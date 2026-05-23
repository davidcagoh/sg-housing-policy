"""Stage 2 OLG — baseline housing market split into BTO and resale.

Extends the Stage 1 baseline (`baseline_olg.py`) by introducing a
government-allocated BTO segment alongside the market-clearing resale
segment. The structural object of interest is

    κ ≡ d p_R / d s

where `p_R` is the stationary resale price and `s` is the per-unit
explicit BTO subsidy. The reduced-form empirical estimation of κ
turned out to be unidentified in available data (see
`writeup/02-grant-capitalisation.md`), so we instead read κ off the
structural model and check whether it falls in the
Phang-literature band [0.6, 1.0] as a consistency test.

Model summary
-------------
Three-period agents (young, middle, old). The Stage 1 housing
decision sits at middle age; we leave young consumption exogenous,
matching the baseline file.

At middle age, an agent is allocated `rho` units of BTO at
administered net-of-grant price `p_R − g_admin − s`, where
  `g_admin` is the structural BTO discount (capturing the empirical
  BTO–resale price gap that exists even before grant);
  `s` is the per-unit explicit grant.

The agent then chooses `h_R` units of resale at price `p_R`. Total
housing held is `h = rho + h_R`. Housing pays a per-period dividend
`d`. At old age, the agent receives `d * h` of dividend, sells the
`h_R` resale units back into the market at `p_R`, loses the `rho`
BTO units to demolition (the depreciation margin that keeps the
aggregate stock stationary), and consumes.

Aggregate housing stock `H_bar` is fixed. Stationarity:
  - BTO supply `rho` per cohort enters via new construction
  - `rho` units exit via demolition each period
  - Resale net supply per period = `h_R = H_bar − rho`

With aggregate stock fixed, the only equilibrium object is the
resale price `p_R`. It is pinned by the middle-age Euler condition:

    p_R · u'(c_mid) = β · (p_R + d) · u'(c_old)

where (using `H_bar` for aggregate housing):
    c_mid = w_mid − p_R · H_bar + (g_admin + s) · rho
    c_old = w_old + d · H_bar + p_R · (H_bar − rho)

When `rho = 0`, `s = 0`, `g_admin = 0`, this reduces to Stage 1.

What this stage *can* say
-------------------------
- The structural κ implied by matching `d/p_R` to the empirical
  rental yield (~0.06).
- The sign and magnitude of the cohort transfer when `s` rises.
- Whether Chua/Phang's claim (κ ∈ [0.6, 1.0]) is internally
  consistent with the other moments we calibrate to.

What this stage *cannot* say
----------------------------
- MOP friction effects (BTO and resale are perfect substitutes
  here once allocated). Adding MOP requires lifecycle heterogeneity
  in housing demand, which is Stage 3 territory.
- Heterogeneity in income or BTO eligibility. Stage 3.
- Anything about supply elasticity or new-construction response to
  prices. `rho` is exogenous.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from scipy.optimize import brentq


@dataclass(frozen=True)
class Stage2Params:
    """Parameters of the Stage 2 OLG with BTO + resale segments.

    Sub-set with `rho = 0`, `s = 0`, `g_admin = 0` reduces to
    `OLGParams` (Stage 1).
    """

    # preferences
    beta: float = 0.96
    sigma: float = 1.5
    # endowments
    w_mid: float = 2.0
    w_old: float = 0.0
    # housing dividend
    d: float = 0.0586  # Stage-1 calibrated value (yield 6%)
    # aggregate housing stock (per cohort)
    H_bar: float = 1.0
    # BTO segment
    rho: float = 0.0        # fraction of cohort's housing acquired via BTO
    s: float = 0.0          # per-unit explicit subsidy
    g_admin: float = 0.0    # structural BTO discount (admin price gap)

    def __post_init__(self) -> None:
        if not 0 < self.beta <= 1:
            raise ValueError("beta must be in (0, 1]")
        if self.sigma <= 0:
            raise ValueError("sigma must be positive")
        if self.d < 0:
            raise ValueError("d must be non-negative")
        if self.H_bar <= 0:
            raise ValueError("H_bar must be positive")
        if not 0 <= self.rho <= self.H_bar:
            raise ValueError("rho must lie in [0, H_bar]")
        if self.s < 0 or self.g_admin < 0:
            raise ValueError("s and g_admin must be non-negative")


# ---- consumption identities ------------------------------------------------


def c_mid(p_R: float, params: Stage2Params) -> float:
    """Middle-age consumption at resale price `p_R`."""
    return params.w_mid - p_R * params.H_bar + (params.g_admin + params.s) * params.rho


def c_old(p_R: float, params: Stage2Params) -> float:
    """Old-age consumption at resale price `p_R`.

    Old gets dividend on full housing stock, sells the resale
    portion (BTO portion demolished), consumes endowment.
    """
    return (
        params.w_old
        + params.d * params.H_bar
        + p_R * (params.H_bar - params.rho)
    )


# ---- equilibrium -----------------------------------------------------------


def euler_residual(p_R: float, params: Stage2Params) -> float:
    """Middle-age Euler condition rearranged so root = stationary price.

    From `p_R · u'(c_mid) = β · (p_R + d) · u'(c_old)` with CRRA
    `u'(c) = c^{-σ}`, divide both sides by `u'(c_mid)`:

        p_R = β · (p_R + d) · (c_old / c_mid)^{-σ}

    Residual is LHS − RHS. Negative below `p_R*`, positive above.
    """
    cm = c_mid(p_R, params)
    co = c_old(p_R, params)
    if cm <= 0 or co <= 0:
        # outside feasible region — return a sign-preserving residual
        return float("inf") if cm <= 0 else float("-inf")
    return p_R - params.beta * (p_R + params.d) * (cm / co) ** params.sigma


def stationary_price(
    params: Stage2Params,
    *,
    bracket: tuple[float, float] | None = None,
    xtol: float = 1e-10,
) -> float:
    """Solve for stationary resale price via Brent's method.

    At `p_R → 0+`, `c_mid → w_mid + transfer > 0` and `c_old → small`,
    so the RHS of the Euler is large and positive; residual is
    negative. At `p_R → w_mid / H_bar`, `c_mid → 0` and the RHS
    blows up, but the residual sign reverses when `c_mid` becomes
    small enough that the ratio `c_old/c_mid` flips. A bracket
    always exists in (0, w_mid/H_bar).
    """
    if bracket is None:
        upper = (params.w_mid + (params.g_admin + params.s) * params.rho) / params.H_bar
        bracket = (1e-4, 0.9999 * upper)
    low, high = bracket
    f_low = euler_residual(low, params)
    f_high = euler_residual(high, params)
    if f_low * f_high > 0:
        raise RuntimeError(
            f"euler_residual does not change sign on [{low}, {high}]: "
            f"f({low})={f_low:.4g}, f({high})={f_high:.4g}"
        )
    return float(brentq(euler_residual, low, high, args=(params,), xtol=xtol))


# ---- structural κ ----------------------------------------------------------


def kappa(
    params: Stage2Params,
    *,
    ds: float = 1e-4,
) -> float:
    """Numerical κ = d p_R / d s at the given parameter point.

    Central-difference derivative of `stationary_price` with respect
    to `s`. The default `ds = 1e-4` is small enough that the central
    difference is sub-percent accurate for the Stage 2 calibrations
    we expect (subsidies of order 0.01 to 0.1 in model units).
    """
    p_plus = stationary_price(replace(params, s=params.s + ds))
    p_minus = stationary_price(replace(params, s=max(params.s - ds, 0.0)))
    # symmetric step if interior, forward step at the s=0 boundary
    step = (params.s + ds) - max(params.s - ds, 0.0)
    return (p_plus - p_minus) / step


# ---- cohort wealth accounting ---------------------------------------------


@dataclass(frozen=True)
class CohortWealthDecomposition:
    """Steady-state wealth decomposition for one middle-aged cohort.

    All entries in model units. Positive = cohort is better off.
    """

    bto_subsidy_received: float       # (g_admin + s) · rho, lump to middle
    resale_payment: float             # p_R · H_bar, paid to old (prior cohort)
    dividend_lifetime: float          # d · H_bar, received in old age
    resale_revenue_old: float         # p_R · (H_bar − rho), received in old age
    c_mid: float
    c_old: float


def cohort_wealth(p_R: float, params: Stage2Params) -> CohortWealthDecomposition:
    """Decompose middle-age and old-age budget identities."""
    return CohortWealthDecomposition(
        bto_subsidy_received=(params.g_admin + params.s) * params.rho,
        resale_payment=p_R * params.H_bar,
        dividend_lifetime=params.d * params.H_bar,
        resale_revenue_old=p_R * (params.H_bar - params.rho),
        c_mid=c_mid(p_R, params),
        c_old=c_old(p_R, params),
    )


def windfall_to_existing_owners(
    params_before: Stage2Params,
    params_after: Stage2Params,
) -> float:
    """Old-cohort wealth change from a subsidy shift `s_before → s_after`.

    Owners holding `H_bar − rho` units of resale stock at the moment
    `s` changes capture the price re-pricing (Claim 2.3 windfall).
    Returns the per-cohort transfer in model units.
    """
    if params_before.s == params_after.s:
        return 0.0
    p_before = stationary_price(params_before)
    p_after = stationary_price(params_after)
    return (p_after - p_before) * (params_before.H_bar - params_before.rho)
