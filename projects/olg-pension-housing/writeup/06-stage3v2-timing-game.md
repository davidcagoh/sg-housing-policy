# Stage 3 v2 — Endogenous take-up and the timing game

> **EIP note.** Numbers here assume `tau_EIP = 0`. The reduced-form
> EIP wedge added in writeup 11 changes welfare aggregates by
> O(0.4%) but leaves q_H comparative statics qualitatively
> unchanged; gaming-rate magnitudes still hold to within ~1pp.


**Tests:** the timing-game caveat to Claim 3.1 — does gaming of the
income-tested eligibility rule shift grant capture from lifetime-M
to lifetime-H, even when the *current-income* eligibility rule is
strictly enforced?
**Status:** model built, equilibrium solved, capture-shift confirmed.

---

## One-sentence result

> At a gaming rate of q_H = 0.20 (one in five lifetime-high-income
> households is eligible by realised income at application), lifetime-H
> per-agent capture rises from +0.024 (v1, no gaming) to +0.034 — a
> 40% gain — while lifetime-M's per-agent capture falls from +0.069
> to +0.064. Capture by the *lifetime*-H group goes from 20% of the
> subsidy bill to 28%. Non-monotone-in-income still holds
> (VL < H < M) but the gap narrows.

## What changed from v1

v1 conflated "middle-income today" with "middle-income for life" —
all M agents got their BTO allocation exogenously, and there was no
realised-income state for H. v2 splits lifetime-H into two realised
sub-types:

- **HL ("lottery-eligible H")**: realised middle-age income is
  transiently low, so they pass the income ceiling. Mass `q_H · ω_H`.
  Receives BTO allocation `b_elig`.
- **HR ("regular H")**: realised income is above ceiling. Mass
  `(1 - q_H) · ω_H`. No BTO.

BTO supply ρ_total is split *evenly across all eligible agents*
(M + HL):

    b_elig(q_H) = ρ_total / (ω_M + q_H · ω_H)

so as q_H rises, b_elig falls — gaming dilutes M's allocation
without reducing the total subsidy bill.

Module: `src/stage3_v2_olg.py`. Driver: `notebooks/06_stage3v2_timing.py`.
At q_H = 0 the model collapses to v1 exactly (covered by test
`test_collapses_to_v1_at_qH_zero`).

## Equilibrium across q_H

| q_H | p_R | b_elig | h_VL | h_M | h_HL | h_HR | agg κ |
|----:|----:|------:|-----:|-----:|------:|------:|------:|
| 0.00 | 1.2852 | 0.6000 | 0.457 | 1.105 | 1.676 | 1.333 | 0.1744 |
| 0.10 | 1.2852 | 0.5714 | 0.457 | 1.089 | 1.660 | 1.333 | 0.1744 |
| 0.20 | 1.2852 | 0.5455 | 0.457 | 1.074 | 1.645 | 1.333 | 0.1744 |

Two structural invariances to note:

1. **p_R is invariant in q_H** at fixed s. Gaming reshuffles *who*
   holds housing, but the aggregate demand function for housing is
   unchanged at this margin. h_HR (non-gaming H types) is identical
   to v1 h_H, and h_M + h_HL clear the remaining supply.
2. **Aggregate κ is invariant in q_H** at 0.1744 = 0.95 · ρ_total.
   The Stage 2 structural law `κ ≈ 0.95 · ρ` continues to hold under
   gaming. *Gaming changes the distribution of capture, not the
   capitalisation rate.* This is the cleanest analytic result of v2.

## Incidence of s : 0.05 → 0.15 across q_H

| q_H | b_elig | Δp_R | W_lifeVL | W_lifeM | W_lifeH | cap_M | cap_H |
|---:|------:|-----:|--------:|-------:|-------:|-----:|-----:|
| 0.00 | 0.600 | +0.0174 | +0.0080 | **+0.0687** | +0.0235 | 1.14 | 0.20 |
| 0.05 | 0.585 | +0.0174 | +0.0080 | +0.0673 | +0.0262 | 1.12 | 0.22 |
| 0.10 | 0.571 | +0.0174 | +0.0080 | +0.0660 | +0.0287 | 1.10 | 0.24 |
| 0.20 | 0.545 | +0.0174 | +0.0080 | +0.0636 | +0.0335 | 1.06 | 0.28 |
| 0.30 | 0.522 | +0.0174 | +0.0080 | +0.0615 | +0.0379 | 1.02 | 0.32 |

`cap_*` is the share of the cohort subsidy bill captured by each
*lifetime* income group. The figures exceed 1.0 because subsidies
also reroute price-channel transfers from the next-cohort young
buyers (who will pay the higher p_R) to current owners — total
"capture" sums to more than the fiscal cost.

Figure: `notebooks/figures/06_stage3v2_capture_vs_qH.png`.

### What moves and why

- **VL's welfare is completely unmoved by q_H.** VL never has BTO
  access, and aggregate p_R is invariant in q_H, so windfall = h_VL ·
  Δp_R is constant.
