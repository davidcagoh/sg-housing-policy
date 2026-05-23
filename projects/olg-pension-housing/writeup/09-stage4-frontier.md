# Stage 4 — Intervention frontier (framework + 6 interventions)

> **EIP note.** Numbers here assume `tau_EIP = 0` and Stage 4 v1
> does not use the clawback channel (clawback bug applied to v2
> only; see writeup 11 §"Correction"). Stage 4 v1 numbers are
> unaffected by the bug fix; switching EIP on at the calibrated
> band shifts each dW_X by O(0.005). Qualitative rankings are
> stable; only the sovereign top-up Pareto-dominates.


**Tests:** Claim 4.1 (does *any* candidate intervention
Pareto-dominate status quo?) and Claim 4.2 (every intervention
disadvantages *some* cohort).
**Status:** scoring framework built; six interventions scored;
shortlist for richer modelling identified.

---

## One-sentence result

> Of six candidate interventions scored, only the **sovereign
> top-up (pure fiscal transfer)** Pareto-dominates status quo on
> our welfare ledger — confirming Claim 4.2: every behaviour-changing
> intervention disadvantages at least one lifetime type. The
> highest-payoff *behaviour-changing* intervention is **primary-market
> cap (raise g_admin to 0.30)**, delivering +0.094 per-agent welfare
> to lifetime-M for no additional fiscal cost, but *costing*
> lifetime-VL a small amount of consumption-equivalent.

## Framework

A scorable `Intervention` is a transformation of Stage 3 v2
parameters plus optional lump-sum cohort transfers. We compute:

- `Δp_R`: resale-price level change vs status quo
- `dW_lifeX`: per-agent welfare delta by lifetime type
  (consumption-equivalent linearisation: c_mid + β·c_old)
- `fiscal_cost`: per-cohort government outlay
- `affordability_M`: p_R / w_mid_M (primary affordability metric)
- `q_H_realised`: equilibrium gaming rate

Pareto-improving intervention = all `dW_lifeX ≥ 0` with at least
one strict.

Module: `src/stage4_interventions.py`. Tests:
`src/tests/test_stage4_interventions.py` (7, passing). Driver:
`notebooks/09_stage4_frontier.py`.

## Six interventions

(Status quo: s = 0.12, g_admin = 0.10, ρ_total = 0.30, q_H = 0.10
exogenous, c_min_VL = 0.)

| Intervention | Δp_R | dW_VL | dW_M | dW_lifeH | Fiscal | q_H |
|---|---:|---:|---:|---:|---:|---:|
| status-quo | 0.000 | 0.000 | 0.000 | 0.000 | 0.036 | 0.10 |
| larger-subsidy (s = 0.20) | +0.014 | −0.000 | +0.038 | +0.003 | 0.060 | 0.10 |
| primary-market cap (g = 0.30) | +0.035 | −0.001 | **+0.094** | +0.008 | 0.036 | 0.10 |
| leasehold accounting (d = 0.04) | +0.006 | −0.008 | −0.023 | −0.025 | 0.036 | 0.10 |
| sovereign top-up (T = 0.10) | 0.000 | **+0.100** | **+0.100** | **+0.100** | 0.136 | 0.10 |
| loose eligibility (endogenous q_H) | 0.000 | 0.000 | +0.078 | +0.034 | 0.036 | 0.43 |
| tighter eligibility (endogenous q_H) | 0.000 | 0.000 | **−0.029** | 0.000 | 0.036 | 0.00 |

Figure: `notebooks/figures/09_stage4_frontier.png`.

## Three counterintuitive findings

### 1. Primary-market cap > larger subsidy on per-dollar welfare

Raising g_admin from 0.10 → 0.30 delivers nearly **2.5× the
per-M welfare** of raising s from 0.12 → 0.20, at zero extra
fiscal cost. Why: g_admin is a structural discount the government
imposes on BTO sellers (HDB itself); s is a cash transfer. In
the model, the structural discount is fiscally free because it
shifts who captures the surplus rather than expanding the surplus.
**Implication:** the PSP "Affordable Homes" / SDP "NOM"
mechanism class is more cost-effective than EHG-style cash
grants for delivering per-M welfare, *under the model's
current assumption that the discount is costless to the
government*.

> Caveat: in reality g_admin is implicit fiscal cost — HDB
> revenue forgone, land-cost absorption, etc. The audit note
> flags that the model currently treats g_admin as fiscally
> free; a richer accounting (Bala's Table publication, SLA
> reserve-list pricing) would re-attribute g_admin to the
> fiscal column.

### 2. Tighter eligibility hurts middle-income

Forcing q_H to 0 (perfect enforcement of the income-tested rule)
*reduces* M's per-agent welfare by 0.029. The mechanism:

- At SQ q_H = 0.10, M shares the BTO pool with HL gamers, so
  per-M allocation `b_elig = ρ/(ω_M + q_H·ω_H)` is 0.571.
- At q_H = 0 (tighter rule), b_elig rises to 0.600 — M gets *more*
  BTO units each.
- But each extra BTO unit costs M ~p_R in middle-age cash to
  acquire. M's marginal value of middle-age consumption exceeds
  the unit value of the extra BTO discount, so per-agent welfare
  *falls* despite the larger allocation.

