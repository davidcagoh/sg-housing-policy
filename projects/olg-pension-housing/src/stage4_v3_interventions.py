"""Stage 4 v3 — score retirement-entitlement interventions on Stage 6.

Adds three interventions to the Stage 4 family, all of which act on
the retirement-wealth decomposition introduced in Stage 6:

  1. lease_topup_99yr  — sovereign restores the lease-decay
     component of the housing dividend at year 50. Modelled as a
     per-old-agent annuity equal to the present value of the
     foregone lease tail, paid by general taxation. (FOSG / Yeoh-
     Tay-Ku 2019 proposal.)

  2. universal_sers — sovereign guarantees an end-of-lease buyback
     at original (purchase-time) real value for every flat at lease
     expiry. Modelled as a larger per-old-agent annuity reflecting
     the higher unit-cost of universal reconstruction. (Catalog
     intervention 5.5 / SERS extrapolated.)

  3. decoupling — paired CPF-style annuity expansion (A up) and
     housing-supply expansion (H_bar up). Designed to deliver
     dp_R < 0 *while* keeping M's old-age wealth weakly higher.
     This is the cross-paradigm intervention.

Each intervention reports the standard Stage 4 score plus the
Stage-6 diagnostic `s_house_M` (housing's share of M's old-age
wealth) post-intervention. The diagnostic is the headline result:
within-paradigm interventions move s_house slightly; decoupling
moves it materially.

Fiscal accounting
-----------------
Per-cohort fiscal cost = base_stage4_components + A * total_old_mass
where total_old_mass = 1.0 (each cohort retires one unit of mass).
For Universal SERS the additional reconstruction premium is folded
into A by construction; we tag it separately in the writeup but
charge it through the same A channel for ledger consistency.

References to catalog (notes/intervention-proposals-catalog.md):
  5.4 FOSG 99-year lease top-up at year 50 -> lease_topup_99yr
  5.5 State-funded 100-year reconstruction -> universal_sers
  (the "Universal SERS" name in the substack draft conflates 5.5
   with a SERS-extrapolated buyback; we use Universal SERS as the
   article-friendly label for the same mechanism.)
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Callable

try:
    from stage3_v2_olg import Stage3V2Equilibrium
    from stage4_interventions import Intervention, InterventionScore
    from stage6_olg import (
        Stage6Params,
        compensation_for,
        decompose_retirement,
        population_s_house,
        price_under_supply_multiplier,
        solve_stage6,
    )
except ImportError:
    from src.stage3_v2_olg import Stage3V2Equilibrium
    from src.stage4_interventions import Intervention, InterventionScore
    from src.stage6_olg import (
        Stage6Params,
        compensation_for,
        decompose_retirement,
        population_s_house,
        price_under_supply_multiplier,
        solve_stage6,
    )


# ---- scoring framework -----------------------------------------------------


@dataclass(frozen=True)
class Stage6Score:
    """Stage 4 v3 score — Stage 4 fields plus Stage 6 diagnostics."""

    name: str
    p_R: float
    dp_R: float
    # per-agent welfare DELTA (intervention − status quo)
    dW_VL: float
    dW_M: float
    dW_HL: float
    dW_HR: float
    dW_lifeH: float
    # fiscal cost includes annuity outlay
    fiscal_cost: float
    fiscal_cost_annuity: float
    fiscal_cost_subsidy: float
    affordability_M: float
    affordability_VL: float
    # Stage 6 diagnostics
    s_house_M: float
    s_house_population: float
    A: float
    # Headline: housing's share of M wealth, change vs status quo
    ds_house_M: float


@dataclass(frozen=True)
class Stage6Intervention:
    """A Stage 6 intervention — applies a parameter transform.

    Unlike Stage 4 interventions, Stage 6 interventions act on
    Stage6Params (which includes A and H_bar_multiplier).
    """

    name: str
    description: str
    transform: Callable[[Stage6Params], Stage6Params]


def _welfare_at_stage6(
    eq: Stage3V2Equilibrium, par: Stage6Params
) -> dict[str, float]:
    """Realised lifetime utility-equivalent under Stage 6.

    Replicates `_welfare_at` from stage4_interventions, but adds A
    to c_old for every type. Linear welfare = c_mid + beta * c_old
    (same first-order approximation as the rest of the project).
    """
    p_R = eq.p_R
    p_resale_VL = p_R * (1.0 - par.phi_EIP_VL * par.tau_EIP)
    p_resale_M = p_R * (1.0 - par.phi_EIP_M * par.tau_EIP)
    p_resale_H = p_R * (1.0 - par.phi_EIP_H * par.tau_EIP)
    p_buy = p_R * (1.0 - par.eip_transfer_share * par.phi_eff_buyer * par.tau_EIP)
    b = par.b_elig
    clawback = par.clawback_lambda * par.g_admin * b

    c_mid_VL = par.w_mid_VL - p_buy * eq.h_VL
    c_old_VL = par.w_old + (par.d + p_resale_VL) * eq.h_VL + par.A

    c_mid_M = par.w_mid_M - p_buy * (eq.h_M - b) - (p_R - par.g_admin - par.s) * b
    c_old_M = par.w_old + par.d * eq.h_M + p_resale_M * (eq.h_M - b) - clawback + par.A

    c_mid_HL = par.w_mid_H - p_buy * (eq.h_HL - b) - (p_R - par.g_admin - par.s) * b
    c_old_HL = par.w_old + par.d * eq.h_HL + p_resale_H * (eq.h_HL - b) - clawback + par.A

    c_mid_HR = par.w_mid_H - p_buy * eq.h_HR
    c_old_HR = par.w_old + (par.d + p_resale_H) * eq.h_HR + par.A

    return {
        "VL": c_mid_VL + par.beta * c_old_VL,
        "M": c_mid_M + par.beta * c_old_M,
        "HL": c_mid_HL + par.beta * c_old_HL,
        "HR": c_mid_HR + par.beta * c_old_HR,
    }


def _fiscal_cost_stage6(par: Stage6Params) -> tuple[float, float, float]:
    """Total per-cohort fiscal cost, broken into subsidy and annuity.

    Returns (total, subsidy_components, annuity_components). The
    annuity component is A * 1.0 (full cohort mass = 1). The subsidy
    component mirrors the Stage 4 formula minus the lump-sum slot,
    which is now folded into A.
    """
    subsidy_bill = par.s * par.rho_total
    structural_discount = par.g_admin * par.rho_total
    clawback_recovery = par.clawback_lambda * par.g_admin * par.rho_total
    subsidy_total = subsidy_bill + structural_discount - clawback_recovery
    annuity_total = par.A * 1.0  # per-cohort old mass = 1
    return subsidy_total + annuity_total, subsidy_total, annuity_total


def score_stage6(
    intervention: Stage6Intervention,
    par_sq: Stage6Params,
) -> Stage6Score:
    par_int = intervention.transform(par_sq)
    eq_sq = solve_stage6(par_sq)
    eq_int = solve_stage6(par_int)
    w_sq = _welfare_at_stage6(eq_sq, par_sq)
    w_int = _welfare_at_stage6(eq_int, par_int)

    dW_VL = w_int["VL"] - w_sq["VL"]
    dW_M = w_int["M"] - w_sq["M"]
    dW_HL = w_int["HL"] - w_sq["HL"]
    dW_HR = w_int["HR"] - w_sq["HR"]
    dW_lifeH = par_int.q_H * dW_HL + (1.0 - par_int.q_H) * dW_HR

    total, subsidy_cost, annuity_cost = _fiscal_cost_stage6(par_int)

    decomp_sq = decompose_retirement(eq_sq, par_sq)
    decomp_int = decompose_retirement(eq_int, par_int)
    s_house_M_sq = decomp_sq["M"].s_house
    s_house_M_int = decomp_int["M"].s_house
    s_house_pop = population_s_house(eq_int, par_int)

    return Stage6Score(
        name=intervention.name,
        p_R=eq_int.p_R,
        dp_R=eq_int.p_R - eq_sq.p_R,
        dW_VL=dW_VL,
        dW_M=dW_M,
        dW_HL=dW_HL,
        dW_HR=dW_HR,
        dW_lifeH=dW_lifeH,
        fiscal_cost=total,
        fiscal_cost_annuity=annuity_cost,
        fiscal_cost_subsidy=subsidy_cost,
        affordability_M=eq_int.p_R / par_int.w_mid_M,
        affordability_VL=eq_int.p_R / par_int.w_mid_VL,
        s_house_M=s_house_M_int,
        s_house_population=s_house_pop,
        A=par_int.A,
        ds_house_M=s_house_M_int - s_house_M_sq,
    )


# ---- intervention library --------------------------------------------------


def status_quo_stage6() -> Stage6Intervention:
    return Stage6Intervention(
        name="status-quo",
        description="Stage 6 baseline (A=0, no supply expansion).",
        transform=lambda p: p,
    )


def lease_topup_99yr(A_topup: float = 0.10) -> Stage6Intervention:
    """FOSG 99-year lease top-up modelled as a sovereign annuity.

    The lease top-up rebuilds the housing asset's tail-end value at
    year ~50 of the lease. In a stationary model, the right way to
    represent this is as a recurring per-cohort transfer from the
    sovereign to old retirees: the sovereign is converting general-
    revenue tax flow into housing-asset preservation. From the
    household's perspective the cash-equivalent value is identical
    to a direct annuity of the same magnitude.

    A_topup default = 0.10 (10% of median w_mid_M = 2.0). Sensitivity
    is reported in the writeup.
    """
    return Stage6Intervention(
        name=f"lease-topup-99yr(A={A_topup:.2f})",
        description=(
            "Sovereign restores lease-decay tail at year 50; "
            "cash-equivalent modelled as a per-old-agent annuity."
        ),
        transform=lambda p: replace(p, A=p.A + A_topup),
    )


def universal_sers(A_buyback: float = 0.20) -> Stage6Intervention:
    """Universal SERS: sovereign buys back every flat at lease expiry.

    Operationally a richer guarantee than the 99-yr top-up (it covers
    full reconstruction at year 100, not just a tail extension), so
    the per-cohort fiscal cost is materially larger. A_buyback
    default = 0.20 (20% of M's median income) is a stylised
    calibration; the catalog source is FOSG's "state-funded 100-year
    reconstruction" variant 5.5.
    """
    return Stage6Intervention(
        name=f"universal-sers(A={A_buyback:.2f})",
        description=(
            "Sovereign guarantees end-of-lease buyback at original "
            "value for every flat; modelled as a larger per-old-agent "
            "annuity."
        ),
        transform=lambda p: replace(p, A=p.A + A_buyback),
    )


def decoupling(
    A_add: float = 0.30,
    H_bar_multiplier: float = 1.15,
) -> Stage6Intervention:
    """Cross-paradigm: expand annuity AND housing supply.

    Pairs a CPF/sovereign-annuity expansion of A_add with a housing-
    supply expansion of H_bar_multiplier. The annuity expansion
    targets the political-economy constraint (compensates incumbent
    old voters for the loss in housing equity); the supply
    expansion delivers the actual affordability gain by lowering
    p_R.

    Default: A_add = 0.30 (15% of M's income), H_bar +15%. The
    parameter envelope is informed by Claim 6.1's compensation
    formula and is sized to deliver dp_R / p_R ~ -10% while keeping
    M's old-age wealth weakly higher.
    """
    return Stage6Intervention(
        name=f"decoupling(A+={A_add:.2f}, H_bar×{H_bar_multiplier:.2f})",
        description=(
            "Paired sovereign-annuity expansion and housing-supply "
            "expansion. Annuity compensates incumbents; supply "
            "delivers affordability."
        ),
        transform=lambda p: replace(
            p,
            A=p.A + A_add,
            H_bar_multiplier=p.H_bar_multiplier * H_bar_multiplier,
        ),
    )


def supply_only(H_bar_multiplier: float = 1.15) -> Stage6Intervention:
    """Counterfactual: supply expansion with NO annuity compensation.

    Demonstrates the political-economy problem directly: dp_R < 0
    cuts old-cohort welfare, so this intervention is welfare-
    dominated for old voters in the absence of compensation.
    """
    return Stage6Intervention(
        name=f"supply-only(H_bar×{H_bar_multiplier:.2f})",
        description=(
            "Housing-supply expansion with no annuity compensation. "
            "Diagnostic counterfactual to the decoupling case."
        ),
        transform=lambda p: replace(
            p, H_bar_multiplier=p.H_bar_multiplier * H_bar_multiplier
        ),
    )


def annuity_only(A_add: float = 0.30) -> Stage6Intervention:
    """Counterfactual: annuity expansion with NO supply change.

    Pure CPF expansion. Reduces s_house but does not affect prices.
    """
    return Stage6Intervention(
        name=f"annuity-only(A+={A_add:.2f})",
        description=(
            "Sovereign-annuity expansion with no supply change. "
            "Reduces s_house but leaves prices unchanged."
        ),
        transform=lambda p: replace(p, A=p.A + A_add),
    )


def stage4_v3_library() -> list[Stage6Intervention]:
    return [
        status_quo_stage6(),
        lease_topup_99yr(0.10),
        lease_topup_99yr(0.20),
        universal_sers(0.20),
        universal_sers(0.30),
        supply_only(1.15),
        annuity_only(0.30),
        decoupling(0.30, 1.15),
    ]


# ---- feasibility frontier --------------------------------------------------


@dataclass(frozen=True)
class FrontierPoint:
    """A point on the (dp_R, dA_required_M) feasibility frontier."""

    H_bar_multiplier: float
    p_R: float
    dp_R: float
    dA_required_M: float
    dA_required_envelope: float


def feasibility_frontier(
    par_sq: Stage6Params,
    multipliers: list[float],
) -> list[FrontierPoint]:
    """Trace the price–compensation frontier under supply expansion.

    For each H_bar_multiplier, solve the new equilibrium, compute
    dp_R relative to status-quo, and use compensation_for to derive
    the per-cohort annuity that holds M's old-age wealth constant.
    The output traces the political-feasibility frontier of
    supply expansion.
    """
    eq_sq = solve_stage6(par_sq)
    out: list[FrontierPoint] = []
    for m in multipliers:
        par_m = replace(par_sq, H_bar_multiplier=par_sq.H_bar_multiplier * m)
        eq_m = solve_stage6(par_m)
        dp = eq_m.p_R - eq_sq.p_R
        rep = compensation_for(eq_sq, par_sq, dp)
        out.append(
            FrontierPoint(
                H_bar_multiplier=m,
                p_R=eq_m.p_R,
                dp_R=dp,
                dA_required_M=rep.dA_M,
                dA_required_envelope=rep.dA_envelope,
            )
        )
    return out
