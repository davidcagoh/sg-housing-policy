"""Inelastic-supply diagram — JC-econ visual for the article.

The argument in one picture: when housing supply is steep
(near-vertical), shifting demand outward by a subsidy raises price
by approximately the subsidy. The new buyer pays more; the seller
captures most of the grant.

Output: notebooks/figures/14_inelastic_supply.png

Run from project root:

    python3 projects/olg-pension-housing/notebooks/14_inelastic_supply.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))


PALETTE = {
    "axis": "#222222",
    "muted": "#777777",
    "demand0": "#3b6ea5",
    "demand1": "#3b6ea5",
    "supply": "#6b8f71",
    "subsidy": "#d97757",
    "annotation": "#222222",
}


def main() -> Path:
    fig, ax = plt.subplots(figsize=(9, 6.5), facecolor="white")

    q = np.linspace(0, 10, 400)

    # supply curves
    # near-vertical (housing) at Q* ≈ 5
    Q_star = 5.0
    eps = 0.06  # small slope so the line is finite-slope but very steep
    p_supply = (q - Q_star) / eps + 4.0  # p when supply is near-vertical
    # for visual sanity clip to plot range
    supply_mask = (p_supply > -0.5) & (p_supply < 11)

    # demand curves
    a0, b = 9.0, 1.0  # p = a - b * q
    d0 = a0 - b * q
    a1 = 11.0
    d1 = a1 - b * q

    # equilibrium prices on the near-vertical supply
    # solve: a - b*q = (q - Q*)/eps + 4
    def eq(a):
        # (q - Q*)/eps + 4 = a - b*q
        # q (1/eps + b) = a - 4 + Q*/eps
        q_eq = (a - 4.0 + Q_star / eps) / (1.0 / eps + b)
        p_eq = a - b * q_eq
        return q_eq, p_eq

    q0, p0 = eq(a0)
    q1, p1 = eq(a1)

    # draw supply (near-vertical)
    ax.plot(q[supply_mask], p_supply[supply_mask],
            color=PALETTE["supply"], linewidth=2.6, label="Housing supply (very steep)")

    # draw original demand
    ax.plot(q, d0, color=PALETTE["demand0"], linewidth=2.2,
            linestyle="-", label="Demand before grant")
    # draw shifted demand
    ax.plot(q, d1, color=PALETTE["demand1"], linewidth=2.2,
            linestyle="--", label="Demand after grant (+ s)")

    # equilibria
    ax.scatter([q0, q1], [p0, p1], s=60, color=PALETTE["annotation"], zorder=5)
    ax.annotate(f"E₀", (q0, p0), textcoords="offset points", xytext=(-14, -14),
                fontsize=12, color=PALETTE["annotation"], weight="bold")
    ax.annotate(f"E₁", (q1, p1), textcoords="offset points", xytext=(8, 6),
                fontsize=12, color=PALETTE["annotation"], weight="bold")

    # arrow showing demand shift = grant size
    shift_y = 1.4
    ax.annotate(
        "",
        xy=(2.5, a1 - b * 2.5),
        xytext=(2.5, a0 - b * 2.5),
        arrowprops=dict(arrowstyle="->", color=PALETTE["subsidy"], lw=2),
    )
    ax.text(
        2.7, a0 - b * 2.5 + 1.0,
        "grant s shifts\ndemand up",
        color=PALETTE["subsidy"],
        fontsize=11,
        va="center",
    )

    # bracket showing price change
    bx = 6.8
    ax.annotate("", xy=(bx, p1), xytext=(bx, p0),
                arrowprops=dict(arrowstyle="<->", color=PALETTE["annotation"], lw=1.6))
    ax.text(bx + 0.15, (p0 + p1) / 2,
            f"price rises\n≈ the grant",
            fontsize=11, va="center", color=PALETTE["annotation"])

    # caption: quantity barely moves
    ax.annotate(
        "",
        xy=(q1, 0.4),
        xytext=(q0, 0.4),
        arrowprops=dict(arrowstyle="<->", color=PALETTE["muted"], lw=1.2),
    )
    ax.text(
        (q0 + q1) / 2,
        0.05,
        "quantity barely changes",
        ha="center",
        fontsize=10,
        color=PALETTE["muted"],
        style="italic",
    )

    # cosmetics
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 11)
    ax.set_xlabel("Housing units", fontsize=11, color=PALETTE["axis"])
    ax.set_ylabel("Price", fontsize=11, color=PALETTE["axis"])
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(PALETTE["muted"])

    ax.set_title(
        "When supply barely budges, a grant shows up in price, not in quantity",
        fontsize=13, weight="bold", color=PALETTE["axis"], pad=14,
    )
    ax.legend(loc="upper right", frameon=False, fontsize=10)

    fig.text(
        0.5, 0.01,
        "Stylised JC-econ diagram: vertical-ish supply + outward demand shift "
        "of size s. Equilibrium price rises by roughly s; quantity barely moves.",
        ha="center", fontsize=9, color=PALETTE["muted"],
    )

    out_dir = PROJECT_ROOT / "notebooks" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "14_inelastic_supply.png"
    fig.savefig(out_path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"saved: {out_path}")
    return out_path


if __name__ == "__main__":
    main()
