# Stage 5 — EIP wedge + correction to Stage 4 v2

**Tests:** how much of the Stage 4 conclusions survive when EIP is
*not* abstracted away, and a transparent correction to a welfare-
accounting bug found while wiring EIP in.
**Status:** EIP wedge added as reduced-form, calibrated, both
deltas reported.

---

## TL;DR (two findings, in plain English)

1. **Writeup 10 was wrong about PSP λ=1.** A bug in `_welfare_at`
   omitted the old-age clawback from middle-income agents' welfare
   calculation. The corrected result: PSP λ=1 at g_admin=0.30
   delivers **dW_M = −0.10, not +0.063**. PSP at high λ saves the
   government money but it does so by *transferring value from
   middle-income agents to the public purse*, not by Pareto-improving
   on status quo. The "discount with lien is cheaper than status quo
   and still helps M" claim does not survive honest accounting.
2. **The EIP wedge changes p_R levels by < 0.1% at the calibrated
   band.** Taken on its own, EIP is a *welfare* story, not a
   *price* story. It costs each lifetime type ~0.004–0.007 in
   welfare per cohort with a regressive incidence pattern
   (loss-per-unit-housing is highest for VL).

---

## Correction note (priority)

While threading EIP into `_welfare_at`, I noticed that the old
implementation computed `c_old_M = par.w_old + par.d·h + p_R·(h-b)`
— *without* subtracting the clawback. The equilibrium solver
(`stage3_v2_olg.system_residuals`) had always included the clawback
in its consumption identity, so the *Euler conditions* were right;
the *welfare aggregation* in Stage 4 was not. The score-function
output therefore over-stated the welfare benefit of PSP at λ > 0.

Corrected Stage 4 v2 panel (EIP **off** for comparability with
writeup 10):

| Intervention | p_R | dW_VL | dW_M (corrected) | dW_M (old, wrong) |
|---|---:|---:|---:|---:|
| status-quo | 1.285 | 0.000 | 0.000 | 0.000 |
| primary-market cap g=0.30 | 1.320 | −0.001 | **+0.094** | +0.094 |
| PSP λ=0.5, g=0.30 | 1.346 | −0.001 | **−0.004** | +0.078 |
| PSP λ=1.0, g=0.30 | 1.372 | −0.002 | **−0.102** | +0.063 |

Pure primary-market cap (λ=0) is unaffected — no clawback in c_old
to subtract. The PSP entries flip in sign once the clawback is
properly debited from middle-income welfare.

**Implications for writeup 10's headline reads:**

- "PSP λ=1 is fiscally cheaper than status quo": **still true**
  (0.036 vs 0.066). This is an equilibrium-side result, not a
  welfare-side result, so the bug doesn't affect it.
- "PSP λ=1 still delivers +0.063 per-M welfare": **false.** The
  correct value is −0.102.
- "Singapore's housing debate is asking the wrong question
  (discount-with-lien vs without)": **partially salvageable.** The
  *fiscal* observation stands; the welfare reading changes from
  "Pareto-bite on VL only" to "M-bite plus VL-bite — the scheme
  transfers value from current middle-income owners to future
  fiscal capacity." That's a sharper, less rosy story.

Writeup 10 has been retained in the repo for the record but
flagged as superseded by this note.

## Stage 5 — adding the EIP wedge

EIP (Ethnic Integration Policy) caps the ethnic mix of buyers in
each HDB block. When a block hits its quota for ethnicity ε, sellers
from ε can only sell to non-ε-saturated buyers, and realise a
discount on the resale price (Sing Tien Foo and co-authors estimate
5–8% across multiple empirical specifications). Because Malay
households cluster spatially and have lower median lifetime income,
the wedge falls regressively along the income distribution.

We add this as a *reduced-form* extension to Stage 3 v2:

- New parameters: `phi_EIP_VL, phi_EIP_M, phi_EIP_H ∈ [0, 1]` and
  `tau_EIP ∈ [0, 1]`. All default to zero (the prior model).
- Sellers of type k realise resale price `p_R · (1 − phi_k · tau_EIP)`
  on every resale-stock unit. BTO units demolish and are unwedged.
- The Euler condition for type k uses an effective return
  `d + p_R · (1 − phi_k · tau_EIP)` rather than `d + p_R`.
- The wedge is treated as *deadweight* (search costs, bargaining-
  power loss, time-on-market), not as a transfer to the buyer side.
  This is the pessimistic reading consistent with how Sing's
  regressions read the data.

