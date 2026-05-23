"""Stage 3 v2 driver — endogenous BTO take-up under the timing game.

Reports:
    1. Baseline equilibrium at q_H = 0 (collapses to v1) and at
       a positive gaming rate.
    2. Per-eligible BTO allocation b_elig as a function of q_H.
    3. Incidence of a subsidy increase across lifetime income types
       at several values of q_H.
    4. Plot: lifetime-income capture share vs q_H.

Run from project root:
    python3 projects/olg-pension-housing/notebooks/06_stage3v2_timing.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.stage3_v2_olg import (  # noqa: E402
    Stage3V2Params,
    aggregate_kappa,
    incidence_v2,
    solve_stage3_v2,
)

FIG_DIR = Path(__file__).resolve().parent / "figures"
FIG_DIR.mkdir(exist_ok=True)


BASELINE_S = 0.12
S_LOW = 0.05
S_HIGH = 0.15


def report_equilibria() -> None:
    print("=== Stage 3 v2 equilibrium ===")
    for q_H in (0.0, 0.10, 0.20):
        par = Stage3V2Params(s=BASELINE_S, q_H=q_H)
        eq = solve_stage3_v2(par)
        k = aggregate_kappa(par)
        print(
            f"  q_H = {q_H:.2f}:  p_R = {eq.p_R:.4f}  "
            f"b_elig = {par.b_elig:.4f}  "
            f"h_VL = {eq.h_VL:.3f}  h_M = {eq.h_M:.3f}  "
            f"h_HL = {eq.h_HL:.3f}  h_HR = {eq.h_HR:.3f}  "
            f"agg = {eq.aggregate_housing(par):.6f}  "
            f"κ = {k:.4f}"
        )


def report_incidence_table() -> None:
    print("\n=== Incidence (s: 0.05 -> 0.15) by gaming rate q_H ===")
    print(
        f"  {'q_H':>5s}  {'b_elig':>7s}  {'dp_R':>7s}  "
        f"{'W_lifeVL':>9s}  {'W_lifeM':>8s}  {'W_lifeH':>8s}  "
        f"{'capM':>6s}  {'capH':>6s}"
    )
    for q_H in (0.00, 0.05, 0.10, 0.20, 0.30):
        par_b = Stage3V2Params(s=S_LOW, q_H=q_H)
        par_a = Stage3V2Params(s=S_HIGH, q_H=q_H)
        inc = incidence_v2(par_b, par_a)
        print(
            f"  {q_H:>5.2f}  {par_b.b_elig:>7.4f}  {inc.dp_R:>+7.4f}  "
            f"{inc.welfare_lifeVL:>+9.4f}  "
            f"{inc.welfare_lifeM:>+8.4f}  "
            f"{inc.welfare_lifeH:>+8.4f}  "
            f"{inc.capture_share_lifeM:>+6.2f}  "
            f"{inc.capture_share_lifeH:>+6.2f}"
        )
    print()
    print("  W_life* : per-agent lifetime-type welfare change.")
    print("  cap*    : share of total subsidy bill captured by that lifetime type.")


def sweep_qH_capture() -> Path:
    print("\n=== Sweep q_H -> capture shares ===")
    qs = np.linspace(0.0, 0.30, 16)
    rows = []
    for q in qs:
        par_b = Stage3V2Params(s=S_LOW, q_H=float(q))
        par_a = Stage3V2Params(s=S_HIGH, q_H=float(q))
        inc = incidence_v2(par_b, par_a)
        rows.append(
            {
                "q_H": float(q),
                "W_lifeVL": inc.welfare_lifeVL,
                "W_lifeM": inc.welfare_lifeM,
                "W_lifeH": inc.welfare_lifeH,
                "cap_VL": inc.capture_share_lifeVL,
                "cap_M": inc.capture_share_lifeM,
                "cap_H": inc.capture_share_lifeH,
            }
        )

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

    ax = axes[0]
    ax.plot([r["q_H"] for r in rows], [r["W_lifeVL"] for r in rows],
            marker="o", label="lifetime VL", color="tab:blue")
    ax.plot([r["q_H"] for r in rows], [r["W_lifeM"] for r in rows],
            marker="s", label="lifetime M", color="tab:orange")
    ax.plot([r["q_H"] for r in rows], [r["W_lifeH"] for r in rows],
            marker="^", label="lifetime H", color="tab:green")
    ax.axhline(0, color="grey", lw=0.5)
    ax.set_xlabel("Gaming rate  q_H")
    ax.set_ylabel("Per-agent welfare gain (s: 0.05 -> 0.15)")
    ax.set_title("Stage 3 v2 — capture by lifetime income")
    ax.legend()
    ax.grid(alpha=0.3)

    ax = axes[1]
    ax.plot([r["q_H"] for r in rows], [r["cap_VL"] for r in rows],
            marker="o", label="lifetime VL", color="tab:blue")
    ax.plot([r["q_H"] for r in rows], [r["cap_M"] for r in rows],
            marker="s", label="lifetime M", color="tab:orange")
    ax.plot([r["q_H"] for r in rows], [r["cap_H"] for r in rows],
            marker="^", label="lifetime H", color="tab:green")
    ax.set_xlabel("Gaming rate  q_H")
    ax.set_ylabel("Share of subsidy bill captured")
    ax.set_title("Stage 3 v2 — lifetime-type capture share")
    ax.legend()
    ax.grid(alpha=0.3)

    fig.tight_layout()
    out = FIG_DIR / "06_stage3v2_capture_vs_qH.png"
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def main() -> None:
    report_equilibria()
    report_incidence_table()
    fig = sweep_qH_capture()
    print(f"\n[fig] {fig}")


if __name__ == "__main__":
    main()
