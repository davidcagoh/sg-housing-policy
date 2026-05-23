"""Endogenous q_H driver — fixed-point solve + comparative statics.

Reports:
    1. Equilibrium q_H at a baseline cost distribution.
    2. Sweep of subsidy s -> equilibrium q_H (the "bigger subsidies
       attract more gaming" channel).
    3. Sweep of c_lo (tighter eligibility costs) at a fixed s.
    4. Welfare consequences: feed endogenous q_H back into Stage 3 v2
       incidence.

Run from project root:
    python3 projects/olg-pension-housing/notebooks/08_endogenous_qH.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.stage3_v2_olg import Stage3V2Params, incidence_v2  # noqa: E402
from src.timing_game import (  # noqa: E402
    TimingGameParams,
    equilibrium_q_H,
    gain_from_eligibility,
)

FIG_DIR = Path(__file__).resolve().parent / "figures"
FIG_DIR.mkdir(exist_ok=True)

BASE_TG = TimingGameParams(c_lo=0.08, c_hi=0.22)
S_LOW = 0.05
S_HIGH = 0.15


def report_baseline() -> None:
    par = Stage3V2Params(s=0.12, q_H=0.0)
    q_eq = equilibrium_q_H(par, BASE_TG)
    gain = gain_from_eligibility(par, q_eq)
    print(f"  cost-of-gaming distribution: Uniform[{BASE_TG.c_lo}, {BASE_TG.c_hi}]")
    print(f"  s = {par.s:.2f}, omega_H = {par.omega_H}, rho_total = {par.rho_total}")
    print(f"  -> equilibrium q_H = {q_eq:.4f}")
    print(f"     marginal gain at q_H = {gain:.4f}  (== marginal cost paid by gamer)")


def sweep_subsidy() -> Path:
    print("\n=== Sweep s -> equilibrium q_H ===")
    s_grid = np.linspace(0.0, 0.25, 26)
    qs = []
    for s in s_grid:
        par = Stage3V2Params(s=float(s), q_H=0.0)
        qs.append(equilibrium_q_H(par, BASE_TG))
    print(f"  {'s':>6s}  {'q_H*':>7s}")
    for s, q in zip(s_grid[::5], qs[::5]):
        print(f"  {s:>6.2f}  {q:>7.4f}")

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(s_grid, qs, marker="o", color="tab:blue")
    ax.set_xlabel("Subsidy size  s")
    ax.set_ylabel("Equilibrium gaming rate  q_H*")
    ax.set_title("Subsidies attract gaming: q_H*(s)")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    out = FIG_DIR / "08_qH_vs_s.png"
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def sweep_cost_floor() -> Path:
    print("\n=== Sweep c_lo -> equilibrium q_H (s = 0.12 fixed) ===")
    par = Stage3V2Params(s=0.12, q_H=0.0)
    c_los = np.linspace(0.0, 0.18, 19)
    qs = []
    for c_lo in c_los:
        tg = TimingGameParams(c_lo=float(c_lo), c_hi=BASE_TG.c_hi)
        qs.append(equilibrium_q_H(par, tg))
    print(f"  {'c_lo':>6s}  {'q_H*':>7s}")
    for c_lo, q in zip(c_los[::3], qs[::3]):
        print(f"  {c_lo:>6.2f}  {q:>7.4f}")

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(c_los, qs, marker="o", color="tab:red")
    ax.set_xlabel("Lower bound of gaming-cost distribution  c_lo")
    ax.set_ylabel("Equilibrium gaming rate  q_H*")
    ax.set_title("Tightening eligibility cost: q_H*(c_lo)")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    out = FIG_DIR / "08_qH_vs_c_lo.png"
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def incidence_with_endogenous_qH() -> None:
    print("\n=== Lifetime-H capture under endogenous q_H ===")
    print(f"  {'s_low':>5s} -> {'s_high':>5s}  {'q_H@s_high':>10s}  "
          f"{'W_lifeM':>8s}  {'W_lifeH':>8s}  {'cap_H':>6s}")
    for s_hi in (0.05, 0.10, 0.15, 0.20):
        par_lo = Stage3V2Params(s=S_LOW, q_H=0.0)
        par_hi = Stage3V2Params(s=s_hi, q_H=0.0)
        q_lo = equilibrium_q_H(par_lo, BASE_TG)
        q_hi = equilibrium_q_H(par_hi, BASE_TG)
        # Compute incidence at the q_H realised under s_hi (the new equilibrium)
        # Approximation: gaming rate co-moves with s; use s_hi's q_H for both
        par_lo_q = Stage3V2Params(s=S_LOW, q_H=q_hi)
        par_hi_q = Stage3V2Params(s=s_hi, q_H=q_hi)
        if par_lo_q.s == par_hi_q.s:
            continue
        inc = incidence_v2(par_lo_q, par_hi_q)
        print(f"  {S_LOW:>5.2f} -> {s_hi:>5.2f}  {q_hi:>10.4f}  "
              f"{inc.welfare_lifeM:>+8.4f}  {inc.welfare_lifeH:>+8.4f}  "
              f"{inc.capture_share_lifeH:>+6.2f}")
    print()
    print("  q_H* rises with s, so per-agent lifetime-H capture rises faster")
    print("  than it would at fixed q_H. The 'subsidies attract gaming'")
    print("  channel amplifies the lifetime-H capture share at high s.")


def main() -> None:
    report_baseline()
    fig_s = sweep_subsidy()
    fig_c = sweep_cost_floor()
    incidence_with_endogenous_qH()
    print(f"\n[fig] {fig_s}")
    print(f"[fig] {fig_c}")


if __name__ == "__main__":
    main()
