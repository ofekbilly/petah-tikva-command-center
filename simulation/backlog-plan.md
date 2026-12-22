# PTCC Jira Backlog — Plan

Status: **CREATED in Jira on 2026-12-22** (PTCC-4 … PTCC-58) by
`simulation/scripts/seed_jira_backlog.py`. Issue keys are in `simulation/jira-map.json`.
Target: project `PTCC` (team-managed, board "KAN board"), shared account, labels as in
`methodology.md` §3. Issue types available: Epic → Task → Subtask.

## 1. WBS reconciliation (report 35 WPs vs. MS Project 29 tasks)

| | Report WBS | MS Project baseline |
|---|---|---|
| 1.1 | 4 | 4 |
| 1.2 | 7 | 6 (no 1.2.7) |
| 1.3 | 6 | 1 (aggregated) |
| 1.4–1.7 | 5 + 5 + 4 + 4 | same |
| **Total** | **35** | **29** |

**Recommendation: Jira mirrors the report WBS (35 Tasks). MS Project stays the
schedule/cost baseline. Don't edit the baseline.**
- **1.3.1–1.3.6** become 6 Tasks labelled `msp:aggregated`. All of them carry the
  MS Project dates of the single 1.3 task. Cost (₪47,040) and EV are controlled at the
  1.3 level, and progress uses the *weighted-deliverables* method (6 design packages, equal
  weight unless the PM decides otherwise). Reason: these are separate engineering
  deliverables (power, structure, HVAC/fire, ergonomics, drawings) with different owners
  and reviewers. Hiding them would hide real work and risk.
- **1.2.7** (contract signature & notice to proceed) becomes a Task labelled
  `msp:not-in-baseline` + `approval:mayor`. It is modelled as a **zero-duration milestone at
  the finish of 1.2.6** (in MS Project its work sits inside 1.2.6). It sits on the critical
  path, because construction cannot start without a signed contract.
- Every Task carries `wbs:<code>` and, where it maps 1:1, `msp:<id>` for traceability.
- Known cost-form gaps (report forms vs. MS Project): 1.2.4 ₪4,500 vs ₪5,920; 1.4.5
  ₪320,000 vs ₪338,400; 1.5.2 ₪85,000 vs ₪42,480. **MS Project values are the BAC.**

**Critical path, verified against the MS Project `Critical` flag** (exported from
`source/project-plan.mpp`; see `simulation/baseline.json`): 1.1.1 → 1.2.1 → 1.2.3 →
1.2.4 → 1.2.5 → 1.2.6 (+1.2.7) → 1.3 → 1.4.1–1.4.5 → 1.5.5 → 1.7.1–1.7.4. This matches
the AON chain `3 → 8 → 10 → 11–14 → 16–20 → 26 → 33–36`. MS Project **also** flags
1.1.2–1.1.4 as critical, because these level-of-effort tasks span the whole project and so
have zero slack. They carry the label too, but slips there do not move handover.
Non-critical: 1.2.2 (11 wd slack), 1.5.1–1.5.4 (45 wd), 1.6.x (46 wd). The label is on 26
Tasks.

## 2. Decision gates (`approval:mayor`)

