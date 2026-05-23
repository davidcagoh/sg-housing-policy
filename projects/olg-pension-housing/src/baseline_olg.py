"""Baseline 3-period OLG model with housing as the sole store of value.

Stage 1 of the project plan. No government, no CPF, no heterogeneity.

The agent works in youth and middle age, buys housing at middle age, sells at
old age, and dies. Housing pays an imputed dividend `d` (interpretable as
the consumption value of shelter / rental imputation) so the Euler condition
pins down a unique stationary price.

Equilibrium condition
---------------------
At an interior optimum, the cohort's middle-age FOC is

    p * u'(c_mid) = beta * (p + d) * u'(c_old)

With CRRA u'(c) = c^{-sigma}, c_mid = w_mid - p*h, c_old = (p + d)*h + w_old,
solving for h(p) is closed-form (see `optimal_housing_demand`). The stationary
equilibrium price is the root of `cohort_size * h(p) - housing_supply = 0`,
found by Brent's method.

This replaces the stage-1 demo loop (grid search + sign-step tâtonnement),
which was accurate enough to show the transfer result but did not converge
to the true root.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import brentq


@dataclass(frozen=True)
class OLGParams:
    """Parameters of the baseline OLG economy.

    `d` is the per-period housing dividend (imputed rent). Stage 1 calibrates
    it so that `d / p* ≈ 0.06`, matching the HDB resale gross rental yield
    observed in `data/processed/rental_yield_annual_median.csv`.
    """

    beta: float = 0.96
    sigma: float = 1.5
    w_young: float = 1.0
    w_mid: float = 2.0
    w_old: float = 0.0
    housing_supply: float = 1.0
    cohort_size: float = 1.0
    d: float = 0.05

    def __post_init__(self) -> None:
        if not 0 < self.beta <= 1:
            raise ValueError("beta must be in (0, 1]")
        if self.sigma <= 0:
            raise ValueError("sigma must be positive")
        if self.d < 0:
            raise ValueError("d (housing dividend) must be non-negative")
        if self.housing_supply <= 0 or self.cohort_size <= 0:
            raise ValueError("housing_supply and cohort_size must be positive")


def crra_utility(c: np.ndarray, sigma: float) -> np.ndarray:
    """CRRA utility. Logarithmic at sigma=1."""
    c = np.asarray(c, dtype=float)
    if np.any(c <= 0):
        return np.full_like(c, -np.inf, dtype=float)
    if np.isclose(sigma, 1.0):
        return np.log(c)
    return (c ** (1.0 - sigma) - 1.0) / (1.0 - sigma)


def lifetime_utility(
    c_young: float, c_mid: float, c_old: float, params: OLGParams
) -> float:
    """Discounted CRRA lifetime utility for one cohort."""
    u = crra_utility(np.array([c_young, c_mid, c_old]), params.sigma)
    discount = np.array([1.0, params.beta, params.beta ** 2])
    return float(np.dot(discount, u))


# --- equilibrium ------------------------------------------------------------


def optimal_housing_demand(p: float, params: OLGParams) -> float:
    """Middle-aged cohort's optimal housing holding at price `p`.

    Closed form from the CRRA Euler condition. With
        c_mid = w_mid - p*h,  c_old = (p + d)*h + w_old,
    the FOC `p*c_mid^{-sigma} = beta*(p+d)*c_old^{-sigma}` rearranges to
        c_old / c_mid = ( beta*(p+d) / p )^{1/sigma} =: r.
    Substituting both budgets and solving for h:
        h = (r * w_mid - w_old) / (r * p + (p + d)).

    h(p) is monotone decreasing in p over (0, w_mid), so the equilibrium
    p* solving `cohort_size * h(p) = housing_supply` is unique.
    """
    if p <= 0:
        raise ValueError("price must be positive")
    if p >= params.w_mid:
        return 0.0
    r = (params.beta * (p + params.d) / p) ** (1.0 / params.sigma)
    return (r * params.w_mid - params.w_old) / (r * p + (p + params.d))


def excess_demand(p: float, params: OLGParams) -> float:
    """Aggregate housing excess demand at price `p`.

    Positive => young/middle cohorts want more housing than exists at this
    price; price should rise. Negative => opposite. Zero at p*.
    """
    return params.cohort_size * optimal_housing_demand(p, params) - params.housing_supply


def stationary_equilibrium_price(
    params: OLGParams,
    *,
    bracket: tuple[float, float] | None = None,
    xtol: float = 1e-10,
) -> float:
    """Solve for the stationary housing price via Brent's method.

    `bracket` is the (low, high) price interval; default tries to bracket
    automatically. The default search range is conservative — if the user
    passes parameters far from the calibration neighbourhood, supply an
    explicit bracket.
    """
    if bracket is None:
        bracket = _auto_bracket(params)

    low, high = bracket
    f_low = excess_demand(low, params)
    f_high = excess_demand(high, params)
    if f_low * f_high > 0:
        raise RuntimeError(
            f"excess_demand does not change sign on [{low}, {high}]: "
            f"f({low})={f_low:.4g}, f({high})={f_high:.4g}. "
            "Supply an explicit `bracket` argument."
        )
    return float(brentq(excess_demand, low, high, args=(params,), xtol=xtol))


def _auto_bracket(params: OLGParams) -> tuple[float, float]:
    """Find a price interval where excess demand changes sign.

    At p → 0+, h(p) → +∞ (excess demand positive). At p → w_mid-, c_mid → 0
    and h → 0 (excess demand → -housing_supply). So a bracket always exists
    in (0, w_mid).
    """
    low = 1e-4
    high = params.w_mid * 0.999
    # expand inward only if needed; for default calibration both endpoints
    # straddle the root by a wide margin.
    return low, high


def calibrate_d_to_yield(
    target_yield: float, base_params: OLGParams | None = None
) -> OLGParams:
    """Return a params object with `d` chosen so that `d / p* = target_yield`.

    `target_yield` is the gross rental yield the model should match. The
    stage-1 empirical anchor is ~0.06 (HDB 2021-2025 median, see
    `data/processed/rental_yield_annual_median.csv`).
    """
    if not 0 < target_yield < 1:
        raise ValueError("target_yield must be in (0, 1)")
    base = base_params if base_params is not None else OLGParams()

    def residual(d: float) -> float:
        candidate = OLGParams(
            beta=base.beta,
            sigma=base.sigma,
            w_young=base.w_young,
            w_mid=base.w_mid,
            w_old=base.w_old,
            housing_supply=base.housing_supply,
            cohort_size=base.cohort_size,
            d=d,
        )
        return d / stationary_equilibrium_price(candidate) - target_yield

    d_star = float(brentq(residual, 1e-5, 0.5, xtol=1e-10))
    return OLGParams(
        beta=base.beta,
        sigma=base.sigma,
        w_young=base.w_young,
        w_mid=base.w_mid,
        w_old=base.w_old,
        housing_supply=base.housing_supply,
        cohort_size=base.cohort_size,
        d=d_star,
    )


# --- transfer accounting ---------------------------------------------------


def anticipated_price_drop_transfer(
    p_old: float, p_new: float, h_held: float
) -> float:
    """Wealth transfer to a retiring cohort from an anticipated price change.

    Positive = transfer to the retiree (price rose).
    Negative = transfer from the retiree (price fell).

    The offsetting gain accrues to the next-cohort buyer; net societal
    change is zero. The driver script reports both sides.
    """
    return (p_new - p_old) * h_held


if __name__ == "__main__":
    params = OLGParams()
    p_star = stationary_equilibrium_price(params)
    print(f"Stationary housing price p* = {p_star:.6f}")
    print(f"Rental yield d/p*           = {params.d / p_star:.4f}")
    transfer = anticipated_price_drop_transfer(
        p_old=p_star, p_new=p_star * 0.8, h_held=params.housing_supply
    )
    print(f"Wealth transfer from a 20% price drop, retiring cohort: {transfer:+.6f}")
