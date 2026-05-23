"""EIP wedge — sensitivity and Stage 4 re-run.

Reports:
    1. Equilibrium delta when the EIP wedge is turned on at the
       calibrated band (phi_VL=0.15, phi_M=0.10, phi_H=0.07, tau=0.06).
    2. Per-lifetime-type welfare loss decomposed.
    3. Stage 4 panel re-scored with EIP on as the realism baseline,
       compared side-by-side with the wedge-off panel.
    4. tau sweep at fixed phi calibration.

Run from project root:
    python3 projects/olg-pension-housing/notebooks/11_eip_wedge.py
"""

from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.stage3_v2_olg import Stage3V2Params, solve_stage3_v2  # noqa: E402
from src.stage4_interventions import (  # noqa: E402
    _welfare_at,
    score,
    stage4_library,
)

FIG_DIR = Path(__file__).resolve().parent / "figures"
FIG_DIR.mkdir(exist_ok=True)


SQ_OFF = Stage3V2Params(s=0.12, q_H=0.10)
SQ_ON = replace(
    SQ_OFF,
    phi_EIP_VL=0.15, phi_EIP_M=0.10, phi_EIP_H=0.07, tau_EIP=0.06,
)


def report_wedge_delta() -> None:
    print("=== EIP wedge: calibrated band (Sing Tien Foo et al.) ===")
    print(f"  phi_VL=0.15  phi_M=0.10  phi_H=0.07  tau=0.06")
    eq_off = solve_stage3_v2(SQ_OFF)
    eq_on = solve_stage3_v2(SQ_ON)
    print(f"\n  {'state':<6s}  {'p_R':>7s}  {'h_VL':>6s}  {'h_M':>6s}  "
          f"{'h_HR':>6s}")
    print(f"  {'off':<6s}  {eq_off.p_R:>7.4f}  {eq_off.h_VL:>6.3f}  "
          f"{eq_off.h_M:>6.3f}  {eq_off.h_HR:>6.3f}")
    print(f"  {'on':<6s}  {eq_on.p_R:>7.4f}  {eq_on.h_VL:>6.3f}  "
          f"{eq_on.h_M:>6.3f}  {eq_on.h_HR:>6.3f}")

    w_off = _welfare_at(eq_off, SQ_OFF)
    w_on = _welfare_at(eq_on, SQ_ON)
    print(f"\n  Welfare loss to switching EIP from OFF to ON:")
    print(f"  {'type':<6s}  {'loss':>8s}  {'loss/h':>8s}")
    for t, h in (("VL", eq_off.h_VL), ("M", eq_off.h_M),
                 ("HL", eq_off.h_HL), ("HR", eq_off.h_HR)):
        loss = w_off[t] - w_on[t]
        print(f"  {t:<6s}  {loss:>+8.5f}  {loss / h:>8.5f}")


def stage4_panel_with_eip() -> None:
    print("\n=== Stage 4 panel — EIP wedge ON (realism baseline) ===")
    print(
        f"  {'intervention':<40s}  {'p_R':>7s}  {'dW_VL':>7s}  "
        f"{'dW_M':>7s}  {'dW_lifeH':>9s}  {'fiscal':>7s}"
    )
    for iv in stage4_library():
        sc = score(iv, SQ_ON)
        print(
            f"  {sc.name:<40s}  {sc.p_R:>7.4f}  {sc.dW_VL:>+7.4f}  "
            f"{sc.dW_M:>+7.4f}  {sc.dW_lifeH:>+9.4f}  {sc.fiscal_cost:>7.4f}"
        )


def tau_sweep() -> Path:
    print("\n=== EIP wedge size sweep (phi held at calibrated levels) ===")
    taus = np.linspace(0.0, 0.15, 16)
    rows = []
    for tau in taus:
        par = replace(SQ_OFF, phi_EIP_VL=0.15, phi_EIP_M=0.10, phi_EIP_H=0.07,
                      tau_EIP=float(tau))
        eq = solve_stage3_v2(par)
        w = _welfare_at(eq, par)
        rows.append({
            "tau": float(tau),
            "p_R": eq.p_R,
            "W_VL": w["VL"],
            "W_M": w["M"],
            "W_HR": w["HR"],
        })

    print(f"  {'tau':>5s}  {'p_R':>7s}  {'W_VL':>7s}  {'W_M':>7s}  {'W_HR':>7s}")
    for r in rows[::3]:
        print(f"  {r['tau']:>5.2f}  {r['p_R']:>7.4f}  "
              f"{r['W_VL']:>7.4f}  {r['W_M']:>7.4f}  {r['W_HR']:>7.4f}")

    # Plot welfare vs tau (relative to tau=0)
    w0 = rows[0]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    ax = axes[0]
    ax.plot([r["tau"] for r in rows],
            [r["W_VL"] - w0["W_VL"] for r in rows],
            marker="o", label="VL", color="tab:blue")
    ax.plot([r["tau"] for r in rows],
            [r["W_M"] - w0["W_M"] for r in rows],
            marker="s", label="M", color="tab:orange")
    ax.plot([r["tau"] for r in rows],
            [r["W_HR"] - w0["W_HR"] for r in rows],
            marker="^", label="HR", color="tab:green")
    ax.axhline(0, color="grey", lw=0.5)
    ax.set_xlabel("EIP wedge size τ_EIP")
    ax.set_ylabel("Welfare loss vs τ=0")
    ax.set_title("EIP wedge — welfare loss by lifetime type")
    ax.legend()
    ax.grid(alpha=0.3)

    ax = axes[1]
    ax.plot([r["tau"] for r in rows], [r["p_R"] for r in rows],
            marker="o", color="tab:red")
    ax.set_xlabel("EIP wedge size τ_EIP")
    ax.set_ylabel("Resale price p_R")
    ax.set_title("EIP wedge — p_R response (substitution-dominant)")
    ax.grid(alpha=0.3)

    fig.tight_layout()
    out = FIG_DIR / "11_eip_tau_sweep.png"
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def main() -> None:
    report_wedge_delta()
    stage4_panel_with_eip()
    fig = tau_sweep()
    print(f"\n[fig] {fig}")


if __name__ == "__main__":
    main()