| Gate | Task | What is signed off | Who signs |
|---|---|---|---|
| G1 | 1.1.1 | Project management plan & baseline (schedule, budget, resources) | Steering Committee |
| G2 | 1.2.6 | Winning vendor & commercial terms | Tender committee → Mayor |
| G3 | 1.2.7 | Contract signature & notice to proceed | Mayor (+ treasurer) |
| G4 | 1.3.6 | Approved-for-construction drawings (go for build) | Steering Committee |
| G5 | 1.5.5 | ATP results: go / no-go for run-in | Steering Committee |
| G6 | 1.6.4 | Municipal SOP handbook | Mayor / Municipality management |
| G7 | 1.7.3 | Launch event & capability demo (Mayor's calendar) | Mayor's office |
| G8 | 1.7.4 | Formal handover; closure report signed by steering-committee reps | Steering Committee |
| — | any `type:change-request` affecting budget, a milestone or agreed scope | Change approval | Steering Committee |

**How gates flow:** the owner agent finishes the deliverable and moves the issue to
`Waiting For Approval`, posting a decision package. It stays there until Ofek records the
decision (a comment `[role:project-manager] APPROVED/REJECTED — <ref>`) and sets
`Done`, or returns it to `In Progress`. Successor WPs that depend on a gate stay `To Do`,
or go `Blocked` if work is already staffed. Because one account is shared, Jira itself
cannot enforce this. Enforce it in the (future) apply script: refuse any `Done` transition
on `approval:mayor` issues that doesn't come from Ofek.

## 3. Epics, Tasks and Sub-tasks (7 + 35 + 13 = 55 issues)

Format: `WBS — Task` · owner role · flags · (MS Project cost ₪)

### Epic 1.1 — Project Management · owner `project-manager` (₪103,824)
- 1.1.1 Project initiation & planning (schedule, budget, resources) · project-manager · G1, CP (1,680)
- 1.1.2 Monitoring, control & status meetings · project-manager (26,880)
- 1.1.3 Risk management & change control · project-manager (26,880). This Task is the parent
  for change requests and holds the R1–R10 register.
- 1.1.4 Periodic reporting to steering committee & city management · project-manager (48,384)

### Epic 1.2 — Procurement, Tenders & Contracts · owner `procurement-advisor` (₪23,104)
- 1.2.1 Draft municipal tender & requirements (RFP) · procurement-advisor · CP (6,048)
- 1.2.2 Legal, regulatory & privacy compliance review · procurement-advisor (C: it-representative) (1,920)
- 1.2.3 Publish tender & receive bids · procurement-advisor · CP · risk:R5 (4,032)
- 1.2.4 Technical & economic evaluation of bids · procurement-advisor · CP (5,920)
  - Sub: Threshold compliance screening (100% pass/fail) · procurement-advisor
  - Sub: Weighted scoring & cost-benefit model · procurement-advisor (C: systems-integrator, it-representative)
- 1.2.5 Site visits & vendor demos · procurement-advisor · CP (2,160)
- 1.2.6 Select winning vendor & close commercial terms · procurement-advisor · G2, CP · risk:R2 (3,024)
- 1.2.7 Sign contract & notice to proceed · procurement-advisor · G3, CP · `msp:not-in-baseline` (0)

### Epic 1.3 — Detailed Engineering Design · owner `telecom-infra-manager` (₪47,040, one control account)
All 1.3.x Tasks: CP, `msp:aggregated`. Consulted: it-representative 30%, systems-integrator 20%.
- 1.3.1 Bill of quantities & supplementary specs · telecom-infra-manager
- 1.3.2 Electrical, lighting & backup-power design · telecom-infra-manager · risk:R10
- 1.3.3 Structural & raised-floor design · telecom-infra-manager
- 1.3.4 HVAC, drainage & fire-suppression design · telecom-infra-manager
- 1.3.5 Ergonomic layout: video wall, consoles, workflow · command-center-manager
- 1.3.6 Approved architectural installation drawings · telecom-infra-manager · G4

### Epic 1.4 — Physical Build & Control Room Infrastructure · owner `telecom-infra-manager` (₪419,200)
- 1.4.1 Construction, renovation & finishing · telecom-infra-manager · CP (28,000)
- 1.4.2 Structured cabling, comms & power points · telecom-infra-manager · CP (25,200)
- 1.4.3 On-site server room & computing equipment · it-representative · CP (16,800)
- 1.4.4 Video wall & ergonomic workstations · systems-integrator · CP (10,800)
- 1.4.5 Connect & calibrate 200+ field endpoints · telecom-infra-manager · CP · risk:R3 (338,400)
  - Sub: Permits & site-access coordination (municipal works permits, property owners) · telecom-infra-manager
  - Sub: Batch A — 50 endpoints · `role:field-technician`
  - Sub: Batch B — 50 endpoints · `role:external-contractor`
  - Sub: Batch C — 50 endpoints · `role:external-contractor`
  - Sub: Batch D — 50+ endpoints · `role:external-contractor`
  - Sub: Per-endpoint acceptance log (signed test per point) · telecom-infra-manager
  - Progress method: output units (endpoints passed ÷ total).

### Epic 1.5 — Software Deployment & System Integration · owner `systems-integrator` (₪180,400)
- 1.5.1 Configure COTS platform, permissions & interfaces · systems-integrator (45,440)
- 1.5.2 API integration with existing city camera network (~80 cameras) · senior-software-dev · risk:R6 (42,480)
- 1.5.3 Sync with municipal 106 hotline · senior-software-dev (C: systems-integrator 50%) (59,400)
- 1.5.4 Backup, cyber & business continuity (DRP) · senior-software-dev · risk:R4, R10 (22,400)
  - Sub: Cyber hardening & penetration test · `role:it-representative`
  - Sub: DR failover drill (blackout / network loss) · senior-software-dev
- 1.5.5 Acceptance testing (ATP) & end-to-end QA · systems-integrator · G5, CP (10,680)

### Epic 1.6 — Training & Procedures · owner `training-manager` (₪5,648)
- 1.6.1 Dispatcher training on the C2 system (~15 dispatchers) · training-manager · risk:R9 (3,120)
  - Sub: Shift-overlap training schedule (no impact on 106 ops) · `role:training-coordinator`
  - Sub: Vendor-led UI & simulator sessions · `role:vendor-instructor`
  - Sub: Certification exams & competency sign-off · training-manager
- 1.6.2 Patrol & enforcement training on the field app · training-manager (864)
- 1.6.3 Management emergency training & strategic reporting · training-manager (704)
- 1.6.4 Write & roll out the municipal SOP handbook · command-center-manager (C: training-manager) · G6 (960)

### Epic 1.7 — Launch, Commissioning & Handover · owner `command-center-manager` (₪1,088)
- 1.7.1 Hot run-in period (gradual cutover) · command-center-manager · CP (432)
- 1.7.2 Punch-list tracking & final fixes · systems-integrator · CP (464)
- 1.7.3 Official launch & capability demo · project-manager · G7, CP (192)
- 1.7.4 Formal handover to municipal operations · project-manager · G8, CP (0)

**Load per agent (Tasks owned, total 35):** telecom-infra-manager 8 · procurement-advisor 7 ·
systems-integrator 4 · senior-software-dev 3 · training-manager 3 ·
command-center-manager 3 · it-representative 1 (+ 2 sub-tasks, plus consulted on 1.2.2, 1.2.4 and 1.3) ·
project-manager (human) 6.

## 4. Pre-creation housekeeping (resolved)
1. Placeholders PTCC-1, PTCC-2 and PTCC-3 were deleted.
2. The board column is named `Waiting For Approval ` (trailing space). Cosmetic only, still open.
3. Epics and Tasks have Start date (`customfield_10015`) and Due date from the MS Project
   baseline. Sub-tasks have no date fields in this project, so their descriptions hold the
   parent's window.
4. Simulation clock: **2026-12-22**. Status at seed time: tasks that finished earlier are
   `Done`. Tasks running on that date are `In Progress`: 1.1.2–1.1.4, 1.4.2 and 1.5.3. Later
   tasks are `To Do`. Each `In Progress` task has a seed comment giving its planned %
   complete.

## 5. Methodology fit — draft for README

> **Why a Kanban board on a plan-driven project?** The course material and the project both
> call for a **plan-driven (PMBOK / stage-gate) lifecycle**. Public tender law fixes scope
> and contract terms up front. Physical construction and field installation follow hard
> finish-to-start dependencies on a critical path. The budget is a fixed municipal
> allocation that is controlled with Earned Value. Key decisions are formal Steering
> Committee / Mayor gates. **Scrum fits poorly.** Time-boxed sprints and a re-prioritized
> backlog clash with a tendered scope and with physical sequencing, and only domain 1.5
> produces software increments that could be demoed each iteration. **Pure Waterfall is the
> right planning and governance model, but it is a poor day-to-day tracking view.** So the
> project uses a **hybrid**: MS Project (WBS, CPM, resource leveling, cost baseline) stays the
> plan of record, and a **Kanban board in Jira** tracks execution flow. Kanban has no
> iterations, so it never conflicts with the baseline. Its explicit `Blocked` and
> `Waiting For Approval` columns make the two things a municipal PM most needs to see,
> external blockers and pending decision gates, visible at a glance.