- **M's per-agent welfare falls by 0.0072 (~10%)** as q_H goes
  0 → 0.30. This is the direct-grant dilution effect: `b_elig` shrinks
  from 0.600 to 0.522.
- **H's per-agent welfare rises by 0.0144 (+61%)**. The driver is the
  conditional probability of receiving a grant — averaged across HL
  (gets direct subsidy) and HR (only price-channel windfall),
  per-lifetime-H-agent capture climbs roughly linearly in q_H.
- **Capture share of the subsidy bill** shifts from
  (M, H) = (1.14, 0.20) at q_H = 0 to (1.02, 0.32) at q_H = 0.30 —
  a 12-pp transfer of capture from lifetime-M to lifetime-H.

## Claim 3.1 verdict under gaming

> Non-monotone-in-income capture (VL < H < M) survives plausible
> gaming rates. But the *quantitative* gap between M and H narrows
> sharply: at q_H = 0.30, the per-agent H/M ratio is 0.62 versus
> 0.34 at q_H = 0. Any empirical attempt to estimate incidence from
> *current* income deciles will systematically understate the share
> of grants flowing to high-lifetime-income households.

This is the model contribution v2 was built for: it gives a
mechanical answer to the timing-game caveat from
`RESEARCH-QUESTIONS.md` — gaming does not break the non-monotone
claim, but it shifts the magnitude.

## What this stage *can* say

1. **Structural decomposition** of who captures the grant by *lifetime*
   income, given a behavioural gaming rate q_H.
2. **The Stage 2 law `κ = 0.95 · ρ` is robust to gaming.** Aggregate
   capitalisation is set by supply ρ alone, independent of how that
   supply is distributed across the eligible pool.
3. **An identifiable wedge** between estimated incidence on observed
   current-income decile vs true lifetime-income incidence:
   approximately `q_H · ω_H · (W_HL − W_HR)` of grant value attributed
   in current-income data to "middle income" actually accrues to
   lifetime-high households.

## What this stage *cannot* say

1. **q_H is exogenous.** It is treated as a behavioural parameter of
   the eligibility rule, not derived from an optimal-stopping problem
   on a stochastic income path. The next refinement is to make q_H
   the equilibrium outcome of a timing decision with explicit costs
   (application moratoria, sabbatical income loss, marriage timing).
2. **Allocation is uniform across all eligible.** In Singapore's BTO
   reality, allocation is by ballot with priority schemes (First-Timer,
   married-with-children, proximity to parents). v2 uses a uniform
   share `b_elig` for all eligible. A priority-weighted draw is a
   tractable extension.
3. **No VL affordability floor.** Same caveat as v1: VL is excluded
   by policy, not by inability to afford the BTO premium.
4. **Single resale price.** No flat type, no mature/non-mature
   distinction. The Singaporean lived-experience literature
   (`notes/bto-lived-experience-audit.md`) flags this as a major
   abstraction — see that note for the model-component-by-realism
   audit.
5. **No queue / wait time.** BTO allocation is instantaneous in the
   model; real-world 4–6-year waits and ballot failure rates are
   not represented.

## What sharpens this next

Ordered by value-per-effort:

1. **Endogenise q_H via optimal stopping.** Give H agents a stochastic
   income path and an application choice with a cost. The
   "willingness to take a transient low-income window" should depend
   on the size of the subsidy `s` and the strictness of the
   eligibility ceiling. This will introduce a feedback channel:
   bigger subsidies attract more gaming.
2. **Priority-weighted allocation.** Replace uniform `b_elig` with a
   weighted draw favouring first-timer M agents. Tests how
   priority schemes interact with gaming.
3. **Stage 4 — intervention frontier.** With v2 incidence in hand,
   score candidate interventions on lifetime-income capture, not
   just current-income capture. The natural Stage 4 question:
   "which intervention reduces grant capture by lifetime-H households
   for the same total subsidy bill?"
4. **VL affordability floor.** Add a liquidity constraint that
   excludes some VL by budget rather than by policy. Sharper test
   of the "priced-out-at-the-bottom" leg.

## Decision

- **Stage 3 v2 built; timing-game caveat closed structurally.**
- **Recommended next: Stage 4 intervention frontier**, scored on
  lifetime-income capture (not current-income). Endogenising q_H is
  valuable but lower-leverage than scoring interventions.
- **Audit note**: a parallel `notes/bto-lived-experience-audit.md`
  is being compiled to cross-check model assumptions against
  Singaporean discourse (Reddit r/singapore, ST/CNA, blogs). Review
  before opening Stage 4.

---

## Reproducibility

- Code: `src/stage3_v2_olg.py`
- Tests: `src/tests/test_stage3_v2_olg.py` (14 tests, all passing)
- Driver: `notebooks/06_stage3v2_timing.py`
- Figure: `notebooks/figures/06_stage3v2_capture_vs_qH.png`
