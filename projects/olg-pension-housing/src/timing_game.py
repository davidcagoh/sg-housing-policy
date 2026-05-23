"""Endogenise q_H — Stage 3 v2's gaming rate — via a timing-cost
distribution over lifetime-H agents.

Setup
-----
Lifetime-H agents differ in their *cost of gaming* the eligibility
rule (taking a sabbatical, deferring a promotion, asking for
unpaid leave, marrying in a low-income year, etc.). The cost
c ~ Uniform[c_lo, c_hi] is private to each agent.

Each H agent compares:

    gain from being eligible := (g_admin + s) * b_elig(q_H)
                                                        (subsidy + BTO discount on BTO units)
    cost of gaming           := c

and games iff gain >= c. Since costs are uniform, the share of H
who game is

    q_H = F( gain ) = clip( (gain - c_lo) / (c_hi - c_lo), 0, 1 )

But `gain` itself depends on q_H through `b_elig(q_H) = ρ / (ω_M + q_H ω_H)`.
So q_H is the fixed point of

    q_H = clip( ( (g + s) ρ / (ω_M + q_H ω_H)  -  c_lo ) / (c_hi - c_lo), 0, 1)

The right-hand side is strictly *decreasing* in q_H (more gamers
dilute b_elig, lowering the marginal benefit), so a unique fixed
point exists in [0, 1] under mild conditions. We solve with
brentq.

What this stage *can* say
-------------------------
- Comparative statics of q_H in s (subsidy size), ω_H (H share),
  and the cost distribution.
- The "subsidies attract more gaming" claim — quantitatively.

What this stage *cannot* say
----------------------------
- The cost distribution is uniform; no microfoundation for the
  range. In a richer model c_lo, c_hi would come from observed
  labour-market frictions.
- No labour-supply response to housing wealth.
- Costs are paid in utils, not in the OLG dollar units. We treat
  the comparison as scalar; integrating the cost into lifetime
  utility is straightforward but doesn't change the fixed-point
  structure.
"""

from __future__ import annotations

from dataclasses import dataclass

from scipy.optimize import brentq

try:
    from stage3_v2_olg import Stage3V2Params
except ImportError:
    from src.stage3_v2_olg import Stage3V2Params


@dataclass(frozen=True)
class TimingGameParams:
    """Distribution of gaming cost across lifetime-H agents.

    c ~ Uniform[c_lo, c_hi]. c is measured in the same dollar units
    as wages — a value of 0.05 means "willing to give up 5 cents
    on a wage of 3.50 to qualify".
    """

    c_lo: float = 0.01
    c_hi: float = 0.20

    def __post_init__(self) -> None:
        if self.c_lo < 0 or self.c_hi <= self.c_lo:
            raise ValueError("require 0 <= c_lo < c_hi")

    def share_gaming(self, gain: float) -> float:
        if gain <= self.c_lo:
            return 0.0
        if gain >= self.c_hi:
            return 1.0
        return (gain - self.c_lo) / (self.c_hi - self.c_lo)


def gain_from_eligibility(par: Stage3V2Params, q_H: float) -> float:
    """Per-agent benefit (in dollar units) of being BTO-eligible.

    Equal to the per-BTO-unit price discount * units received:
    (g_admin + s) * b_elig(q_H). Ignores the resale-price effect
    because that effect is invariant in q_H (proven in Stage 3 v2)
    and accrues regardless of gaming.
    """
    b_elig = par.rho_total / (par.omega_M + q_H * par.omega_H)
    return (par.g_admin + par.s) * b_elig


def equilibrium_q_H(par: Stage3V2Params, tg: TimingGameParams) -> float:
    """Fixed point of q_H = F(gain(q_H))."""
    def residual(q: float) -> float:
        return tg.share_gaming(gain_from_eligibility(par, q)) - q

    # Check corners.
    if residual(0.0) <= 0.0:
        return 0.0
    if residual(1.0) >= 0.0:
        return 1.0
    return float(brentq(residual, 0.0, 1.0, xtol=1e-10))


def equilibrium_marginal_cost(par: Stage3V2Params, tg: TimingGameParams) -> float:
    """The cost-of-gaming faced by the *marginal* (just-indifferent) H agent.

    Useful as a diagnostic — equals the gain at the equilibrium q_H.
    """
    q = equilibrium_q_H(par, tg)
    return gain_from_eligibility(par, q)
