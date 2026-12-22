"""Validate and apply agent-proposed Jira actions for the PTCC simulation.

Usage:
  python simulation/scripts/jira_apply.py actions.json [--dry-run] [--pm-approved] [--skip-invalid]
  <agent output> | python simulation/scripts/jira_apply.py - --dry-run

Input: a JSON list of actions, {"actions": [...]}, or agent text that contains fenced
```json blocks (all blocks are merged). Action shapes:
  {"issue": "PTCC-29" | "1.4.2", "action": "comment",        "body": "[role:<slug>] ..."}
  {"issue": ...,                 "action": "transition",     "to": "<exact status>", "body": "optional comment"}
  {"issue": ...,                 "action": "label",          "add": [...], "remove": [...]}
  {"issue": <parent>,            "action": "create-subtask", "summary": "...", "role": "<slug>", "body": "..."}

Guardrails (enforced in code, not only in agent prompts):
  * A transition to Done on an issue labelled `approval:mayor`, or currently in
    `Waiting For Approval`, is BLOCKED unless --pm-approved is passed. Only the human PM passes it.
  * Removing the `approval:mayor` label is BLOCKED unless --pm-approved.
  * Every comment / transition note must start with `[role:<known slug>]`.
  * Status names must match the project's statuses exactly.
By default the whole batch is rejected if any action is invalid; --skip-invalid applies the
valid ones only. --dry-run performs read-only calls and prints the plan without writing.
"""
import argparse
import base64
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STATUSES = ["To Do", "In Progress", "Blocked", "Waiting For Approval", "Done"]
ROLES = {"project-manager", "command-center-manager", "systems-integrator", "senior-software-dev",
         "it-representative", "telecom-infra-manager", "procurement-advisor", "training-manager",
         "field-technician", "external-contractor", "training-coordinator", "vendor-instructor"}
GATE_LABEL = "approval:mayor"
ROLE_PREFIX = re.compile(r"^\s*\[role:([a-z-]+)\]")
ACTIONS = {"comment", "transition", "label", "create-subtask"}


def load_env():
    env = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


class Jira:
    def __init__(self, dry):
        env = load_env()
        self.url = env["JIRA_URL"].rstrip("/")
        self.key = env["JIRA_PROJECT_KEY"]
        self.auth = "Basic " + base64.b64encode(f'{env["JIRA_EMAIL"]}:{env["JIRA_API_TOKEN"]}'.encode()).decode()
        self.dry = dry

    def call(self, method, path, body=None):
        if self.dry and method != "GET":
            return {}
        req = urllib.request.Request(self.url + path, method=method,
                                     data=json.dumps(body).encode() if body is not None else None,
                                     headers={"Authorization": self.auth, "Accept": "application/json",
                                              "Content-Type": "application/json"})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    raw = r.read()
                    time.sleep(0.1)
                    return json.loads(raw) if raw else {}
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 3:
                    time.sleep(2 * (attempt + 1))
                    continue
                raise RuntimeError(f"{method} {path} -> HTTP {e.code}: {e.read().decode()[:300]}") from None


def adf(text):
    return {"type": "doc", "version": 1, "content": [
        {"type": "paragraph", "content": [{"type": "text", "text": ln}]} for ln in text.splitlines() if ln.strip()]}


