"""Stage 4 v2 — PSP Affordable Homes clawback sweep.

Sweeps clawback rate λ ∈ [0, 1] at g_admin = 0.30 to map the
"discount with lien" frontier. Compares to:
  - status quo (g_admin = 0.10, no clawback)
  - pure primary-market cap (g_admin = 0.30, λ = 0; identical to PSP λ=0)
  - full-recovery PSP (λ = 1)

Run from project root:
    python3 projects/olg-pension-housing/notebooks/10_stage4v2_psp.py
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
    psp_affordable_homes,
    score,
    stage4_library,
    status_quo,
)

FIG_DIR = Path(__file__).resolve().parent / "figures"
FIG_DIR.mkdir(exist_ok=True)


SQ = Stage3V2Params(s=0.12, q_H=0.10)


def report_library() -> list:
    print("=== Updated Stage 4 library (with PSP entries) ===")
    print(
        f"  {'intervention':<40s}  {'p_R':>7s}  {'dW_VL':>7s}  "
        f"{'dW_M':>7s}  {'dW_lifeH':>9s}  {'fiscal':>7s}"
    )
    scores = []
    for iv in stage4_library():
        sc = score(iv, SQ)
        scores.append(sc)
        print(
            f"  {sc.name:<40s}  {sc.p_R:>7.4f}  {sc.dW_VL:>+7.4f}  "
            f"{sc.dW_M:>+7.4f}  {sc.dW_lifeH:>+9.4f}  {sc.fiscal_cost:>7.4f}"
        )
    return scores


def sweep_lambda(g_admin: float = 0.30) -> Path:
    print(f"\n=== PSP λ sweep at g_admin = {g_admin:.2f} ===")
    lambdas = np.linspace(0.0, 1.0, 21)
    rows = []
    for lam in lambdas:
        iv = psp_affordable_homes(g_admin=g_admin, clawback_lambda=float(lam))
        sc = score(iv, SQ)
        rows.append({
            "lambda": float(lam),
            "p_R": sc.p_R,
            "dW_M": sc.dW_M,
            "dW_VL": sc.dW_VL,
            "dW_lifeH": sc.dW_lifeH,
            "fiscal": sc.fiscal_cost,
        })

    print(f"  {'λ':>5s}  {'p_R':>7s}  {'dW_VL':>7s}  {'dW_M':>7s}  "
          f"{'dW_lifeH':>9s}  {'fiscal':>7s}")
    for r in rows[::4]:
        print(f"  {r['lambda']:>5.2f}  {r['p_R']:>7.4f}  "
              f"{r['dW_VL']:>+7.4f}  {r['dW_M']:>+7.4f}  "
              f"{r['dW_lifeH']:>+9.4f}  {r['fiscal']:>7.4f}")

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    ax = axes[0]
    ax.plot([r["lambda"] for r in rows], [r["dW_VL"] for r in rows],
            marker="o", label="lifetime VL", color="tab:blue")
    ax.plot([r["lambda"] for r in rows], [r["dW_M"] for r in rows],
            marker="s", label="lifetime M", color="tab:orange")
    ax.plot([r["lambda"] for r in rows], [r["dW_lifeH"] for r in rows],
            marker="^", label="lifetime H", color="tab:green")
    ax.axhline(0, color="grey", lw=0.5)
    ax.set_xlabel("Clawback rate  λ")
    ax.set_ylabel("Per-agent welfare delta vs status quo")
    ax.set_title(f"PSP λ-sweep — welfare by lifetime type (g_admin={g_admin})")
    ax.legend()
    ax.grid(alpha=0.3)

    ax = axes[1]
    ax.scatter([r["fiscal"] for r in rows],
               [r["dW_M"] for r in rows],
               c=[r["lambda"] for r in rows], cmap="viridis", s=60)
    # annotate λ=0 and λ=1
    ax.annotate(f"λ=0", (rows[0]["fiscal"], rows[0]["dW_M"]),
                xytext=(6, -8), textcoords="offset points", fontsize=9)
    ax.annotate(f"λ=1", (rows[-1]["fiscal"], rows[-1]["dW_M"]),
                xytext=(6, 4), textcoords="offset points", fontsize=9)
    # add SQ
    sc_sq = score(status_quo(), SQ)
    ax.scatter([sc_sq.fiscal_cost], [0.0], marker="x", s=100, color="red", label="status quo")
    ax.legend()
    ax.set_xlabel("Per-cohort fiscal cost")
    ax.set_ylabel("Δ welfare per lifetime-M agent")
    ax.set_title("PSP λ-sweep — fiscal cost vs M welfare")
    ax.grid(alpha=0.3)

    fig.tight_layout()
    out = FIG_DIR / "10_psp_lambda_sweep.png"
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def main() -> None:
    report_library()
    fig = sweep_lambda()
    print(f"\n[fig] {fig}")


if __name__ == "__main__":
    main()
