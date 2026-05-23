# Stage 3 — Grant incidence with three income types

> **EIP note.** This writeup assumes no Ethnic Integration Policy
> wedge. EIP is added as a reduced-form parameter in writeup 11;
> the welfare numbers here are valid for the case `tau_EIP = 0`
> only. Activating the calibrated EIP band shaves ~0.4% of W_M
> per cohort and is regressive per unit of housing held.


**Tests:** Claim 3.1 — within-cohort grant capture is non-monotone
in income.
**Status:** model built, equilibrium solved, Claim 3.1 structurally
confirmed at baseline calibration and robust across feasible
ω_M ∈ [0.35, 0.80].

---

## One-sentence result

> At the calibrated three-income-type economy, a 10pp grant
> increase delivers a per-agent welfare gain of (VL, M, H) =
> (+0.008, +0.069, +0.024). **Middle-income wins**: not because
> they receive a bigger price-channel windfall (high-income's
> windfall is larger), but because the direct grant
> (+0.060) lands only on them.

## Model in one paragraph

Three-period OLG with three income types (VL, M, H) and shares
(0.25, 0.50, 0.25). BTO supply ρ_total = 0.30 of housing is
allocated *only* to middle-income agents, with per-M allocation
b_M = ρ_total / ω_M. VL and H are ineligible (VL by income floor,
H by income ceiling). Each type has its own Euler condition; total
housing market clears at a single resale price p_R. System of four
equations solved via `scipy.optimize.root`.

Module: `src/stage3_olg.py`. Driver: `notebooks/05_stage3_incidence.py`.

At baseline (s = 0.12):
- p_R = 1.285
- (h_VL, h_M, h_H) = (0.46, 1.10, 1.33)
- aggregate housing = 1.000 (market clears to 6 decimals)
- aggregate κ = 0.174 (matches Stage 2 single-agent κ at ρ = 0.30 — sanity)

## Incidence of a subsidy increase (s : 0.05 → 0.15)

Per-agent welfare decomposed into direct subsidy and price-channel
windfall:

| Type | Income | h_type | Direct | Windfall | Total |
|---|---:|---:|---:|---:|---:|
| VL | 1.20 | 0.46 | 0.000 | +0.008 | **+0.008** |
| M | 2.00 | 1.10 | +0.060 | +0.009 | **+0.069** |
| H | 3.50 | 1.35 | 0.000 | +0.024 | **+0.024** |

- The Δp_R from the subsidy increase is +0.0174 (κ × Δs = 0.174 × 0.10).
- Total subsidy bill per cohort = ω_M × b_M × Δs = 0.030.
- Sum of per-agent welfare × population shares =
  0.25 × 0.008 + 0.50 × 0.069 + 0.25 × 0.024 = 0.043.
- The 0.013 excess over the subsidy bill is the wealth transfer
  from *next-cohort young buyers* (who will pay the higher p_R)
  to current middle-aged owners.

### Why M wins

Per-agent windfall is roughly proportional to net resale stock
(h_type for VL and H; h_M − b_M for M because BTO units are
demolished, not sold). Magnitudes:

- VL windfall = h_VL · Δp_R = 0.46 × 0.0174 = 0.008
- M windfall = (h_M − b_M) · Δp_R = (1.10 − 0.60) × 0.0174 = 0.009
- H windfall = h_H · Δp_R = 1.35 × 0.0174 = 0.024

H gets the largest windfall in absolute terms because they hold
the most housing. But M alone gets the direct subsidy
(+0.060 = Δs · b_M), which dwarfs the windfall channel.

### Claim 3.1 verdict

> **The non-monotone-in-income capture claim holds**, but the
> mechanism is sharper than "very low priced out, middle captures
> most, high excluded." In our calibration VL is *not* priced
> out — they hold a positive housing stock and capture a small
> windfall — but their *direct* eligibility is zero by
> construction of the eligibility schedule. **All non-monotonicity
> in this model is a direct consequence of the income-tested
> eligibility schedule, not of an affordability floor on VL.**

## Robustness — middle-income population share ω_M

Sweeping ω_M ∈ [0.35, 0.80] (smaller ω_M is infeasible because
b_M > H_bar):

