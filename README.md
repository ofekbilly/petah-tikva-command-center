# Petah Tikva Municipal Command & Control Center

**A full end-to-end project management plan for a city-wide command & control center, from business case to schedule, resources, cost and risk.**

> 📄 The full project report is written in **Hebrew**. This README summarizes it in English. The analysis charts below are regenerated from the report's own data by [`scripts/make_figures.py`](scripts/make_figures.py); the schedule views are exported directly from MS Project.

---

## Context & Role

- **Program:** Technological Project Management course, Department of Management, Bar-Ilan University
- **Team:** Ofek Hamami & Tom Rubin (team of 2)
- **Client (academic case):** Petah Tikva Municipality
- **Goal:** Plan the setup of a unified municipal command & control center that brings security and emergency data together in real time, replacing today's fragmented reporting channels.

We built the plan end to end: needs analysis, stakeholder management, comparing alternatives, scope (WBS), organization and responsibilities, scheduling, resource leveling, cash flow and risk management.

---

## Key Figures

| Area | Figure |
|---|---|
| **Business case** | Cut average emergency response time from **~15 min to ≤ 5 min**; connect **200+ endpoints** (cameras, IoT sensors, distress call points); keep the center running through blackouts and network failures |
| **Stakeholders** | **7** key stakeholders mapped on involvement vs. motivation; **3** flagged as problematic, each with a mitigation plan |
| **Alternatives** | **3** non-dominated alternatives over a 5-year lifecycle at a 5% discount rate: A in-house build (₪8.55M PV), **B off-the-shelf product (₪8.96M PV)**, C full outsourcing (₪11.03M PV) |
| **Recommendation** | **Alternative B**: best benefit-to-cost ratio, **0.865 benefit points per ₪1M**, and the best option for benefit weights 0.234 < X < 0.542 |
| **Scope** | **7** WBS domains and **35** work packages in the report; **29** scheduled tasks in MS Project (see notes) |
| **Schedule (MS Project)** | **224 working days**, Jun 24, 2026 to May 3, 2027; **4,511.2 work hours** |
| **Execution cost (MS Project)** | **₪780,304**, peaking in Q1 2027 with the field endpoint rollout (₪338,400) |
| **Risk** | **10** key risks scored as probability × weighted impact; after mitigation, every risk sits in a green (low) cell |

---

## Key Deliverables

