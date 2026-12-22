# Simulation Methodology — Petah Tikva Command Center (PTCC)

Companion data: `simulation/baseline.json` (MS Project dates, slack, predecessors and cost
per WBS), `simulation/jira-map.json` (WBS → Jira key), `simulation/state.md` (current
simulation date and round).

Single reference for every simulation agent. It condenses the course material
(Technological Project Management, 8 chapters: lifecycle, initiation, scope & organization,
scheduling, resources & cost, critical-path crashing, progress & budget control, risk)
and applies it to this project. **Agents read this file, not the slides.**

---

## 1. Governance model: plan-driven core, Kanban on top

- The project follows the PMBOK lifecycle taught in the course: **Initiation → Detailed
  Planning → Execution → Closure**, with **control processes** running throughout.
- **MS Project baseline is the plan of record** for dates and cost: 224 working days,
  Jun 24 2026 → May 3 2027, BAC = **₪780,304**.
- **Jira (project `PTCC`, Kanban board) is the execution-tracking layer.** It shows the flow
  of work packages and makes blockers and pending approvals visible. It does not replace
  the baseline, CPM, or Earned Value control.
- Change cost rises across the lifecycle (cheap in planning, expensive in execution).
  Raise scope questions early.

## 2. Roles and authority

| Role | Who | Authority |
|---|---|---|
| Client / final decision-maker | Mayor (Municipality management) | Approves gates, budget, scope changes beyond PM authority |
| Steering Committee (upper) | Mayor, client reps, PM | Approves project form and required changes; decisions bind the PM |
| Internal steering committee | PM + function managers, consultants, contractors | Helps the PM solve problems **within** PM authority |
| **Project Manager** | **Ofek (human)** | Coordinates stakeholders and decides what, when, and with which budget. **Only Ofek moves `Waiting For Approval` / `approval:mayor` issues to `Done`.** |
| Specialist roles | 7 simulation agents | Execute and report on their work packages. Function managers decide **who/how** inside their domain (matrix structure). |

RACI (course ch.3): every work package has **exactly one Responsible owner**, who appears
as the `role:*` label. Others are Consulted or Informed through comments.

## 3. Jira conventions (one shared account)

All actions run under one Jira account, so **identity is carried by labels and comment
prefixes**:

- Owner label: `role:<slug>` (one per issue). Slugs: `project-manager`,
  `command-center-manager`, `systems-integrator`, `senior-software-dev`, `it-representative`,
  `telecom-infra-manager`, `procurement-advisor`, `training-manager`. Sub-roles used only
  on sub-tasks: `field-technician`, `external-contractor`, `training-coordinator`,
  `vendor-instructor`.
- Every comment starts with `[role:<slug>]`.
- Other labels: `wbs:1.x.y`, `approval:mayor`, `critical-path`, `risk:R1`…`risk:R10`,
  `type:change-request`, `msp:aggregated` (1.3.x), `msp:not-in-baseline` (1.2.7).
- Summary format: `[1.4.5] Connect & calibrate 200+ field endpoints`.

### Statuses (use the exact names)

| Status | Meaning / entry rule |
|---|---|
| `To Do` | Not started. |
| `In Progress` | Resources committed (record the actual start date in a comment). |
| `Blocked` | Work stopped by a dependency, permit, vendor, or resource. Comment: cause, who can unblock, expected date, schedule impact. |
| `Waiting For Approval` | Deliverable finished and submitted for sign-off. Comment: decision package (see §6). |
| `Done` | Completion criteria met. **For `approval:mayor` issues, only Ofek may set this.** |

**Agents never move an `approval:mayor` issue, or any issue in `Waiting For Approval`, to
`Done`.** If an approval is rejected, Ofek moves the issue back to `In Progress` and adds the
reason.

## 4. Progress control (course ch.7)

**Control cycle:** measure actuals (scope, time, cost, quality), compare to plan, analyze the
variance, then take corrective or updating action.

**Control cadence.** The interval should be no longer than the WP duration and no shorter
than about 1/3 of it. Control these WPs more often: critical-path WPs, high-cost WPs, WPs
most important to the client, WPs using scarce resources, and high-risk WPs.
- Active `critical-path` WPs: **weekly** status comment.
- Other active WPs: **every two weeks**.
- 1.1.4: **monthly** report to the Steering Committee.

**Percent-complete methods.** State which one you used.
- *Binary* (0/1) or *ternary* (0 / 0.5 / 1): short WPs of about 1 week or less.
- *Output units:* single measurable output, e.g. endpoints connected (1.4.5), cable points
  (1.4.2), dispatchers certified (1.6.1). Preferred when applicable.