| ω_M | p_R | W_VL | W_M | W_H |
|---:|---:|---:|---:|---:|
| 0.35 | 1.316 | +0.008 | +0.092 | +0.023 |
| 0.50 | 1.285 | +0.008 | +0.069 | +0.024 |
| 0.65 | 1.255 | +0.008 | +0.056 | +0.024 |
| 0.80 | 1.224 | +0.009 | +0.049 | +0.025 |

W_VL < W_H < W_M holds **for all feasible ω_M**. M wins by a
larger margin when ω_M is small (fewer M agents share the same
total grant pool → bigger per-M allocation). H's welfare is
nearly invariant to ω_M (windfall driven by h_H, which is set by
H's own Euler — barely moves with composition).

Figure: `notebooks/figures/05_stage3_incidence_vs_omegaM.png`.

## What this stage *can* say

1. **Structural confirmation of Claim 3.1.** Under any plausible
   composition (ω_M ≥ 0.35), middle-income captures more per agent
   than either tail.
2. **Decomposition of incidence into direct vs windfall.** Direct
   capture is the dominant channel for M; windfall is the only
   channel for VL and H, scaled by their housing holdings.
3. **High-income captures a meaningful share of grant value
   indirectly.** Per-agent windfall to H is ~3× the per-agent
   windfall to VL, despite both being officially ineligible.
   "Ineligibility" is not "no capture" once the price channel is
   included.
4. **κ is composition-invariant.** Aggregate κ = 0.174 = 0.95 ×
   ρ_total holds across ω_M values, confirming the Stage 2
   structural result.

## What this stage *cannot* say

1. **BTO take-up is exogenous.** All M agents receive their
   allocation; the timing-game caveat from `RESEARCH-QUESTIONS.md`
   (high-income couples gaming eligibility through transient low-
   income windows) is not modelled. Stage 3 v2.
2. **No affordability floor on VL.** VL is priced out of BTO by
   eligibility, not by inability to afford the BTO premium. A
   genuine "priced-out floor" mechanism would require an
   additional constraint on h_VL ≥ 0 and possibly liquidity
   constraints on the middle-age budget.
3. **Income distribution is exogenous.** No labour-market response
   to housing wealth changes.
4. **Within-type heterogeneity ignored.** All M agents have
   identical h_M; in reality even within an income band, wealth
   and housing decisions vary widely.

## What sharpens this next

Ordered by value-per-effort:

1. **Endogenous BTO take-up + timing game.** M agents face a
   stochastic income shock and choose application timing. High
   types whose income is *currently* below the ceiling but
   *expected* to rise have an option to apply early. This is the
   timing-game caveat written into the model. Tests whether
   observed incidence by current income overstates lifetime-income
   capture.
2. **Add a genuine affordability floor on VL.** Currently VL is
   excluded by policy, not by inability to afford. A second income
   constraint (require c_VL_mid > 0 even at BTO premium) would
   give the "priced out at the bottom" leg of Phang/Chua's
   non-monotone claim its own mechanism.
3. **Within-type heterogeneity at M.** A continuous income
   distribution within M would reveal which sub-segment of
   middle-income captures the most.
4. **Stage 4 — intervention frontier.** With Stage 3 incidence in
   hand, intervention scenarios (sovereign top-up, CPF de-linking,
   primary-market caps) can be scored per-type. This is where the
   user's deep-dive backlog on parliament/manifesto proposals
   plus a graph-theoretic or mechanism-design reframing belongs
   (see `wiki/scope-and-style.md`).

## Decision

- **Stage 3 v1 built and Claim 3.1 confirmed.** Ready to extend.
- **Recommended next step: Stage 3 v2 with endogenous BTO take-up
  and a timing-game extension.** Resolves the most-flagged
  caveat in `RESEARCH-QUESTIONS.md`.
- **Alternative: jump to Stage 4.** Stage 3 v1 is enough to start
  scoring policy interventions in incidence terms.

---

## Reproducibility

- Code: `src/stage3_olg.py`
- Driver: `notebooks/05_stage3_incidence.py`
- Figure: `notebooks/figures/05_stage3_incidence_vs_omegaM.png`
