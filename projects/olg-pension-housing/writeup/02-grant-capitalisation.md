# Stage 2 — Grant capitalisation: empirical κ is not identified from reduced form

**Status:** the reduced-form long-difference design we set up does not
identify κ. Stage 2 OLG modelling should not be anchored to a single
empirical κ; it should treat κ as a derived parameter to be checked
against the rental-yield and price-to-income moments instead.

**Tests:** Claim 2.1 — `P_resale = baseline + κ · s`, with
`κ ∈ [0.6, 1.0]` predicted by Phang Sock-Yong and related work.

---

## Result in one sentence

Across the specifications we ran (short-window 2017–2024,
long-history 2008–2024, leave-one-flat-out, MOP-lagged first
differences), **the κ̂ point estimate ranges from −11 to +1.9**
with the sign and magnitude controlled by which flat types and years
are included. There is no defensible reduced-form κ to report.

## What we ran

All specifications use the same pipeline (see `src/kappa.py`):

1. Compute explicit AHG/SHG grant per flat-type per year as
   gross BTO midpoint minus net-of-grant midpoint, treating
   `post_grant = 0` rows (pre-AHG/SHG eligibility) as grant = 0
   rather than the gross price.
2. Compute median resale price per (year, town, flat_type).
3. Long-difference across a start window and end window.
4. OLS with town fixed effects and HC0 robust SEs.

### Specifications and results

| Spec | Identifying variation | κ̂ | 95% CI | N |
|---|---|---:|---|---:|
| 2017-18 → 2023-24 (short window) | Δgrant across 4 flat types | **+0.64** | [−0.28, +1.56] | 100 |
| 2008-10 → 2022-24 (long history) | Δgrant across 4 flat types | **−8.29** | [−9.99, −6.60] | 89 |
| Long-history, drop 5 ROOM | 3 flat types | −11.36 | [−14.38, −8.33] | 63 |
| Long-history, drop 4 ROOM | 3 flat types | −8.44 | [−10.24, −6.63] | 63 |
| MOP-lagged Δ-spec, L=3 | within (town × flat) Δgrant_{t−3} | +0.01 | [−0.16, +0.18] | 1449 |
| MOP-lagged Δ-spec, L=4 | within (town × flat) Δgrant_{t−4} | **−0.55** | [−0.74, −0.37] | 1361 |
| MOP-lagged Δ-spec, L=5 | within (town × flat) Δgrant_{t−5} | −0.32 | [−0.51, −0.13] | 1273 |
| MOP-lagged Δ-spec, L=6 | within (town × flat) Δgrant_{t−6} | +0.06 | [−0.15, +0.27] | 1183 |

Sign and magnitude depend heavily on the spec. **Three specifications
give negative κ̂; two are near zero; one gives a Phang-band-consistent
positive value.** That is not a "headline κ̂".

## Why the long-history design fails

The long-history headline κ̂ = −8.29 is being identified off the
cross-section of *Δgrant* and *Δresale* by flat type:

| Flat type | Δgrant 2008-10 → 2022-24 | Δresale (avg) |
|---|---:|---:|
| 2 ROOM | +$77K | +$108K |
| 3 ROOM | +$68K | +$130K |
| 4 ROOM | +$63K | +$190K |
| 5 ROOM | +$51K | +$302K |

Bigger flats got *smaller* grant increases (HDB targets grants at
smaller flats) and *larger* absolute resale increases (bigger flats
have higher price levels and bigger absolute price growth). The
across-flat-type slope of Δresale on Δgrant is therefore strongly
negative *by construction*, with nothing to do with capitalisation
in the Phang sense.

Town fixed effects do not help here — they absorb level differences
across towns, not the across-flat-type correlation that's driving the
result.

## Why the short-window design also fails

The earlier short-window estimate (κ̂ = +1.56 in the first pass,
+0.64 after the BTO `post_grant = 0` fix) had the same identification
problem in the opposite direction: in 2017–2024, 5 ROOM happened to
receive the *biggest* grant step-up (when EHG was first extended to
5 ROOM in 2019) while also seeing large resale increases for COVID-era
reasons. The sign was right for the wrong reason.

