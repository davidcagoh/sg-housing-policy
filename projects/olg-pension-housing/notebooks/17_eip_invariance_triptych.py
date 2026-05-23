"""EIP-invariance triptych — picture-is-the-argument figure.

Three bar charts at phi-scale {0.5, 1.0, 1.5}. The argument is that
the *shape* of the per-household welfare loss across lifetime-income
types is preserved across plausible phi miscalibration — only the
height changes. No annotation should be needed; the eye should see
that the three panels are the same picture at different heights.

Bars are per-household welfare loss relative to a no-EIP baseline
(phi = 0). Each lifetime type has its own bar; the ratios VL : M : H
should be visibly similar across panels.

Output: notebooks/figures/17_eip_invariance_triptych.png

Run from project root:

    python3 projects/olg-pension-housing/notebooks/17_eip_invariance_triptych.py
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
)
from src.stage3_v2_olg import Stage3V2Params, solve_stage3_v2  # noqa: E402
from src.stage4_interventions import _welfare_at  # noqa: E402


PALETTE = {
    "axis": "#222222",
    "muted": "#777777",
    "VL": "#d97757",
    "M": "#c9a86a",
    "H": "#6b8f71",
}


def _params(phi_scale: float) -> Stage3V2Params:
    phi_VL, phi_M, phi_H = calibrated_phi_triple()
    return Stage3V2Params(
        s=0.12, q_H=0.10,
        phi_EIP_VL=phi_VL * phi_scale,
        phi_EIP_M=phi_M * phi_scale,
        phi_EIP_H=phi_H * phi_scale,
        tau_EIP=TAU_EIP_CALIBRATED,
        eip_transfer_share=0.0,
    )


def _welfare_loss_vs_no_eip(par: Stage3V2Params) -> dict:
    """Per-unit-housing welfare loss vs no-EIP baseline, by lifetime type.

    Per-unit makes the regressivity visible: VL holds less housing but
    is exposed to a bigger phi, so per-h hit is largest.
    """
    par_off = replace(par, phi_EIP_VL=0.0, phi_EIP_M=0.0, phi_EIP_H=0.0, tau_EIP=0.0)
    eq_on = solve_stage3_v2(par)
    eq_off = solve_stage3_v2(par_off)
    w_on = _welfare_at(eq_on, par)
    w_off = _welfare_at(eq_off, par_off)
    return {
        "VL": (w_off["VL"] - w_on["VL"]) / eq_on.h_VL,
        "M":  (w_off["M"]  - w_on["M"])  / eq_on.h_M,
        "H":  (w_off["HR"] - w_on["HR"]) / eq_on.h_HR,
    }


def main() -> Path:
    scales = (0.5, 1.0, 1.5)
    panels = [(s, _welfare_loss_vs_no_eip(_params(s))) for s in scales]

    # find a shared y-limit so the *heights* differ honestly
    ymax = max(max(p[1].values()) for p in panels) * 1.18

    fig, axes = plt.subplots(1, 3, figsize=(11.5, 4.6), facecolor="white", sharey=True)

    titles = (
        "phi scaled to 50%",
        "phi at calibrated value",
        "phi scaled to 150%",
    )

    for ax, (scale, losses), title in zip(axes, panels, titles):
        types = ("VL", "M", "H")
        values = [losses[t] for t in types]
        colors = [PALETTE[t] for t in types]
        labels = ("Very-low", "Middle", "High")
        bars = ax.bar(labels, values, color=colors, edgecolor="white", linewidth=1)
        ax.set_ylim(0, ymax)
        ax.set_title(title, fontsize=11, color=PALETTE["axis"], pad=8)
        ax.set_xlabel("Lifetime income", fontsize=10, color=PALETTE["axis"])
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(PALETTE["muted"])
        ax.tick_params(colors=PALETTE["axis"])
        ax.set_yticks([])  # the heights are the whole point — exact values would distract

    axes[0].set_ylabel("Welfare lost to EIP wedge\n(per unit of housing held)",
                       fontsize=10, color=PALETTE["axis"])

    fig.suptitle(
        "The shape doesn't change — only the height",
        fontsize=14, weight="bold", color=PALETTE["axis"], y=1.02,
    )
    fig.text(
        0.5, -0.04,
        "If we'd calibrated the EIP wedge half or one-and-a-half times larger, the picture is the same. "
        "Very-low-income lifetime takes the biggest per-unit hit by a wide margin; middle and high cluster together below.",
        ha="center", fontsize=9.5, color=PALETTE["muted"],
    )

    out_dir = PROJECT_ROOT / "notebooks" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "17_eip_invariance_triptych.png"
    fig.savefig(out_path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"saved: {out_path}")
    for scale, losses in panels:
        ratios = {k: losses[k] / losses["H"] if losses["H"] != 0 else float("nan")
                  for k in losses}
        print(f"  scale={scale:.1f}  VL={losses['VL']:+.5f} "
              f"M={losses['M']:+.5f} H={losses['H']:+.5f}  "
              f"VL:M:H ratio = {ratios['VL']:.2f}:{ratios['M']:.2f}:1.00")
    return out_path


if __name__ == "__main__":
    main()
