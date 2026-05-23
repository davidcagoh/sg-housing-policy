"""EIP relaxations — calibrated phi, transfer-share sweep, phi sensitivity.

Reports:
  1. Phi calibration from literature moments (replaces opinion).
  2. Transfer-share sweep at calibrated phi: how welfare incidence
     changes as the buyer-side captures more of the wedge.
  3. Phi sensitivity band (phi * 0.5, 1.0, 1.5) — robustness check,
     not relaxation. Documents that qualitative conclusions hold
     across plausible phi miscalibration.

Run from project root:
    python3 projects/olg-pension-housing/notebooks/12_eip_relaxations.py
"""

from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.eip_calibration import (  # noqa: E402
    TAU_EIP_CALIBRATED,
    calibrated_phi_triple,
    report as calibration_report,
)
from src.stage3_v2_olg import Stage3V2Params, solve_stage3_v2  # noqa: E402
from src.stage4_interventions import _welfare_at  # noqa: E402

FIG_DIR = Path(__file__).resolve().parent / "figures"
FIG_DIR.mkdir(exist_ok=True)


def make_params(phi_scale: float = 1.0, xi: float = 0.0) -> Stage3V2Params:
    phi_VL, phi_M, phi_H = calibrated_phi_triple()
    return Stage3V2Params(
        s=0.12, q_H=0.10,
        phi_EIP_VL=phi_VL * phi_scale,
        phi_EIP_M=phi_M * phi_scale,
        phi_EIP_H=phi_H * phi_scale,
        tau_EIP=TAU_EIP_CALIBRATED,
        eip_transfer_share=xi,
    )


def report_calibration() -> None:
    print(calibration_report())


def transfer_share_sweep() -> Path:
    print("\n=== Transfer-share sweep at calibrated phi, xi ∈ [0, 1] ===")
    xis = np.linspace(0.0, 1.0, 11)
    rows = []
    par0 = make_params(xi=0.0)
    eq0 = solve_stage3_v2(par0)
    w0 = _welfare_at(eq0, par0)
    for xi in xis:
        par = make_params(xi=float(xi))
        eq = solve_stage3_v2(par)
        w = _welfare_at(eq, par)
        rows.append({
            "xi": float(xi),
            "p_R": eq.p_R,
            "dW_VL": w["VL"] - w0["VL"],
            "dW_M": w["M"] - w0["M"],
            "dW_HR": w["HR"] - w0["HR"],
        })

    print(f"  {'xi':>4s}  {'p_R':>7s}  {'dW_VL':>8s}  {'dW_M':>8s}  {'dW_HR':>8s}")
    for r in rows[::2]:
        print(f"  {r['xi']:>4.1f}  {r['p_R']:>7.4f}  "
              f"{r['dW_VL']:>+8.5f}  {r['dW_M']:>+8.5f}  {r['dW_HR']:>+8.5f}")

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot([r["xi"] for r in rows], [r["dW_VL"] for r in rows],
            marker="o", label="lifetime VL", color="tab:blue")
    ax.plot([r["xi"] for r in rows], [r["dW_M"] for r in rows],
            marker="s", label="lifetime M", color="tab:orange")
    ax.plot([r["xi"] for r in rows], [r["dW_HR"] for r in rows],
            marker="^", label="lifetime HR", color="tab:green")
    ax.axhline(0, color="grey", lw=0.5)
    ax.set_xlabel("Buyer-side transfer share  ξ")
    ax.set_ylabel("Welfare delta vs ξ=0 (pure deadweight)")
    ax.set_title("EIP wedge — buyer-side capture redistributes")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    out = FIG_DIR / "12_eip_xi_sweep.png"
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def phi_sensitivity_band() -> None:
    print("\n=== Phi sensitivity band (robustness, not relaxation) ===")
    print(f"  {'scale':>5s}  {'phi_VL':>7s}  {'phi_M':>7s}  {'phi_H':>7s}  "
          f"{'p_R':>7s}  {'W_VL':>7s}  {'W_M':>7s}  {'W_HR':>7s}")
    for scale in (0.5, 1.0, 1.5):
        par = make_params(phi_scale=scale, xi=0.0)
        eq = solve_stage3_v2(par)
        w = _welfare_at(eq, par)
        print(f"  {scale:>5.1f}  {par.phi_EIP_VL:>7.4f}  "
              f"{par.phi_EIP_M:>7.4f}  {par.phi_EIP_H:>7.4f}  "
              f"{eq.p_R:>7.4f}  {w['VL']:>7.4f}  {w['M']:>7.4f}  {w['HR']:>7.4f}")
    print()
    print("  Qualitative conclusions to check across the band:")
    print("    (i) phi is regressive: phi_VL > phi_M > phi_H — by construction.")
    print("    (ii) p_R rises slightly with phi-scale (substitution channel).")
    print("    (iii) every type loses welfare as scale rises (no winners).")


def main() -> None:
    report_calibration()
    fig = transfer_share_sweep()
    phi_sensitivity_band()
    print(f"\n[fig] {fig}")


if __name__ == "__main__":
    main()