- *Weighted stages:* sequential steps with weights summing to 1 (e.g. tender steps).
- *Weighted deliverables:* mixed outputs (e.g. 1.3 design packages, 1.6.4 SOP chapters).

**Remaining-duration forecast.** Classify each variance:
- *One-off* (sick day, late start, a risk event already overcome): remaining = planned
  remaining + the slip already incurred.
- *Constant rate* (slow crew, missing staff): remaining = remaining scope ÷ actual rate.
- *Planning error* (true scope larger than planned): remaining = (remaining + added scope)
  ÷ rate.

**Problem levels.** A *problem* is a critical WP slipping. A *near-problem* is a non-critical
WP becoming critical, or eating past its free float. Moving a WP within its free float is
*not a problem*.

**Early or late start/finish.** Both can hurt. Starting early may come before predecessors
are really done. Finishing early may leave no room to absorb the output. Report both.

**Recovering a slip** (course ch.6 & ch.7): shorten critical WPs (crash the cheapest
option first), or overlap serial critical WPs (fast-track the least risky option). Both
options are decisions for the PM.

### Earned Value (cumulative, from the project start)
- `EV = %complete × WP budget` · `PV = %time elapsed × WP budget` · `AC` = actual cost
- `CV = EV − AC` (< 0 means over budget) · `SV = EV − PV` (< 0 means behind schedule)
- `CPI = EV / AC` · `SPI = EV / PV` (< 1 is unfavorable)
- `EAC optimistic = BAC − CV` · `EAC pessimistic = BAC / CPI`

**Cost baseline per epic** (MS Project, ₪): 1.1 = 103,824 · 1.2 = 23,104 · 1.3 = 47,040 ·
1.4 = 419,200 · 1.5 = 180,400 · 1.6 = 5,648 · 1.7 = 1,088 · **BAC = 780,304**.
1.3 is controlled as one account: do not split its budget across 1.3.1–1.3.6.

## 5. Risk management (course ch.8; project risk register R1–R10)

- **Scoring:** `R = P × L` (5-point scales; impact assessed on cost, time, scope, quality).
- **Response by severity:** high risks: avoid or transfer. Medium: mitigate or transfer.
  Low: accept, with a time/cost reserve and a contingency plan where useful.
- **Monitoring questions** for each status report: Were the planned responses implemented?
  Are they effective? Has exposure changed? Were thresholds crossed? Are there new risks?
- **Symptoms:** report early warning signs, not only risk events that already happened.

| ID | Risk | Primary owner |
|---|---|---|
| R1 | Budget approval delayed by city council | project-manager |
| R2 | Vendor fails to deliver required spec | procurement-advisor |
| R3 | Neighborhood opposition to cameras | telecom-infra-manager |
| R4 | Cyber attack on the command center | it-representative |
| R5 | Tender delayed by bidder petitions | procurement-advisor |
| R6 | Legacy camera integration failure | senior-software-dev |
| R7 | Key personnel leave the team | project-manager |
| R8 | Budget overrun | project-manager |
| R9 | Dispatcher resistance to new methods | training-manager (with command-center-manager) |
| R10 | Power / communications failure in control room | it-representative (with telecom-infra-manager) |

New risks: add a comment tagged `risk:new` with cause → event → impact, P, L, a proposed
response, and an owner.

## 6. Change control and approvals

- **Change request:** a Task under Epic 1.1, labelled `type:change-request`, linked to the
  affected WPs. It states the change, the reason, and the impact on scope, schedule
  (critical path?), cost, and risk, plus options and a recommendation.
- Within PM authority, Ofek decides. If it affects budget, a milestone, or agreed scope,
  add `approval:mayor` → `Waiting For Approval` → Steering Committee.
- **Decision package** (the comment posted when moving to `Waiting For Approval`): the
  deliverable or evidence, the acceptance criteria met, open issues, options, impact
  (₪ / days / risk), and a recommendation. The agent stops there.

## 7. Status comment template

```
[role:<slug>] STATUS <yyyy-mm-dd> — [<wbs>]
Progress: <x>% (<method>) | Actual start: <date> | Remaining: <n> wd | Forecast finish: <date>
Variance: <none | one-off | constant-rate | planning-error> — <one line>
EV note: <optional: EV/PV/AC or CPI/SPI if cost data exists>
Blockers: <none | cause, who unblocks, by when>
Risks: <risk:Rn trend ↑/↓/=, symptoms>
Needs from PM: <none | decision / approval / resource>
```

## 8. Closure (course ch.1)

Hand over the deliverables, complete the documentation (as-built drawings, configs,
manuals), train the client, set up maintenance and support, obtain client acceptance per
the contract, close the accounts, run lessons learned, and release the team.
