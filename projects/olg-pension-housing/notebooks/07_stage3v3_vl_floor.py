"""Stage 3 v3 driver — VL affordability floor.

Sweeps c_min_VL across slack -> binding to show the binding point
and the equilibrium consequences (h_VL falls, p_R rises slightly
as the VL housing demand is shifted to other types).

Run from project root:
    python3 projects/olg-pension-housing/notebooks/07_stage3v3_vl_floor.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.stage3_v3_olg import Stage3V3Params, solve_stage3_v3  # noqa: E402

FIG_DIR = Path(__file__).resolve().parent / "figures"
FIG_DIR.mkdir(exist_ok=True)


def main() -> None:
    floors = np.linspace(0.0, 1.05, 22)
    rows = []
    for c_min in floors:
        par = Stage3V3Params(s=0.12, q_H=0.0, c_min_VL=float(c_min))
        eq = solve_stage3_v3(par)
        c_mid = par.w_mid_VL - eq.p_R * eq.h_VL
        rows.append({
            "c_min_VL": float(c_min),
            "p_R": eq.p_R,
            "h_VL": eq.h_VL,
            "h_M": eq.h_M,
            "h_HR": eq.h_HR,
            "c_mid_VL": c_mid,
            "binding": eq.floor_binding,
        })

    print(f"  {'c_min':>6s}  {'p_R':>7s}  {'h_VL':>6s}  {'h_M':>6s}  "
          f"{'h_HR':>6s}  {'c_mid_VL':>9s}  {'binding':>8s}")
    for r in rows:
        print(f"  {r['c_min_VL']:>6.2f}  {r['p_R']:>7.4f}  "
              f"{r['h_VL']:>6.3f}  {r['h_M']:>6.3f}  {r['h_HR']:>6.3f}  "
              f"{r['c_mid_VL']:>9.4f}  {'yes' if r['binding'] else 'no':>8s}")

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

    ax = axes[0]
    ax.plot([r["c_min_VL"] for r in rows], [r["h_VL"] for r in rows],
            marker="o", color="tab:blue", label="h_VL")
    ax.plot([r["c_min_VL"] for r in rows], [r["h_M"] for r in rows],
            marker="s", color="tab:orange", label="h_M")
    ax.plot([r["c_min_VL"] for r in rows], [r["h_HR"] for r in rows],
            marker="^", color="tab:green", label="h_HR")
    ax.set_xlabel("VL consumption floor  c_min_VL")
    ax.set_ylabel("Housing holdings")
    ax.set_title("Stage 3 v3 — housing reallocation as VL floor binds")
    ax.legend()
    ax.grid(alpha=0.3)

    ax = axes[1]
    ax.plot([r["c_min_VL"] for r in rows], [r["p_R"] for r in rows],
            marker="o", color="tab:red")
    ax.set_xlabel("VL consumption floor  c_min_VL")
    ax.set_ylabel("Resale price  p_R")
    ax.set_title("Stage 3 v3 — p_R response to VL floor")
    ax.grid(alpha=0.3)

    fig.tight_layout()
    out = FIG_DIR / "07_stage3v3_vl_floor_sweep.png"
    fig.savefig(out, dpi=140)
    plt.close(fig)
    print(f"\n[fig] {out}")


if __name__ == "__main__":
    main()