def parse_input(raw):
    raw = raw.strip()
    blocks = re.findall(r"```json\s*(.*?)```", raw, flags=re.S)
    chunks = blocks if blocks else [raw]
    actions = []
    for c in chunks:
        data = json.loads(c)
        if isinstance(data, dict):
            data = data.get("actions", [data])
        actions.extend(data)
    return actions


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stdin.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", help="JSON file path, or '-' for stdin")
    ap.add_argument("--dry-run", action="store_true", help="validate and preview only; no writes")
    ap.add_argument("--pm-approved", action="store_true",
                    help="HUMAN PM ONLY: allow Done on approval:mayor / Waiting For Approval issues")
    ap.add_argument("--skip-invalid", action="store_true", help="apply valid actions even if others are rejected")
    a = ap.parse_args()

    raw = sys.stdin.read() if a.source == "-" else Path(a.source).read_text(encoding="utf-8")
    try:
        actions = parse_input(raw)
    except (json.JSONDecodeError, AttributeError) as e:
        sys.exit(f"Input is not valid JSON actions: {e}")

    jira = Jira(a.dry_run)
    wbs_map = json.loads((ROOT / "simulation/jira-map.json").read_text(encoding="utf-8"))
    cache = {}

    def issue(key):
        if key not in cache:
            f = jira.call("GET", f"/rest/api/3/issue/{key}?fields=status,labels,summary,issuetype")["fields"]
            cache[key] = {"status": f["status"]["name"].strip(), "labels": f["labels"],
                          "summary": f["summary"], "type": f["issuetype"]["name"]}
        return cache[key]

    def check_role(text, what):
        m = ROLE_PREFIX.match(text or "")
        if not m:
            return f"{what} must start with [role:<slug>]"
        if m.group(1) not in ROLES:
            return f"unknown role '{m.group(1)}'"
        return None

    plan, rejected = [], []
    for n, act in enumerate(actions, 1):
        errs, warn = [], []
        kind = act.get("action")
        ref = str(act.get("issue", "")).strip()
        key = wbs_map.get(ref, ref)
        if kind not in ACTIONS:
            errs.append(f"unknown action '{kind}'")
        if not re.fullmatch(rf"{jira.key}-\d+", key or ""):
            errs.append(f"cannot resolve issue '{ref}'")
        info = None
        if not errs:
            try:
                info = issue(key)
            except RuntimeError as e:
                errs.append(str(e))
        if info:
            gated = GATE_LABEL in info["labels"] or info["status"] == "Waiting For Approval"
            if kind == "comment":
                errs += [e for e in [check_role(act.get("body"), "comment")] if e]
            elif kind == "transition":
                to = act.get("to")
                if to not in STATUSES:
                    errs.append(f"status '{to}' is not one of {STATUSES} (exact names)")
                elif to == info["status"]:
                    warn.append(f"already in '{to}' (no-op)")
                if to == "Done" and gated and not a.pm_approved:
                    errs.append("GUARDRAIL: Done on an approval:mayor / Waiting For Approval issue "
                                "requires the human PM (--pm-approved)")
                if to == "Waiting For Approval" and not act.get("body"):
                    errs.append("moving to Waiting For Approval requires a decision-package comment (body)")
                if act.get("body"):
                    errs += [e for e in [check_role(act["body"], "transition note")] if e]
            elif kind == "label":
                add, rem = act.get("add", []), act.get("remove", [])
                if not add and not rem:
                    errs.append("label action needs 'add' and/or 'remove'")
                if GATE_LABEL in rem and not a.pm_approved:
                    errs.append("GUARDRAIL: removing approval:mayor requires --pm-approved")
                if any(" " in x for x in add):
                    errs.append("labels cannot contain spaces")
            elif kind == "create-subtask":
                if info["type"] == "Subtask":
                    errs.append("parent cannot be a sub-task")
                if not act.get("summary"):
                    errs.append("summary required")
                if act.get("role") not in ROLES:
                    errs.append("role must be a known slug")
                if act.get("body"):
                    errs += [e for e in [check_role(act["body"], "sub-task description")] if e]
        entry = {"n": n, "key": key, "act": act, "info": info, "warn": warn}
        (rejected if errs else plan).append((entry, errs))

    print(f"{'DRY-RUN' if a.dry_run else 'APPLY'}: {len(actions)} action(s), "
          f"{len(plan)} valid, {len(rejected)} rejected{' [PM-APPROVED MODE]' if a.pm_approved else ''}")
    for entry, errs in plan + rejected:
        act, info = entry["act"], entry["info"] or {}
        what = act.get("action")
        detail = {"transition": lambda: f"{info.get('status')} -> {act.get('to')}",
                  "label": lambda: f"+{act.get('add', [])} -{act.get('remove', [])}",
                  "comment": lambda: (act.get("body") or "")[:70].replace("\n", " "),
                  "create-subtask": lambda: f"'{act.get('summary')}' role:{act.get('role')}"}.get(what, lambda: "")()
        mark = "REJECT" if errs else "ok"
        print(f"  #{entry['n']:<2} {mark:<6} {entry['key']:<9} {what:<14} {detail}")
        for e in errs:
            print(f"         ! {e}")
        for w in entry["warn"]:
            print(f"         ~ {w}")

    if rejected and not a.skip_invalid:
        sys.exit("\nBatch rejected: fix the actions above or pass --skip-invalid. Nothing was applied.")
    if a.dry_run:
        print("\nDry run: nothing was written.")
        return

    done = 0
    for entry, _ in plan:
        act, key, info = entry["act"], entry["key"], entry["info"]
        try:
            if act["action"] == "comment":
                jira.call("POST", f"/rest/api/3/issue/{key}/comment", {"body": adf(act["body"])})
            elif act["action"] == "transition":
                if act["to"] != info["status"]:
                    trs = jira.call("GET", f"/rest/api/3/issue/{key}/transitions")["transitions"]
                    t = next((x for x in trs if x["to"]["name"].strip() == act["to"]), None)
                    if not t:
                        raise RuntimeError(f"no workflow transition to '{act['to']}'")
                    if act.get("body"):
                        jira.call("POST", f"/rest/api/3/issue/{key}/comment", {"body": adf(act["body"])})
                    jira.call("POST", f"/rest/api/3/issue/{key}/transitions", {"transition": {"id": t["id"]}})
                    if act["to"] == "Done" and a.pm_approved and (GATE_LABEL in info["labels"]
                                                                   or info["status"] == "Waiting For Approval"):
                        jira.call("POST", f"/rest/api/3/issue/{key}/comment", {"body": adf(
                            "[role:project-manager] APPROVED by the PM; closed via jira_apply.py --pm-approved.")})
                    info["status"] = act["to"]
            elif act["action"] == "label":
                ops = [{"add": x} for x in act.get("add", [])] + [{"remove": x} for x in act.get("remove", [])]
                jira.call("PUT", f"/rest/api/3/issue/{key}", {"update": {"labels": ops}})
            elif act["action"] == "create-subtask":
                wbs = next((x for x in info["labels"] if x.startswith("wbs:")), None)
                labels = [f"role:{act['role']}"] + ([wbs] if wbs else []) + act.get("labels", [])
                res = jira.call("POST", "/rest/api/3/issue", {"fields": {
                    "project": {"key": jira.key}, "issuetype": {"name": "Subtask"}, "parent": {"key": key},
                    "summary": act["summary"], "labels": labels,
                    **({"description": adf(act["body"])} if act.get("body") else {})}})
                print(f"  created {res.get('key')} under {key}")
            done += 1
        except RuntimeError as e:
            print(f"  ERROR #{entry['n']} {key}: {e}")
    print(f"\nApplied {done}/{len(plan)} action(s).")


if __name__ == "__main__":
    main()
