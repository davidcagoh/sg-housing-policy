"""Stage 6 + Stage 4 v3 — driver script.

Reproduces all figures and tables for:
  - writeup/13-stage6-retirement-decomposition.md
  - writeup/14-stage4v3-lease-and-sers.md

Run from the project root:

    python3 projects/olg-pension-housing/notebooks/18_stage6_decoupling.py
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parent
SRC = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC))

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from stage4_v3_interventions import (  # noqa: E402
    annuity_only,
    decoupling,
    feasibility_frontier,
    lease_topup_99yr,
    score_stage6,
    stage4_v3_library,
    status_quo_stage6,
    supply_only,
    universal_sers,
)
from stage6_olg import (  # noqa: E402
    Stage6Params,
    compensation_for,
    decompose_retirement,
    population_s_house,
    solve_stage6,
)

FIG_DIR = PROJECT_ROOT / "notebooks" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def baseline() -> Stage6Params:
    return Stage6Params(s=0.12, g_admin=0.10, q_H=0.10, A=0.0)


def table_s_house_at_baseline() -> None:
    par = baseline()
    eq = solve_stage6(par)
    decomp = decompose_retirement(eq, par)
    print("=== Table 1: Retirement-wealth decomposition at SQ (A=0) ===")
    print(f"{'type':>4} {'housing':>9} {'annuity':>9} {'total':>9} {'s_house':>9}")
    for k, dc in decomp.items():
        print(
            f"{k:>4} {dc.housing_equity:>9.4f} {dc.annuity:>9.4f} "
            f"{dc.total:>9.4f} {dc.s_house:>9.3f}"
        )
    print(f"pop s_house = {population_s_house(eq, par):.4f}")
    print()


def table_intervention_scores() -> None:
    par = baseline()
    print("=== Table 2: Stage 4 v3 intervention scores ===")
    header = (
        f"{'name':<46} {'dp_R':>8} {'dW_M':>8} {'dW_HR':>8} "
        f"{'fisc':>8} {'s_house_M':>10}"
    )
    print(header)
    print("-" * len(header))
    for itv in stage4_v3_library():
        sc = score_stage6(itv, par)
        print(
            f"{sc.name:<46} {sc.dp_R:>+8.4f} {sc.dW_M:>+8.4f} "
            f"{sc.dW_HR:>+8.4f} {sc.fiscal_cost:>8.4f} {sc.s_house_M:>10.3f}"
        )
    print()


def table_feasibility_frontier() -> None:
    par = baseline()
    multipliers = [1.00, 1.05, 1.10, 1.15, 1.20, 1.25, 1.30]
    pts = feasibility_frontier(par, multipliers)
    print("=== Table 3: Feasibility frontier under supply expansion ===")
    print(f"{'H_bar×':>7} {'p_R':>8} {'dp_R':>9} {'dA_M':>9} {'dA_env':>9}")
    for fp in pts:
        print(
            f"{fp.H_bar_multiplier:>7.2f} {fp.p_R:>8.4f} "
            f"{fp.dp_R:>+9.4f} {fp.dA_required_M:>9.4f} "
            f"{fp.dA_required_envelope:>9.4f}"
        )
    print()


def figure_s_house_vs_A() -> None:
    """s_house_population as a function of A. Headline diagnostic."""
    par = baseline()
    A_grid = np.linspace(0.0, 0.8, 41)
    s_pop = []
    s_M = []
    for A in A_grid:
        from dataclasses import replace

        par_A = replace(par, A=float(A))
        eq = solve_stage6(par_A)
        s_pop.append(population_s_house(eq, par_A))
        s_M.append(decompose_retirement(eq, par_A)["M"].s_house)

    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    ax.plot(A_grid, s_pop, label="population-weighted", lw=2.4)
    ax.plot(A_grid, s_M, label="M (median) type", lw=1.6, ls="--")
    ax.axhline(0.5, color="grey", lw=0.6, ls=":")
    ax.set_xlabel("sovereign annuity A (per old agent, w_mid_M = 2.0)")
    ax.set_ylabel("housing share of old-age wealth")
    ax.set_title("How fast does decoupling buy political room?")
    ax.set_ylim(0, 1.05)
    ax.legend(frameon=False)
    fig.tight_layout()
    out = FIG_DIR / "18_s_house_vs_A.png"
    fig.savefig(out, dpi=144)
    plt.close(fig)
    print(f"  wrote {out.relative_to(PROJECT_ROOT)}")


def figure_feasibility_frontier() -> None:
    par = baseline()
    multipliers = np.linspace(1.00, 1.35, 36)
    pts = feasibility_frontier(par, list(multipliers))

    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    pct_drop = [-fp.dp_R / pts[0].p_R * 100 for fp in pts]
    ax.plot(
        pct_drop,
        [fp.dA_required_M for fp in pts],
        label="compensate M (median voter)",
        lw=2.4,
    )
    ax.plot(
        pct_drop,
        [fp.dA_required_envelope for fp in pts],
        label="compensate every type (envelope = HR-binding)",
        lw=1.6,
        ls="--",
    )
    ax.set_xlabel("price drop from supply expansion (% of SQ p_R)")
    ax.set_ylabel("required annuity (per old agent)")
    ax.set_title("Political-economy cost of supply elasticity")
    ax.legend(frameon=False)
    fig.tight_layout()
    out = FIG_DIR / "18_feasibility_frontier.png"
    fig.savefig(out, dpi=144)
    plt.close(fig)
    print(f"  wrote {out.relative_to(PROJECT_ROOT)}")


def figure_intervention_scatter() -> None:
    """dW_M vs fiscal cost, coloured by s_house_M change."""
    par = baseline()
    rows = []
    for itv in stage4_v3_library():
        sc = score_stage6(itv, par)
        rows.append(sc)

    fig, ax = plt.subplots(figsize=(7.5, 5.2))
    for sc in rows:
        if sc.name == "status-quo":
            color = "black"
        elif sc.name.startswith("lease-topup") or sc.name.startswith("universal-sers"):
            color = "#c7522a"
        elif sc.name.startswith("decoupling"):
            color = "#0a7e8c"
        elif sc.name.startswith("supply-only"):
            color = "#6b6b6b"
        else:
            color = "#888888"
        ax.scatter(sc.fiscal_cost, sc.dW_M, s=120, color=color, zorder=3)
        ax.annotate(
            sc.name,
            (sc.fiscal_cost, sc.dW_M),
            xytext=(6, 6),
            textcoords="offset points",
            fontsize=8,
        )
    ax.axhline(0, color="grey", lw=0.5)
    ax.set_xlabel("per-cohort fiscal cost")
    ax.set_ylabel("per-agent ΔW for M")
    ax.set_title("Within-paradigm vs cross-paradigm interventions")
    fig.tight_layout()
    out = FIG_DIR / "18_intervention_scatter.png"
    fig.savefig(out, dpi=144)
    plt.close(fig)
    print(f"  wrote {out.relative_to(PROJECT_ROOT)}")


def main() -> None:
    table_s_house_at_baseline()
    table_intervention_scores()
    table_feasibility_frontier()
    print("=== Figures ===")
    figure_s_house_vs_A()
    figure_feasibility_frontier()
    figure_intervention_scatter()


if __name__ == "__main__":
    main()