| Deliverable | File | Notes |
|---|---|---|
| Full project report (39 pages) | [`docs/project-report.pdf`](docs/project-report.pdf) | In Hebrew. Personal details are removed for public viewing. |
| MS Project schedule | [`source/project-plan.mpp`](source/project-plan.mpp) | Needs Microsoft Project. Gantt, AON and resource views are exported below in [MS Project Desktop Exports](#ms-project-desktop-exports). |
| Figure generator | [`scripts/make_figures.py`](scripts/make_figures.py) | Every number is transcribed with its report page and cross-checked in code. |

---

## Visual Walkthrough

### 1. Stakeholder Map

![Stakeholder map: involvement vs. motivation for 7 stakeholders](screenshots/stakeholder-map.png)

*Takeaway:* The three risky stakeholders (IT department, dispatchers, neighborhood committees) are highly involved but less motivated, so they get targeted mitigation plans rather than general communication.

### 2. Alternatives: Cost vs. Benefit

![Cost vs. benefit and efficiency frontier for alternatives A, B and C](screenshots/alternatives-cost-benefit.png)

*Takeaway:* Moving from A to B buys +1.35 benefit points for +₪0.41M; the same gain from B to C costs about 5× more (+₪2.06M), so B is where value per shekel peaks.

### 3. Sensitivity Analysis (Normalization Method 2)

![Method 2 sensitivity lines with crossovers at X = 0.234 and X = 0.542](screenshots/method2-sensitivity.png)

*Takeaway:* B wins across the whole middle range of decision-maker weights (0.234 < X < 0.542), so the recommendation doesn't depend on a single assumed weighting.

### 4. Cumulative Present-Value Cost

![Cumulative PV cost by year for the three alternatives](screenshots/cumulative-pv-cost.png)

*Takeaway:* C is cheapest up front but has the steepest running costs; B costs the most at Year 0 but ends up between A and C over the lifecycle.

### 5. Work Breakdown Structure

![WBS tree: 7 domains and 35 work packages](screenshots/wbs-tree.png)

*Takeaway:* Physical build (1.4) and software integration (1.5) account for ₪599,600, or 77% of the ₪780,304 execution budget.

### 6. Cash Flow (MS Project Baseline)

![Quarterly cost and cumulative cost for the MS Project baseline](screenshots/cash-flow.png)

*Takeaway:* Spending is back-loaded: about 85% lands in Q4 2026 and Q1 2027, when installation and integration run.
*Data note:* Quarterly values are digitized from the report's MS Project chart (±₪2k per bar); the total of **₪780,304** is exact.

### 7. Risk Matrix (Before vs. After Mitigation)

![5x5 risk matrix before and after mitigation for 10 risks](screenshots/risk-matrix.png)

*Takeaway:* Mitigation moves the three highest-scoring risks (vendor failure, budget overrun, power/communications failure) out of medium cells, leaving every risk in a green (low) cell.

### MS Project Desktop Exports

Exported directly from [`source/project-plan.mpp`](source/project-plan.mpp) and rendered at 300 DPI.

#### Leveled Gantt Chart

![Leveled MS Project Gantt chart with the critical path in red](screenshots/gantt-leveled.png)

*Takeaway:* The leveled baseline runs 224 working days (Jun 24, 2026 to May 3, 2027), and the red critical path shows exactly which tasks can't slip without delaying handover.

#### AON Network Diagram

![AON network diagram with the critical chain in red](screenshots/aon-network.png)

*Takeaway:* The critical chain runs 3 → 8 → 10 → 11–14 → 16–20 → 26 → 33–36; nodes show task IDs that match the ID column of the Gantt chart above.

#### Resource Profile (After Leveling)

![Post-leveling resource profile for the Systems Integrator](screenshots/resource-profile.png)

*Takeaway:* After leveling, the Systems Integrator runs at 100% in Oct–Nov 2026, 50% in Dec 2026 and 100% in Jan–Apr 2027, with no over-allocation bars left.

---

## Known Scope & Consistency Notes

These are documented for transparency. The report itself is unchanged.

- **Timeline:** the report sets a **28-month** project target. The MS Project baseline schedules **224 working days** (about 10.5 months) of execution.
- **Budget:** **₪8.96M** is Alternative B's present-value lifecycle cost (initial investment plus 5 years of maintenance). **₪780,304** is the MS Project execution baseline (resource and labor cost) only.
- **PV horizon:** Alternative A's PV table runs Years 0–6 (₪8.553M), while B and C run Years 0–5. Over the same 0–5 horizon, A comes to **₪8.031M**.
- **Method 2 crossover:** 0.234 comes from the report's printed, rounded equations. With unrounded inputs, the A/B crossover is **0.233** (the B/C crossover is 0.542 either way).
- **WBS vs. schedule:** the report's WBS has **35** work packages. MS Project schedules **29** tasks: domain 1.3 is a single task (no 1.3.1–1.3.6), and 1.2.7 is not a separate task.
- **Risk labeling:** Risks 1 and 6 score 7.80 and are green in the risk register, but sit in an orange cell on the risk map (the map rounds impact). The summary text says risks moved out of "orange and red" zones, but no risk started in a red cell.

---

## Methodologies & Tools

- Stakeholder Mapping (Motivation–Involvement Matrix)
- Alternatives Analysis: Present-Value Cost, Cost-Benefit, Marginal Analysis & Efficiency Frontier
- Work Breakdown Structure (WBS) & Work Package Definition Forms
- Organizational Structure & Responsibility Assignment Matrix (RAM)
- AON Network & Critical Path Method (CPM)
- Gantt Scheduling (early start and final leveled schedule)
- Resource Profiling & Resource Leveling
- Cost Profile & Cash Flow Analysis
- Risk Management: Probability × Impact Risk Matrix
- **Microsoft Project**, **Python (matplotlib)** for the figures

---

## Repository Structure

```
petah-tikva-command-center/
├── README.md
├── .gitignore
├── docs/
│   └── project-report.pdf              # Full report (Hebrew, sanitized)
├── source/
│   └── project-plan.mpp                # MS Project source file
├── scripts/
│   └── make_figures.py                 # Regenerates every chart from the report's data
└── screenshots/                        # 300 DPI figures
    ├── stakeholder-map.png             # generated by make_figures.py
    ├── alternatives-cost-benefit.png
    ├── method2-sensitivity.png
    ├── cumulative-pv-cost.png
    ├── wbs-tree.png
    ├── cash-flow.png
    ├── risk-matrix.png
    ├── gantt-leveled.png               # exported from MS Project
    ├── aon-network.png
    └── resource-profile.png
```

To regenerate the figures:

```bash
pip install matplotlib
python scripts/make_figures.py
```
