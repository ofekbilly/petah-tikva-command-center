"""
Generate the portfolio figures in ../screenshots/ from the project report's data.

Usage:  python scripts/make_figures.py        (requires matplotlib)

Every number below is transcribed from docs/project-report.pdf, with the page
number it comes from. Values that are derived (not printed in the report) are
computed in code from the transcribed inputs, and checked against the report's
printed results with assertions, so a transcription error fails loudly.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Patch, Rectangle  # noqa: E402

# =============================================================================
# DATA (report page numbers in brackets)
# =============================================================================

# --- Stakeholders [p.5 table 1.2.2, plotted on p.6 map 1.2.3] -----------------
# (name, involvement 1-10, motivation 1-10). Scale: 1 = low/negative, 10 = high/positive.
STAKEHOLDERS = [
    ("Municipal Management (Mayor)", 9, 9),
    ("Israel Police (Petah Tikva Station)", 8, 8),
    ("Municipal IT Department", 9, 7),
    ("Petah Tikva Residents", 4, 8),
    ("Dispatchers & City Patrol Teams", 8, 4),
    ("C2 System & Technology Vendors", 7, 9),
    ("Neighborhood Committees", 7, 3),
]
# [p.6, section 1.2.4] The three "problematic" stakeholders (motivation < involvement,
# i.e. below the diagonal), with the report's expected mitigation success.
PROBLEMATIC = {
    "Dispatchers & City Patrol Teams": "8/10",
    "Neighborhood Committees": "6/10",
    "Municipal IT Department": "9/10",
}

# --- Alternatives: present-value cost tables, ₪ thousands, 5% rate [p.7-9] ---
# Year -> (nominal cost C, PV, cumulative PV). Note: Alternative A's table runs to
# Year 6 while B and C stop at Year 5 (as printed in the report).
PV_TABLES = {
    "A": {  # In-house build & operation [p.8]
        0: (3000, 3000, 3000), 1: (2800, 2667, 5667), 2: (700, 635, 6302),
        3: (700, 605, 6906), 4: (700, 576, 7482), 5: (700, 548, 8031),
        6: (700, 522, 8553),
    },
    "B": {  # Off-the-shelf (COTS) product [p.8-9]
        0: (4200, 4200, 4200), 1: (1100, 1048, 5248), 2: (1100, 998, 6245),
        3: (1100, 950, 7196), 4: (1100, 905, 8101), 5: (1100, 862, 8962),
    },
    "C": {  # Full outsourcing [p.9]
        0: (1500, 1500, 1500), 1: (2200, 2095, 3595), 2: (2200, 1995, 5591),
        3: (2200, 1900, 7491), 4: (2200, 1810, 9301), 5: (2200, 1724, 11025),
    },
}
ALT_NAMES = {
    "A": "A · In-house build",
    "B": "B · Off-the-shelf product",
    "C": "C · Full outsourcing",
}

# --- Cost vs. weighted benefit summary [p.10, section 1.3.2] ------------------
TOTAL_COST = {"A": 8_553_000, "B": 8_962_000, "C": 11_025_000}  # ₪, lifecycle PV
WEIGHTED_BENEFIT = {"A": 6.4, "B": 7.75, "C": 9.1}  # weighted benefit score (1-10)
REPORTED_BENEFIT_PER_MILLION_B = 0.865  # [p.12]

# --- Normalization, Method 2 [p.11, section 1.3.4] ----------------------------
# B_i = (T_i - 1) / 9, NC_i = C_min / C_i, Y_i = NC_i + X * (B_i - NC_i)
REPORTED_METHOD2 = {  # (intercept, slope) as printed on p.11
    "A": (1.0, -0.4),
    "B": (0.954, -0.204),
    "C": (0.776, 0.124),
}
REPORTED_THRESHOLDS = (0.234, 0.542)  # [p.12] A wins for X < 0.234, C for X > 0.542

# --- MS Project execution baseline [README; report p.26] ----------------------
MSP_TOTAL_COST = 780_304  # ₪
# Per-task cost, ₪, from the MS Project cost table [p.26-27]. MS Project models
# 1.3 as a single task, and has no separate 1.2.7 task.
MSP_TASK_COST = {
    "1.1": [1_680, 26_880, 26_880, 48_384],
    "1.2": [6_048, 1_920, 4_032, 5_920, 2_160, 3_024],
    "1.3": [47_040],
    "1.4": [28_000, 25_200, 16_800, 10_800, 338_400],
    "1.5": [45_440, 42_480, 59_400, 22_400, 10_680],
    "1.6": [3_120, 864, 704, 960],
    "1.7": [432, 464, 192, 0],
}

# --- Cash flow per calendar quarter [p.26, MS Project "Cash Flow" report] -----
# The report shows cost per QUARTER (not per month). The exact quarterly values
# are not printed. Q3'26-Q2'27 were digitized from the chart image at native
# resolution (scale: 188 px = ₪400,000, so about ±₪2,000 per bar). Q2'26 (only
# Jun 24-30) is the residual to the exact total.
QUARTERS = ["Q2 2026", "Q3 2026", "Q4 2026", "Q1 2027", "Q2 2027"]
_DIGITIZED_Q3_TO_Q2 = [53_000, 262_000, 402_000, 60_000]
QUARTER_COST = [MSP_TOTAL_COST - sum(_DIGITIZED_Q3_TO_Q2)] + _DIGITIZED_Q3_TO_Q2

# --- WBS [p.13-14, section 2.1.1] (English translation) -----------------------
WBS = [
    ("1.1", "Project Management", [
        ("1.1.1", "Project initiation & planning (schedule, budget, resources)"),
        ("1.1.2", "Monitoring, control & status meetings"),
        ("1.1.3", "Risk management & change control"),
        ("1.1.4", "Periodic reporting to steering committee & city management"),
    ]),
    ("1.2", "Procurement, Tenders & Contracts", [
        ("1.2.1", "Draft municipal tender & requirements documents"),
        ("1.2.2", "Legal, regulatory & privacy compliance review"),
        ("1.2.3", "Publish tender & receive vendor bids"),
        ("1.2.4", "Technical & economic evaluation of bids"),
        ("1.2.5", "Site visits & demos at shortlisted vendors"),
        ("1.2.6", "Select winning vendor & close commercial terms"),
        ("1.2.7", "Sign contract & issue notice to proceed"),
    ]),
    ("1.3", "Detailed Engineering Design", [
        ("1.3.1", "Bill of quantities & supplementary specifications"),
        ("1.3.2", "Electrical, lighting & backup power design"),
        ("1.3.3", "Structural & raised-floor design"),
        ("1.3.4", "HVAC, drainage & fire-suppression design"),
        ("1.3.5", "Ergonomic layout: video wall, consoles & workflow"),
        ("1.3.6", "Approved architectural installation drawings"),
    ]),
    ("1.4", "Physical Build & Control Room Infrastructure", [
        ("1.4.1", "Construction, renovation & architectural finishing"),
        ("1.4.2", "Structured cabling, communications & power points"),
        ("1.4.3", "On-site server room & computing equipment"),
        ("1.4.4", "Video wall & ergonomic workstations"),
        ("1.4.5", "Connect & calibrate 200+ field endpoints (cameras, IoT)"),
    ]),
    ("1.5", "Software Deployment & System Integration", [
        ("1.5.1", "Configure COTS platform, permissions & interfaces"),
        ("1.5.2", "API integration with existing city camera network"),
        ("1.5.3", "Sync with the municipal 106 hotline"),
        ("1.5.4", "Backup, cyber & business continuity (DRP)"),
        ("1.5.5", "Acceptance testing (ATP) & end-to-end QA"),
    ]),
    ("1.6", "Training & Procedures", [
        ("1.6.1", "Dispatcher training on the C2 system"),
        ("1.6.2", "Patrol & enforcement training on the field app"),
        ("1.6.3", "Management emergency training & strategic reporting"),
        ("1.6.4", "Write & roll out the municipal SOP handbook"),
    ]),
    ("1.7", "Launch, Commissioning & Handover", [
        ("1.7.1", "Hot run-in period (gradual cutover)"),
        ("1.7.2", "Punch list tracking & final fixes"),
        ("1.7.3", "Official launch & capability demo"),
        ("1.7.4", "Formal handover to municipal operations"),
    ]),
]

# --- Risk register [p.28-37] and risk maps [p.38] -----------------------------
# (id, short English name, P before, weighted impact before, P after, weighted impact after)
# Score = P x weighted impact (out of 25). On the p.38 maps, impact is rounded to
# the nearest whole number to place each risk in a cell.
RISKS = [
    (1, "Budget approval delayed by city council", 3, 2.60, 2, 1.40),
    (2, "Vendor fails to deliver the required spec", 2, 4.30, 1, 2.00),
    (3, "Neighborhood opposition to cameras", 3, 2.05, 2, 1.30),
    (4, "Cyber attack on the command center", 1, 4.55, 1, 2.55),
    (5, "Tender delayed by bidder petitions", 2, 2.75, 1, 1.65),
    (6, "Legacy camera integration failure", 3, 2.60, 2, 1.60),
    (7, "Key personnel leave the project team", 2, 2.60, 1, 1.30),
    (8, "Budget overrun beyond approved budget", 3, 2.90, 2, 1.45),
    (9, "Dispatcher resistance to new work methods", 3, 2.25, 2, 1.35),
    (10, "Power / communications failure in control room", 2, 4.05, 1, 1.75),
]
# Cell colors of both p.38 maps (sampled from the page), rows P=5..1, columns I=1..5.
RISK_ZONES = [
    "GORRR",  # P=5
    "GOORR",  # P=4
    "GGOOR",  # P=3
    "GGGOO",  # P=2
    "GGGGG",  # P=1
]
ZONE_COLORS = {"G": "#8bc24b", "O": "#f9a925", "R": "#e53835"}  # exact report colors

# =============================================================================
# STYLE
# =============================================================================

OUT = Path(__file__).resolve().parent.parent / "screenshots"
DPI = 300

INK = "#191919"
INK_2 = "#666666"
GRID = "#e6e6e6"
SERIES = {"A": "#257de0", "B": "#f47230", "C": "#00b894"}  # validated slots 1-3
BAR = "#257de0"

plt.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"],
    "font.size": 10,
    "text.color": INK,
    "axes.labelcolor": INK,
    "axes.edgecolor": "#bdbdbd",
    "axes.linewidth": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.titlepad": 12,
    "xtick.color": INK_2,
    "ytick.color": INK_2,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "legend.frameon": False,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
})


def source_note(fig, text, y=0.01):
    fig.text(0.01, y, text, fontsize=7.5, color=INK_2, ha="left", va="bottom")


def save(fig, name):
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / name, dpi=DPI, bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
    print(f"wrote screenshots/{name}")


def shekels_m(v):
    return f"₪{v / 1e6:.2f}M"


# =============================================================================
# CONSISTENCY CHECKS (fail loudly on transcription errors)
# =============================================================================

def check_data():
    for alt, table in PV_TABLES.items():
        cum = 0
        for year, (c, pv, cum_pv) in sorted(table.items()):
            assert abs(c / 1.05 ** year - pv) <= 1, (alt, year)
            cum += pv
            assert abs(cum - cum_pv) <= 2, (alt, year, cum, cum_pv)
        assert table[max(table)][2] * 1000 == TOTAL_COST[alt], alt
    assert sum(sum(v) for v in MSP_TASK_COST.values()) == MSP_TOTAL_COST
    assert sum(QUARTER_COST) == MSP_TOTAL_COST
    assert sum(len(wps) for _, _, wps in WBS) == 35
    b = WEIGHTED_BENEFIT["B"] / (TOTAL_COST["B"] / 1e6)
    assert round(b, 3) == REPORTED_BENEFIT_PER_MILLION_B, b
    for alt, (a, s) in method2_lines().items():
        ra, rs = REPORTED_METHOD2[alt]
        assert abs(a - ra) < 0.001 and abs(s - rs) < 0.001, (alt, a, s)
    x1, x2 = method2_thresholds()
    assert int(x1 * 1000) / 1000 == REPORTED_THRESHOLDS[0], x1
    assert int(x2 * 1000) / 1000 == REPORTED_THRESHOLDS[1], x2


def method2_lines():
    c_min = min(TOTAL_COST.values())
    lines = {}
    for alt in "ABC":
        b = (WEIGHTED_BENEFIT[alt] - 1) / 9
        nc = c_min / TOTAL_COST[alt]
        lines[alt] = (nc, b - nc)  # Y = nc + X * (b - nc)
    return lines


def method2_thresholds(lines=None):
    """Crossovers A=B and B=C. Default: the report's published (rounded) equations.
    With unrounded inputs (method2_lines()) the A=B crossover is 0.233 instead of 0.234."""
    lines = lines or REPORTED_METHOD2
    (a1, s1), (b1, t1), (c1, u1) = (lines[k] for k in "ABC")
    return (a1 - b1) / (t1 - s1), (b1 - c1) / (u1 - t1)


# =============================================================================
# FIGURES
# =============================================================================

def fig_stakeholder_map():
    fig, ax = plt.subplots(figsize=(9, 7.2))
    ax.add_patch(plt.Polygon([(0, 0), (0, 10), (10, 10)], color="#e3f2da", zorder=0))
    ax.add_patch(plt.Polygon([(0, 0), (10, 0), (10, 10)], color="#fbe3da", zorder=0))
    ax.plot([0, 10], [0, 10], color="#9e9e9e", lw=1, zorder=1)
    ax.axhline(5, color="#bdbdbd", lw=0.8, zorder=1)
    ax.axvline(5, color="#bdbdbd", lw=0.8, zorder=1)
    ax.text(0.4, 9.55, "Supportive\nmotivation ≥ involvement", fontsize=9,
            color="#3d7a1f", va="top", fontweight="bold")
    ax.text(9.6, 0.45, "At risk\nmotivation < involvement", fontsize=9,
            color="#b3261e", ha="right", va="bottom", fontweight="bold")

    offsets = {  # label placement (dx, dy, ha), chosen to avoid collisions
        "Municipal Management (Mayor)": (0.85, 0.75, "right"),
        "Israel Police (Petah Tikva Station)": (-0.25, 0.42, "right"),
        "Municipal IT Department": (-0.25, -0.55, "right"),
        "Petah Tikva Residents": (0.0, -0.5, "center"),
        "Dispatchers & City Patrol Teams": (-0.25, -0.6, "right"),
        "C2 System & Technology Vendors": (0.0, 0.4, "center"),
        "Neighborhood Committees": (-0.25, -0.6, "right"),
    }
    for name, inv, mot in STAKEHOLDERS:
        bad = name in PROBLEMATIC
        ax.scatter(inv, mot, s=110, color="#d32f2f" if bad else "#2e7d32",
                   edgecolor="white", linewidth=2, zorder=3)
        dx, dy, ha = offsets[name]
        label = f"{name}  ({inv}, {mot})"
        if bad:
            label += f"\nmitigation success: {PROBLEMATIC[name]}"
        ax.annotate(label, (inv, mot), xytext=(inv + dx, mot + dy), ha=ha,
                    va="center", fontsize=8.5, color=INK, zorder=4,
                    fontweight="bold" if bad else "normal")

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_xticks(range(0, 11))
    ax.set_yticks(range(0, 11))
    ax.set_aspect("equal")
    ax.set_xlabel("Involvement (1 = low, 10 = high)")
    ax.set_ylabel("Motivation (1 = negative, 10 = positive)")
    ax.set_title("Stakeholder Map: Involvement vs. Motivation")
    ax.legend(handles=[
        plt.Line2D([], [], marker="o", ls="", color="#2e7d32", label="Supportive"),
        plt.Line2D([], [], marker="o", ls="", color="#d32f2f",
                   label="Problematic, needs a mitigation plan"),
    ], loc="lower left", bbox_to_anchor=(0.0, 0.0), facecolor="white", frameon=True,
       edgecolor="white", framealpha=0.85)
    source_note(fig, "Source: project report, sections 1.2.2–1.2.4 (pp. 5–6). Seven key stakeholders.")
    save(fig, "stakeholder-map.png")


def fig_alternatives():
    fig, ax = plt.subplots(figsize=(9, 6))
    xs = [TOTAL_COST[k] / 1e6 for k in "ABC"]
    ys = [WEIGHTED_BENEFIT[k] for k in "ABC"]
    ax.plot(xs, ys, color="#9e9e9e", lw=2, zorder=1, label="Efficiency frontier")
    for k, x, y in zip("ABC", xs, ys):
        ratio = y / x
        ax.scatter(x, y, s=170 if k == "B" else 110, color=SERIES[k],
                   edgecolor="white", linewidth=2, zorder=3)
        txt = (f"{ALT_NAMES[k]}\nPV cost {shekels_m(TOTAL_COST[k])} · benefit {y}\n"
               f"{ratio:.3f} benefit pts per ₪1M")
        pos = {"A": (8.72, 6.15, "left"), "B": (9.15, 7.45, "left"),
               "C": (10.95, 9.6, "right")}[k]
        ax.annotate(txt, (x, y), xytext=pos[:2], ha=pos[2], va="center",
                    fontsize=8.8, color=INK,
                    fontweight="bold" if k == "B" else "normal",
                    arrowprops=dict(arrowstyle="-", color="#9e9e9e", lw=0.8))
    ax.scatter(xs[1], ys[1], s=600, facecolor="none", edgecolor=SERIES["B"],
               linewidth=1.5, zorder=2)
    ax.text(xs[1], ys[1] + 0.5, "RECOMMENDED", color=INK, ha="center",
            fontsize=8.5, fontweight="bold")

    # marginal analysis [p.11]
    ax.annotate("", xy=(xs[1], 5.75), xytext=(xs[0], 5.75),
                arrowprops=dict(arrowstyle="->", color=INK_2, lw=1))
    ax.text((xs[0] + xs[1]) / 2, 5.55, "A → B: +₪0.41M for +1.35 pts",
            ha="center", fontsize=8.3, color=INK_2)
    ax.annotate("", xy=(xs[2], 5.75), xytext=(xs[1], 5.75),
                arrowprops=dict(arrowstyle="->", color=INK_2, lw=1))
    ax.text((xs[1] + xs[2]) / 2, 5.55,
            "B → C: +₪2.06M for the same +1.35 pts\n(≈5× the cost: diminishing returns)",
            ha="center", va="top", fontsize=8.3, color=INK_2)

    ax.set_xlim(8.0, 11.5)
    ax.set_ylim(4.8, 10)
    ax.grid(True, axis="y")
    ax.set_xlabel("Lifecycle cost, present value (₪ millions, 5% discount rate)")
    ax.set_ylabel("Weighted benefit score")
    ax.set_title("Alternatives: Cost vs. Benefit and the Efficiency Frontier")
    ax.legend(loc="upper left")
    source_note(fig, "Source: project report, sections 1.3.2–1.3.5 (pp. 7–12). "
                     "No alternative is dominated: all three lie on the frontier.")
    save(fig, "alternatives-cost-benefit.png")


def fig_method2():
    lines = dict(REPORTED_METHOD2)  # plot the equations exactly as published
    x1, x2 = method2_thresholds()
    fig, ax = plt.subplots(figsize=(9, 5.8))
    for lo, hi, k in [(0, x1, "A"), (x1, x2, "B"), (x2, 1, "C")]:
        ax.axvspan(lo, hi, color=SERIES[k], alpha=0.08, lw=0)
        ax.text((lo + hi) / 2, 1.005, f"{k} is best", ha="center", va="bottom",
                fontsize=9, fontweight="bold", color=INK)
    for k, (a, s) in lines.items():
        ra, rs = REPORTED_METHOD2[k]
        sign = "+" if rs >= 0 else "−"
        ax.plot([0, 1], [a, a + s], color=SERIES[k], lw=2,
                label=f"{ALT_NAMES[k]}:  Y = {ra:g} {sign} {abs(rs):g}X")
    for x, (k1, k2), lab in [(x1, "AB", REPORTED_THRESHOLDS[0]),
                             (x2, "BC", REPORTED_THRESHOLDS[1])]:
        y = lines[k1][0] + lines[k1][1] * x
        ax.axvline(x, color=INK_2, lw=0.8, ls="--")
        ax.scatter(x, y, s=60, color="white", edgecolor=INK, linewidth=1.5, zorder=4)
        ax.annotate(f"X = {lab}\n{k1} = {k2}", (x, y), xytext=(x + 0.02, y - 0.055),
                    fontsize=9, fontweight="bold", color=INK)
    ax.set_xlim(0, 1)
    ax.set_ylim(0.72, 1.04)
    ax.set_xticks([i / 10 for i in range(11)])
    ax.grid(True)
    ax.set_xlabel("X = weight given to benefit (1 − X = weight given to cost savings)")
    ax.set_ylabel("Normalized score Y")
    ax.set_title("Sensitivity Analysis (Normalization Method 2)")
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.11), ncol=1, fontsize=9)
    source_note(fig, "Source: project report, sections 1.3.4–1.3.5 (pp. 11–12). "
                     "Bᵢ = (Tᵢ − 1)/9,  NCᵢ = C_min / Cᵢ,  Y = NCᵢ + X·(Bᵢ − NCᵢ).", y=-0.1)
    save(fig, "method2-sensitivity.png")


def fig_cumulative_pv():
    fig, ax = plt.subplots(figsize=(9, 5.8))
    for k in "ABC":
        t = PV_TABLES[k]
        years = sorted(t)
        vals = [t[y][2] / 1000 for y in years]
        ax.plot(years, vals, color=SERIES[k], lw=2, marker="o", ms=6,
                markeredgecolor="white", markeredgewidth=1.5, label=ALT_NAMES[k])
        ax.text(years[-1] + 0.12, vals[-1], f"₪{vals[-1]:.2f}M", va="center",
                fontsize=9, color=INK, fontweight="bold")
    # flag the horizon mismatch
    a5, a6 = PV_TABLES["A"][5][2] / 1000, PV_TABLES["A"][6][2] / 1000
    ax.axvspan(5.5, 6.5, color="#f2a600", alpha=0.12, lw=0)
    ax.annotate(
        f"Only Alternative A has a Year 6 row.\n"
        f"Over the same 0–5 year horizon as B and C,\nA's cumulative PV is ₪{a5:.3f}M "
        f"(not ₪{a6:.3f}M).",
        (5, a5), xytext=(3.0, 2.2), fontsize=8.8, color=INK,
        arrowprops=dict(arrowstyle="->", color=INK_2, lw=1))
    ax.scatter(5, a5, s=140, facecolor="none", edgecolor=INK, linewidth=1.2, zorder=4)
    ax.set_xlim(-0.3, 7.0)
    ax.set_ylim(0, 12)
    ax.set_xticks(range(0, 7))
    ax.set_xticklabels([f"Year {y}" for y in range(0, 7)])
    ax.grid(True, axis="y")
    ax.set_ylabel("Cumulative present-value cost (₪ millions)")
    ax.set_title("Cumulative Present-Value Cost by Year")
    ax.legend(loc="upper left")
    source_note(fig, "Source: project report, section 1.3.2 PV tables (pp. 7–9), "
                     "₪ thousands at a 5% annual discount rate.")
    save(fig, "cumulative-pv-cost.png")


def fig_wbs():
    import textwrap

    n = len(WBS)
    col_w, gap = 2.55, 0.25
    total_w = n * col_w + (n - 1) * gap
    fig_h = 9.6
    fig, ax = plt.subplots(figsize=(total_w * 0.98, fig_h))
    ax.set_xlim(0, total_w)
    ax.set_ylim(0, fig_h)
    ax.axis("off")

    def box(x, y, w, h, fc, ec, lw=1.0):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.08",
                                    fc=fc, ec=ec, lw=lw))

    # root
    rw, rh = 5.2, 0.75
    rx, ry = total_w / 2 - rw / 2, fig_h - 1.05
    box(rx, ry, rw, rh, "#1f3a5f", "#1f3a5f")
    ax.text(total_w / 2, ry + rh / 2 + 0.1, "1  Municipal Command & Control Center",
            ha="center", va="center", color="white", fontsize=12, fontweight="bold")
    ax.text(total_w / 2, ry + rh / 2 - 0.2,
            f"7 domains · 35 work packages · MS Project cost ₪{MSP_TOTAL_COST:,}",
            ha="center", va="center", color="#d6e2f0", fontsize=8.5)

    bus_y = ry - 0.35
    ax.plot([total_w / 2, total_w / 2], [ry, bus_y], color="#7a8ba0", lw=1.2)
    x_centers = [i * (col_w + gap) + col_w / 2 for i in range(n)]
    ax.plot([x_centers[0], x_centers[-1]], [bus_y, bus_y], color="#7a8ba0", lw=1.2)

    dh = 0.95
    dy = bus_y - 0.25 - dh
    lowest = dy
    for (code, title, wps), xc in zip(WBS, x_centers):
        x0 = xc - col_w / 2
        ax.plot([xc, xc], [bus_y, dy + dh], color="#7a8ba0", lw=1.2)
        box(x0, dy, col_w, dh, "#dbe6f3", "#1f3a5f", 1.2)
        ax.text(xc, dy + dh - 0.22, code, ha="center", va="center",
                fontsize=10, fontweight="bold", color="#1f3a5f")
        ax.text(xc, dy + dh / 2 - 0.12, textwrap.fill(title, 24), ha="center",
                va="center", fontsize=8.6, fontweight="bold", color=INK, linespacing=1.15)
        cost = sum(MSP_TASK_COST[code])
        ax.text(xc, dy - 0.16, f"₪{cost:,} · {len(wps)} WPs", ha="center",
                va="center", fontsize=7.6, color=INK_2)

        # work packages, hanging from a vertical spine
        spine_x = x0 + 0.14
        y = dy - 0.42
        last_mid = y
        for wcode, wtitle in wps:
            lines = textwrap.fill(wtitle, 27).split("\n")
            h = 0.22 + 0.205 * len(lines)
            top = y
            mid = top - h / 2
            box(x0 + 0.3, top - h, col_w - 0.3, h, "white", "#b7c4d4", 0.8)
            ax.plot([spine_x, x0 + 0.3], [mid, mid], color="#b7c4d4", lw=0.9)
            ax.text(x0 + 0.38, top - 0.14, wcode, ha="left", va="top", fontsize=7.4,
                    fontweight="bold", color="#1f3a5f")
            ax.text(x0 + 0.38, top - 0.34, "\n".join(lines), ha="left", va="top",
                    fontsize=7.1, color=INK, linespacing=1.15)
            last_mid = mid
            y = top - h - 0.1
            lowest = min(lowest, top - h)
        ax.plot([spine_x, spine_x], [dy, last_mid], color="#b7c4d4", lw=0.9)

    ymin = lowest - 0.25
    ax.set_ylim(ymin, fig_h)
    fig.set_size_inches(total_w * 0.98, fig_h - ymin)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.04)
    ax.set_title("Work Breakdown Structure (WBS)", fontsize=15, pad=4)
    source_note(fig, "Source: project report, section 2.1.1 (pp. 13–14), translated from Hebrew. "
                     "Domain costs come from the MS Project cost table (pp. 26–27); MS Project "
                     "schedules domain 1.3 as one task and has no separate 1.2.7 task.")
    save(fig, "wbs-tree.png")


def fig_cash_flow():
    cum = []
    run = 0
    for v in QUARTER_COST:
        run += v
        cum.append(run)
    xs = range(len(QUARTERS))

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 7.2), sharex=True,
                                   gridspec_kw={"height_ratios": [1, 1.15], "hspace": 0.18})
    # top panel: cumulative cost (its own axis; no dual-axis chart)
    ax1.plot(xs, [c / 1000 for c in cum], color="#1f3a5f", lw=2, marker="o", ms=6,
             markeredgecolor="white", markeredgewidth=1.5)
    for x, c in zip(xs, cum):
        lab = f"₪{MSP_TOTAL_COST:,}" if x == len(QUARTERS) - 1 else f"≈₪{c / 1000:,.0f}k"
        last = x == len(QUARTERS) - 1
        ax1.annotate(lab, (x, c / 1000), xytext=(0, 9) if last else (-8, 6),
                     textcoords="offset points", ha="center" if last else "right", fontsize=8.8, color=INK,
                     fontweight="bold" if x == len(QUARTERS) - 1 else "normal")
    ax1.set_ylim(0, 950)
    ax1.set_ylabel("Cumulative cost (₪ thousands)")
    ax1.grid(True, axis="y")
    ax1.set_title("Cash Flow: MS Project Execution Baseline")

    # bottom panel: cost per quarter
    bars = ax2.bar(xs, [v / 1000 for v in QUARTER_COST], width=0.55, color=BAR,
                   edgecolor="white", linewidth=2)
    for b, v in zip(bars, QUARTER_COST):
        ax2.annotate(f"≈₪{v / 1000:,.0f}k", (b.get_x() + b.get_width() / 2, v / 1000),
                     xytext=(0, 4), textcoords="offset points", ha="center",
                     fontsize=8.8, color=INK)
    ax2.set_ylim(0, 470)
    ax2.set_ylabel("Cost per quarter (₪ thousands)")
    ax2.grid(True, axis="y")
    ax2.set_xticks(list(xs))
    ax2.set_xticklabels([
        "Q2 2026\n(from Jun 24)", "Q3 2026", "Q4 2026", "Q1 2027", "Q2 2027\n(to May 3)"])
    ax2.annotate("Peak: field endpoints (1.4.5, ₪338,400)\nand software integration (1.5)",
                 (3, QUARTER_COST[3] / 1000), xytext=(1.2, 380), fontsize=8.5, color=INK_2,
                 arrowprops=dict(arrowstyle="->", color=INK_2, lw=1))
    source_note(fig, "Source: MS Project Cash Flow report, project report p. 26. The total "
                     "(₪780,304) is exact; quarterly values are read from the report's chart "
                     "(±₪2k). Execution baseline only, not the ₪8.96M lifecycle PV.")
    save(fig, "cash-flow.png")


def fig_risk_matrix():
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.6))
    for ax, phase in zip(axes, ("before", "after")):
        cells = {}
        for rid, _name, pb, ib, pa, ia in RISKS:
            p, i = (pb, ib) if phase == "before" else (pa, ia)
            cells.setdefault((p, int(i + 0.5)), []).append(rid)  # round half up, as on p.38
        for r, row in enumerate(RISK_ZONES):
            p = 5 - r
            for c, z in enumerate(row):
                i = c + 1
                ax.add_patch(Rectangle((i - 0.5, p - 0.5), 1, 1, fc=ZONE_COLORS[z],
                                       ec="white", lw=3))
                ids = cells.get((p, i))
                if ids:
                    ax.text(i, p, ",".join(map(str, ids)), ha="center", va="center",
                            fontsize=14, fontweight="bold", color=INK)
        ax.set_xlim(0.5, 5.5)
        ax.set_ylim(0.5, 5.5)
        ax.set_aspect("equal")
        ax.set_xticks(range(1, 6))
        ax.set_yticks(range(1, 6))
        ax.tick_params(length=0, labelsize=10)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_xlabel("Impact (I), weighted, 1–5")
        ax.set_ylabel("Probability (P), 1–5")
        ax.set_title("Before mitigation" if phase == "before" else "After mitigation",
                     loc="center")

    lines = [f"{rid:>2}. {name}  (score {pb * ib:.2f} → {pa * ia:.2f})"
             for rid, name, pb, ib, pa, ia in RISKS]
    for col, chunk in ((0.07, lines[:5]), (0.53, lines[5:])):
        fig.text(col, 0.04, "\n".join(chunk), ha="left", va="top", fontsize=8.6,
                 color=INK, linespacing=1.5)
    fig.legend(handles=[Patch(color=ZONE_COLORS["G"], label="Low"),
                        Patch(color=ZONE_COLORS["O"], label="Medium"),
                        Patch(color=ZONE_COLORS["R"], label="High")],
               loc="upper center", bbox_to_anchor=(0.5, 0.95), ncol=3)
    fig.suptitle("Risk Matrix: 10 Key Risks Before and After Mitigation",
                 x=0.02, ha="left", fontsize=14, fontweight="bold")
    fig.text(0.01, -0.15, "Source: project report, risk register (pp. 28–37) and risk maps "
             "(p. 38). Score = probability × weighted impact (out of 25); the map rounds "
             "impact to the nearest whole number.", fontsize=7.5, color=INK_2)
    save(fig, "risk-matrix.png")


if __name__ == "__main__":
    check_data()
    fig_stakeholder_map()
    fig_alternatives()
    fig_method2()
    fig_cumulative_pv()
    fig_wbs()
    fig_cash_flow()
    fig_risk_matrix()
