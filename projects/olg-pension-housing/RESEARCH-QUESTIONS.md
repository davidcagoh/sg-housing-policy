# Research Questions

What we are investigating, what we want to show, and what would falsify each claim.

This sharpens the broader project README into stage-by-stage testable claims.
Update as stages complete.

---

## The thesis in one sentence

Singapore's HDB resale price is simultaneously a young-cohort consumption price
and an old-cohort retirement asset, so every price path is an intergenerational
transfer — and the dominant policy lever (cash grants) does not reduce the
price-to-income ratio because grants capitalise into resale prices.

The OLG model is the minimal apparatus that lets us state both halves of this
claim formally and quantify them.

---

## Falsifiable claims, by stage

### Stage 1 — The trap exists in the cleanest possible setting

**Claim 1.1.** In a three-period OLG with housing as the sole store of value,
any anticipated price drop of magnitude `Δp` produces a cohort transfer equal
to `Δp × h_held` from the retiring cohort to the buying cohort, with zero net
welfare change.

**Status:** shown. See `writeup/01-baseline-result.md`.

**Empirical anchor:** the calibrated rent-to-price ratio `d/p*` should match
the empirical HDB resale gross rental yield (~3–4%). This is the only
free parameter with a direct data counterpart at this stage.

**What would falsify:** if there is no calibration of `d` that produces
`d/p* ∈ [0.025, 0.045]` while keeping `p*` finite and positive, the model is
mis-specified before we add anything.

---

### Stage 2 — Cash grants capitalise into resale prices

This is the Chua Beng Huat claim, restated mechanically.

**Claim 2.1 (capitalisation).** When the government subsidises BTO purchase
by `s` per unit, with MOP friction `T_mop` periods before resale, the
long-run resale price rises by `κ·s` where `κ ∈ [0.6, 1.0]`.

**Claim 2.2 (no affordability gain).** The price-to-lifetime-income ratio
faced by the marginal new buyer in steady state is approximately invariant
to `s`, once Claim 2.1 holds.

**Claim 2.3 (incidence).** The grant is captured by the cohort that holds
BTO units at the moment of subsidy introduction (they receive a windfall
when their MOP ends). New buyers in later cohorts are no better off than
they would have been without the grant.

**Empirical anchors:**
- BTO–resale price gap by flat type and town (HDB + URA)
- Estimated pass-through rates from Phang Sock-Yong and related work
- HDB price-to-income ratio time series across grant policy changes

**What would falsify:** if the model produces `κ < 0.3` or `κ > 1.3` under
plausible calibrations, the mechanism we are attributing to the data is
not what the model is generating, and either (a) the model needs richer
structure (supply elasticity, credit constraints) or (b) Chua's claim
is over-stated.

---

### Stage 3 — Incidence by income type

**Claim 3.1.** Once we add two income types with income-tested grant
eligibility, the within-cohort distribution of grant capture is
non-monotone in income: very-low-income households are capped out of
high-quality units, middle-income households capture most of the grant,
and high-income households are eligibility-excluded.

**Empirical anchor:** observed HDB grant take-up by income decile (HDB
annual report; DOS household income statistics).

**What would falsify:** if model take-up is monotone in income across all
plausible parameterisations, our representation of the grant-eligibility
schedule is too coarse.

**Timing-game caveat (open).** Eligibility is assessed on observable
current income, not lifetime income. High-earning couples plausibly
strategically apply for BTO during transient low-income windows
(career break, overseas non-resident stint, pre-promotion). H3.1
may hold mechanically on current-income data while overstating the
incidence claim on lifetime income. A stylised optimal-stopping
extension (stochastic income path + application timing) would let us
compare incidence under random vs strategic timing — this is a model
contribution, not just a robustness check. Flagged for Stage 3 design.

---

### Stage 4 — Does any candidate intervention dominate the status quo?

For each candidate intervention (sovereign top-up fund, CPF-housing
de-linking, primary-market-only price caps, explicit leasehold accounting),
compute:

- The per-cohort wealth change relative to status quo
- The implicit fiscal cost
- The price-to-income trajectory for the next five cohorts

**Claim 4.1 (the strong claim, may not hold).** At least one candidate
intervention produces a Pareto improvement over status quo: no cohort is
worse off in present-value terms, at least one cohort is strictly better
off, and the fiscal cost is finite.

**Claim 4.2 (the weaker claim, likely to hold).** Every candidate
intervention has a non-empty set of cohorts that are worse off. The
choice among interventions is a choice of *which* cohort to disadvantage,
not whether to disadvantage one.

**What we want to show:** the size and location of the trade-off frontier.
Not which point on it is "right" — that is a normative question outside
the model.

---

## What this project is *not* trying to show

- Whether Singapore's `p*` is at the right level. The model has no
  welfare benchmark for the right ratio of housing wealth to lifetime
  income.
- Short-run price dynamics (model is stationary).
- Crisis episodes (1997, 2008, COVID).
- The effect of foreign buyers. Abstracted by design (small share of
  HDB-eligible demand).
- En-bloc/SERS, ethnic quotas (EIP), and PR/citizen tiers are
  abstracted in Stage 1 only. They are **not** permanently out of
  scope — see `wiki/scope-and-style.md` for the plan to fold them in
  as model extensions in later stages.
- Macro feedback (interest rates, GDP, productivity).

Each of these is a debt to flag in the writeup, not a defect to fix in
the model.

---

## The empirical moments we will match

| Moment | Source | Used in stage | Target value |
|--------|--------|---------------|--------------|
| HDB resale gross rental yield | data.gov.sg rental approvals ÷ resale transactions | 1 | 0.050–0.070 (was guessed 0.030–0.040; revised after first data pull) |
| BTO–resale price gap (4-room, mature estates) | HDB BTO launches + HDB resale | 2 | TBD from data |
| Grant pass-through coefficient `κ` | Literature (Phang et al.) | 2 | 0.6–1.0 |
| HDB price-to-income ratio | HDB resale + DOS median household income | 2, 4 | ~5× nationally |
| Grant take-up by income decile | HDB annual report + DOS | 3 | non-monotone in income |

The corresponding loaders live in `src/data/`. The current calibration
targets live in `src/data/calibration_targets.py`.

---

## How to read model results

For every numerical result in a writeup, state:

1. The claim being tested (by number, above).
2. The calibration used (parameters, source).
3. The empirical moment(s) being matched, if any.
4. The sensitivity: which parameters move the result by more than 10%?

If a result cannot be tied to a numbered claim, either add the claim
or drop the result.
