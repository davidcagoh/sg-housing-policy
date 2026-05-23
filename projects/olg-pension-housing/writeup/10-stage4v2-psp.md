# Stage 4 v2 — PSP Affordable Homes with land-lien clawback

> **⚠ SUPERSEDED.** A bug in `_welfare_at` omitted the clawback
> from middle-income agents' c_old aggregation, over-stating PSP's
> per-M welfare. The corrected headline: **PSP λ=1 hurts M by
> −0.10, not helps by +0.063**. The *fiscal* finding (PSP λ=1 is
> cheaper than status quo) is unaffected and stands. See
> `writeup/11-eip-wedge.md` §"Correction note" for the full
> diff and the corrected panel. This writeup is retained for the
> record; treat numbers below as wrong and see 11 for the
> corrected version.


**Tests:** the catalog's top-flagged "OLG-unique" intervention —
whether a primary-market discount *with deferred land-lien recovery*
dominates either a pure discount or a cash grant.
**Status:** model extended, λ-sweep computed, three counterintuitive
findings.

Also surfaces a fiscal-accounting fix to Stage 4 v1: structural BTO
discounts (`g_admin · ρ`) are now charged to the fiscal column, not
treated as free.

---

## One-sentence result

> At g_admin = 0.30 and full clawback (λ = 1.0), PSP Affordable
> Homes delivers **+0.063 per-agent welfare to lifetime-M** at a
> per-cohort fiscal cost of 0.036 — **below the status-quo fiscal
> cost of 0.066** while still delivering 67% of the per-M welfare
> of a pure primary-market cap. The clawback channel makes the
> structural discount self-financing.

## Model extension

Stage 3 v2's `Stage3V2Params` gains `clawback_lambda ∈ [0, 1]`.
Eligible agents (M and HL) repay a fraction λ of their BTO discount
at old age:

    c_old_eligible(p_R, h, par)
      = w_old + d·h + p_R·(h − b_elig)
          − λ · g_admin · b_elig         ← clawback

The clawback is a lump-sum at old age (independent of h choice),
so it enters as a wealth effect on c_old. The Euler structure is
unchanged; the demand response is purely through the marginal-utility
shift on c_old.

Stage 4 v2 also fixes the v1 accounting: structural BTO discount
(`g_admin · ρ`) is now part of fiscal cost. So *status-quo fiscal
cost rose from 0.036 to 0.066* — making the v1 "primary-market cap
is fiscally free" finding an artifact of incomplete accounting.

Module: `src/stage3_v2_olg.py` (parameter + identity update),
`src/stage4_interventions.py` (PSP factory + fiscal-cost update).
Tests: `src/tests/test_stage4_interventions.py` (now 11 tests
including 4 PSP-specific). Driver: `notebooks/10_stage4v2_psp.py`.

## PSP λ-sweep at g_admin = 0.30

| λ | p_R | dW_VL | dW_M | dW_lifeH | Fiscal | Notes |
|---:|---:|---:|---:|---:|---:|---|
| 0.00 | 1.320 | −0.0007 | **+0.094** | +0.008 | 0.126 | Pure primary-market cap |
| 0.20 | 1.331 | −0.0009 | +0.088 | +0.006 | 0.108 | |
| 0.40 | 1.341 | −0.0011 | +0.081 | +0.005 | 0.090 | |
| 0.50 | 1.346 | −0.0012 | +0.078 | +0.005 | 0.081 | |
| 0.60 | 1.351 | −0.0013 | +0.075 | +0.004 | 0.072 | |
| 0.80 | 1.362 | −0.0014 | +0.069 | +0.003 | 0.054 | |
| 1.00 | 1.372 | −0.0016 | **+0.063** | +0.002 | **0.036** | Full lien — cheaper than SQ |

Status quo for comparison: `p_R = 1.285, fiscal = 0.066`.

Figure: `notebooks/figures/10_psp_lambda_sweep.png`.

## Three findings

### 1. p_R rises with λ — the "deferred land cost" channel

Counterintuitive: tightening the clawback (raising λ) does not
discipline prices; it *raises* p_R. From λ=0 to λ=1, p_R rises
0.052 (4%).

Mechanism: the clawback at old age reduces eligible agents' c_old.
Lower c_old → higher u'(c_old) → housing more attractive as a
savings vehicle (it pays a higher *relative* return to consumption
in the lifecycle balance). So eligible agents demand more housing,
pushing up p_R.

**Policy implication:** PSP-style deferred-cost schemes *raise*
realised resale prices through the lifecycle smoothing channel.
The official "lower BTO price" effect is real, but the resale-side
effect runs the opposite direction. This is not a critique of PSP
— it's a result the OLG framework can produce that simpler "cost
plus" arguments miss.

### 2. PSP at high λ is fiscally below status quo

Status-quo fiscal cost (with the v2 accounting): 0.066. PSP at
λ=1.0, g_admin=0.30: **0.036**. Saves 0.030 per cohort while
still delivering +0.063 to M.

Mechanism: the deeper discount (g_admin: 0.10 → 0.30) costs +0.060
per cohort upfront. Full clawback recovers 0.090 (= λ·g_admin·ρ =
1.0 · 0.30 · 0.30). Net fiscal effect: 0.090 inflow − 0.060
outflow = +0.030 saving. The status-quo 0.10 discount is *not*
recovered, so PSP-λ=1 is cheaper than maintaining SQ.