## Why the MOP-lagged design also fails

The MOP-lagged spec uses within-(town × flat) variation, dropping the
cross-flat confound. But it identifies κ from year-to-year noise in
median resale at the town × flat level, which is dominated by
sample-size variation in thin sub-markets. The signs are inconsistent
across lags, and even the L=4 negative estimate is hard to interpret
because grant changes coincide with national policy events that move
all resale markets.

## What this means for Stage 2

The original plan was: pin κ from data, then build the OLG with that
κ. **That plan does not work.** Reduced-form identification of κ in
this dataset requires either:

- an exogenous shock to grant *amounts* that varies orthogonally to
  flat type and time (e.g. a randomised pilot — does not exist), or
- a structural model that maps observable moments (rental yield,
  price-to-income, BTO–resale gap) into κ.

The structural route is the one Stage 2 should take. The OLG
extension implies a value of κ as a function of the deeper preference
and supply parameters; we can then check whether the implied κ falls
in the [0.6, 1.0] Phang band as a *consistency check*, not a
calibration target.

## What this stage *can* say

1. **Direction.** The BTO–resale gap has widened substantially over
   2010–2024 in periods of grant expansion (the headline empirical
   pattern from Stage 1 wiki). That is consistent with some
   capitalisation, but the same pattern is consistent with general
   price growth across both segments. Cannot say more from reduced
   form alone.
2. **A null on the reduced-form approach.** With the available
   variation (national grant policy, no across-town variation, only
   four flat types), no reduced-form design we tried produced a κ̂
   with sign stable across specifications. Future analysis that
   reports a single reduced-form κ should be treated with
   substantial scepticism.

## What this stage *cannot* say

(Original caveats list, still relevant to any future reduced-form work.)

1. Whether grants capitalise into resale prices at all is *not*
   determined by these regressions. The Chua/Phang claim is about
   the long-run stationary equilibrium, which we are not estimating.
2. Declared grant ≠ effective per-buyer subsidy. The AHG/SHG/EHG
   schemes are income-tested; using declared grant overstates the
   per-unit subsidy by a factor that itself varies across flat
   types.
3. The 2010 introduction of post-grant data in our BTO file means
   the long-history window endpoints sit *just inside* the AHG/SHG
   expansion era. Pre-2008 BTO grant data would be needed to use
   the AHG (2006) introduction as a cleaner natural experiment.

## Decision

- **Do not update the calibration target.** Leave
  `grant_pass_through_kappa = [0.6, 1.0]` in
  `src/data/calibration_targets.py`, with the note that this is the
  Phang literature value, not an estimate from our data.
- **Treat κ as derived in Stage 2**, not calibrated. After building
  the BTO + resale OLG, check whether the κ implied by matching
  rental yield + price-to-income falls in [0.6, 1.0]. If it does,
  the Phang claim is internally consistent with the rest of the
  Singapore data we observe. If it does not, that is a finding.
- **Re-open reduced-form κ later** only with a different design:
  either an exogenous shock (HDB administrative records on a
  scheme-launch town pilot, if any exist) or a structural difference
  estimator that uses BTO–resale gap dynamics alongside the OLG
  predictions.

## What sharpens this next

In order of value:

1. **Build the Stage 2 OLG extension.** Treat κ as derived; check
   against the Phang band as a consistency test.
2. **HDB administrative grant take-up by income decile.** The
   per-buyer subsidy is what the model wants, not declared scheme
   amount. This needs FOI / HDB direct.
3. **BTO supply schedule by town × year.** Differential supply
   shocks across towns are the only reduced-form source of variation
   we have not yet used. Could be paired with the existing resale
   data for a clean DiD on capitalisation through the supply margin.

---

## Reproducibility

- Code: `src/kappa.py`
- Driver: `notebooks/02_kappa_capitalisation.py`
- Pre-2017 resale downloader: `src/data/fetch_resale_history.py`
- Figures: `notebooks/figures/02_grant_trajectory.png`,
  `notebooks/figures/02_long_difference.png`
- Calibration target row: `grant_pass_through_kappa` in
  `src/data/calibration_targets.py`, *unchanged* (Phang literature
  range, not our estimate).
