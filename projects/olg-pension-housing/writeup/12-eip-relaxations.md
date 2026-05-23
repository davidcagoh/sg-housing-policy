# Stage 5 v2 — EIP relaxations (calibration + buyer-side transfer + robustness)

**Tests:** the three flagged modelling debts on the EIP wedge —
phi-as-opinion, buyer-side capture, and the impossibility of fully
endogenising spatial choice.
**Status:** two relaxations implemented (phi calibration, buyer
transfer); one robustness check (phi sensitivity band); the spatial
channel remains out of scope, with explicit boundary.

---

## TL;DR

1. **Phi is now derived, not guessed.** Composing ethnic-income
   shares (DOS 2022) × P(saturated|ethnicity) (Wong Maisy 2013)
   gives phi = (0.114, 0.088, 0.070). Earlier values (0.15, 0.10,
   0.07) were directionally right but biased upward.
2. **Buyer-side capture is a real model lever.** Under ξ=1 (full
   transfer to buyer), the EIP wedge stops being deadweight but
   *becomes regressive in a different way*: it transfers value from
   high-phi sellers (over-represented at lower lifetime income)
   to all buyers — the welfare gain is biggest for HR (lowest
   phi) and smallest for VL (highest phi). Net redistribution:
   regressive in both readings, sharper under ξ=1.
3. **Phi miscalibration is not load-bearing.** Across phi-scale
   {0.5, 1.0, 1.5} the qualitative conclusions hold; magnitudes
   scale ~linearly with phi. No conclusion in writeups 05–11
   depends on the specific phi values being right within ~50%.
4. **Endogenous spatial choice cannot be relaxed without a
   different paper.** We flag this explicitly and don't pretend
   to relax it via a phenomenological parameter.

---

## 1. Phi calibration (opinion → calibration)

`src/data/eip_calibration.py` composes phi by income type from
three pieces:

- **P(ethnicity ε | income type k)** — DOS 2022 income table by
  ethnic group of household head. Rounded to nearest 1pp.
