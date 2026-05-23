# Stage 3 v3 — VL affordability floor

> **EIP note.** Numbers here assume `tau_EIP = 0`. With EIP on at
> the calibrated band (writeup 11), VL takes an additional welfare
> hit per unit of housing that *compounds* with the squeeze
> identified here — the lower-leg story of Phang's claim gets
> sharper teeth when EIP is honestly modelled.


**Tests:** the "priced out at the bottom" leg of Phang's non-monotone
claim — does it survive once VL is excluded by *affordability*
(consumption floor) rather than by *policy* (eligibility schedule)?
**Status:** model built, binding-point identified, equilibrium
consequences mapped.

---

## One-sentence result

> Adding a VL middle-age consumption floor c_min_VL binds at
> ~0.61 (baseline w_mid_VL = 1.20). As the floor tightens from 0.65
> to 1.05, VL housing falls 70% (h_VL: 0.43 → 0.13), M and H absorb
> the freed-up stock, and **p_R falls 0.11**. Affordability
> exclusion of VL is therefore *deflationary* for the resale market
> — a counterintuitive result that complicates the welfare reading
> of "priced out at the bottom."

## Model in one paragraph

Stage 3 v2 extended with a KKT consumption floor on VL's middle-age
budget:

    c_mid_VL = w_mid_VL - p_R · h_VL ≥ c_min_VL

If unconstrained Euler gives c_mid_VL > c_min_VL the floor is slack
and the v2 system holds. If the floor binds, h_VL is pinned at
(w_mid_VL − c_min_VL) / p_R and we solve a 4-equation system (FOC_M,
FOC_HL, FOC_HR, market clearing) for (p_R, h_M, h_HL, h_HR).
Setting c_min_VL = 0 reproduces v2 exactly.

Module: `src/stage3_v3_olg.py`. Driver: `notebooks/07_stage3v3_vl_floor.py`.
Tests: `src/tests/test_stage3_v3_olg.py` (6, all passing).

## VL floor sweep at q_H = 0, s = 0.12

| c_min_VL | p_R | h_VL | h_M | h_HR | c_mid_VL | binding |
|---:|---:|---:|---:|---:|---:|:---:|
| 0.00 | 1.2852 | 0.457 | 1.105 | 1.333 | 0.6126 | no |
| 0.60 | 1.2852 | 0.457 | 1.105 | 1.333 | 0.6126 | no |
| 0.65 | 1.2741 | 0.432 | 1.112 | 1.345 | 0.6500 | **yes** |
| 0.75 | 1.2444 | 0.362 | 1.131 | 1.376 | 0.7500 | yes |
| 0.85 | 1.2147 | 0.288 | 1.151 | 1.410 | 0.8500 | yes |
| 0.95 | 1.1850 | 0.211 | 1.172 | 1.445 | 0.9500 | yes |
| 1.05 | 1.1553 | 0.130 | 1.194 | 1.482 | 1.0500 | yes |

Figure: `notebooks/figures/07_stage3v3_vl_floor_sweep.png`.

## Three findings

1. **Floor binds at ~0.61** (≈ 51% of w_mid_VL = 1.20). Below this,
   the model is identical to v2.

2. **VL is displaced linearly past the binding point.** Each
   0.05 rise in c_min_VL costs VL ~0.038 units of housing — VL is
   pushed toward h ≈ 0 only at c_min ≈ 1.10.

3. **p_R falls as VL is squeezed out.** Counterintuitive: a tighter
   affordability constraint on the *poorest* households is
   *deflationary* for the resale market. Mechanism: housing demand
   is more concave in income than housing supply (aggregate H_bar
   fixed); pushing VL out of housing reallocates the stock to
   higher-income types whose marginal utility of housing is lower
   per unit, depressing the price needed to clear the market.

## Implication for Claim 3.1

The original Phang/Chua framing — "VL priced out at the bottom" —
implicitly assumes that excluding VL from housing makes them
strictly worse off. In our model, the *price-channel* response
runs the opposite direction: at a binding floor, p_R falls, so
*every* surviving housing position (M, HL, HR) loses some wealth.
The welfare arithmetic of squeezing VL is therefore:

- VL: gives up housing wealth; gains consumption floor.
- M, H: lose price-channel wealth; gain housing stock (re-priced).
- Future young buyers: pay lower p_R — benefit.

The Stage 4 intervention frontier should score "VL affordability
support" interventions on this full ledger, not just on VL welfare.

## What this stage *can* say

- The binding point of a VL affordability floor under the
  current calibration (~0.61).
- The direction and magnitude of the price-channel response
  (negative, ~0.11 over the full sweep).
- Which lifetime types absorb VL's vacated stock (M takes ~26%,
  H types take the rest, weighted to HR).

## What this stage *cannot* say

- No rental market — VL's outside option is implicitly
  "consume housing services from nowhere" (i.e. no housing).
  A rental sector with rent r_R < p_R · (d / p_R) would change
  VL's outside option meaningfully.
- The floor is calibrated, not estimated. Mapping c_min_VL to
  Singaporean subsistence consumption budgets needs a separate
  data pull (DOS Household Expenditure Survey).
- No borrowing market — VL cannot smooth consumption against
  future income.

## What this informs

Stage 4 must score affordability interventions on the *system*
welfare ledger, not just on VL. Any intervention that pushes a VL
agent into housing (e.g. enhanced grants conditional on income
floor) raises p_R via demand — a redistribution from M/H/future-young
to VL, not a free policy lunch.

---

## Reproducibility

- Code: `src/stage3_v3_olg.py`
- Tests: `src/tests/test_stage3_v3_olg.py` (6 tests, passing)
- Driver: `notebooks/07_stage3v3_vl_floor.py`
- Figure: `notebooks/figures/07_stage3v3_vl_floor_sweep.png`
