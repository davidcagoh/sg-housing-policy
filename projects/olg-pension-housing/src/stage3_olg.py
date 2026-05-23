"""Stage 3 OLG — three income types and grant incidence.

Tests Claim 3.1: within-cohort grant capture is non-monotone in
income (very-low priced out, middle captures most, high excluded).

Model
-----
Cohort split into three types with population shares
(omega_VL, omega_M, omega_H), summing to 1.

  VL: ineligible (income too low for BTO premium / opts out)
   M: eligible, receives BTO allocation b_M = rho / omega_M
   H: ineligible (income above eligibility ceiling)

Each type holds h_type units of housing in middle age and has its
own Euler condition. Aggregate housing stock is fixed at H_bar.

Stationary equilibrium: solve simultaneously
    FOC_VL, FOC_M, FOC_H, market_clearing
for (p_R, h_VL, h_M, h_H) using `scipy.optimize.root`.

The structural κ from Stage 2 generalises: in Stage 3, κ may differ
across income types because each type has a different MU-of-wealth.
We report (i) the aggregate dp_R/ds (the resale-market κ), and
(ii) the per-type welfare incidence in dollar-equivalent units.

What this stage *can* say
-------------------------
- Whether Phang/Chua's non-monotone grant capture claim holds for
  the calibrated income distribution.
- The split of grant incidence into (a) direct subsidy, (b) price-
  channel windfall, (c) reoptimisation losses, by type.

What this stage *cannot* say
----------------------------
- BTO take-up is still exogenous (M agents always receive their
  allocation). The timing-game caveat from RESEARCH-QUESTIONS.md
  requires endogenous application — Stage 3 v2.
- Income shares are exogenous. No labour-market response.
- Within-type heterogeneity (e.g. wealth differences at same
  income) is ignored.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from scipy.optimize import root


@dataclass(frozen=True)
class Stage3Params:
    """Parameters of the Stage 3 OLG with three income types.

    Reduces to Stage 2 (single representative agent) when
    omega_M = 1 and w_VL = w_M = w_H (with rho_total interpreted
    as the per-cohort BTO share).
    """

    # preferences (shared)
    beta: float = 0.96
    sigma: float = 1.5
    # endowments by type
    w_mid_VL: float = 1.2
    w_mid_M: float = 2.0
    w_mid_H: float = 3.5
    w_old: float = 0.0
    # population shares
    omega_VL: float = 0.25
    omega_M: float = 0.50
    omega_H: float = 0.25
    # housing dividend (same across types — no per-type dividend yet)
    d: float = 0.0586
    # aggregate housing supply per cohort
    H_bar: float = 1.0
    # BTO supply per cohort (total, not per-agent). Allocated only to M.
    rho_total: float = 0.30
    # subsidy per BTO unit
    s: float = 0.0
    # structural BTO discount
    g_admin: float = 0.10

    def __post_init__(self) -> None:
        if not 0 < self.beta <= 1:
            raise ValueError("beta must be in (0, 1]")
        if self.sigma <= 0:
            raise ValueError("sigma must be positive")
        share_sum = self.omega_VL + self.omega_M + self.omega_H
        if not np.isclose(share_sum, 1.0, atol=1e-9):
            raise ValueError(f"omega shares must sum to 1, got {share_sum}")
        if not (self.w_mid_VL <= self.w_mid_M <= self.w_mid_H):
            raise ValueError("incomes must be ordered VL ≤ M ≤ H")
        if self.rho_total <= 0 or self.rho_total > self.H_bar:
            raise ValueError("rho_total must be in (0, H_bar]")
        if self.s < 0 or self.g_admin < 0:
            raise ValueError("s and g_admin must be non-negative")

    @property
    def b_M(self) -> float:
        """Per-M-agent BTO allocation."""
        return self.rho_total / self.omega_M


# ---- consumption identities ------------------------------------------------


def c_mid_VL(p_R: float, h_VL: float, par: Stage3Params) -> float:
    return par.w_mid_VL - p_R * h_VL


def c_old_VL(p_R: float, h_VL: float, par: Stage3Params) -> float:
    return par.w_old + (par.d + p_R) * h_VL


def c_mid_M(p_R: float, h_M: float, par: Stage3Params) -> float:
    return par.w_mid_M - p_R * h_M + (par.g_admin + par.s) * par.b_M


def c_old_M(p_R: float, h_M: float, par: Stage3Params) -> float:
    return par.w_old + par.d * h_M + p_R * (h_M - par.b_M)


def c_mid_H(p_R: float, h_H: float, par: Stage3Params) -> float:
    return par.w_mid_H - p_R * h_H


def c_old_H(p_R: float, h_H: float, par: Stage3Params) -> float:
    return par.w_old + (par.d + p_R) * h_H


# ---- Euler residuals -------------------------------------------------------


def _euler_residual(cm: float, co: float, p_R: float, par: Stage3Params) -> float:
    """Generic Euler residual: p_R - β(p_R+d)·(c_mid/c_old)^σ."""
    if cm <= 0 or co <= 0:
        return 1e6  # repel infeasible points
    return p_R - par.beta * (p_R + par.d) * (cm / co) ** par.sigma


def system_residuals(
    x: np.ndarray, par: Stage3Params
) -> np.ndarray:
    """Return (FOC_VL, FOC_M, FOC_H, market_clearing) at state `x`.

    `x = (p_R, h_VL, h_M, h_H)`.
    """
    p_R, h_VL, h_M, h_H = x
    f_VL = _euler_residual(c_mid_VL(p_R, h_VL, par), c_old_VL(p_R, h_VL, par), p_R, par)
    f_M = _euler_residual(c_mid_M(p_R, h_M, par), c_old_M(p_R, h_M, par), p_R, par)
    f_H = _euler_residual(c_mid_H(p_R, h_H, par), c_old_H(p_R, h_H, par), p_R, par)
    aggregate = par.omega_VL * h_VL + par.omega_M * h_M + par.omega_H * h_H
    f_mkt = aggregate - par.H_bar
    return np.array([f_VL, f_M, f_H, f_mkt])


@dataclass(frozen=True)
class Stage3Equilibrium:
    """Solved stationary equilibrium of the Stage 3 economy."""

    p_R: float
    h_VL: float
    h_M: float
    h_H: float

    def aggregate_housing(self, par: Stage3Params) -> float:
        return par.omega_VL * self.h_VL + par.omega_M * self.h_M + par.omega_H * self.h_H


def solve_stage3(
    par: Stage3Params,
    *,
    initial_guess: tuple[float, float, float, float] | None = None,
) -> Stage3Equilibrium:
    """Solve the Stage 3 system for the stationary equilibrium."""
    if initial_guess is None:
        # Stage 2 single-agent p_R at average income works as a guess.
        initial_guess = (1.2, par.H_bar * 0.8, par.H_bar * 1.0, par.H_bar * 1.2)
    sol = root(system_residuals, initial_guess, args=(par,), method="hybr", tol=1e-10)
    if not sol.success:
        raise RuntimeError(f"Stage 3 solver failed: {sol.message}")
    p_R, h_VL, h_M, h_H = sol.x
    return Stage3Equilibrium(p_R=float(p_R), h_VL=float(h_VL), h_M=float(h_M), h_H=float(h_H))


# ---- κ and per-type incidence ---------------------------------------------


def aggregate_kappa(par: Stage3Params, *, ds: float = 1e-4) -> float:
    """Aggregate κ = dp_R/ds via central difference."""
    p_plus = solve_stage3(replace(par, s=par.s + ds)).p_R
    p_minus = solve_stage3(replace(par, s=max(par.s - ds, 0.0))).p_R
    step = (par.s + ds) - max(par.s - ds, 0.0)
    return (p_plus - p_minus) / step


@dataclass(frozen=True)
class IncidenceResult:
    """Per-cohort welfare decomposition of a subsidy change.

    All values are in model dollar units (consumption-equivalent
    approximation: subsidy is a lump-sum transfer in middle age, so
    per-agent welfare change ≈ direct transfer + price-channel
    capital gain on net resale position).
    """

    s_before: float
    s_after: float
    p_R_before: float
    p_R_after: float
    dp_R: float
    # per-agent welfare change by type
    welfare_VL: float
    welfare_M: float
    welfare_H: float
    # aggregate transfer cohorts cost (subsidy bill)
    subsidy_bill: float
    # share of subsidy captured by each type (welfare / subsidy_bill)
    capture_share_VL: float
    capture_share_M: float
    capture_share_H: float


def incidence(
    par_before: Stage3Params,
    par_after: Stage3Params,
) -> IncidenceResult:
    """Decompose welfare change across income types for s_before → s_after.

    Per-agent welfare change uses the first-order approximation:

        ΔW_type ≈ (direct subsidy received per agent)
                  + (dp_R) · (net resale position per agent)

    where net resale position = h_type - b_M for M (since BTO units
    are demolished, only h - b_M of stock is sold at the new price),
    and = h_type for VL and H. This is the consumption-equivalent
    gain for a representative *middle-aged* agent at the moment the
    price re-prices; it omits second-order reoptimisation gains.
    """
    if par_before.s == par_after.s:
        raise ValueError("incidence requires s_before != s_after")
    eq_b = solve_stage3(par_before)
    eq_a = solve_stage3(par_after)
    ds = par_after.s - par_before.s
    dp = eq_a.p_R - eq_b.p_R

    b_M = par_before.b_M
    # direct subsidy per agent (only M receives)
    direct_VL = 0.0
    direct_M = ds * b_M
    direct_H = 0.0

    # price-channel windfall per agent at the moment of repricing
    # (positive = gain to seller, negative = loss to buyer; for an
    #  agent owning h units of stock that will be sold next period,
    #  the windfall is h × dp; for the M agent the BTO units are
    #  demolished, so the resale position is h_M - b_M)
    windfall_VL = dp * eq_b.h_VL
    windfall_M = dp * (eq_b.h_M - b_M)
    windfall_H = dp * eq_b.h_H

    welfare_VL = direct_VL + windfall_VL
    welfare_M = direct_M + windfall_M
    welfare_H = direct_H + windfall_H

    subsidy_bill = ds * b_M * par_before.omega_M  # total grant disbursed per cohort

    return IncidenceResult(
        s_before=par_before.s,
        s_after=par_after.s,
        p_R_before=eq_b.p_R,
        p_R_after=eq_a.p_R,
        dp_R=dp,
        welfare_VL=welfare_VL,
        welfare_M=welfare_M,
        welfare_H=welfare_H,
        subsidy_bill=subsidy_bill,
        capture_share_VL=(par_before.omega_VL * welfare_VL) / subsidy_bill if subsidy_bill else 0.0,
        capture_share_M=(par_before.omega_M * welfare_M) / subsidy_bill if subsidy_bill else 0.0,
        capture_share_H=(par_before.omega_H * welfare_H) / subsidy_bill if subsidy_bill else 0.0,
    )
