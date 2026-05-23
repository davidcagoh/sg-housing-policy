"""Stage 6 — explicit retirement decomposition.

Extends Stage 3 v2 so old-cohort wealth is decomposed into

    W_old(type) = w_old + housing-equity flow + A

where A is a per-capita sovereign annuity flow received at old age,
funded out of general taxation. A = 0 reproduces the pre-Stage-6
model exactly. A > 0 represents an expansion of the CPF / sovereign-
wealth-fund leg of the retirement system.

This is the load-bearing extension behind the "nest-egg trap"
question. The current OLG treats housing as the *only* store of
value for old-age consumption; that is the structural reason any
price drop is welfare-equivalent to a transfer (Stage 1 result) and
why supply-elasticity policy is politically infeasible (no incumbent
old voter willingly accepts a smaller asset). Adding A breaks this:
when A is large enough that housing is only a minority of retirement
wealth, the political-economy constraint on supply elasticity slackens.

Claim 6.1 (political-feasibility decomposition)
-----------------------------------------------
For the median (M) type, old-age wealth at equilibrium is

    W_old_M = w_old + d * h_M + p_R * (h_M - b_elig) - clawback + A.

Let s_house_M = (d * h_M + p_R * (h_M - b_elig)) / W_old_M denote
housing's share of M's retirement wealth. A supply-elasticity policy
delivering dp_R < 0 changes W_old_M by (h_M - b_elig) * dp_R. The
sovereign-annuity compensation that holds W_old_M constant is

    dA_compensation = -(h_M - b_elig) * dp_R.

As s_house_M -> 0, the same dp_R requires arbitrarily smaller
dA_compensation, and supply expansion becomes fiscally cheap to
politically buffer.

What this stage can say
-----------------------
- How housing's share of retirement wealth depends on A.
- How much compensation a given dp_R requires for each lifetime type.
- The s_house threshold below which a supply intervention of a given
  dp_R is Pareto-feasible.

What this stage cannot say
--------------------------
- The political process by which A is set. We treat A as exogenous
  policy; in reality CPF contribution rates, RA topping-up rules,
  and means-tested supplements are themselves contested.
- The transition path. We compare stationary equilibria.
- The general-equilibrium effect of taxation that funds A on labour
  supply. w_mid is held fixed; this is a sufficient-statistic
  approximation valid for small A.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from scipy.optimize import root

try:
    from stage3_v2_olg import (
        Stage3V2Equilibrium,
        Stage3V2Params,
        solve_stage3_v2,
        system_residuals,
    )
except ImportError:
    from src.stage3_v2_olg import (
        Stage3V2Equilibrium,
        Stage3V2Params,
        solve_stage3_v2,
        system_residuals,
    )


@dataclass(frozen=True)
class Stage6Params(Stage3V2Params):
    """Stage 3 v2 parameters plus sovereign annuity A.

    A is paid as a lump sum to every old agent regardless of type. It
    does not enter any Euler condition (lump-sum at old age, perfectly
    anticipated), so the equilibrium price and quantities are
    identical to Stage 3 v2 at the same (s, g_admin, q_H, ...).

    Equilibrium invariance means we can reuse `solve_stage3_v2`
    directly; the wealth decomposition that follows is post-processing
    on top of the equilibrium.
    """

    # per-capita sovereign annuity flow received at old age. Same
    # units as w_mid / p_R. A = 0 reproduces Stage 3 v2.
    A: float = 0.0
    # explicit aggregate housing-stock multiplier. H_bar in the parent
    # is the per-cohort housing supply; supply-side interventions
    # multiply it. Default 1.0 keeps the existing calibration.
    H_bar_multiplier: float = 1.0

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.A < 0:
            raise ValueError("A must be non-negative")
        if self.H_bar_multiplier <= 0:
            raise ValueError("H_bar_multiplier must be positive")

    @property
    def H_bar_effective(self) -> float:
        return self.H_bar * self.H_bar_multiplier


# ---- equilibrium -----------------------------------------------------------


def _stage3v2_view(par: Stage6Params) -> Stage3V2Params:
    """Project a Stage6Params onto the Stage3V2Params signature.

    The equilibrium solver depends only on Stage3V2Params fields; A
    and H_bar_multiplier do not appear in any Euler residual or the
    market-clearing condition. We construct a Stage3V2Params with the
    same field values (rebasing H_bar by the multiplier) and pass it
    to the existing solver.
    """
    return Stage3V2Params(
        beta=par.beta,
        sigma=par.sigma,
        w_mid_VL=par.w_mid_VL,
        w_mid_M=par.w_mid_M,
        w_mid_H=par.w_mid_H,
        w_old=par.w_old,
        omega_VL=par.omega_VL,
        omega_M=par.omega_M,
        omega_H=par.omega_H,
        d=par.d,
        H_bar=par.H_bar_effective,
        rho_total=par.rho_total,
        s=par.s,
        g_admin=par.g_admin,
        q_H=par.q_H,
        clawback_lambda=par.clawback_lambda,
        phi_EIP_VL=par.phi_EIP_VL,
        phi_EIP_M=par.phi_EIP_M,
        phi_EIP_H=par.phi_EIP_H,
        tau_EIP=par.tau_EIP,
        eip_transfer_share=par.eip_transfer_share,
    )


def solve_stage6(par: Stage6Params) -> Stage3V2Equilibrium:
    """Solve the Stage 6 equilibrium.

    Delegates to `solve_stage3_v2` on the projected parameters.
    Equilibrium quantities (p_R, h_VL, h_M, h_HL, h_HR) are unchanged
    by A; only the welfare decomposition differs.
    """
    return solve_stage3_v2(_stage3v2_view(par))


# ---- retirement-wealth decomposition --------------------------------------


@dataclass(frozen=True)
class RetirementDecomposition:
    """Per-type old-age wealth split into housing-equity and annuity.

    All quantities are per-agent of the named realised type. The
    housing component sums lease-dividend flow (d * h) and resale
    proceeds (p_resale * (h - b_BTO_held)) where the BTO-held part
    is zero for ineligible types. clawback is subtracted for
    eligible types under PSP-style policies.
    """

    type_name: str
    housing_equity: float
    annuity: float
    w_old: float

    @property
    def total(self) -> float:
        return self.housing_equity + self.annuity + self.w_old

    @property
    def s_house(self) -> float:
        """Housing share of total old-age wealth.

        Defined on total > 0. Returns NaN if total <= 0 (which would
        indicate a degenerate calibration).
        """
        if self.total <= 0:
            return float("nan")
        return self.housing_equity / self.total

    @property
    def s_annuity(self) -> float:
        if self.total <= 0:
            return float("nan")
        return self.annuity / self.total


def decompose_retirement(
    eq: Stage3V2Equilibrium, par: Stage6Params
) -> dict[str, RetirementDecomposition]:
    """Return per-type retirement-wealth decomposition at equilibrium.

    Mirrors the c_old expressions from stage3_v2 (sellers realise
    seller-side EIP wedges; BTO units demolish and do not carry the
    wedge; clawback applies to eligible types).
    """
    p_R = eq.p_R
    b = par.b_elig

    p_resale_VL = p_R * (1.0 - par.phi_EIP_VL * par.tau_EIP)
    p_resale_M = p_R * (1.0 - par.phi_EIP_M * par.tau_EIP)
    p_resale_H = p_R * (1.0 - par.phi_EIP_H * par.tau_EIP)

    clawback = par.clawback_lambda * par.g_admin * b

    housing_VL = (par.d + p_resale_VL) * eq.h_VL
    housing_M = par.d * eq.h_M + p_resale_M * (eq.h_M - b) - clawback
    housing_HL = par.d * eq.h_HL + p_resale_H * (eq.h_HL - b) - clawback
    housing_HR = (par.d + p_resale_H) * eq.h_HR

    return {
        "VL": RetirementDecomposition("VL", housing_VL, par.A, par.w_old),
        "M": RetirementDecomposition("M", housing_M, par.A, par.w_old),
        "HL": RetirementDecomposition("HL", housing_HL, par.A, par.w_old),
        "HR": RetirementDecomposition("HR", housing_HR, par.A, par.w_old),
    }


def population_s_house(
    eq: Stage3V2Equilibrium, par: Stage6Params
) -> float:
    """Population-weighted average housing share of old-age wealth.

    Weights by realised-type population mass (omega_VL, omega_M,
    omega_HL, omega_HR).
    """
    decomp = decompose_retirement(eq, par)
    masses = {
        "VL": par.omega_VL,
        "M": par.omega_M,
        "HL": par.omega_HL,
        "HR": par.omega_HR,
    }
    num = 0.0
    den = 0.0
    for k, dc in decomp.items():
        m = masses[k]
        num += m * dc.housing_equity
        den += m * (dc.housing_equity + dc.annuity + dc.w_old)
    if den <= 0:
        return float("nan")
    return num / den


# ---- claim 6.1: political-feasibility compensation -------------------------


@dataclass(frozen=True)
class FeasibilityReport:
    """Sufficient annuity compensation for a supply-elasticity policy.

    Given a target dp_R < 0 from a hypothetical supply expansion,
    `dA_required[type]` is the per-cohort sovereign-annuity increase
    that holds each type's old-age wealth at least constant. The
    headline number is `dA_required_M`; supply policies are
    politically binding through the median voter.
    """

    dp_R: float
    dA_VL: float
    dA_M: float
    dA_HL: float
    dA_HR: float
    dA_envelope: float  # max over all types

    @property
    def dA_M_per_unit_dp(self) -> float:
        if self.dp_R == 0:
            return float("nan")
        return self.dA_M / abs(self.dp_R)


def compensation_for(eq: Stage3V2Equilibrium, par: Stage6Params, dp_R: float) -> FeasibilityReport:
    """How much A must rise per cohort to compensate each type for dp_R.

    Linearises old-age wealth in p_R: dW_old(type) = (net resale
    position) * dp_R, where net resale position = h - b for eligible
    types and h for ineligible/non-BTO-holders. The compensation
    required is -dW_old(type) when dW_old < 0.

    For dp_R > 0 (a price increase) compensation is negative —
    formally the report still returns the per-type number; callers
    decide how to interpret. The "envelope" is the max over all
    types — the binding compensation requirement.
    """
    b = par.b_elig
    dW_VL = eq.h_VL * dp_R
    dW_M = (eq.h_M - b) * dp_R
    dW_HL = (eq.h_HL - b) * dp_R
    dW_HR = eq.h_HR * dp_R

    dA_VL = max(-dW_VL, 0.0)
    dA_M = max(-dW_M, 0.0)
    dA_HL = max(-dW_HL, 0.0)
    dA_HR = max(-dW_HR, 0.0)

    return FeasibilityReport(
        dp_R=dp_R,
        dA_VL=dA_VL,
        dA_M=dA_M,
        dA_HL=dA_HL,
        dA_HR=dA_HR,
        dA_envelope=max(dA_VL, dA_M, dA_HL, dA_HR),
    )


# ---- supply-expansion comparative statics ----------------------------------


def price_under_supply_multiplier(
    par: Stage6Params, H_bar_multiplier: float
) -> float:
    """Solve equilibrium under a hypothetical supply multiplier.

    Used to compute dp_R for a counterfactual supply expansion of
    given magnitude, holding everything else fixed.
    """
    par_new = replace(par, H_bar_multiplier=H_bar_multiplier)
    eq_new = solve_stage6(par_new)
    return eq_new.p_R
