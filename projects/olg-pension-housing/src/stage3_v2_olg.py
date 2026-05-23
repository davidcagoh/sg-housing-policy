"""Stage 3 v2 — endogenous BTO take-up with timing-game gaming.

Extends Stage 3 v1 to address the timing-game caveat in
RESEARCH-QUESTIONS.md: BTO eligibility is assessed on *current*
(realised) income, not lifetime income. High lifetime-income (H)
agents whose realised middle-age income is transiently low (career
break, overseas stint, pre-promotion) can qualify and capture BTO.

Model
-----
Lifetime income types VL, M, H with population shares
(omega_VL, omega_M, omega_H). At the moment of BTO application,
each agent's *realised* middle-age income is drawn:

  VL: always ineligible by income floor (held fixed for tractability)
   M: always eligible (realised income within band)
   H: eligible with probability q_H (transient low draw)

A lifetime-H agent who is eligible (lottery-lucky) becomes a separate
agent type "HL" in the realised-state economy; the rest are "HR".

BTO supply per cohort is rho_total. It is split *evenly* across all
eligible agents (M + HL), so the per-eligible allocation is

    b_elig(q_H) = rho_total / (omega_M + q_H * omega_H)

When q_H = 0, b_elig = rho_total / omega_M and the model collapses
to Stage 3 v1.

Four types now hold housing (VL, M, HL, HR), each with its own Euler
condition. Aggregate market clears at a single resale price p_R.
System: 5 equations in 5 unknowns (p_R, h_VL, h_M, h_HL, h_HR).

Interpretation of q_H
---------------------
q_H is a reduced-form summary of the timing game:
- q_H = 0: no gaming. Stage 3 v1.
- q_H > 0: a share of lifetime-H agents are eligible at application time.
  Higher q_H = more permissive eligibility rule and/or more strategic
  application timing by H households.

A future extension would derive q_H from an explicit optimal-stopping
problem with a stochastic income path. The point of this stage is to
show the *consequence* of q_H > 0 on incidence by lifetime income.

What this stage can say
-----------------------
- How grant capture shifts from lifetime-M to lifetime-H as the
  realised-income eligibility rule lets in more high-lifetime-income
  agents.
- How M's per-agent capture falls under dilution (b_elig shrinks).
- Whether the non-monotone-in-income claim survives gaming.

What this stage cannot say
--------------------------
- q_H is exogenous; no application-timing optimisation. Endogenising
  q_H is the next refinement.
- No reoptimisation of lifetime-H labour supply in response to the
  eligibility rule.
- VL still excluded by policy, not affordability — same caveat as v1.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from scipy.optimize import root


@dataclass(frozen=True)
class Stage3V2Params:
    """Parameters of Stage 3 v2 with timing-game gaming rate q_H.

    Reduces to Stage 3 v1 when q_H = 0.
    """

    # preferences (shared)
    beta: float = 0.96
    sigma: float = 1.5
    # endowments by lifetime type
    w_mid_VL: float = 1.2
    w_mid_M: float = 2.0
    w_mid_H: float = 3.5
    w_old: float = 0.0
    # population shares (lifetime)
    omega_VL: float = 0.25
    omega_M: float = 0.50
    omega_H: float = 0.25
    # housing dividend
    d: float = 0.0586
    # aggregate housing supply per cohort
    H_bar: float = 1.0
    # BTO supply per cohort (total)
    rho_total: float = 0.30
    # subsidy per BTO unit
    s: float = 0.0
    # structural BTO discount
    g_admin: float = 0.10
    # fraction of lifetime-H who realise eligible income at application
    q_H: float = 0.0
    # PSP-style land-lien clawback: fraction of the BTO discount that
    # eligible agents repay at old age (collected by the government as
    # deferred land cost). 0 = no clawback (status quo / pure
    # primary-market cap); 1 = full discount recovered at resale.
    clawback_lambda: float = 0.0
    # EIP (Ethnic Integration Policy) wedge — reduced-form: each
    # lifetime type faces a probability phi_EIP_TYPE of being in a
    # quota-saturated block, where they realise a resale-price
    # discount of tau_EIP. Modelled as deadweight (search costs,
    # bargaining-power loss, time on market), not as a transfer to
    # the buyer side. Calibration band from Sing Tien Foo et al.:
    # tau_EIP ~ 0.05-0.08, phi correlated with spatial clustering
    # (Malay sellers hit quotas disproportionately, and Malay HHs
    # have lower median income → loose correlation with lifetime-VL).
    # All defaults 0 reproduce the pre-EIP model exactly.
    phi_EIP_VL: float = 0.0
    phi_EIP_M: float = 0.0
    phi_EIP_H: float = 0.0
    tau_EIP: float = 0.0
    # EIP buyer-side capture: share of the seller's wedge that
    # transfers to the buyer (cheaper purchase) rather than being
    # destroyed as deadweight (search costs, time on market).
    # 0 = pure deadweight (current Stage 5 model); 1 = pure transfer.
    # The Coasean buyer-side reading would suggest xi >> 0; Sing's
    # estimates are silent on the buyer side because they only
    # observe seller-realised discounts.
    eip_transfer_share: float = 0.0

    def __post_init__(self) -> None:
        if not 0 < self.beta <= 1:
            raise ValueError("beta must be in (0, 1]")
        if self.sigma <= 0:
            raise ValueError("sigma must be positive")
        share_sum = self.omega_VL + self.omega_M + self.omega_H
        if not np.isclose(share_sum, 1.0, atol=1e-9):
            raise ValueError(f"omega shares must sum to 1, got {share_sum}")
        if not (self.w_mid_VL <= self.w_mid_M <= self.w_mid_H):
            raise ValueError("incomes must be ordered VL <= M <= H")
        if self.rho_total <= 0 or self.rho_total > self.H_bar:
            raise ValueError("rho_total must be in (0, H_bar]")
        if self.s < 0 or self.g_admin < 0:
            raise ValueError("s and g_admin must be non-negative")
        if not 0.0 <= self.q_H <= 1.0:
            raise ValueError("q_H must be in [0, 1]")
        if not 0.0 <= self.clawback_lambda <= 1.0:
            raise ValueError("clawback_lambda must be in [0, 1]")
        for name in ("phi_EIP_VL", "phi_EIP_M", "phi_EIP_H"):
            val = getattr(self, name)
            if not 0.0 <= val <= 1.0:
                raise ValueError(f"{name} must be in [0, 1]")
        if not 0.0 <= self.tau_EIP <= 1.0:
            raise ValueError("tau_EIP must be in [0, 1]")
        if not 0.0 <= self.eip_transfer_share <= 1.0:
            raise ValueError("eip_transfer_share must be in [0, 1]")

    @property
    def eligible_mass(self) -> float:
        """Population mass of eligible agents (M + lucky-H)."""
        return self.omega_M + self.q_H * self.omega_H

    @property
    def b_elig(self) -> float:
        """Per-eligible-agent BTO allocation."""
        return self.rho_total / self.eligible_mass

    @property
    def phi_eff_buyer(self) -> float:
        """Population-weighted average phi — the aggregate-market
        expected wedge faced by a generic buyer. Used to apply the
        buyer-side capture term under eip_transfer_share > 0.

        Weighted by lifetime-income mass (omega_k), not by per-agent
        sell-volume. This is conservative for high-h types and
        aggressive for low-h types; phi-supply-weighting would make
        phi_eff endogenous to the equilibrium, which complicates
        the FOC. The error is bounded by the spread of phi_k.
        """
        return (
            self.omega_VL * self.phi_EIP_VL
            + self.omega_M * self.phi_EIP_M
            + self.omega_H * self.phi_EIP_H
        )

    @property
    def omega_HL(self) -> float:
        """Population share of lifetime-H, lottery-eligible."""
        return self.q_H * self.omega_H

    @property
    def omega_HR(self) -> float:
        """Population share of lifetime-H, lottery-ineligible."""
        return (1.0 - self.q_H) * self.omega_H


# ---- consumption identities ------------------------------------------------


def _resale_price(p_R: float, phi: float, par: Stage3V2Params) -> float:
    """Effective resale price realised by a type-`phi` seller under EIP.

    Sellers always realise p_R · (1 − phi · tau_EIP). The buyer-side
    fate of the wedge is governed by eip_transfer_share, applied via
    `_buyer_price` below; the seller-side wedge is determined solely
    by phi and tau.
    """
    return p_R * (1.0 - phi * par.tau_EIP)


def _buyer_price(p_R: float, par: Stage3V2Params) -> float:
    """Effective resale-market purchase price seen by a buyer.

    Under eip_transfer_share > 0, buyers capture a fraction of the
    aggregate seller wedge: a constrained-block buyer pays below the
    list price. We use the population-weighted aggregate phi
    (phi_eff_buyer) — buyers don't sort by their own seller-type at
    application time, so the buyer-side wedge is type-invariant in
    the reduced form.

    When eip_transfer_share = 0 (default): p_buyer = p_R (pure
    deadweight reading; current model).
    When eip_transfer_share = 1: p_buyer = p_R · (1 − phi_eff · tau)
    (Coasean full-transfer reading; aggregate deadweight vanishes).
    """
    return p_R * (1.0 - par.eip_transfer_share * par.phi_eff_buyer * par.tau_EIP)


def c_mid_VL(p_R: float, h_VL: float, par: Stage3V2Params) -> float:
    return par.w_mid_VL - _buyer_price(p_R, par) * h_VL


def c_old_VL(p_R: float, h_VL: float, par: Stage3V2Params) -> float:
    p_resale = _resale_price(p_R, par.phi_EIP_VL, par)
    return par.w_old + (par.d + p_resale) * h_VL


def c_mid_eligible(
    p_R: float, h: float, w_mid: float, par: Stage3V2Params
) -> float:
    """Eligible agent (M or HL): receives BTO at administered price.

    Project convention: g_admin and s are absolute-dollar discounts
    per BTO unit, so the BTO admin price is (p_R − g_admin − s).
    Buys (h − b_elig) resale units at the (possibly buyer-wedged)
    p_buyer, plus b_elig BTO units at admin price.

    When eip_transfer_share = 0 this collapses algebraically to the
    pre-EIP form: w_mid − p_R · h + (g_admin + s) · b_elig.
    """
    p_buy = _buyer_price(p_R, par)
    return (
        w_mid
        - p_buy * (h - par.b_elig)
        - (p_R - par.g_admin - par.s) * par.b_elig
    )


def c_old_eligible(
    p_R: float, h: float, par: Stage3V2Params, phi: float = 0.0
) -> float:
    """Eligible agent sells (h - b_elig) units at resale; BTO units retire.

    With clawback_lambda > 0 the agent repays a fraction of the
    deferred land cost at old age (PSP Affordable Homes mechanism).
    Under EIP the agent realises the wedged resale price `p_resale`
    on the (h - b_elig) units that go through the resale market;
    BTO units demolish at old age so the wedge does not apply to
    them. `phi` is the agent's lifetime-type EIP probability —
    callers pass par.phi_EIP_M for M and par.phi_EIP_H for HL.
    """
    p_resale = _resale_price(p_R, phi, par)
    clawback = par.clawback_lambda * par.g_admin * par.b_elig
    return par.w_old + par.d * h + p_resale * (h - par.b_elig) - clawback


def c_mid_HR(p_R: float, h_HR: float, par: Stage3V2Params) -> float:
    return par.w_mid_H - _buyer_price(p_R, par) * h_HR


def c_old_HR(p_R: float, h_HR: float, par: Stage3V2Params) -> float:
    p_resale = _resale_price(p_R, par.phi_EIP_H, par)
    return par.w_old + (par.d + p_resale) * h_HR


# ---- Euler residuals -------------------------------------------------------


def _euler_residual(
    cm: float,
    co: float,
    p_R: float,
    par: Stage3V2Params,
    p_resale: float | None = None,
    p_buyer: float | None = None,
) -> float:
    """Euler residual: p_buyer − β · (d + p_resale) · (c_mid/c_old)^σ.

    `p_resale` is the price the agent realises as a seller (defaults
    to p_R = no seller wedge).
    `p_buyer` is the price the agent pays as a buyer in middle age
    (defaults to p_R = no buyer-side capture).
    Under EIP with no buyer transfer, both equal p_R - phi·tau·p_R
    only on the seller side. Under buyer-side transfer (xi > 0), the
    buyer pays a wedged price too.
    """
    if cm <= 0 or co <= 0:
        return 1e6
    if p_resale is None:
        p_resale = p_R
    if p_buyer is None:
        p_buyer = p_R
    return p_buyer - par.beta * (p_resale + par.d) * (cm / co) ** par.sigma


def system_residuals(x: np.ndarray, par: Stage3V2Params) -> np.ndarray:
    """Return (FOC_VL, FOC_M, FOC_HL, FOC_HR, market_clearing).

    x = (p_R, h_VL, h_M, h_HL, h_HR)
    """
    p_R, h_VL, h_M, h_HL, h_HR = x
    p_resale_VL = _resale_price(p_R, par.phi_EIP_VL, par)
    p_resale_M = _resale_price(p_R, par.phi_EIP_M, par)
    p_resale_H = _resale_price(p_R, par.phi_EIP_H, par)
    p_buy = _buyer_price(p_R, par)
    f_VL = _euler_residual(
        c_mid_VL(p_R, h_VL, par),
        c_old_VL(p_R, h_VL, par),
        p_R, par, p_resale_VL, p_buy,
    )
    f_M = _euler_residual(
        c_mid_eligible(p_R, h_M, par.w_mid_M, par),
        c_old_eligible(p_R, h_M, par, phi=par.phi_EIP_M),
        p_R, par, p_resale_M, p_buy,
    )
    f_HL = _euler_residual(
        c_mid_eligible(p_R, h_HL, par.w_mid_H, par),
        c_old_eligible(p_R, h_HL, par, phi=par.phi_EIP_H),
        p_R, par, p_resale_H, p_buy,
    )
    f_HR = _euler_residual(
        c_mid_HR(p_R, h_HR, par),
        c_old_HR(p_R, h_HR, par),
        p_R, par, p_resale_H, p_buy,
    )
    aggregate = (
        par.omega_VL * h_VL
        + par.omega_M * h_M
        + par.omega_HL * h_HL
        + par.omega_HR * h_HR
    )
    f_mkt = aggregate - par.H_bar
    return np.array([f_VL, f_M, f_HL, f_HR, f_mkt])


@dataclass(frozen=True)
class Stage3V2Equilibrium:
    p_R: float
    h_VL: float
    h_M: float
    h_HL: float
    h_HR: float

    def aggregate_housing(self, par: Stage3V2Params) -> float:
        return (
            par.omega_VL * self.h_VL
            + par.omega_M * self.h_M
            + par.omega_HL * self.h_HL
            + par.omega_HR * self.h_HR
        )


def solve_stage3_v2(
    par: Stage3V2Params,
    *,
    initial_guess: tuple[float, float, float, float, float] | None = None,
) -> Stage3V2Equilibrium:
    """Solve the Stage 3 v2 system for the stationary equilibrium.

    When q_H = 0, omega_HL = 0 and h_HL is unidentified by market
    clearing. We still solve its Euler (which pins h_HL to the same
    value an eligible H agent would choose at zero mass), so the
    result is well-defined and continuous in q_H at 0.
    """
    if initial_guess is None:
        initial_guess = (
            1.2,
            par.H_bar * 0.5,
            par.H_bar * 1.0,
            par.H_bar * 1.2,
            par.H_bar * 1.3,
        )
    sol = root(system_residuals, initial_guess, args=(par,), method="hybr", tol=1e-10)
    if not sol.success:
        raise RuntimeError(f"Stage 3 v2 solver failed: {sol.message}")
    p_R, h_VL, h_M, h_HL, h_HR = sol.x
    return Stage3V2Equilibrium(
        p_R=float(p_R),
        h_VL=float(h_VL),
        h_M=float(h_M),
        h_HL=float(h_HL),
        h_HR=float(h_HR),
    )


# ---- aggregate kappa -------------------------------------------------------


def aggregate_kappa(par: Stage3V2Params, *, ds: float = 1e-4) -> float:
    p_plus = solve_stage3_v2(replace(par, s=par.s + ds)).p_R
    p_minus = solve_stage3_v2(replace(par, s=max(par.s - ds, 0.0))).p_R
    step = (par.s + ds) - max(par.s - ds, 0.0)
    return (p_plus - p_minus) / step


# ---- incidence with lifetime aggregation -----------------------------------


@dataclass(frozen=True)
class IncidenceV2Result:
    """Per-cohort welfare decomposition under timing-game gaming.

    Realised-type welfare uses the same first-order approximation as
    v1: ΔW ≈ direct + dp_R * net_resale_position.

    Lifetime-type capture aggregates HL and HR back into lifetime-H:
        ΔW_lifeH_per_lifeH_agent = q_H * ΔW_HL + (1 - q_H) * ΔW_HR
    """

    s_before: float
    s_after: float
    q_H: float
    p_R_before: float
    p_R_after: float
    dp_R: float
    # per-agent welfare by realised type
    welfare_VL: float
    welfare_M: float
    welfare_HL: float
    welfare_HR: float
    # per-agent welfare aggregated to lifetime type
    welfare_lifeVL: float
    welfare_lifeM: float
    welfare_lifeH: float
    # cohort-total subsidy bill
    subsidy_bill: float
    # share of subsidy bill captured by each lifetime type
    capture_share_lifeVL: float
    capture_share_lifeM: float
    capture_share_lifeH: float


def incidence_v2(
    par_before: Stage3V2Params,
    par_after: Stage3V2Params,
) -> IncidenceV2Result:
    """Decompose welfare change for s_before -> s_after at fixed q_H.

    Requires q_H_before == q_H_after (the gaming rate is a structural
    parameter of the eligibility rule, not co-moved with the subsidy).
    """
    if par_before.s == par_after.s:
        raise ValueError("incidence requires s_before != s_after")
    if par_before.q_H != par_after.q_H:
        raise ValueError("incidence requires q_H_before == q_H_after")
    eq_b = solve_stage3_v2(par_before)
    eq_a = solve_stage3_v2(par_after)
    ds = par_after.s - par_before.s
    dp = eq_a.p_R - eq_b.p_R
    b = par_before.b_elig  # b_elig depends only on q_H, which is fixed

    direct_VL = 0.0
    direct_M = ds * b
    direct_HL = ds * b
    direct_HR = 0.0

    windfall_VL = dp * eq_b.h_VL
    windfall_M = dp * (eq_b.h_M - b)
    windfall_HL = dp * (eq_b.h_HL - b)
    windfall_HR = dp * eq_b.h_HR

    welfare_VL = direct_VL + windfall_VL
    welfare_M = direct_M + windfall_M
    welfare_HL = direct_HL + windfall_HL
    welfare_HR = direct_HR + windfall_HR

    q = par_before.q_H
    welfare_lifeVL = welfare_VL
    welfare_lifeM = welfare_M
    welfare_lifeH = q * welfare_HL + (1.0 - q) * welfare_HR

    # subsidy bill = ds * b * (mass of eligible agents)
    subsidy_bill = ds * b * par_before.eligible_mass

    if subsidy_bill > 0:
        cap_VL = (par_before.omega_VL * welfare_lifeVL) / subsidy_bill
        cap_M = (par_before.omega_M * welfare_lifeM) / subsidy_bill
        cap_H = (par_before.omega_H * welfare_lifeH) / subsidy_bill
    else:
        cap_VL = cap_M = cap_H = 0.0

    return IncidenceV2Result(
        s_before=par_before.s,
        s_after=par_after.s,
        q_H=q,
        p_R_before=eq_b.p_R,
        p_R_after=eq_a.p_R,
        dp_R=dp,
        welfare_VL=welfare_VL,
        welfare_M=welfare_M,
        welfare_HL=welfare_HL,
        welfare_HR=welfare_HR,
        welfare_lifeVL=welfare_lifeVL,
        welfare_lifeM=welfare_lifeM,
        welfare_lifeH=welfare_lifeH,
        subsidy_bill=subsidy_bill,
        capture_share_lifeVL=cap_VL,
        capture_share_lifeM=cap_M,
        capture_share_lifeH=cap_H,
    )
