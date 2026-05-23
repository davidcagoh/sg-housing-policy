"""Stage 4 — intervention frontier.

Score candidate housing interventions against status quo on:
  - per-agent welfare delta by lifetime type (VL, M, H)
  - lifetime-H capture share of incremental subsidy
  - fiscal cost per cohort (in model dollar units)
  - resale price level p_R
  - affordability ratio p_R / w_mid_M (primary affordability metric)

Each intervention is represented as a transformation of Stage 3 v2
parameters plus, optionally, a lump-sum transfer paid to a specific
cohort (for purely-fiscal interventions like the sovereign top-up).

The interventions implemented here are a subset of the recommended
Stage 4 shortlist in `notes/intervention-proposals-catalog.md`:

  1. status-quo (anchor)
  2. larger-subsidy (s: 0.12 -> 0.20)             — counterfactual policy
  3. primary-market cap (raise g_admin)             — PSP-style discount
  4. leasehold accounting (reduce d)                — explicit lease decay
  5. sovereign top-up (transfer T to retiring old)  — pure fiscal
  6. tighter eligibility (raise gaming cost)        — c_lo channel

Interventions that need structural extensions (CPF de-linking,
universal SERS, the WP HPI=3 inverse problem, resale clawback) are
flagged for follow-up.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Callable

try:
    from stage3_v2_olg import (
        Stage3V2Equilibrium,
        Stage3V2Params,
        solve_stage3_v2,
    )
    from timing_game import TimingGameParams, equilibrium_q_H
except ImportError:
    from src.stage3_v2_olg import (
        Stage3V2Equilibrium,
        Stage3V2Params,
        solve_stage3_v2,
    )
    from src.timing_game import TimingGameParams, equilibrium_q_H


# ---- intervention representation ------------------------------------------


@dataclass(frozen=True)
class Intervention:
    """A scorable policy intervention.

    `transform` takes the status-quo parameters and returns the new
    parameters under the intervention. `lump_sum_transfers` is a
    cohort-indexed dict of per-agent lump-sum transfers in dollar
    units (e.g. {"old": +0.10} for a sovereign top-up to retiring
    old). Transfers do not affect the equilibrium (they are
    exogenous wealth) but enter the welfare ledger.

    The optional `timing_game` field, if set, re-solves q_H
    endogenously after the parameter transform.
    """

    name: str
    description: str
    transform: Callable[[Stage3V2Params], Stage3V2Params]
    lump_sum_transfers: dict[str, float] = field(default_factory=dict)
    timing_game: TimingGameParams | None = None

    def apply(self, par: Stage3V2Params) -> Stage3V2Params:
        par_new = self.transform(par)
        if self.timing_game is not None:
            q_eq = equilibrium_q_H(par_new, self.timing_game)
            par_new = replace(par_new, q_H=q_eq)
        return par_new


# ---- scoring ---------------------------------------------------------------


@dataclass(frozen=True)
class InterventionScore:
    name: str
    p_R: float
    dp_R: float
    # per-agent welfare DELTA (intervention − status quo)
    dW_VL: float
    dW_M: float
    dW_HL: float
    dW_HR: float
    dW_lifeH: float
    # share of "new" subsidy bill captured by each lifetime type
    fiscal_cost: float
    affordability_M: float  # p_R / w_mid_M
    affordability_VL: float  # p_R / w_mid_VL
    q_H_realised: float


def _welfare_at(eq: Stage3V2Equilibrium, par: Stage3V2Params) -> dict[str, float]:
    """Realised lifetime utility-equivalent at a given equilibrium.

    Uses the same first-order approximation as Stage 3 v2 incidence:
    welfare = c_mid + beta * c_old (linear, ignoring curvature for
    deltas — good for small policy changes; flagged as a sensitivity
    target).

    Applies the EIP wedge on the *resale* portion of c_old (BTO units
    demolish and are unwedged) and the clawback for eligible types.
    """
    p_R = eq.p_R
    p_resale_VL = p_R * (1.0 - par.phi_EIP_VL * par.tau_EIP)
    p_resale_M = p_R * (1.0 - par.phi_EIP_M * par.tau_EIP)
    p_resale_H = p_R * (1.0 - par.phi_EIP_H * par.tau_EIP)
    p_buy = p_R * (1.0 - par.eip_transfer_share * par.phi_eff_buyer * par.tau_EIP)
    b = par.b_elig
    clawback = par.clawback_lambda * par.g_admin * b

    c_mid_VL = par.w_mid_VL - p_buy * eq.h_VL
    c_old_VL = par.w_old + (par.d + p_resale_VL) * eq.h_VL

    # Eligible types buy (h - b) resale at p_buy and b BTO at admin price (p_R - g_admin - s)
    c_mid_M = par.w_mid_M - p_buy * (eq.h_M - b) - (p_R - par.g_admin - par.s) * b
    c_old_M = par.w_old + par.d * eq.h_M + p_resale_M * (eq.h_M - b) - clawback

    c_mid_HL = par.w_mid_H - p_buy * (eq.h_HL - b) - (p_R - par.g_admin - par.s) * b
    c_old_HL = par.w_old + par.d * eq.h_HL + p_resale_H * (eq.h_HL - b) - clawback

    c_mid_HR = par.w_mid_H - p_buy * eq.h_HR
    c_old_HR = par.w_old + (par.d + p_resale_H) * eq.h_HR

    return {
        "VL": c_mid_VL + par.beta * c_old_VL,
        "M": c_mid_M + par.beta * c_old_M,
        "HL": c_mid_HL + par.beta * c_old_HL,
        "HR": c_mid_HR + par.beta * c_old_HR,
    }


def _fiscal_cost(par: Stage3V2Params, lump_sum: dict[str, float]) -> float:
    """Total per-cohort fiscal cost net of clawback recovery.

    Components:
      + subsidy bill: s · rho_total (cash grant on BTO units)
      + structural-discount fiscal attribution: g_admin · rho_total
        (revenue HDB forgoes by selling at the administered price —
        was previously implicit / "fiscally free"; surfaced now to
        match the audit recommendation)
      − clawback recovery: lambda · g_admin · rho_total (collected
        at old age from eligible agents)
      + lump-sum transfers to specific cohorts
    """
    subsidy_bill = par.s * par.rho_total
    structural_discount = par.g_admin * par.rho_total
    clawback_recovery = par.clawback_lambda * par.g_admin * par.rho_total
    transfers = 0.0
    if "old" in lump_sum:
        transfers += lump_sum["old"]
    if "young" in lump_sum:
        transfers += lump_sum["young"]
    return subsidy_bill + structural_discount - clawback_recovery + transfers


def score(
    intervention: Intervention,
    par_sq: Stage3V2Params,
) -> InterventionScore:
    """Score `intervention` against status-quo parameters `par_sq`."""
    par_int = intervention.apply(par_sq)
    eq_sq = solve_stage3_v2(par_sq)
    eq_int = solve_stage3_v2(par_int)
    w_sq = _welfare_at(eq_sq, par_sq)
    w_int = _welfare_at(eq_int, par_int)

    lump = intervention.lump_sum_transfers
    bonus_VL = lump.get("VL", 0.0)
    bonus_M = lump.get("M", 0.0)
    bonus_HL = lump.get("HL", 0.0)
    bonus_HR = lump.get("HR", 0.0)
    # convenience: "all old" applies the same transfer to every old
    bonus_old = lump.get("old", 0.0)

    dW_VL = w_int["VL"] - w_sq["VL"] + bonus_VL + bonus_old
    dW_M = w_int["M"] - w_sq["M"] + bonus_M + bonus_old
    dW_HL = w_int["HL"] - w_sq["HL"] + bonus_HL + bonus_old
    dW_HR = w_int["HR"] - w_sq["HR"] + bonus_HR + bonus_old

    dW_lifeH = par_int.q_H * dW_HL + (1.0 - par_int.q_H) * dW_HR

    return InterventionScore(
        name=intervention.name,
        p_R=eq_int.p_R,
        dp_R=eq_int.p_R - eq_sq.p_R,
        dW_VL=dW_VL,
        dW_M=dW_M,
        dW_HL=dW_HL,
        dW_HR=dW_HR,
        dW_lifeH=dW_lifeH,
        fiscal_cost=_fiscal_cost(par_int, lump),
        affordability_M=eq_int.p_R / par_int.w_mid_M,
        affordability_VL=eq_int.p_R / par_int.w_mid_VL,
        q_H_realised=par_int.q_H,
    )


# ---- intervention library --------------------------------------------------


def status_quo() -> Intervention:
    return Intervention(
        name="status-quo",
        description="Current PAP regime: g_admin=0.10, s=0.12, q_H exogenous at 0.10.",
        transform=lambda p: p,
    )


def larger_subsidy(new_s: float = 0.20) -> Intervention:
    return Intervention(
        name=f"larger-subsidy(s={new_s:.2f})",
        description=(
            "Increase the BTO grant. Counterfactual to test the "
            "'subsidies attract gaming' channel."
        ),
        transform=lambda p: replace(p, s=new_s),
    )


def primary_market_cap(new_g_admin: float = 0.30) -> Intervention:
    return Intervention(
        name=f"primary-market-cap(g={new_g_admin:.2f})",
        description=(
            "Mandate a larger administrative BTO discount (PSP-style "
            "Affordable Homes / SDP NOM family). Raises g_admin without "
            "changing s. Per audit notes the true gap is 25-40%; we "
            "test g_admin=0.30."
        ),
        transform=lambda p: replace(p, g_admin=new_g_admin),
    )


def leasehold_accounting(new_d: float = 0.04) -> Intervention:
    return Intervention(
        name=f"leasehold-accounting(d={new_d:.3f})",
        description=(
            "Explicit lease-decay accounting: housing dividend is "
            "reduced from 0.059 to 0.04 to reflect the depreciating "
            "leasehold. Tests whether honest lease accounting reduces "
            "the housing-pension entanglement."
        ),
        transform=lambda p: replace(p, d=new_d),
    )


def sovereign_top_up(T_per_old: float = 0.10) -> Intervention:
    """Pure fiscal transfer to retiring cohort.

    Does not change equilibrium quantities; redistributes wealth.
    """
    return Intervention(
        name=f"sovereign-top-up(T={T_per_old:.2f})",
        description=(
            "Off-balance-sheet sovereign-fund transfer of T to every "
            "retiring old agent. Preserves equilibrium quantities; "
            "purely redistributive."
        ),
        transform=lambda p: p,
        lump_sum_transfers={"old": T_per_old},
    )


def psp_affordable_homes(
    g_admin: float = 0.30,
    clawback_lambda: float = 0.50,
) -> Intervention:
    """PSP Affordable Homes with explicit land-lien clawback.

    Eligible agents pay a reduced BTO price (larger g_admin discount),
    but at old age they surrender `lambda` of the discount back to the
    government as deferred land cost. This is the distinguishing
    feature of the PSP scheme vs SDP NOM or a simple primary-market
    cap: the government recovers part of the discount at resale,
    making the discount a *loan* rather than a *grant*.

    Defaults: g_admin = 0.30 (≈25-40% audit-band midpoint),
    lambda = 0.50 (half the deferred cost recovered).
    """
    return Intervention(
        name=f"psp-affordable-homes(g={g_admin:.2f},λ={clawback_lambda:.2f})",
        description=(
            "Deepen the structural BTO discount and recover a fraction "
            "of it from eligible agents at old age as a deferred land "
            "lien. Distinguishes 'discount with lien' from 'discount "
            "with no lien'."
        ),
        transform=lambda p: replace(
            p, g_admin=g_admin, clawback_lambda=clawback_lambda
        ),
    )


def tighter_eligibility(
    c_lo: float = 0.15, c_hi: float = 0.30
) -> Intervention:
    """Raise the gaming cost (12-month income test, ceiling lookback)."""
    tg = TimingGameParams(c_lo=c_lo, c_hi=c_hi)
    return Intervention(
        name=f"tighter-eligibility(c_lo={c_lo:.2f})",
        description=(
            "Raise the floor of the gaming-cost distribution by "
            "tightening eligibility checks (longer income lookback, "
            "sabbatical penalties). q_H endogenously falls."
        ),
        transform=lambda p: p,
        timing_game=tg,
    )


def loose_eligibility_endogenous(
    c_lo: float = 0.04, c_hi: float = 0.20
) -> Intervention:
    """Baseline endogenous-q_H regime for comparison with tighter rule."""
    tg = TimingGameParams(c_lo=c_lo, c_hi=c_hi)
    return Intervention(
        name=f"loose-eligibility(c_lo={c_lo:.2f})",
        description="Endogenous q_H under a permissive eligibility rule.",
        transform=lambda p: p,
        timing_game=tg,
    )


def eip_on(
    phi_VL: float = 0.15,
    phi_M: float = 0.10,
    phi_H: float = 0.07,
    tau: float = 0.06,
) -> Intervention:
    """Reduced-form EIP wedge — *not* a counterfactual policy, but a
    realism setting. Use this when you want to score interventions
    on top of a model where the EIP resale wedge is already on.

    Default calibration from Sing Tien Foo et al.: tau in the 5-8%
    discount band; phi loosely ordered to reflect that Malay HHs
    (over-represented at lower lifetime income) hit quotas more.
    """
    return Intervention(
        name=f"eip-on(τ={tau:.2f})",
        description=(
            "Activate the reduced-form EIP resale wedge. tau is the "
            "per-sale discount for quota-saturated sellers; phi is the "
            "type-specific probability of facing the wedge."
        ),
        transform=lambda p: replace(
            p, phi_EIP_VL=phi_VL, phi_EIP_M=phi_M, phi_EIP_H=phi_H, tau_EIP=tau
        ),
    )


def stage4_library() -> list[Intervention]:
    """The default intervention panel for Stage 4 reporting."""
    return [
        status_quo(),
        larger_subsidy(0.20),
        primary_market_cap(0.30),
        psp_affordable_homes(0.30, 0.50),
        psp_affordable_homes(0.30, 1.00),
        leasehold_accounting(0.04),
        sovereign_top_up(0.10),
        loose_eligibility_endogenous(),
        tighter_eligibility(),
    ]
