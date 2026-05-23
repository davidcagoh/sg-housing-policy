"""Stage 3 OLG driver — three-income-type incidence of grants.

Reports:
    1. Equilibrium at the baseline calibration.
    2. Aggregate κ (should match Stage 2 at the same ρ).
    3. Per-agent incidence of a subsidy increase (Claim 3.1 test).
    4. Sensitivity to middle-income population share.

Run from project root:
    python3 projects/olg-pension-housing/notebooks/05_stage3_incidence.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from stage3_olg import (  # noqa: E402
    Stage3Params,
    aggregate_kappa,
    incidence,
    solve_stage3,
)

FIG_DIR = Path(__file__).resolve().parent / "figures"
FIG_DIR.mkdir(exist_ok=True)


# Default calibration: three income types with shares roughly matching
# Singapore's HDB-resident income distribution.
#   VL (very low):  25%, w_mid = 1.2
#   M  (middle):    50%, w_mid = 2.0
#   H  (high):      25%, w_mid = 3.5
# Subsidy s = 0.12, structural BTO discount g_admin = 0.10, total
# BTO supply rho_total = 0.30 of housing stock.
BASELINE = Stage3Params(s=0.12)


def report_equilibrium() -> None:
    print("=== Stage 3 equilibrium at baseline ===")
    eq = solve_stage3(BASELINE)
    print(f"  p_R   = {eq.p_R:.4f}")
    print(f"  h_VL  = {eq.h_VL:.4f}  (income {BASELINE.w_mid_VL})")
    print(f"  h_M   = {eq.h_M:.4f}   (income {BASELINE.w_mid_M}, b_M = {BASELINE.b_M:.3f})")
    print(f"  h_H   = {eq.h_H:.4f}   (income {BASELINE.w_mid_H})")
    print(f"  agg   = {eq.aggregate_housing(BASELINE):.6f}  (target {BASELINE.H_bar})")

    k = aggregate_kappa(BASELINE)
    print(f"  aggregate κ = {k:.4f}")


def report_incidence() -> None:
    print("\n=== Claim 3.1 — incidence of subsidy increase ===")
    par_low = Stage3Params(s=0.05)
    par_high = Stage3Params(s=0.15)
    inc = incidence(par_low, par_high)
    print(f"  s shift:        {inc.s_before:.2f} → {inc.s_after:.2f}")
    print(f"  Δp_R:           {inc.dp_R:+.4f}")
    print(f"  subsidy bill:   {inc.subsidy_bill:.4f}  (per cohort)")
    print()
    print(f"  {'Type':<5s}  {'income':>7s}  {'h_type':>7s}  {'direct':>8s}  "
          f"{'windfall':>9s}  {'total':>7s}")
    print(f"  {'-'*5}  {'-'*7}  {'-'*7}  {'-'*8}  {'-'*9}  {'-'*7}")
    eq_b = solve_stage3(par_low)
    print(f"  {'VL':<5s}  {par_low.w_mid_VL:>7.2f}  {eq_b.h_VL:>7.4f}  "
          f"{0.0:>+8.4f}  {inc.welfare_VL:>+9.4f}  {inc.welfare_VL:>+7.4f}")
    direct_M = (par_high.s - par_low.s) * par_low.b_M
    print(f"  {'M':<5s}  {par_low.w_mid_M:>7.2f}  {eq_b.h_M:>7.4f}  "
          f"{direct_M:>+8.4f}  {inc.welfare_M-direct_M:>+9.4f}  {inc.welfare_M:>+7.4f}")
    print(f"  {'H':<5s}  {par_low.w_mid_H:>7.2f}  {eq_b.h_H:>7.4f}  "
          f"{0.0:>+8.4f}  {inc.welfare_H:>+9.4f}  {inc.welfare_H:>+7.4f}")
    print()
    print("  Per-agent welfare:  VL < H < M  → non-monotone in income.")
    print(f"  M wins because direct subsidy (+{direct_M:.4f}) dominates the")
    print(f"  windfall channel. H has the biggest housing stock and the biggest")
    print(f"  windfall but no direct grant.")


def sensitivity_omega_M() -> Path:
    print("\n=== Sensitivity: M population share ω_M ===")
    omegas = np.linspace(0.20, 0.80, 13)
    results = []
    for w in omegas:
        # split the residual mass evenly between VL and H
        residual = 1.0 - w
        par = Stage3Params(omega_VL=residual / 2, omega_M=float(w), omega_H=residual / 2, s=0.12)
        try:
            eq = solve_stage3(par)
            inc = incidence(
                Stage3Params(omega_VL=residual / 2, omega_M=float(w), omega_H=residual / 2, s=0.05),
                Stage3Params(omega_VL=residual / 2, omega_M=float(w), omega_H=residual / 2, s=0.15),
            )
            results.append({
                "omega_M": w,
                "p_R": eq.p_R,
                "W_VL": inc.welfare_VL,
                "W_M": inc.welfare_M,
                "W_H": inc.welfare_H,
            })
        except Exception as exc:
            print(f"  ω_M = {w:.2f}: solver failed — {exc}")

    print(f"  {'ω_M':>5s}  {'p_R':>7s}  {'W_VL':>8s}  {'W_M':>8s}  {'W_H':>8s}")
    for r in results:
        print(f"  {r['omega_M']:>5.2f}  {r['p_R']:>7.4f}  "
              f"{r['W_VL']:>+8.4f}  {r['W_M']:>+8.4f}  {r['W_H']:>+8.4f}")

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot([r["omega_M"] for r in results], [r["W_VL"] for r in results],
            marker="o", label="VL", color="tab:blue")
    ax.plot([r["omega_M"] for r in results], [r["W_M"] for r in results],
            marker="s", label="M", color="tab:orange")
    ax.plot([r["omega_M"] for r in results], [r["W_H"] for r in results],
            marker="^", label="H", color="tab:green")
    ax.axhline(0, color="grey", lw=0.5)
    ax.set_xlabel("Middle-income population share  ω_M")
    ax.set_ylabel("Per-agent welfare gain from s: 0.05 → 0.15")
    ax.set_title("Stage 3 — non-monotone grant incidence by income")
    ax.legend()
    ax.grid(alpha=0.3)
    out = FIG_DIR / "05_stage3_incidence_vs_omegaM.png"
    fig.tight_layout()
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def main() -> None:
    report_equilibrium()
    report_incidence()
    fig = sensitivity_omega_M()
    print(f"\n[fig] {fig}")


if __name__ == "__main__":
    main()
