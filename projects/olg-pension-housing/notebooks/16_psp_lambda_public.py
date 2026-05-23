"""Public-facing PSP λ-sweep — who pays as clawback rises.

X axis: clawback rate (how much of the discount the government takes
back via a lien). 0 = pure subsidy, 1 = full recovery.

Y axis: welfare gain or loss vs status quo, per household, by
lifetime income.

Centerpiece for the article's "PSP is fiscally cheap but the bill is
paid by middle-income owners" section.

Output: notebooks/figures/16_psp_lambda_public.png

Run from project root:

    python3 projects/olg-pension-housing/notebooks/16_psp_lambda_public.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.stage3_v2_olg import Stage3V2Params  # noqa: E402
from src.stage4_interventions import psp_affordable_homes, score  # noqa: E402


PALETTE = {
    "axis": "#222222",
    "muted": "#777777",
    "grid": "#dddddd",
    "VL": "#d97757",
    "M": "#c9a86a",
    "H": "#6b8f71",
}


def main() -> Path:
    sq = Stage3V2Params(s=0.12, q_H=0.10)
    lambdas = np.linspace(0.0, 1.0, 21)
    rows = []
    for lam in lambdas:
        iv = psp_affordable_homes(g_admin=0.30, clawback_lambda=float(lam))
        sc = score(iv, sq)
        rows.append({
            "lambda": float(lam),
            "dW_VL": sc.dW_VL,
            "dW_M": sc.dW_M,
            "dW_H": sc.dW_lifeH,
            "fiscal": sc.fiscal_cost,
        })

    fig, ax = plt.subplots(figsize=(10.5, 6), facecolor="white")

    xs = [r["lambda"] for r in rows]
    ax.plot(xs, [r["dW_VL"] for r in rows], color=PALETTE["VL"], lw=2.4,
            label="Very-low-income lifetime")
    ax.plot(xs, [r["dW_M"] for r in rows], color=PALETTE["M"], lw=2.4,
            label="Middle-income lifetime")
    ax.plot(xs, [r["dW_H"] for r in rows], color=PALETTE["H"], lw=2.4,
            label="High-income lifetime")

    ax.axhline(0, color=PALETTE["muted"], lw=0.8)

    # status-quo reference at the left
    ax.axvline(0.0, color=PALETTE["muted"], lw=0.5, linestyle=":")
    # annotate the two anchor points
    sc_lam0 = rows[0]
    sc_lam1 = rows[-1]
    ax.annotate(
        "λ = 0\npure discount;\nfiscally costly",
        xy=(0.02, sc_lam0["dW_M"]),
        xytext=(0.10, sc_lam0["dW_M"] - 0.025),
        fontsize=9, color=PALETTE["muted"],
        arrowprops=dict(arrowstyle="->", color=PALETTE["muted"], lw=0.8),
    )
    ax.annotate(
        "λ = 1\nfull clawback;\nfiscally cheaper than SQ\nbut middle-income loses 0.10",
        xy=(0.98, sc_lam1["dW_M"]),
        xytext=(0.55, sc_lam1["dW_M"] + 0.018),
        fontsize=9, color=PALETTE["muted"],
        ha="left",
        arrowprops=dict(arrowstyle="->", color=PALETTE["muted"], lw=0.8),
    )

    ax.set_xlabel("Clawback rate λ  (share of discount the government recovers)",
                  fontsize=11, color=PALETTE["axis"])
    ax.set_ylabel("Welfare gain per household vs status quo",
                  fontsize=11, color=PALETTE["axis"])
    ax.set_title(
        "PSP Affordable Homes: as the clawback gets stricter, middle-income loses more",
        fontsize=13, weight="bold", color=PALETTE["axis"], pad=14,
    )

    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(PALETTE["muted"])
    ax.grid(True, color=PALETTE["grid"], lw=0.5)
    ax.legend(loc="lower left", frameon=False, fontsize=10)

    fig.text(
        0.5, 0.01,
        "g_admin = 0.30 (deeper BTO discount at booking). λ is the share of that discount "
        "the government claws back at resale.",
        ha="center", fontsize=9, color=PALETTE["muted"],
    )

    out_dir = PROJECT_ROOT / "notebooks" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "16_psp_lambda_public.png"
    fig.savefig(out_path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"saved: {out_path}")
    for r in rows[::4]:
        print(f"  λ={r['lambda']:.2f} dW_VL={r['dW_VL']:+.4f} "
              f"dW_M={r['dW_M']:+.4f} dW_H={r['dW_H']:+.4f} fiscal={r['fiscal']:.4f}")
    return out_path


if __name__ == "__main__":
    main()
