"""Stage 3 v3 — VL affordability floor.

Extends Stage 3 v2 by adding a consumption floor c_min_VL on VL's
middle-age consumption. This makes "priced out at the bottom"
a real liquidity / affordability mechanism rather than a pure
eligibility-schedule artifact.

KKT formulation
---------------
VL chooses h_VL to maximise lifetime utility subject to
  c_mid_VL = w_mid_VL - p_R * h_VL >= c_min_VL
  c_old_VL = (d + p_R) * h_VL                          (w_old = 0)

Cases:
  (a) Floor slack: Euler holds, c_mid_VL > c_min_VL.
  (b) Floor binding: c_mid_VL = c_min_VL, so
      h_VL = (w_mid_VL - c_min_VL) / p_R, and the Euler residual is
      shadow-priced by lambda > 0 (VL wants more h but can't afford).

When c_min_VL = 0 the module collapses to Stage 3 v2.

What changes for the equilibrium
--------------------------------
If the floor binds, h_VL is a deterministic function of p_R, so we
solve a 4-equation system (FOC_M, FOC_HL, FOC_HR, market_clearing)
with h_VL substituted out. If the floor is slack, we fall through
to the 5-equation v2 system.

The driver tries the unconstrained solve first; if VL ends up below
the floor, it switches to the constrained branch.

What this stage can say
-----------------------
- Whether the lower leg of the non-monotone-incidence claim
  (Phang's "priced out at the bottom") stands on its own as an
  affordability mechanism, separate from eligibility exclusion.
- How a binding floor shifts κ and capture shares vs unconstrained.

What this stage cannot say
--------------------------
- The floor is a fixed parameter; no labour-market response.
- The floor binds on consumption only; rental or non-housing
  borrowing markets are abstracted away.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from scipy.optimize import root

try:
    from stage3_v2_olg import (
        Stage3V2Params,
        c_mid_eligible,
        c_mid_HR,
        c_old_eligible,
        c_old_HR,
        _euler_residual,
        solve_stage3_v2,
    )
except ImportError:
    from src.stage3_v2_olg import (
        Stage3V2Params,
        c_mid_eligible,
        c_mid_HR,
        c_old_eligible,
        c_old_HR,
        _euler_residual,
        solve_stage3_v2,
    )


@dataclass(frozen=True)
class Stage3V3Params(Stage3V2Params):
    """v2 params plus a VL middle-age consumption floor.

    c_min_VL = 0.0 reproduces v2 exactly.
    """

    c_min_VL: float = 0.0

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.c_min_VL < 0:
            raise ValueError("c_min_VL must be non-negative")
        if self.c_min_VL >= self.w_mid_VL:
            raise ValueError("c_min_VL must be < w_mid_VL (else VL holds h=0)")


def _v2_params_from_v3(par: Stage3V3Params) -> Stage3V2Params:
    """Strip the v3-only field so we can call v2 helpers."""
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
        H_bar=par.H_bar,
        rho_total=par.rho_total,
        s=par.s,
        g_admin=par.g_admin,
        q_H=par.q_H,
        clawback_lambda=par.clawback_lambda,
        phi_EIP_VL=par.phi_EIP_VL,
        phi_EIP_M=par.phi_EIP_M,
        phi_EIP_H=par.phi_EIP_H,
        tau_EIP=par.tau_EIP,
    )


def _h_VL_at_floor(p_R: float, par: Stage3V3Params) -> float:
    return (par.w_mid_VL - par.c_min_VL) / p_R


def _constrained_residuals(
    x: np.ndarray, par: Stage3V3Params
) -> np.ndarray:
    """4-equation system when VL floor binds.

    x = (p_R, h_M, h_HL, h_HR); h_VL = (w_mid_VL - c_min_VL) / p_R.
    """
    p_R, h_M, h_HL, h_HR = x
    h_VL = _h_VL_at_floor(p_R, par)
    par_v2 = _v2_params_from_v3(par)
    p_resale_M = p_R * (1.0 - par_v2.phi_EIP_M * par_v2.tau_EIP)
    p_resale_H = p_R * (1.0 - par_v2.phi_EIP_H * par_v2.tau_EIP)
    p_buy = p_R * (1.0 - par_v2.eip_transfer_share * par_v2.phi_eff_buyer * par_v2.tau_EIP)

    f_M = _euler_residual(
        c_mid_eligible(p_R, h_M, par_v2.w_mid_M, par_v2),
        c_old_eligible(p_R, h_M, par_v2, phi=par_v2.phi_EIP_M),
        p_R, par_v2, p_resale_M, p_buy,
    )
    f_HL = _euler_residual(
        c_mid_eligible(p_R, h_HL, par_v2.w_mid_H, par_v2),
        c_old_eligible(p_R, h_HL, par_v2, phi=par_v2.phi_EIP_H),
        p_R, par_v2, p_resale_H, p_buy,
    )
    f_HR = _euler_residual(
        c_mid_HR(p_R, h_HR, par_v2),
        c_old_HR(p_R, h_HR, par_v2),
        p_R, par_v2, p_resale_H, p_buy,
    )
    aggregate = (
        par.omega_VL * h_VL
        + par.omega_M * h_M
        + par.omega_HL * h_HL
        + par.omega_HR * h_HR
    )
    f_mkt = aggregate - par.H_bar
    return np.array([f_M, f_HL, f_HR, f_mkt])


@dataclass(frozen=True)
class Stage3V3Equilibrium:
    p_R: float
    h_VL: float
    h_M: float
    h_HL: float
    h_HR: float
    floor_binding: bool

    def aggregate_housing(self, par: Stage3V3Params) -> float:
        return (
            par.omega_VL * self.h_VL
            + par.omega_M * self.h_M
            + par.omega_HL * self.h_HL
            + par.omega_HR * self.h_HR
        )


def solve_stage3_v3(
    par: Stage3V3Params,
    *,
    initial_guess: tuple[float, float, float, float, float] | None = None,
) -> Stage3V3Equilibrium:
    """Solve Stage 3 v3 with the VL floor.

    Strategy: solve unconstrained (v2). If c_mid_VL >= c_min_VL,
    return that. Otherwise solve the 4-equation constrained system.
    """
    par_v2 = _v2_params_from_v3(par)
    eq_unc = solve_stage3_v2(par_v2, initial_guess=initial_guess)
    c_mid_unc = par.w_mid_VL - eq_unc.p_R * eq_unc.h_VL
    if par.c_min_VL <= 0 or c_mid_unc >= par.c_min_VL - 1e-12:
        return Stage3V3Equilibrium(
            p_R=eq_unc.p_R,
            h_VL=eq_unc.h_VL,
            h_M=eq_unc.h_M,
            h_HL=eq_unc.h_HL,
            h_HR=eq_unc.h_HR,
            floor_binding=False,
        )
    guess = (eq_unc.p_R, eq_unc.h_M, eq_unc.h_HL, eq_unc.h_HR)
    sol = root(_constrained_residuals, guess, args=(par,), method="hybr", tol=1e-10)
    if not sol.success:
        raise RuntimeError(f"Stage 3 v3 (constrained) solver failed: {sol.message}")
    p_R, h_M, h_HL, h_HR = sol.x
    return Stage3V3Equilibrium(
        p_R=float(p_R),
        h_VL=float(_h_VL_at_floor(p_R, par)),
        h_M=float(h_M),
        h_HL=float(h_HL),
        h_HR=float(h_HR),
        floor_binding=True,
    )


def aggregate_kappa(par: Stage3V3Params, *, ds: float = 1e-4) -> float:
    p_plus = solve_stage3_v3(replace(par, s=par.s + ds)).p_R
    p_minus = solve_stage3_v3(replace(par, s=max(par.s - ds, 0.0))).p_R
    step = (par.s + ds) - max(par.s - ds, 0.0)
    return (p_plus - p_minus) / step