**This is the headline finding.** The catalog flagged PSP as the
top OLG-unique intervention precisely because the framework can
distinguish "discount with lien" from "discount with no lien" —
and the lien version turns out to be cheaper than the status quo
while still giving meaningful welfare to M.

### 3. PSP slightly hurts VL through p_R — Pareto bite

VL welfare delta is negative across the λ sweep: −0.0007 at λ=0
falling to −0.0016 at λ=1. Mechanism: VL holds h_VL > 0 of housing
and the price effect on their old-age sale is positive (Δp_R · h_VL
in their windfall), but their middle-age budget loses *more* on the
purchase side (Δp_R · h_VL is paid upfront when they accumulate).
Net effect: small VL loss.

**Implication:** PSP at λ = 1 fails the Pareto test on the lower
leg. VL is harmed by ~0.0016 per agent — small in absolute terms
but real. Claim 4.2 (every behaviour-changing intervention
disadvantages some cohort) survives PSP.

## Per-dollar welfare ranking (additive over status quo)

Defining `efficiency = ΔW_M / Δfiscal` where `Δfiscal` is the
intervention's fiscal cost above status quo (negative = saving):

| Intervention | ΔW_M | Δfiscal | Efficiency |
|---|---:|---:|---:|
| sovereign top-up T=0.10 | +0.100 | +0.100 | 1.00 |
| larger-subsidy s=0.20 | +0.038 | +0.024 | 1.58 |
| primary-market cap g=0.30 | +0.094 | +0.060 | 1.57 |
| PSP g=0.30, λ=0.5 | +0.078 | +0.015 | **5.20** |
| PSP g=0.30, λ=1.0 | +0.063 | **−0.030** | ∞ (saves) |

The two PSP entries dominate every other lever on per-dollar
welfare to M. PSP at λ=1.0 is **fiscally negative** — it pays for
itself and adds welfare.

## What this stage *can* say

1. **The clawback channel is a powerful policy instrument the
   current discourse mostly ignores.** Going from "deeper discount
   only" (pure primary-market cap) to "deeper discount + 50%
   clawback" trades 17pp of M welfare for 36% lower fiscal cost —
   a steep efficiency improvement.
2. **Stage 4 v1's "primary-market cap is fiscally free" is wrong**
   under honest accounting of `g_admin · ρ`. The new accounting
   shows pure-cap has efficiency 1.57, identical to a larger cash
   subsidy — but PSP λ ≥ 0.5 still dominates both.
3. **Claim 4.2 holds for PSP** — every PSP regime hurts VL
   slightly, contradicting Pareto-improvement claims sometimes
   made for the PSP scheme.
4. **The "discount with lien" finding is OLG-unique.** A reduced-
   form or partial-equilibrium model would have no mechanism to
   show that the lien *raises* p_R via lifecycle smoothing; this
   is the value-add of the structural framework.

## What this stage *cannot* say

1. **Clawback is a lump-sum constant in c_old.** A richer
   formulation would tie the clawback to the agent's *realised*
   resale price (clawback = λ · (P_resale − P_BTO)), making it
   stochastic and changing the FOC. Worth a v3.
2. **Eligibility for PSP is identical to the status-quo BTO rule.**
   In real PSP proposals, the income ceiling could differ. Easy
   extension.
3. **No bequest motive.** Agents fully consume c_old; PSP schemes
   in practice debate bequest implications (heirs absorb the lien),
   which would change the welfare arithmetic for HL especially.
4. **No supply response to g_admin.** A deeper structural discount
   in reality risks shrinking BTO supply (HDB capacity, land-cost
   pressure); ρ_total is held fixed here.

## What this informs

The substack / paper writeup should foreground three things:

1. **Singapore's housing-policy debate is asking the wrong question.**
   The visible debate is "bigger subsidy vs no subsidy." The
   right question is "discount with lien vs discount without lien" —
   the model finds the lien dominates the no-lien version on
   nearly every dimension.
2. **PSP Affordable Homes (with full lien) is fiscally cheaper than
   the status quo** in this model. That's a specific, testable
   policy claim that hasn't been made publicly in this form.
3. **But the VL leg is real.** PSP is *not* Pareto-improving;
   ~0.16% of VL middle-age consumption is the cost. Whether this
   is acceptable depends on the normative weighting Stage 4 was
   built to *avoid* prescribing.

## Next steps (Stage 4 v3)

1. **Stochastic-clawback variant** — tie λ to actual appreciation
   instead of nominal discount.
2. **Universal SERS / WP HPI=3 / SDP NOM** from the catalog
   shortlist, scored on the same ledger.
3. **Cohort-trajectory dimension.** Per RESEARCH-QUESTIONS.md
   Claim 4 framing, 5-cohort p_R / w trajectories under each
   intervention.

---

## Reproducibility

- Code: `src/stage3_v2_olg.py` (clawback wired into c_old_eligible),
  `src/stage4_interventions.py` (PSP factory + updated fiscal cost)
- Tests: `src/tests/test_stage4_interventions.py` (11 tests, all passing)
- Driver: `notebooks/10_stage4v2_psp.py`
- Figure: `notebooks/figures/10_psp_lambda_sweep.png`
- Source: catalog at `notes/intervention-proposals-catalog.md`,
  intervention class "Primary-market price levers"