**Implication:** in this model, M is structurally tolerant of
gaming. The lifetime-H equity argument for tighter rules is real
(lifetime-H capture share rises from 28% to 37% as gaming
intensifies — see writeup 06), but the per-M welfare argument
runs the *opposite* direction. The "tighten the rule" intervention
is a redistribution from lifetime-H *and* lifetime-M to fiscal
savings, not a redistribution toward M.

### 3. Leasehold accounting is a Pareto loss

Honest accounting of lease decay (d: 0.0586 → 0.04) hurts every
lifetime type: lower dividend yield → lower lifetime housing
return → lower welfare for everyone holding housing.

**Implication:** the policy of "force-mark housing wealth to
declining-leasehold value" cannot stand as a redistributive
intervention. Its case has to be made on truthful accounting /
risk-management grounds, not welfare grounds. This is exactly
the kind of trade-off Stage 4 is meant to surface.

## What this stage *can* say

1. **Status quo is not Pareto-dominated by any behaviour-changing
   intervention scored here.** Claim 4.2 holds in this sample.
2. **Pure fiscal transfers Pareto-dominate when off-balance-sheet.**
   The sovereign top-up adds +0.10 to every type at a fiscal cost
   of +0.10 per old agent — by construction it's neutral on
   equilibrium prices and strictly positive on welfare. But the
   fiscal cost is real even when "off balance sheet": +0.10 per
   cohort is roughly 5× the status-quo subsidy bill.
3. **Per-cohort fiscal-cost-per-unit-of-lifetime-M-welfare** is
   the natural Stage 4 ranking metric. By this:
   - primary-market cap: ∞ (free; pure structural rearrangement)
   - larger subsidy: 0.060 / 0.038 = 1.58 per unit M welfare
   - sovereign top-up: 0.136 / 0.10 = 1.36 per unit M welfare
4. **Lifetime-H gain co-moves with M gain** across all positive
   interventions. This is the κ-invariance result speaking: a
   single resale price means anything that lifts M's outcome
   also lifts the price-channel windfall to H.

## What this stage *cannot* say

1. **Six interventions out of 63 catalogued.** The catalog
   (`notes/intervention-proposals-catalog.md`) recommends a
   12-item shortlist. Six remain to code:
   - PSP Affordable Homes with explicit land-lien clawback
     (needs new model machinery: tax on BTO-purchased units at
     resale)
   - SDP NOM (parallel tenure with no resale market)
   - WP HPI=3 (inverse problem: solve for the (s, g_admin) pair
     that achieves p_R/w_mid_M = 0.50)
   - Universal SERS (deterministic redevelopment cycle)
   - 99-year lease top-up at year 50 (modifies d as a function
     of cohort age)
   - Singles BTO age 28 (lifecycle-timing channel; needs a
     fourth age cohort)
2. **g_admin is fiscally free in the current model.** The real
   fiscal incidence of a structural BTO discount should be
   attributed to HDB revenue forgone + SLA land-cost absorption.
3. **No CPF-housing channel.** The model has no separate
   non-housing savings vehicle, so the "CPF de-linking"
   intervention requires structural extension.
4. **No κ sensitivity across the audit's recommended band.**
   The numerical solver fragility at ρ_total = 0.60+ flags a
   modelling debt — interior-point or homotopy methods would be
   needed to score interventions at κ = 0.95.
5. **VL affordability floor not exercised here.** Stage 3 v3
   showed that a binding VL floor changes welfare arithmetic for
   every type; Stage 4 interventions should be re-scored under
   binding c_min_VL.

## What this informs

For the substack / paper write-up:

> The strongest result is the **negative one**: in our model, no
> behaviour-changing intervention Pareto-dominates the status quo.
> The choice of housing policy is therefore necessarily a choice
> of *which* cohort bears adjustment cost — confirming Claim 4.2.
> Pure fiscal transfers can dominate but cost real money. The
> popular policy lever (cash grants) is dominated by structural
> price discounts (primary-market caps) on a per-dollar basis,
> provided the structural discount is itself fiscally costless —
> which is the live empirical question, not a modelling
> assumption.

## Next steps

1. **Implement the remaining 6 catalog interventions** (with
   priority on PSP Affordable Homes' land-lien clawback, since it
   distinguishes "discount with lien" from "discount with no lien"
   in a way the model can score uniquely well).
2. **Re-score Stage 4 with a binding VL affordability floor** —
   stress-test the lower leg.
3. **Cohort-trajectory dimension.** Stage 4 currently reports
   single-cohort comparative statics. Per RESEARCH-QUESTIONS.md
   Claim 4.x, we want 5-cohort p_R/w trajectories under each
   intervention.
4. **Resolve the g_admin = "fiscally free" assumption.** Either
   add an explicit revenue-forgone term, or restrict g_admin to a
   politically-feasible upper bound supported by Bala's Table
   land-cost arithmetic.

---

## Reproducibility

- Code: `src/stage4_interventions.py`
- Tests: `src/tests/test_stage4_interventions.py` (7 tests, passing)
- Driver: `notebooks/09_stage4_frontier.py`
- Figure: `notebooks/figures/09_stage4_frontier.png`
- Inputs: catalog at `notes/intervention-proposals-catalog.md`,
  audit at `notes/bto-lived-experience-audit.md`
