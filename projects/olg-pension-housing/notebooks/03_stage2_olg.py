"""Stage 2 OLG driver — structural κ and Claim 2.x tests.

Builds the BTO/resale extension and reports:

    1. Steady-state p_R and κ at the empirical calibration point.
    2. κ across BTO share `rho` (0.1 → 0.9).
    3. κ across structural BTO discount `g_admin`.
    4. The three Claim 2.x checks: capitalisation magnitude, price-
       to-income invariance, and incumbent windfall.

Run from project root:
    python3 projects/olg-pension-housing/notebooks/03_stage2_olg.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from stage2_olg import (  # noqa: E402
    Stage2Params,
    cohort_wealth,
    kappa,
    stationary_price,
    windfall_to_existing_owners,
)

FIG_DIR = Path(__file__).resolve().parent / "figures"
FIG_DIR.mkdir(exist_ok=True)


# ---- calibration -----------------------------------------------------------
# Stage-1 yield calibration gave d ≈ 0.0586 with p* = 0.977 (yield 6%).
# For Stage 2, set s and g_admin to match the empirical BTO–resale
# discount on a 4-ROOM flat: structural gap ≈ 10% of resale, plus
# grant ≈ 12% of resale (in 2022-24 data). In model units where
# p_R ≈ 1, that's g_admin ≈ 0.10, s ≈ 0.12.
#
# `rho` is the share of each cohort's housing acquired via BTO.
# Singapore-specific: BTO supply averaged ~20-25K units per year in
# the 2010s against ~25K resale transactions, so flow share ≈ 0.45.
# Stock share is lower (~0.30 used here).

D_CALIBRATED = 0.0586
RHO_CALIBRATED = 0.30
G_ADMIN_CALIBRATED = 0.10
S_CALIBRATED = 0.12


def calibrated_params() -> Stage2Params:
    return Stage2Params(
        d=D_CALIBRATED,
        rho=RHO_CALIBRATED,
        g_admin=G_ADMIN_CALIBRATED,
        s=S_CALIBRATED,
    )


def _print_block(title: str) -> None:
    print(f"\n=== {title} ===")


def report_calibration_point() -> None:
    _print_block("Calibration point")
    p_no_bto = stationary_price(Stage2Params(d=D_CALIBRATED, rho=0.0, s=0.0, g_admin=0.0))
    print(f"  Stage 1 (no BTO segment)         p_R = {p_no_bto:.4f}")

    p_no_subsidy = stationary_price(
        Stage2Params(d=D_CALIBRATED, rho=RHO_CALIBRATED, s=0.0, g_admin=0.0)
    )
    print(f"  BTO segment, no s, no g_admin    p_R = {p_no_subsidy:.4f}")

    cal = calibrated_params()
    p_cal = stationary_price(cal)
    print(f"  Full calibration (s={S_CALIBRATED}, g_admin={G_ADMIN_CALIBRATED}, rho={RHO_CALIBRATED})  p_R = {p_cal:.4f}")
    print(f"    implied yield d/p_R            = {D_CALIBRATED / p_cal:.4f}")
    print(f"    BTO net price (p_R-g-s)        = {p_cal - G_ADMIN_CALIBRATED - S_CALIBRATED:.4f}")
    print(f"    BTO–resale gap / p_R           = {(G_ADMIN_CALIBRATED + S_CALIBRATED) / p_cal:.3f}")

    k = kappa(cal)
    print(f"\n  κ = dp_R/ds at calibration        = {k:.3f}")
    print(f"  Phang literature band             = [0.6, 1.0]")
    if 0.6 <= k <= 1.0:
        print("  → IMPLIED κ falls in Phang band.")
    elif k < 0.6:
        print(f"  → IMPLIED κ ≈ {k:.2f} BELOW Phang band.")
    else:
        print(f"  → IMPLIED κ ≈ {k:.2f} ABOVE Phang band.")


def kappa_vs_rho() -> Path:
    _print_block("κ across BTO segment share ρ")
    rhos = np.linspace(0.05, 0.95, 19)
    kappas = []
    for r in rhos:
        params = Stage2Params(
            d=D_CALIBRATED, rho=float(r),
            g_admin=G_ADMIN_CALIBRATED, s=S_CALIBRATED,
        )
        try:
            kappas.append(kappa(params))
        except Exception:
            kappas.append(np.nan)
    for r, k in zip(rhos, kappas):
        if np.isnan(k):
            print(f"  ρ = {r:.2f}: solver failed")
        else:
            print(f"  ρ = {r:.2f}  κ = {k:+.3f}")

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.axhspan(0.6, 1.0, color="orange", alpha=0.2, label="Phang band [0.6, 1.0]")
    ax.plot(rhos, kappas, marker="o", color="black", label="Model κ(ρ)")
    ax.axvline(RHO_CALIBRATED, color="grey", ls="--", lw=1, label=f"ρ = {RHO_CALIBRATED}")
    ax.set_xlabel("BTO share of cohort housing  ρ")
    ax.set_ylabel("κ = dp_R/ds")
    ax.set_title("Structural κ across BTO share")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    out = FIG_DIR / "03_kappa_vs_rho.png"
    fig.tight_layout()
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def kappa_vs_gadmin() -> Path:
    _print_block("κ across structural BTO discount g_admin")
    gs = np.linspace(0.0, 0.30, 16)
    kappas = []
    for g in gs:
        params = Stage2Params(
            d=D_CALIBRATED, rho=RHO_CALIBRATED,
            g_admin=float(g), s=S_CALIBRATED,
        )
        try:
            kappas.append(kappa(params))
        except Exception:
            kappas.append(np.nan)
    for g, k in zip(gs, kappas):
        print(f"  g_admin = {g:.2f}  κ = {k:+.3f}")
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.axhspan(0.6, 1.0, color="orange", alpha=0.2, label="Phang band")
    ax.plot(gs, kappas, marker="s", color="navy", label="κ(g_admin)")
    ax.axvline(G_ADMIN_CALIBRATED, color="grey", ls="--", lw=1, label=f"calib g_admin = {G_ADMIN_CALIBRATED}")
    ax.set_xlabel("Structural BTO discount  g_admin")
    ax.set_ylabel("κ = dp_R/ds")
    ax.set_title("Structural κ across BTO discount")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    out = FIG_DIR / "03_kappa_vs_gadmin.png"
    fig.tight_layout()
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def claim_checks() -> None:
    _print_block("Claims 2.1, 2.2, 2.3")
    cal = calibrated_params()
    p_cal = stationary_price(cal)
    k = kappa(cal)
    print(f"Claim 2.1 — κ at calibration: {k:.3f}  (Phang predicts ∈ [0.6, 1.0])")

    # Claim 2.2: price-to-lifetime-income invariance.
    # Lifetime income proxy: w_mid (the only labour income in the model).
    s_range = [0.0, 0.05, 0.10, 0.15, 0.20]
    print(f"\nClaim 2.2 — p_R and price-to-lifetime-income across s:")
    print(f"  {'s':>6s}  {'p_R':>8s}  {'p_R/w_mid':>10s}  {'BTO-net-price':>14s}")
    for s in s_range:
        params = Stage2Params(
            d=D_CALIBRATED, rho=RHO_CALIBRATED,
            g_admin=G_ADMIN_CALIBRATED, s=s,
        )
        p = stationary_price(params)
        bto_net = p - G_ADMIN_CALIBRATED - s
        print(f"  {s:>6.2f}  {p:>8.4f}  {p/params.w_mid:>10.4f}  {bto_net:>14.4f}")
    print("  Note: Claim 2.2 predicts p_R/w_mid invariant to s if κ = 1.")
    print("        κ < 1 ⇒ affordability does improve (BTO net price falls faster than p_R rises).")

    # Claim 2.3: windfall to existing owners on subsidy increase.
    s_step_low = Stage2Params(
        d=D_CALIBRATED, rho=RHO_CALIBRATED, g_admin=G_ADMIN_CALIBRATED, s=0.05
    )
    s_step_high = Stage2Params(
        d=D_CALIBRATED, rho=RHO_CALIBRATED, g_admin=G_ADMIN_CALIBRATED, s=0.15
    )
    windfall = windfall_to_existing_owners(s_step_low, s_step_high)
    print(f"\nClaim 2.3 — windfall to old cohort if s: 0.05 → 0.15:")
    print(f"  per-cohort transfer = {windfall:+.4f} model units")
    print(f"  as % of c_old baseline = {windfall / cohort_wealth(stationary_price(s_step_low), s_step_low).c_old * 100:.1f}%")


def main() -> None:
    report_calibration_point()
    fig1 = kappa_vs_rho()
    print(f"\n[fig] {fig1}")
    fig2 = kappa_vs_gadmin()
    print(f"[fig] {fig2}")
    claim_checks()


if __name__ == "__main__":
    main()