Module: `src/stage3_v2_olg.py` (extended in place). Threading
through `src/stage3_v3_olg.py` and `src/stage4_interventions.py`
(welfare aggregator). Tests: `src/tests/test_eip_wedge.py` (7 new,
all passing). Driver: `notebooks/11_eip_wedge.py`.

## Calibration

| Parameter | Value | Source |
|---|---:|---|
| tau_EIP | 0.06 | Midpoint of Sing Tien Foo et al. literature band [0.05, 0.08] |
| phi_EIP_VL | 0.15 | Malay HH over-represented at lower lifetime income, spatial clustering raises quota-hit probability |
| phi_EIP_M | 0.10 | Population average roughly the share of transactions cited as quota-constrained (~10–15%) |
| phi_EIP_H | 0.07 | Higher-income HHs more geographically dispersed, hit quotas less |

All four numbers are **opinions**, not estimates, and would benefit
from a literature-back calibration exercise. They are flagged as a
modelling debt in `wiki/learnings.md` when that file gets updated.

## What the wedge does at the calibrated band

Switching `tau_EIP` from 0 to 0.06 at the calibrated phi values:

| Quantity | EIP off | EIP on | Δ |
|---|---:|---:|---:|
| p_R | 1.2852 | 1.2861 | +0.0009 |
| h_VL | 0.457 | 0.457 | ≈ 0 |
| h_M | 1.089 | 1.088 | −0.001 |
| h_HR | 1.333 | 1.333 | ≈ 0 |
| W_VL | 1.2022 | 1.1971 | **−0.0051** |
| W_M | 1.4260 | 1.4216 | **−0.0044** |
| W_HL | n/a | n/a | **−0.0062** |
| W_HR | 3.5065 | 3.4995 | **−0.0070** |

**Counterintuitive p_R direction.** Under σ=1.5 CRRA, switching
the wedge on *raises* p_R slightly. Mechanism: the wedge lowers
c_old → raises u'(c_old) → makes housing more attractive as a
savings vehicle (substitution effect dominates the lower-return
effect). Same mechanism as PSP λ-clawback raising p_R in writeup 10.

**Welfare losses are non-zero for every type.** Even VL takes a
hit (~0.005 in welfare-units) despite holding the least housing,
because the per-unit-h wedge cost is highest for them (phi_VL =
0.15 is the highest among the three groups).

**Regressive incidence per unit of housing:**

| Type | Loss | h | Loss / h |
|---|---:|---:|---:|
| VL | 0.0051 | 0.457 | **0.0112** |
| M | 0.0044 | 1.088 | 0.0040 |
| HL | 0.0062 | 1.660 | 0.0037 |
| HR | 0.0070 | 1.333 | 0.0052 |

VL pays 2.8× the per-unit-housing welfare cost of M, even though
their absolute housing stock is much smaller. The regressivity is
sharper *per unit of housing* than it looks in absolute welfare
terms.

## Stage 4 panel re-scored with EIP on as realism baseline

Comparison to writeup 10's panel — EIP **on** is now the default
"realism baseline" status quo. Interventions are scored against
this new baseline:

| Intervention | p_R | dW_VL | dW_M | dW_lifeH | Fiscal |
|---|---:|---:|---:|---:|---:|
| status-quo (EIP on) | 1.286 | 0.000 | 0.000 | 0.000 | 0.066 |
| larger-subsidy s=0.20 | 1.300 | −0.000 | +0.037 | +0.003 | 0.090 |
| primary-market cap g=0.30 | 1.321 | −0.001 | +0.093 | +0.008 | 0.126 |
| PSP λ=0.5, g=0.30 | 1.347 | −0.001 | **−0.005** | −0.004 | 0.081 |
| PSP λ=1.0, g=0.30 | 1.374 | −0.002 | **−0.103** | −0.015 | 0.036 |
| leasehold accounting d=0.04 | 1.292 | −0.008 | −0.023 | −0.025 | 0.066 |
| sovereign top-up T=0.10 | 1.286 | +0.100 | +0.100 | +0.100 | 0.166 |
| loose eligibility | 1.286 | −0.000 | +0.078 | +0.034 | 0.066 |
| tighter eligibility | 1.286 | +0.000 | −0.029 | +0.000 | 0.066 |

Compared to writeup 10's panel:

- **Primary-market cap (no clawback) is essentially unchanged.**
  dW_M = +0.093 (was +0.094). The EIP wedge costs roughly 0.001
  of M welfare per cohort even at the cap.
