# Simulation State — handoff

| Item | Value |
|---|---|
| Simulation date | **2026-12-22** (Tuesday), day 130 of 224 in the baseline |
| Next round | **Round 1**: status week 2026-12-22 → 2026-12-29 |
| Jira | `https://ofekbilly.atlassian.net`, project **PTCC**, board "KAN board" (id 2) |
| Credentials | local `.env` only (git-ignored) |
| Human PM | Ofek. **Only he** moves `approval:mayor` / `Waiting For Approval` issues to `Done` |

## Completed setup (2026-12-22)
1. `.env` / `.env.*` added to `.gitignore`. Read-only Jira connectivity check passed.
2. `simulation/methodology.md` written (course concepts applied to PTCC).
3. 7 role agents in `.claude/agents/` (haiku/sonnet). They are read-only and return proposed
   Jira actions as JSON.
4. MS Project baseline exported from `source/project-plan.mpp`, then saved as
   `simulation/baseline.json`.
5. Placeholders PTCC-1, PTCC-2 and PTCC-3 deleted.
6. Backlog seeded by `simulation/scripts/seed_jira_backlog.py`. Keys are in
   `simulation/jira-map.json`.
   - **55 issues** (PTCC-4 … PTCC-58): 7 Epics, 35 Tasks, 13 Sub-tasks.
   - Status: 24 Done · 8 In Progress · 23 To Do.
   - Labels: 26 `critical-path` · 8 `approval:mayor` · 7 `msp:aggregated` · 1 `msp:not-in-baseline`.
   - Gates G1–G4 are Done (historical, closed by the PM with seed comments). G5–G8 are open.

## Position at 2026-12-22 (from the baseline)
- **In Progress:**
  - 1.4.2 cabling (PTCC-29): planned 27%, 4 of 15 wd, critical.
  - 1.5.3 106 sync (PTCC-35): planned 31%, 14 of 45 wd, 45 wd slack.
  - 1.1.2–1.1.4 (PTCC-12/13/14): 58% elapsed.
- **Next up:**
  - 1.4.3 server room (PTCC-30) starts 2027-01-07.
  - 1.4.4 video wall (PTCC-31) starts 2027-01-21.
  - 1.4.5 endpoints (PTCC-32) starts 2027-02-04. It needs 1.4.4 and 1.5.2, plus permits.
- **Open gates:**
  - G5 ATP (PTCC-37), 2027-04-28.
  - G6 SOP (PTCC-41), 2027-02-10.
  - G7 launch (PTCC-44), 2027-05-03.
  - G8 handover (PTCC-45), 2027-05-03.

## Apply tool (built)
`simulation/scripts/jira_apply.py <file|-> [--dry-run] [--pm-approved] [--skip-invalid]`
- Accepts a JSON list, `{"actions": [...]}`, or raw agent text containing fenced `json`
  blocks. Issues can be given as a key or a WBS code (resolved via `jira-map.json`).
- **Guardrails in code:**
  - `Done` on an `approval:mayor` or `Waiting For Approval` issue is blocked without
    `--pm-approved`, which only Ofek passes.
  - Removing `approval:mayor` is blocked the same way.
  - Comments and notes must start with `[role:<known slug>]`.
  - Status names must be exact.
  - `Waiting For Approval` requires a decision-package comment.
- If any action is invalid, the whole batch is rejected unless `--skip-invalid` is passed.

Optional later: "blocks" issue links from the baseline predecessors.

## Round 1 prompt (paste into a new session)

```
Continue the PTCC simulation. Read simulation/state.md, simulation/methodology.md and
simulation/backlog-plan.md. Do not commit or push without my approval.

Round 1 = status week 2026-12-22 → 2026-12-29.
1. Read issues and comments from Jira (read-only) for the In Progress issues and for
   issues starting within 3 weeks.
2. For each active or soon-starting issue, invoke its owner agent (from the role:* label)
   with the issue key, the baseline row from simulation/baseline.json, the current status
   and the recent comments. Run: telecom-infra-manager (1.4.2, prep for 1.4.5 permits),
   senior-software-dev (1.5.3), it-representative (1.4.3 readiness), systems-integrator
   (1.4.4 readiness), training-manager and command-center-manager (prep for 1.6.4 / 1.6.1).
3. Inject at most ONE realistic disturbance consistent with the risk register (e.g., an R3
   symptom on endpoint permits, or a vendor lead-time slip on server-room hardware) and
   let the owners react.
4. Merge the agents' actions into one file and run
   simulation/scripts/jira_apply.py <file> --dry-run. Show me the preview. Apply without
   --dry-run only after I approve. Never pass --pm-approved unless I explicitly say so.
5. Write any PM decisions I need to make as a short list. Then update simulation/state.md
   (date → 2026-12-29, round → 2, a summary of what changed).
```
