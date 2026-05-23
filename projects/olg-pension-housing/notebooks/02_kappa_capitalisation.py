"""Stage 2 driver — estimate κ from long-difference panel.

Reproduces every figure and number reported in
`writeup/02-grant-capitalisation.md`.

Run from project root:

    python3 projects/olg-pension-housing/notebooks/02_kappa_capitalisation.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from kappa import (  # noqa: E402
    DEFAULT_WINDOW,
    LONG_HISTORY_WINDOW,
    LongDifferenceWindow,
    annual_grant_by_flat_type,
    fit_kappa,
    leave_one_flat_out,
    long_difference_panel,
    mop_lagged_panel,
)


FIG_DIR = Path(__file__).resolve().parent / "figures"
FIG_DIR.mkdir(exist_ok=True)


def _summary(result, window: LongDifferenceWindow) -> str:
    ci_lo = result.kappa - 1.96 * result.kappa_se
    ci_hi = result.kappa + 1.96 * result.kappa_se
    return (
        f"Window: {window.label}\n"
        f"  N obs (town × flat_type pairs) = {result.n_obs}\n"
        f"  N town groups                  = {result.n_groups_town}\n"
        f"  κ (long-diff, town FE)         = {result.kappa:.3f}\n"
        f"  HC0 SE                         = {result.kappa_se:.3f}\n"
        f"  95% CI                         = [{ci_lo:.3f}, {ci_hi:.3f}]\n"
        f"  R²                             = {result.r2:.3f}\n"
    )


def _plot_grant_trajectory(grant: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7, 4))
    for flat, sub in grant.groupby("flat_type"):
        sub = sub.sort_values("year")
        ax.plot(sub["year"], sub["grant_mean"] / 1000.0, marker="o", label=flat)
    ax.set_xlabel("Year")
    ax.set_ylabel("Mean explicit AHG/SHG grant per launch (SGD '000)")
    ax.set_title("Explicit BTO grant trajectory by flat type")
    ax.legend(title="Flat type", fontsize=8)
    ax.grid(alpha=0.3)
    out = FIG_DIR / "02_grant_trajectory.png"
    fig.tight_layout()
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def _plot_long_difference(panel: pd.DataFrame, result, window: LongDifferenceWindow) -> Path:
    fig, ax = plt.subplots(figsize=(7, 5))
    for flat, sub in panel.groupby("flat_type"):
        ax.scatter(
            sub["delta_grant"] / 1000.0,
            sub["delta_resale"] / 1000.0,
            label=flat,
            alpha=0.7,
        )
    x = np.linspace(panel["delta_grant"].min(), panel["delta_grant"].max(), 50)
    ax.plot(
        x / 1000.0,
        result.kappa * x / 1000.0,
        "k--",
        alpha=0.6,
        label=f"slope κ = {result.kappa:.2f}",
    )
    ax.set_xlabel(f"Δ explicit grant (SGD '000)  [{window.label}]")
    ax.set_ylabel("Δ median resale price (SGD '000)")
    ax.set_title("Long-difference: resale response to grant changes by flat type")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    out = FIG_DIR / "02_long_difference.png"
    fig.tight_layout()
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return out


def main() -> None:
    grant = annual_grant_by_flat_type(fill_missing_as_zero=False)
    fig_grant = _plot_grant_trajectory(grant)
    print(f"[fig] {fig_grant}")

    # === Headline: long-history window (2008-2010 → 2022-2024) ===
    print("=== Headline: long-history window ===")
    panel = long_difference_panel(window=LONG_HISTORY_WINDOW, full_history=True)
    print("\nLong-difference panel head:")
    print(panel.head().to_string(index=False))
    print(f"... N = {len(panel)} (town, flat_type) pairs\n")
    result = fit_kappa(panel)
    print(_summary(result, LONG_HISTORY_WINDOW))
    fig_panel = _plot_long_difference(panel, result, LONG_HISTORY_WINDOW)
    print(f"[fig] {fig_panel}")

    # === Short-window for comparison (original pre-history estimate) ===
    print("\n=== Comparison: short window (2017-2018 → 2023-2024) ===")
    panel_short = long_difference_panel(window=DEFAULT_WINDOW, full_history=False)
    result_short = fit_kappa(panel_short)
    print(_summary(result_short, DEFAULT_WINDOW))

    # === Robustness 1: leave-one-flat-type-out (headline panel) ===
    print("\n=== Robustness: leave-one-flat-type-out (long-history) ===")
    for dropped, r in leave_one_flat_out(panel).items():
        ci_lo = r.kappa - 1.96 * r.kappa_se
        ci_hi = r.kappa + 1.96 * r.kappa_se
        print(
            f"  drop {dropped:<10s} κ = {r.kappa:+.3f}  "
            f"SE = {r.kappa_se:.3f}  95% CI = [{ci_lo:+.3f}, {ci_hi:+.3f}]  "
            f"N = {r.n_obs}  R² = {r.r2:.3f}"
        )

    # === Robustness 2: MOP-lagged first-difference spec ===
    print("\n=== Robustness: MOP-lagged first differences ===")
    for lag in (3, 4, 5, 6):
        try:
            lag_panel = mop_lagged_panel(lag_years=lag, full_history=True)
            if lag_panel.empty:
                print(f"  lag = {lag}: empty panel")
                continue
            r = fit_kappa(lag_panel)
            ci_lo = r.kappa - 1.96 * r.kappa_se
            ci_hi = r.kappa + 1.96 * r.kappa_se
            print(
                f"  lag = {lag}y  κ = {r.kappa:+.3f}  SE = {r.kappa_se:.3f}  "
                f"95% CI = [{ci_lo:+.3f}, {ci_hi:+.3f}]  N = {r.n_obs}"
            )
        except Exception as exc:
            print(f"  lag = {lag}: failed — {exc}")


if __name__ == "__main__":
    main()
