"""Seed the PTCC Jira backlog from simulation/backlog-plan.md + simulation/baseline.json.

Usage:  python simulation/scripts/seed_jira_backlog.py [--dry-run]
Reads JIRA_URL / JIRA_EMAIL / JIRA_API_TOKEN / JIRA_PROJECT_KEY from .env (never printed).
Idempotent: an issue whose `wbs:<code>` label (or sub-task summary) already exists is skipped.
Writes simulation/jira-map.json (wbs/sub-task -> issue key).
"""
import base64
import datetime as dt
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SIM_DATE = dt.date(2026, 12, 22)
DRY = "--dry-run" in sys.argv

# --- backlog definition (mirrors simulation/backlog-plan.md) -----------------
EPICS = {
    "1.1": ("Project Management", "project-manager"),
    "1.2": ("Procurement, Tenders & Contracts", "procurement-advisor"),
    "1.3": ("Detailed Engineering Design", "telecom-infra-manager"),
    "1.4": ("Physical Build & Control Room Infrastructure", "telecom-infra-manager"),
    "1.5": ("Software Deployment & System Integration", "systems-integrator"),
    "1.6": ("Training & Procedures", "training-manager"),
    "1.7": ("Launch, Commissioning & Handover", "command-center-manager"),
}
# wbs: (title, owner role, consulted, gate, risks, progress method)
TASKS = {
    "1.1.1": ("Project initiation & planning (schedule, budget, resources)", "project-manager", "", "G1", [], "binary"),
    "1.1.2": ("Monitoring, control & status meetings", "project-manager", "all roles", "", [], "level of effort (time elapsed)"),
    "1.1.3": ("Risk management & change control", "project-manager", "all roles", "", [], "level of effort; parent for change requests and the R1-R10 register"),
    "1.1.4": ("Periodic reporting to steering committee & city management", "project-manager", "", "", ["R1", "R8"], "level of effort (monthly reports)"),
    "1.2.1": ("Draft municipal tender & requirements (RFP)", "procurement-advisor", "it-representative, systems-integrator", "", [], "weighted stages"),
    "1.2.2": ("Legal, regulatory & privacy compliance review", "procurement-advisor", "it-representative", "", [], "weighted stages"),
    "1.2.3": ("Publish tender & receive vendor bids", "procurement-advisor", "", "", ["R5"], "weighted stages"),
    "1.2.4": ("Technical & economic evaluation of bids", "procurement-advisor", "systems-integrator, it-representative", "", [], "weighted stages"),
    "1.2.5": ("Site visits & vendor demos", "procurement-advisor", "systems-integrator, it-representative", "", [], "ternary"),
    "1.2.6": ("Select winning vendor & close commercial terms", "procurement-advisor", "", "G2", ["R2"], "ternary"),
    "1.2.7": ("Sign contract & issue notice to proceed", "procurement-advisor", "", "G3", ["R2"], "binary (zero-duration milestone)"),
    "1.3.1": ("Bill of quantities & supplementary specifications", "telecom-infra-manager", "it-representative, systems-integrator", "", [], "weighted deliverables (1.3 account)"),
    "1.3.2": ("Electrical, lighting & backup-power design", "telecom-infra-manager", "it-representative", "", ["R10"], "weighted deliverables (1.3 account)"),
    "1.3.3": ("Structural & raised-floor design", "telecom-infra-manager", "", "", [], "weighted deliverables (1.3 account)"),
    "1.3.4": ("HVAC, drainage & fire-suppression design", "telecom-infra-manager", "", "", [], "weighted deliverables (1.3 account)"),
    "1.3.5": ("Ergonomic layout: video wall, consoles & workflow", "command-center-manager", "systems-integrator", "", [], "weighted deliverables (1.3 account)"),
    "1.3.6": ("Approved architectural installation drawings", "telecom-infra-manager", "command-center-manager", "G4", [], "weighted deliverables (1.3 account)"),
    "1.4.1": ("Construction, renovation & architectural finishing", "telecom-infra-manager", "", "", [], "weighted stages"),
    "1.4.2": ("Structured cabling, communications & power points", "telecom-infra-manager", "it-representative", "", [], "output units (cable/power points)"),
    "1.4.3": ("On-site server room & computing equipment", "it-representative", "systems-integrator", "", ["R10"], "weighted deliverables"),
    "1.4.4": ("Video wall & ergonomic workstations", "systems-integrator", "command-center-manager", "", [], "weighted deliverables"),
    "1.4.5": ("Connect & calibrate 200+ field endpoints (cameras, IoT)", "telecom-infra-manager", "systems-integrator, senior-software-dev", "", ["R3"], "output units (endpoints passed / total)"),
    "1.5.1": ("Configure COTS platform, permissions & interfaces", "systems-integrator", "it-representative", "", [], "weighted stages"),
    "1.5.2": ("API integration with existing city camera network (~80 cameras)", "senior-software-dev", "systems-integrator, it-representative", "", ["R6"], "output units (cameras integrated)"),
    "1.5.3": ("Sync with the municipal 106 hotline", "senior-software-dev", "systems-integrator (50%)", "", [], "weighted stages"),
    "1.5.4": ("Backup, cyber & business continuity (DRP)", "senior-software-dev", "it-representative", "", ["R4", "R10"], "weighted stages"),
    "1.5.5": ("Acceptance testing (ATP) & end-to-end QA", "systems-integrator", "command-center-manager, it-representative", "G5", [], "output units (test cases passed)"),
    "1.6.1": ("Dispatcher training on the C2 system (~15 dispatchers)", "training-manager", "command-center-manager", "", ["R9"], "output units (dispatchers certified)"),
    "1.6.2": ("Patrol & enforcement training on the field app", "training-manager", "", "", [], "ternary"),
    "1.6.3": ("Management emergency training & strategic reporting", "training-manager", "", "", [], "ternary"),
    "1.6.4": ("Write & roll out the municipal SOP handbook", "command-center-manager", "training-manager", "G6", ["R9"], "weighted deliverables (SOP chapters)"),
    "1.7.1": ("Hot run-in period (gradual cutover)", "command-center-manager", "all roles", "", [], "weighted stages (shadow, parallel, primary)"),
    "1.7.2": ("Punch-list tracking & final fixes", "systems-integrator", "all roles", "", [], "output units (punch items closed)"),
    "1.7.3": ("Official launch & capability demo", "project-manager", "command-center-manager", "G7", [], "binary"),
    "1.7.4": ("Formal handover to municipal operations", "project-manager", "command-center-manager", "G8", [], "binary (milestone)"),
}
# parent wbs: [(title, role label)]
SUBTASKS = {
    "1.2.4": [("Threshold compliance screening (100% pass/fail)", "procurement-advisor"),
              ("Weighted scoring & cost-benefit model", "procurement-advisor")],
    "1.4.5": [("Permits & site-access coordination", "telecom-infra-manager"),
              ("Batch A - 50 endpoints", "field-technician"),
              ("Batch B - 50 endpoints", "external-contractor"),
              ("Batch C - 50 endpoints", "external-contractor"),
              ("Batch D - 50+ endpoints", "external-contractor"),
              ("Per-endpoint acceptance log (signed test per point)", "telecom-infra-manager")],
    "1.5.4": [("Cyber hardening & penetration test", "it-representative"),
              ("DR failover drill (blackout / network loss)", "senior-software-dev")],
    "1.6.1": [("Shift-overlap training schedule (no impact on 106 ops)", "training-coordinator"),
              ("Vendor-led UI & simulator sessions", "vendor-instructor"),
              ("Certification exams & competency sign-off", "training-manager")],
}
GATE_TEXT = {
    "G1": "Project management plan & baseline - Steering Committee",
    "G2": "Winning vendor & commercial terms - Tender committee, then Mayor",
    "G3": "Contract signature & notice to proceed - Mayor (+ treasurer)",
    "G4": "Approved-for-construction drawings - Steering Committee",
    "G5": "ATP results, go/no-go for run-in - Steering Committee",
    "G6": "Municipal SOP handbook - Mayor / Municipality management",
    "G7": "Launch event & capability demo - Mayor's office",
    "G8": "Formal handover & closure report - Steering Committee",
}


