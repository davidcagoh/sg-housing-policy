"""Driver script for the baseline OLG model.

Runs as a plain Python script. If you want a .ipynb, convert with:
    jupytext --to ipynb 01_baseline_olg.py

Produces three figures in ./figures/:
    01_price_path_scenarios.png      : baseline vs anticipated-drop path
    02_cohort_incidence.png          : who gains, who loses, by cohort
    03_sensitivity_beta_sigma.png    : how the trap depth depends on preferences

What this notebook shows
------------------------
The single empirical claim from this stage is:

    In an OLG economy where housing is the sole store of value, any
    anticipated reduction in the housing price path is a one-for-one
    wealth transfer from currently-retired cohorts to currently-young
    cohorts. The size of the transfer scales with the housing stock
    held at the moment of revaluation.

This is the cleanest possible statement of the "you cannot lower housing
prices without destroying pensions" problem. Stages 2+ will show how
CPF/HDB mechanics amplify rather than dampen this base case.
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from baseline_olg import (  # noqa: E402
    OLGParams,
    anticipated_price_drop_transfer,
    calibrate_d_to_yield,
    stationary_equilibrium_price,
)

# Stage-1 empirical anchor: HDB 2021-2025 median gross rental yield.
# See data/processed/rental_yield_annual_median.csv.
EMPIRICAL_YIELD = 0.06
CALIBRATED_PARAMS = calibrate_d_to_yield(EMPIRICAL_YIELD)

FIG_DIR = Path(__file__).parent / "figures"
FIG_DIR.mkdir(exist_ok=True)


def figure_price_path_scenarios() -> None:
    """Baseline price path vs an announced 20% reduction over 10 periods."""
    params = CALIBRATED_PARAMS
    p_star = stationary_equilibrium_price(params)
    horizon = 30
    t = np.arange(horizon)

    baseline = np.full(horizon, p_star)
    intervention = baseline.copy()
    announcement = 5
    completion = 15
    intervention[announcement:completion] = np.linspace(
        p_star, 0.8 * p_star, completion - announcement
    )
    intervention[completion:] = 0.8 * p_star

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(t, baseline, label="baseline (status quo)", linewidth=2)
    ax.plot(t, intervention, label="announced 20% reduction", linewidth=2)
    ax.axvline(announcement, color="grey", linestyle=":", alpha=0.6)
    ax.axvline(completion, color="grey", linestyle=":", alpha=0.6)
    ax.set_xlabel("period")
    ax.set_ylabel("housing price")
    ax.set_title("Two price paths the government could announce")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "01_price_path_scenarios.png", dpi=150)
    plt.close(fig)


def figure_cohort_incidence() -> None:
    """Show who gains and who loses from the announced reduction."""
    params = CALIBRATED_PARAMS
    p_star = stationary_equilibrium_price(params)
    p_new = 0.8 * p_star
    h_held = params.housing_supply

    cohorts = [
        "already retired\n(sold pre-announce)",
        "retiring during transition",
        "currently working\n(will retire post-drop)",
        "currently young\n(buys at new price)",
        "unborn",
    ]
    transfers = [
        0.0,
        anticipated_price_drop_transfer(p_star, p_new, h_held),
        anticipated_price_drop_transfer(p_star, p_new, h_held),
        -anticipated_price_drop_transfer(p_star, p_new, h_held),
        -anticipated_price_drop_transfer(p_star, p_new, h_held),
    ]
    colors = ["#888"] + ["#c0392b"] * 2 + ["#27ae60"] * 2

    fig, ax = plt.subplots(figsize=(9, 4.5))
    bars = ax.bar(cohorts, transfers, color=colors)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_ylabel("wealth change (consumption units)")
    ax.set_title("Cohort incidence of an anticipated 20% price reduction")
    for bar, val in zip(bars, transfers):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + (0.01 if val >= 0 else -0.025),
            f"{val:+.2f}",
            ha="center",
            fontsize=9,
        )
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "02_cohort_incidence.png", dpi=150)
    plt.close(fig)


def figure_sensitivity_beta_sigma() -> None:
    """Stationary price as preferences vary. Shows the trap depth is robust."""
    betas = np.linspace(0.90, 0.99, 10)
    sigmas = [1.0, 1.5, 2.0, 3.0]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    for sigma in sigmas:
        prices = []
        for beta in betas:
            p = stationary_equilibrium_price(OLGParams(beta=beta, sigma=sigma))
            prices.append(p)
        ax.plot(betas, prices, marker="o", label=f"sigma = {sigma}")
    ax.set_xlabel("discount factor beta")
    ax.set_ylabel("stationary housing price p*")
    ax.set_title("Equilibrium price across preference parameters")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "03_sensitivity_beta_sigma.png", dpi=150)
    plt.close(fig)


def main() -> None:
    print("Running baseline OLG analysis...")
    figure_price_path_scenarios()
    figure_cohort_incidence()
    figure_sensitivity_beta_sigma()
    print(f"Figures written to {FIG_DIR}")

    params = CALIBRATED_PARAMS
    p_star = stationary_equilibrium_price(params)
    transfer = anticipated_price_drop_transfer(
        p_star, 0.8 * p_star, params.housing_supply
    )
    print(f"\nKey numbers:")
    print(f"  p* (stationary)                 = {p_star:.4f}")
    print(f"  retiring-cohort loss from -20%  = {transfer:+.4f}")
    print(f"  young-cohort gain from -20%     = {-transfer:+.4f}")
    print(f"  net wealth change (society)     = {0.0:+.4f}  (pure transfer)")


if __name__ == "__main__":
    main()
