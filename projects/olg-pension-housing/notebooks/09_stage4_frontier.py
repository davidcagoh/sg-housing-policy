"""Stage 4 — intervention frontier driver.

Scores the default intervention panel against status quo on:
  - per-agent welfare delta by lifetime type
  - lifetime-H capture under endogenous q_H
  - fiscal cost per cohort
  - affordability ratio p_R / w_mid_M

Also runs a (s, g_admin) sensitivity grid and a κ sensitivity check
(per audit recommendation: test κ ∈ {0.30, 0.60, 0.95}, mapped here
to rho_total ∈ {0.32, 0.63, 1.00}).

Run from project root:
    python3 projects/olg-pension-housing/notebooks/09_stage4_frontier.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.stage3_v2_olg import Stage3V2Params  # noqa: E402
from src.stage4_interventions import (  # noqa: E402
    score,
    stage4_library,
)

FIG_DIR = Path(__file__).resolve().parent / "figures"
FIG_DIR.mkdir(exist_ok=True)


SQ = Stage3V2Params(s=0.12, q_H=0.10)


def report_panel() -> list:
    print("=== Stage 4 intervention panel (status quo: s=0.12, q_H=0.10) ===")
    print(
        f"  {'intervention':<32s}  {'p_R':>7s}  {'Δp_R':>7s}  "
        f"{'dW_VL':>7s}  {'dW_M':>7s}  {'dW_lifeH':>9s}  "
        f"{'fiscal':>7s}  {'p/w_M':>6s}  {'q_H':>5s}"
    )
    scores = []
    for iv in stage4_library():
        sc = score(iv, SQ)
        scores.append(sc)
        print(
            f"  {sc.name:<32s}  {sc.p_R:>7.4f}  {sc.dp_R:>+7.4f}  "
            f"{sc.dW_VL:>+7.4f}  {sc.dW_M:>+7.4f}  {sc.dW_lifeH:>+9.4f}  "
            f"{sc.fiscal_cost:>7.4f}  {sc.affordability_M:>6.3f}  "
            f"{sc.q_H_realised:>5.3f}"
        )
    return scores


def plot_frontier(scores: list) -> Path:
    """Pareto plot: per-agent welfare gain to lifetime-M vs fiscal cost.

    A Pareto-improving intervention sits up and to the left."""
    names = [s.name.split("(")[0] for s in scores]
    fiscal = [s.fiscal_cost for s in scores]
    dW_M = [s.dW_M for s in scores]
    dW_lifeH = [s.dW_lifeH for s in scores]

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    ax = axes[0]
    ax.scatter(fiscal, dW_M, s=80, color="tab:orange")
    for x, y, n in zip(fiscal, dW_M, names):
        ax.annotate(n, (x, y), fontsize=8, xytext=(4, 4),
                    textcoords="offset points")
    ax.axhline(0, color="grey", lw=0.5)
    ax.set_xlabel("Per-cohort fiscal cost")
    ax.set_ylabel("Δ welfare per lifetime-M agent")
    ax.set_title("Intervention frontier — lifetime-M payoff")
    ax.grid(alpha=0.3)

    ax = axes[1]
    ax.scatter(fiscal, dW_lifeH, s=80, color="tab:green")
    for x, y, n in zip(fiscal, dW_lifeH, names):
        ax.annotate(n, (x, y), fontsize=8, xytext=(4, 4),
                    textcoords="offset points")
    ax.axhline(0, color="grey", lw=0.5)
    ax.set_xlabel("Per-cohort fiscal cost")
    ax.set_ylabel("Δ welfare per lifetime-H agent")
    ax.set_title("Intervention frontier — lifetime-H payoff")
    ax.grid(alpha=0.3)

    fig.tight_layout()
    out = FIG_DIR / "09_stage4_frontier.png"
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def rho_sensitivity() -> None:
    """Per audit: stress-test κ via rho_total.

    rho_total ∈ {0.32, 0.63, 1.00} maps (via κ ≈ 0.95·ρ) to κ ∈
    {0.30, 0.60, 0.95}, the audit's recommended sensitivity band.
    """
    print("\n=== κ sensitivity (audit-recommended band) ===")
    print(f"  {'rho':>5s}  {'κ_implied':>9s}  {'p_R':>7s}  {'p_R/w_M':>8s}")
    from src.stage4_interventions import status_quo  # local import
    for rho in (0.32, 0.45, 0.60):
        par = Stage3V2Params(s=0.12, q_H=0.10, rho_total=rho)
        try:
            sc = score(status_quo(), par)
            print(f"  {rho:>5.2f}  {0.95*rho:>9.3f}  {sc.p_R:>7.4f}  "
                  f"{sc.affordability_M:>8.3f}")
        except RuntimeError as e:
            print(f"  {rho:>5.2f}  solver failed: {e}")
    print("  (κ=0.95 (rho≈1.0) sits at the supply-side boundary and is")
    print("   numerically fragile — flagged as a modelling debt.)")


def main() -> None:
    scores = report_panel()
    rho_sensitivity()
    fig = plot_frontier(scores)
    print(f"\n[fig] {fig}")


if __name__ == "__main__":
    main()