# --- helpers ------------------------------------------------------------------
def load_env():
    env = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


ENV = load_env()
URL = ENV["JIRA_URL"].rstrip("/")
KEY = ENV["JIRA_PROJECT_KEY"]
AUTH = "Basic " + base64.b64encode(f'{ENV["JIRA_EMAIL"]}:{ENV["JIRA_API_TOKEN"]}'.encode()).decode()
ERRORS = []


def api(method, path, body=None):
    if DRY and method != "GET":
        api.n = getattr(api, "n", 0) + 1
        return {"key": f"DRY-{api.n}"}
    req = urllib.request.Request(URL + path, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": AUTH, "Accept": "application/json",
                                          "Content-Type": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                time.sleep(0.12)
                raw = r.read()
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 3:
                time.sleep(2 * (attempt + 1))
                continue
            msg = f"{method} {path} -> {e.code}: {e.read().decode()[:300]}"
            ERRORS.append(msg)
            print("  ERROR", msg)
            return None


def adf(lines):
    return {"type": "doc", "version": 1,
            "content": [{"type": "paragraph", "content": [{"type": "text", "text": ln}]} for ln in lines if ln]}


def workdays(a, b):  # inclusive count Mon-Fri
    n, d = 0, a
    while d <= b:
        n += d.weekday() < 5
        d += dt.timedelta(days=1)
    return n


def status_for(start, finish):
    s, f = dt.date.fromisoformat(start), dt.date.fromisoformat(finish)
    if f < SIM_DATE:
        return "Done"
    if s <= SIM_DATE:
        return "In Progress"
    return "To Do"


# --- baseline -----------------------------------------------------------------
BL = {t["wbs"]: t for t in json.loads((ROOT / "simulation/baseline.json").read_text(encoding="utf-8"))["tasks"]}


def baseline_for(wbs):
    if wbs.startswith("1.3."):
        b = dict(BL["1.3"]); b["note"] = "MS Project models 1.3 as ONE task (ID 14): dates, cost and EV are shared at the 1.3 level."
        return b
    if wbs == "1.2.7":
        b = dict(BL["1.2.6"]); b.update(start=b["finish"], dur_wd=0, cost_ils=0, msp_id=None, preds=["1.2.6"], critical=True)
        b["note"] = "Not a separate MS Project task: modelled as a zero-duration milestone at the finish of 1.2.6 (critical, since 1.3 cannot start without a contract)."
        return b
    return BL[wbs]


# --- existing issues (idempotency) -----------------------------------------------
existing = {}
start_at = None
while True:
    q = f"/rest/api/3/search/jql?jql=project%3D{KEY}&maxResults=100&fields=summary,labels"
    if start_at:
        q += "&nextPageToken=" + urllib.request.quote(start_at)
    res = api("GET", q) or {}
    for i in res.get("issues", []):
        for lb in i["fields"]["labels"]:
            if lb.startswith("wbs:"):
                existing.setdefault(lb[4:], i["key"])
        existing.setdefault("sub:" + i["fields"]["summary"], i["key"])
    start_at = res.get("nextPageToken")
    if not start_at:
        break

mapping = {}
created = {"Epic": 0, "Task": 0, "Subtask": 0}
plan_status = {}
comments = {}


def create(kind, wbs_key, fields):
    if wbs_key in existing:
        print(f"  skip {wbs_key} (exists {existing[wbs_key]})")
        return existing[wbs_key]
    fields.update(project={"key": KEY}, issuetype={"name": kind})
    res = api("POST", "/rest/api/3/issue", {"fields": fields})
    if res and "key" in res:
        created[kind] += 1
        print(f"  {kind:<7} {res['key']:<9} {fields['summary']}")
        return res["key"]
    return None


# Epics
for wbs, (title, role) in EPICS.items():
    b = BL[wbs]
    kids = [t for t in TASKS if t.startswith(wbs + ".")]
    st = [status_for(baseline_for(k)["start"], baseline_for(k)["finish"]) for k in kids]
    estatus = "Done" if all(s == "Done" for s in st) else ("To Do" if all(s == "To Do" for s in st) else "In Progress")
    labels = [f"wbs:{wbs}", f"role:{role}", f"msp:{b['msp_id']}"] + (["msp:aggregated"] if wbs == "1.3" else [])
    desc = [f"WBS {wbs} - {title}. MS Project ID {b['msp_id']}.",
            f"Baseline: {b['start']} to {b['finish']} ({b['dur_wd']} working days). Cost baseline: ILS {b['cost_ils']:,.0f}.",
            f"Epic owner: role:{role}. Follow simulation/methodology.md for status, EV and approvals."]
    k = create("Epic", wbs, {"summary": f"[{wbs}] {title}", "labels": labels, "description": adf(desc),
                              "customfield_10015": b["start"], "duedate": b["finish"]})
    mapping[wbs] = k
    plan_status[k] = estatus

# Tasks
for wbs, (title, role, consulted, gate, risks, method) in TASKS.items():
    b = baseline_for(wbs)
    labels = [f"wbs:{wbs}", f"role:{role}"] + [f"risk:{r}" for r in risks]
    if b.get("msp_id") and not wbs.startswith("1.3."):
        labels.append(f"msp:{b['msp_id']}")
    if wbs.startswith("1.3."):
        labels.append("msp:aggregated")
    if wbs == "1.2.7":
        labels.append("msp:not-in-baseline")
    if b["critical"]:
        labels.append("critical-path")
    if gate:
        labels.append("approval:mayor")
    desc = [f"WBS {wbs} - {title}." + (f" MS Project ID {b['msp_id']}." if b.get("msp_id") else ""),
            f"Baseline: {b['start']} to {b['finish']} ({b['dur_wd']} wd), total slack {b['total_slack_wd']} wd"
            + ("; CRITICAL PATH." if b["critical"] else "."),
            f"Predecessors: {', '.join(b['preds']) or 'none'}. Cost baseline: ILS {b['cost_ils']:,.0f}.",
            f"Owner (Responsible): role:{role}." + (f" Consulted: {consulted}." if consulted else ""),
            f"Progress method: {method}.",
            (f"DECISION GATE {gate}: {GATE_TEXT[gate]}. Owner moves to 'Waiting For Approval' with a decision package; "
             "ONLY the human PM (Ofek) may move it to Done.") if gate else "",
            b.get("note", "")]
    epic = wbs.rsplit(".", 1)[0]
    k = create("Task", wbs, {"summary": f"[{wbs}] {title}", "labels": labels, "description": adf(desc),
                              "parent": {"key": mapping[epic]}, "customfield_10015": b["start"], "duedate": b["finish"]})
    mapping[wbs] = k
    s = status_for(b["start"], b["finish"])
    plan_status[k] = s
    if s == "In Progress":
        s0, f0 = dt.date.fromisoformat(b["start"]), dt.date.fromisoformat(b["finish"])
        done_wd, tot = workdays(s0, SIM_DATE), workdays(s0, f0)
        comments[k] = (f"[role:project-manager] SEED {SIM_DATE}: simulation start. Planned progress per baseline: "
                       f"{round(100 * done_wd / tot)}% ({done_wd} of {tot} working days elapsed). "
                       f"Actual status to be reported by role:{role} in Round 1.")
    elif s == "Done" and gate:
        comments[k] = (f"[role:project-manager] SEED {SIM_DATE}: gate {gate} ({GATE_TEXT[gate]}) was approved on the "
                       f"baseline date {b['finish']}. Closed at simulation start by the PM.")

# Sub-tasks
for parent, subs in SUBTASKS.items():
    pb = baseline_for(parent)
    for title, role in subs:
        summ = f"[{parent}] {title}"
        desc = [f"Sub-task of WBS {parent}. Window: parent baseline {pb['start']} to {pb['finish']} (sub-tasks have no date fields in this project).",
                f"Owner label: role:{role}." + ("" if role in {r for _, r, *_ in TASKS.values()} else
                                                 f" Updates are written by the managing agent of {parent}.")]
        k = create("Subtask", "sub:" + summ, {"summary": summ, "labels": [f"wbs:{parent}", f"role:{role}"],
                                               "description": adf(desc), "parent": {"key": mapping[parent]}})
        mapping[summ] = k
        plan_status[k] = plan_status.get(mapping[parent], "To Do")

# Transitions
moved = 0
for k, target in plan_status.items():
    if not k or target == "To Do" or DRY:
        continue
    cur = api("GET", f"/rest/api/3/issue/{k}?fields=status")
    if cur and cur["fields"]["status"]["name"].strip().lower() == target.lower():
        continue
    tr = api("GET", f"/rest/api/3/issue/{k}/transitions") or {"transitions": []}
    t = next((x for x in tr["transitions"] if x["to"]["name"].strip().lower() == target.lower()), None)
    if not t:
        ERRORS.append(f"{k}: no transition to {target}")
        continue
    if api("POST", f"/rest/api/3/issue/{k}/transitions", {"transition": {"id": t["id"]}}) is not None:
        moved += 1

# Seed comments
for k, text in comments.items():
    if k and not DRY:
        api("POST", f"/rest/api/3/issue/{k}/comment", {"body": adf([text])})

if not DRY:
    (ROOT / "simulation/jira-map.json").write_text(json.dumps(mapping, indent=1, ensure_ascii=False), encoding="utf-8")
counts = {s: sum(1 for v in plan_status.values() if v == s) for s in ("Done", "In Progress", "To Do")}
print(f"\ncreated={created} transitions={moved} comments={len(comments)} planned_status={counts} errors={len(ERRORS)}")
for e in ERRORS:
    print(" -", e)
