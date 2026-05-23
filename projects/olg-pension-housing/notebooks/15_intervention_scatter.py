"""Intervention scatter — public-facing version of the Stage 4 frontier.

X = fiscal cost per cohort.
Y = welfare gain to a lifetime-middle-income household (the median
target of housing policy).

Each dot is one policy on our menu. Status quo sits at the origin's
own (cost, payoff) point — labelled. The "no-one-loses" sovereign
top-up dominates everything else on welfare but is exactly as
expensive as the money it gives. PSP-style discount with lien is
fiscally cheaper than the status quo but transfers value away from
middle-income households.

Output: notebooks/figures/15_intervention_scatter.png

Run from project root:

    python3 projects/olg-pension-housing/notebooks/15_intervention_scatter.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.stage3_v2_olg import Stage3V2Params  # noqa: E402
from src.stage4_interventions import (  # noqa: E402
    score,
    stage4_library,
)

PALETTE = {
    "axis": "#222222",
    "muted": "#777777",
    "sq": "#3b6ea5",
    "pareto": "#6b8f71",   # sovereign top-up
    "worse": "#d97757",     # PSP, primary cap
    "neutral": "#c9a86a",
    "grid": "#dddddd",
}

# Public-facing labels for the intervention panel.
PUBLIC_LABEL = {
    "status-quo": "Status quo",
    "larger-subsidy": "Bigger cash grant",
    "primary-market-cap": "Primary-market price cap",
    "psp-affordable-homes": "PSP discount + lien (λ=0.5)",
    "leasehold-accounting": "Leasehold accounting reform",
    "sovereign-top-up": "Sovereign top-up",
    "loose-eligibility": "Loosen eligibility (endog. gaming)",
    "tighter-eligibility": "Tighten eligibility",
}

PUBLIC_COLOR = {
    "Status quo": PALETTE["sq"],
    "Sovereign top-up": PALETTE["pareto"],
    "PSP discount + lien (λ=0.5)": PALETTE["worse"],
    "PSP discount + lien (λ=1.0)": PALETTE["worse"],
    "Primary-market price cap": PALETTE["worse"],
    "Bigger cash grant": PALETTE["neutral"],
    "Leasehold accounting reform": PALETTE["neutral"],
    "Loosen eligibility (endog. gaming)": PALETTE["neutral"],
    "Tighten eligibility": PALETTE["neutral"],
}


def _pretty(name: str) -> str:
    head = name.split("(")[0]
    label = PUBLIC_LABEL.get(head, head)
    # disambiguate the two PSP variants
    if head == "psp-affordable-homes":
        if "λ=1.00" in name or "lambda=1.00" in name:
            label = "PSP discount + lien (λ=1.0)"
        else:
            label = "PSP discount + lien (λ=0.5)"
    return label


def main() -> Path:
    sq = Stage3V2Params(s=0.12, q_H=0.10)
    rows = []
    for iv in stage4_library():
        sc = score(iv, sq)
        rows.append((_pretty(sc.name), sc.fiscal_cost, sc.dW_M))
    # also pin status quo at (sq fiscal cost, dW_M=0) — score() of status_quo() should give that
    # but reading from rows is fine.

    fig, ax = plt.subplots(figsize=(10.5, 7), facecolor="white")

    # axes
    ax.axhline(0, color=PALETTE["muted"], lw=0.8, zorder=0)
    sq_cost = next(r[1] for r in rows if r[0] == "Status quo")
    ax.axvline(sq_cost, color=PALETTE["muted"], lw=0.8, linestyle="--", zorder=0)

    # set limits based on data
    xs_all = [r[1] for r in rows]
    ys_all = [r[2] for r in rows]
    ax.set_xlim(min(xs_all) - 0.012, max(xs_all) + 0.020)
    ax.set_ylim(min(ys_all) - 0.025, max(ys_all) + 0.035)

    # quadrant tint: up-and-left of (sq_cost, 0) is "dominates status quo"
    ax.axhspan(0, ax.get_ylim()[1], xmin=0,
               xmax=(sq_cost - ax.get_xlim()[0]) / (ax.get_xlim()[1] - ax.get_xlim()[0]),
               facecolor="#f1f6ee", alpha=0.5, zorder=-1)

    # scatter
    for label, x, y in rows:
        color = PUBLIC_COLOR.get(label, PALETTE["muted"])
        ax.scatter(x, y, s=120, color=color, edgecolor="white", linewidth=1.5, zorder=4)

    # label points with mild offset to avoid overlap
    offsets = {
        "Status quo": (10, -4),
        "Bigger cash grant": (10, 8),
        "Primary-market price cap": (-12, 10),
        "PSP discount + lien (λ=0.5)": (10, -12),
        "PSP discount + lien (λ=1.0)": (12, 4),
        "Leasehold accounting reform": (10, -12),
        "Sovereign top-up": (-12, 8),
        "Loosen eligibility (endog. gaming)": (12, 0),
        "Tighten eligibility": (12, 0),
    }
    aligns = {
        "Sovereign top-up": "right",
        "Primary-market price cap": "right",
    }
    for label, x, y in rows:
        dx, dy = offsets.get(label, (10, 8))
        ha = aligns.get(label, "left")
        ax.annotate(
            label, (x, y),
            textcoords="offset points", xytext=(dx, dy),
            fontsize=10, color=PALETTE["axis"], ha=ha,
        )

    # quadrant guides — place near top of plot area
    y_top = ax.get_ylim()[1] * 0.92
    ax.text(sq_cost - 0.005, y_top, "← cheaper than status quo",
            fontsize=9, color=PALETTE["muted"], ha="right")
    ax.text(sq_cost + 0.005, y_top, "more expensive →",
            fontsize=9, color=PALETTE["muted"], ha="left")

    ax.set_xlabel("Fiscal cost per cohort", fontsize=11, color=PALETTE["axis"])
    ax.set_ylabel("Welfare gain per middle-income household", fontsize=11, color=PALETTE["axis"])
    ax.set_title(
        "Only one policy helps everyone — and it costs the money it gives",
        fontsize=14, weight="bold", color=PALETTE["axis"], pad=14,
    )

    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(PALETTE["muted"])
    ax.grid(True, color=PALETTE["grid"], lw=0.5)

    fig.text(
        0.5, 0.01,
        "Vertical dashed line: status-quo fiscal cost. Horizontal line: zero welfare gain. "
        "Up-and-left dominates status quo. Down-and-right is worse on both counts.",
        ha="center", fontsize=9, color=PALETTE["muted"],
    )

    out_dir = PROJECT_ROOT / "notebooks" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "15_intervention_scatter.png"
    fig.savefig(out_path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"saved: {out_path}")
    for r in rows:
        print(f"  {r[0]:<40s} fiscal={r[1]:+.4f}  dW_M={r[2]:+.4f}")
    return out_path


if __name__ == "__main__":
    main()