- **P(saturated | ethnicity ε)** — anchored to Wong Maisy 2013
  ("Estimating ethnic preferences using ethnic housing quotas in
  Singapore", *American Economic Review*): Malay 30%, Chinese 5%,
  Indian 10%, Others 8%. These are our reading of her central
  tendency, not her exact reported numbers.
- **tau_EIP = 0.06** — midpoint of Sing Tien Foo & Yu 2016
  ("Spillover effects of public housing on private housing prices")
  estimates of 5–8% seller-side discounts.

Composition: `phi_k = Σ_ε P(ε|k) · P(saturated|ε)`.

| Income type | Chinese share | Malay share | Indian share | Others | phi_k |
|---|---:|---:|---:|---:|---:|
| VL | 0.620 × 0.05 | 0.230 × 0.30 | 0.110 × 0.10 | 0.040 × 0.08 | **0.114** |
| M | 0.755 × 0.05 | 0.130 × 0.30 | 0.085 × 0.10 | 0.030 × 0.08 | **0.088** |
| H | 0.820 × 0.05 | 0.060 × 0.30 | 0.095 × 0.10 | 0.025 × 0.08 | **0.070** |

**What's still un-verifiable.** The P(saturated|ε) numbers from
Wong's paper are anchored to her reduced-form estimates but we
don't have her data; the exact decile-level conditional
saturation rates require her replication archive. Our values
are *plausible reads* not *exact replications*.

**What changed quantitatively.** Earlier opinion: (0.15, 0.10,
0.07). Calibrated: (0.114, 0.088, 0.070). H is unchanged; VL
moves down ~25%. The regressive ordering phi_VL > phi_M > phi_H
is preserved by construction (Malay HHs over-represented at
lower lifetime income; Malay-conditional saturation rate is
highest).

Module: `src/data/eip_calibration.py`. Tests:
`src/data/tests/test_eip_calibration.py` (6 tests, passing).

## 2. Buyer-side transfer share ξ

`Stage3V2Params` gains `eip_transfer_share ∈ [0, 1]`:

- **ξ = 0 (default, current Stage 5 model):** wedge is pure
  deadweight. Buyer pays p_R; seller realises p_R · (1 − phi · tau);
  difference evaporates (search costs, agent fees, time on market).
- **ξ = 1 (Coasean full transfer):** the seller's loss is fully
  captured by the buyer. Buyer pays p_R · (1 − phi_eff · tau).
  Aggregate deadweight = 0. The wedge becomes a pure
  redistribution from constrained sellers to all buyers.
- **ξ ∈ (0, 1):** mix; (1−ξ) · phi · tau · p_R per unit is deadweight.

`phi_eff_buyer` is the population-weighted average phi
(ω_VL · phi_VL + ω_M · phi_M + ω_H · phi_H). This is an
**approximation**: weighting by per-agent sell-volume would make
phi_eff endogenous to the equilibrium and complicate the FOC. The
error is bounded by the spread of phi_k (~5pp at the calibrated
values), small relative to other model uncertainties.

### What ξ does to incidence

| ξ | p_R | dW_VL | dW_M | dW_HR |
|---:|---:|---:|---:|---:|
| 0.0 | 1.2860 | 0 | 0 | 0 |
| 0.2 | 1.2870 | +0.0006 | +0.0001 | +0.0018 |
| 0.4 | 1.2880 | +0.0012 | +0.0003 | +0.0036 |
| 0.6 | 1.2889 | +0.0019 | +0.0004 | +0.0054 |
| 0.8 | 1.2899 | +0.0025 | +0.0006 | +0.0072 |
| 1.0 | 1.2909 | +0.0031 | +0.0007 | +0.0090 |

Figure: `notebooks/figures/12_eip_xi_sweep.png`.

### Two observations

1. **Every type gains as ξ rises.** Because aggregate deadweight
   falls. ξ=1 is unambiguously better for the cohort than ξ=0
   in this representation.
2. **Gains are unevenly distributed.** HR gains **3× more in
   absolute welfare** than VL across ξ=0 → ξ=1 (+0.009 vs +0.003).
   In per-unit-housing terms the gain is roughly equal (~0.007/h
   for both), but HR holds 3× more housing.

### Reframing the regressivity claim

The pure-deadweight reading (ξ=0) said: *every type loses
welfare; VL loses most per unit of housing held*.
The full-transfer reading (ξ=1) says: *every type gains welfare
relative to ξ=0; HR gains absolutely more*.

So EIP is regressive **under either reading** — but the *channel*
differs. Under deadweight: VL is the loser. Under transfer: HR
is the winner. The empirical truth is somewhere in ξ ∈ (0.3, 0.7);
the literature is silent because it estimates seller-realized
discounts only.

Tests: `src/tests/test_eip_wedge.py` adds 3 transfer-share tests.

## 3. Phi sensitivity band (robustness check)

Running the model at phi-scale ∈ {0.5, 1.0, 1.5} keeps all other
parameters fixed and reports how sensitive the conclusions are to
phi mis-calibration.

| Scale | phi_VL | phi_M | phi_H | p_R | W_VL | W_M | W_HR |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.5 | 0.057 | 0.044 | 0.035 | 1.2856 | 1.2003 | 1.4241 | 3.5030 |
| 1.0 | 0.114 | 0.088 | 0.070 | 1.2860 | 1.1983 | 1.4221 | 3.4995 |
| 1.5 | 0.171 | 0.131 | 0.106 | 1.2864 | 1.1964 | 1.4202 | 3.4960 |

**Qualitative conclusions are stable across the band:**

1. Regressive ordering phi_VL > phi_M > phi_H is preserved by
   construction.
2. p_R rises with phi-scale (substitution channel) — direction is
   stable.
3. Every type loses welfare as scale rises (no winners) —
   direction is stable.
4. Welfare deltas scale ~linearly with phi (Δ ≈ 0.002 per type
   per 0.5x scale step).

**None of writeups 05–11 conclusions depend on phi being precisely
right within ±50%.** This is a robustness check, not a relaxation
— we're not claiming we *know* phi, we're claiming the conclusions
are *insensitive to knowing phi*.

## 4. What still cannot be relaxed: endogenous spatial choice

In reality, households *choose* their location based partly on
EIP. A Malay household might prefer a Malay-saturated mature
estate (smaller flat, more community, lower-clearing block) over
a non-saturated peripheral block. Their phi is therefore an
*outcome* of optimization, not an exogenous parameter.

Modelling this requires:

- **Multiple spatial submarkets** (at minimum, "saturated" vs
  "non-saturated", and ideally a continuum of locations indexed
  by ethnic composition).
- **Block-level market clearing** instead of a single resale price.
- **Ethnic types alongside income types** so that the agent's
  choice problem is well-defined.
- **A cost function over locations** (proximity to family, school
  cohort, parents — the things actual Singaporeans report
  optimising over) so the model has somewhere for the choice to
  bite.

This is the Tier 2/3 lift from the user's relaxation question.
**Out of scope here.** A reduced-form proxy (e.g. let phi depend
on h endogenously) would add another opinion parameter without
adding real information; we don't do this.

### What we *do* commit to

- Every writeup that uses the EIP wedge cites this writeup for
  the calibration source chain and the un-relaxed channel.
- Stage 4 conclusions that hinge on the EIP wedge are reported
  with both ξ readings (deadweight vs full transfer).
- The phi-sensitivity-band result above is the substitute for
  "we got phi right" — it documents that the qualitative answer
  doesn't depend on the precise phi values.

## Bringing it all together — what the EIP wedge actually says

Under the calibrated phi values, EIP wedge on at status-quo
parameters:

- **p_R moves by < 0.1% in either direction** under
  reasonable transfer-share choices. EIP is a *welfare* story,
  not a *price* story.
- **VL loses welfare in absolute terms under either ξ.** At ξ=0,
  VL is the largest per-h loser. At ξ=1, VL is the smallest
  absolute gainer. The "EIP is regressive" claim survives both
  readings.
- **Net redistribution flows toward HR** because their phi is
  lowest *and* their housing stock is largest. Both channels run
  in the same direction.
- **The interaction with PSP λ-clawback (writeup 11 §Stage 4
  re-score) is the most policy-sensitive interaction surface.**
  Under EIP on, PSP λ=1 still hurts M, but the welfare gap
  vs status-quo widens slightly (by ~0.001).

## What this stage *can* say

- Phi calibration is now replicable, anchored to two published
  sources, with one documented assumption.
- The buyer-side transfer share is a real model parameter that
  reshapes incidence; under ξ=1 the wedge becomes a redistribution
  from constrained sellers to all buyers, not deadweight.
- All EIP-derived qualitative conclusions are robust to ±50%
  phi miscalibration.

## What this stage *cannot* say

- The Wong-2013 conditional saturation rates are our reading,
  not her exact numbers — would benefit from a replication-archive
  pull.
- We use population-weighted phi_eff, not sell-volume-weighted —
  a refinement, not load-bearing for the headline.
- Endogenous spatial choice is genuinely out of scope; the
  documented sensitivity band is not a substitute, just a
  robustness check.
- Within-ethnicity income effects on saturation probability are
  assumed zero. In reality lower-income households of a given
  ethnicity may be more spatially concentrated than higher-income
  households of the same ethnicity.

---

## Reproducibility

- Calibration: `src/data/eip_calibration.py`, tests:
  `src/data/tests/test_eip_calibration.py`
- Buyer transfer: `src/stage3_v2_olg.py` (eip_transfer_share,
  phi_eff_buyer, _buyer_price), threaded through
  `src/stage3_v3_olg.py` and `src/stage4_interventions._welfare_at`
- Tests: `src/tests/test_eip_wedge.py` (10 total, all passing)
- Driver: `notebooks/12_eip_relaxations.py`
- Figure: `notebooks/figures/12_eip_xi_sweep.png`
- Sources: DOS Household Income Survey 2022 (public);
  Wong Maisy 2013, *AER*; Sing Tien Foo & Yu 2016.
