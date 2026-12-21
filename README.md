# Petah Tikva Municipal Command & Control Center

**A full end-to-end project management plan for a city-wide command & control center, from business case to schedule, resources, cost and risk.**

> 📄 The full project report is written in **Hebrew**. This README summarizes it in English.

---

## Context & Role

- **Program:** Technological Project Management course, Department of Management, Bar-Ilan University
- **Team:** Ofek Hamami & Tom Rubin (team of 2)
- **Client (academic case):** Petah Tikva Municipality
- **Goal:** Plan the setup of a unified municipal command & control center that brings security and emergency data together in real time, replacing today's fragmented reporting channels.

We built the plan end to end: needs analysis, stakeholder management, comparing alternatives, scope (WBS), organization and responsibilities, scheduling, resource leveling, cash flow and risk management.

---

## Key Deliverables

| Deliverable | File | Notes |
|---|---|---|
| Full project report (39 pages) | [`docs/project-report.pdf`](docs/project-report.pdf) | In Hebrew. Personal details are removed for public viewing. |
| MS Project schedule | [`source/project-plan.mpp`](source/project-plan.mpp) | Needs Microsoft Project. If you don't have it, high-resolution exports are coming to `screenshots/`. |

### Highlights

**Business case**
- **Response time goal:** cut the average response time to urban emergencies from about **15 minutes to 5 minutes or less**.
- **Integration goal:** connect **200+ endpoints** (security cameras, IoT sensors, distress call centers) to one unified system.
- **Continuity goal:** keep the center fully operational during blackouts or communication network failures.

**Analysis**
- **Stakeholders:** mapped **7 key stakeholders** on motivation and involvement, with mitigation plans for the problematic ones.
- **Alternatives:** compared **3 non-dominated alternatives** (in-house build, off-the-shelf product, full outsourcing) using present-value cost analysis, marginal analysis and an efficiency frontier.
- **Recommendation:** the off-the-shelf product (Alternative B), which gave the best benefit-to-cost ratio, **0.865 benefit points per ₪1M**.
- **Risks:** identified **10 key risks**, scored by probability and impact, and mapped on a risk matrix before and after mitigation.

**MS Project baseline**
- **224 working days**, from Jun 24, 2026 to May 3, 2027
- **4,511.2 work hours**
- **₪780,304 total cost**

---

## Known Scope Notes (for transparency)

This is the **Phase 1 baseline upload**. Phase 2 will add high-resolution MS Project exports and align a few labels and scope figures between the report and the schedule:

- **Timeline:** the report text sets a **28-month** project target. The MS Project baseline schedules **224 working days**.
- **Budget:** the **₪8.96M** figure is the present-value lifecycle cost of Alternative B (initial investment plus 5 years of maintenance). The **₪780,304** in MS Project is the execution baseline (resource and labor cost) only.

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
- **Microsoft Project**

---

## Visual Preview (Coming in Phase 2)

High-resolution visuals will be added to `screenshots/` and embedded here:

- WBS tree
- Stakeholder map
- Alternatives cost-benefit and efficiency frontier
- Organizational chart & RAM
- AON network with critical path
- Gantt chart (baseline and leveled)
- Resource profiles
- Cash flow
- Risk matrix (before and after mitigation)

---

## Repository Structure

```
petah-tikva-command-center/
├── README.md
├── .gitignore
├── docs/
│   └── project-report.pdf      # Full report (Hebrew, sanitized)
├── source/
│   └── project-plan.mpp        # MS Project source file
└── screenshots/                # High-res visuals (Phase 2)
```