- **PSP λ=0.5: dW_M moves from +0.078 (wrong) to −0.005 (corrected
  + EIP on).** Most of the move comes from the welfare-aggregator
  bug fix; EIP adds another fraction of a basis point.
- **PSP λ=1: dW_M = −0.103 (corrected + EIP on)** vs the wrong
  +0.063. Stage 4 v2's headline finding does not survive.
- **Sovereign top-up** still Pareto-dominates SQ. Claim 4.1 is
  satisfied only by purely-fiscal redistribution (as expected).
- **Larger subsidy and primary-market cap remain net-positive for
  M** but at meaningful fiscal cost.

## What this stage *can* say

1. **A reduced-form EIP wedge is a small but real welfare cost.**
   Calibrated per the literature band, it shaves ~0.4% of W_M and
   bigger fractions of W_VL per cohort.
2. **The wedge incidence is regressive per unit of housing.** VL
   loses 2.8× the per-h welfare of M. The regressivity is
   sharper in per-h terms than the absolute numbers suggest.
3. **EIP off vs on does not change any Stage 4 *qualitative*
   conclusion.** Rankings are stable; only PSP looks slightly worse
   with EIP on. The bug fix is more important than EIP for the
   PSP rankings.
4. **p_R rises ~0.07% under EIP** because the substitution channel
   dominates. The "EIP suppresses house prices" intuition is wrong
   in this model.

## What this stage *cannot* say

1. **No spatial structure.** Real EIP is block-level; we have a
   single resale market. A real spatial / quota-clearing model
   would have multi-market clearing and may change the wedge's
   incidence non-trivially. Out of scope.
2. **No ethnic types.** Our types are lifetime-income only. EIP
   correlates with ethnicity, which correlates loosely with
   income; we collapse the correlation into a single phi parameter
   per lifetime type. A model with explicit ethnicity would
   uncover within-income disparities the current model cannot.
3. **No buyer-side effect.** The wedge is treated as deadweight.
   In reality some of the seller's loss is captured by the buyer
   (cheaper purchase price). A symmetric reading would split the
   wedge half-and-half; we don't do this. Both readings
   give similar-magnitude welfare aggregates but redistribute
   differently across the lifecycle.
4. **Phi calibration is opinion.** The four phi values are
   plausible-seeming guesses, not estimates. Sensitivity bands
   should be reported in any policy-facing version.
5. **No interaction with q_H gaming.** Lifetime-H who *game* the
   eligibility rule (HL) face phi_H, but in reality their
   spatial choices may differ from non-gamers. Not modelled.
6. **No correlation between phi and h.** In the model phi is
   exogenous; in reality, households facing high quota probability
   may choose to hold less housing or different locations.
   Endogenous spatial choice is the next refinement.
7. **EIP enforcement is itself a policy choice.** A "relax EIP"
   intervention is conceptually scoring `eip_off` against the new
   "EIP on" baseline. The fiscal cost is zero by construction
   (EIP is administrative, not budgetary), but the distributional
   effects are not trivial. Worth a Stage 6 entry.

## What this informs

- **Substack / paper writeup must front-load the correction.**
  The fascinating headline finding of writeup 10 was an artifact;
  the corrected story is sharper but less attention-grabbing
  ("PSP is fiscally clever but doesn't help M either"). Honesty
  here matters more than a cleaner narrative.
- **Every prior writeup needs an explicit "EIP abstracted as
  reduced-form wedge; spatial/quota-clearing out of scope" line
  in its 'cannot say' section.** Adding now.
- **The lower leg of Claim 3.1 (Phang's "priced out at the
  bottom") gets sharper teeth.** VL loses welfare to EIP at 2.8×
  the per-unit-housing rate of M, on top of the policy exclusion
  studied in v1 and the affordability floor in v3.

---

## Reproducibility

- Code: `src/stage3_v2_olg.py` (EIP params + wedge + Euler update),
  `src/stage3_v3_olg.py` (threading), `src/stage4_interventions.py`
  (_welfare_at clawback fix + EIP wedge, `eip_on()` intervention factory)
- Tests: `src/tests/test_eip_wedge.py` (7 new tests, all passing)
- Driver: `notebooks/11_eip_wedge.py`
- Figure: `notebooks/figures/11_eip_tau_sweep.png`
- Source: Sing Tien Foo et al. on EIP-discount regressions
  (see `notes/bto-lived-experience-audit.md`)
