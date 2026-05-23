# Stage 6 — Explicit retirement decomposition

**Stage:** 6 of 6 (article-driven extension; runs on top of Stage 3 v2 / 5)
**Driver:** `notebooks/18_stage6_decoupling.py`
**Source:** `src/stage6_olg.py`, `src/stage4_v3_interventions.py`
**Tests:** `src/tests/test_stage6.py` (12/12 passing)

---

## Why this stage exists

The substack piece (`notes/article-substack-v1.md`, published 2026-05-17 in
abbreviated form alongside the redistricting post) closed with an explicit
promise:

> A future piece will pick that triangle apart and ask what a Singapore
> that ran its retirement system on something other than house prices
> would look like.

Stages 1–5 take *housing-as-sole-store-of-value* as a structural fact and
quantify the consequences. That assumption is also the model's most
restrictive: it's the reason any anticipated price drop is welfare-equivalent
to a transfer (Stage 1), the reason supply elasticity is politically
infeasible (the audit's unresolved supply question), and the reason every
intervention to date trades affordability against incumbent retirement
wealth.

Stage 6 relaxes the assumption. We let old-age wealth contain a non-housing
component — a sovereign annuity `A`, funded by general taxation — and trace
what changes.

## What the math says

### Setup

We extend `Stage3V2Params` with one new field:

```python
A: float = 0.0   # per-capita sovereign annuity at old age
```

Old-age consumption for every realised type now reads

    c_old(type) = w_old + (housing-equity flow for type) + A.

The Euler conditions are unchanged. Lump-sum old-age transfers do not enter
any first-order condition (no labour-leisure choice; perfectly anticipated;
no liquidity constraint at old age). So the entire equilibrium path
`(p_R, h_VL, h_M, h_HL, h_HR)` is *invariant* in `A`. We can reuse the
existing solver and run all of Stage 6 as a welfare-decomposition layer on
top of Stage 3 v2.

### The new diagnostic

For every realised type, decompose old-age wealth into

    W_old(type) = housing_equity(type) + A + w_old.

The headline number is the **housing share**

    s_house(type) = housing_equity(type) / W_old(type).

At `A = 0` and the standard calibration (`w_old = 0`), `s_house = 1.0` for
every type. The retirement system is, by construction, housing-equity. As
`A` rises, `s_house` falls — slowly at first because `A` is small relative
to housing equity (per-agent housing equity at SQ is 0.61 for VL, 0.73 for
M, 1.79 for HR), then faster as `A` becomes comparable.

### Claim 6.1 — political-feasibility decomposition

Consider a hypothetical supply-elasticity policy delivering `dp_R < 0`. The
linearised effect on old-age wealth of type `k` is

    dW_old(k) = (h_k − b_k_BTO) · dp_R

where `b_k_BTO = b_elig` for eligible types (M, HL) and 0 otherwise. The
sovereign-annuity compensation that holds each type weakly nondecreasing is

    dA_required(k) = max(−dW_old(k), 0).

Two facts follow immediately:

1. **The binding constraint is not the median voter.** It is `HR`: the
   high-lifetime-income agent whose realised income kept them out of BTO,
   so they hold a fully-long position in resale-priced housing. At
   `dp_R = −0.1946` (15% supply expansion), the compensation envelope is
   driven by `dA_HR = 0.2594` — more than 2× the compensation `M` needs
   (`dA_M = 0.1006`).
2. **The cost scales linearly in the price drop.** Doubling the supply
   expansion doubles the required compensation. The frontier is well-
   behaved over the calibrated range (table 3).

### Calibration check

| H_bar× | p_R    | dp_R    | dA_M   | dA_envelope |
|--------|--------|---------|--------|-------------|
| 1.00   | 1.2852 | +0.0000 | 0.0000 | 0.0000      |
| 1.05   | 1.2131 | −0.0721 | 0.0373 | 0.0961      |
| 1.10   | 1.1486 | −0.1366 | 0.0706 | 0.1820      |
| 1.15   | 1.0906 | −0.1946 | 0.1006 | 0.2594      |
| 1.20   | 1.0381 | −0.2470 | 0.1278 | 0.3293      |
| 1.25   | 0.9904 | −0.2947 | 0.1524 | 0.3929      |
| 1.30   | 0.9469 | −0.3383 | 0.1750 | 0.4509      |

A 15% supply expansion lowers `p_R` by 15.1% (essentially unit elasticity
at the local margin — `H_bar` is fixed in the parent calibration, so the
price response is purely from quantity dilution given Cobb-Douglas-flavoured
demand). The cost to make this Pareto-feasible across all types is
~0.26 per cohort (about 13% of M's mid-life income).

## What this stage can say

- **The retirement-system composition is a tunable policy variable.** It is
  not a fact of nature that `s_house ≈ 1.0`. Lifting `A` from 0 to 0.40
  cuts `s_house_M` from 1.00 to about 0.65 (figure 1).
- **There is a Pareto-feasible supply policy.** Any `dp_R < 0` can be made
  weakly non-harmful for every realised type by pairing it with an
  appropriate `dA`. The trade-off is fiscal cost, not lost welfare.
- **The binding political-economy constraint is the rich incumbent (HR),
  not the median voter (M).** Compensation envelopes are roughly 2.5× the
  M-only compensation across the calibrated range. This is consistent with
  the lived politics of HDB pricing: it is the older, asset-rich households
  who block any explicit price-reduction policy, not first-time buyers.

## What this stage cannot say

- **No general-equilibrium tax response.** `A` is funded by an unmodelled
  tax that does not affect `w_mid_*`. For small `A` this is innocuous; for
  `A` approaching `w_mid_M / 4` (the upper grid here) a fuller treatment
  needs a labour-supply margin. The qualitative story survives because the
  compensation is per-old, not per-mid.
- **No transition dynamics.** All claims compare stationary equilibria. A
  cohort already retired at the moment `A` is announced gets the full
  windfall; future cohorts internalise the new path. Mapping the
  cohort-of-incidence requires Stage 7.
- **No within-cohort heterogeneity in `A`.** `A` is uniform across
  realised types. A means-tested annuity (CPF Retirement Sum, Workfare
  supplements) would target compensation more efficiently but introduce
  the same eligibility-gaming channel modelled in Stage 3 v2.
- **The political-economy reading is informal.** We compute compensation
  required to make each type weakly nondecreasing; we do not solve a
  formal voter model. The reading is "if no incumbent is made worse off,
  a coalition-shifting policy is feasible," which is a sufficient
  condition for political feasibility, not a necessary one.

## How this changes the project

This stage gives the **decoupling intervention** its formal denomination.
Previously the model had only two ways to lower `p_R`: supply expansion
(politically blocked) or larger subsidies (capitalised away). Stage 6
introduces a third — pair supply expansion with sovereign-annuity
compensation. We score that intervention against the catalog's
within-paradigm reforms (99-yr top-up, Universal SERS) in `writeup/14-...`.

The headline finding from `writeup/14-...`: within-paradigm reforms move
`s_house_M` from 1.00 to 0.71 at fiscal cost 0.37; the decoupling
intervention moves `s_house_M` to 0.73 at the *same* fiscal cost while
also delivering a 15% price drop. The cross-paradigm reform Pareto-
dominates the within-paradigm reforms on the model's own welfare metric.

## Files

- `src/stage6_olg.py` — `Stage6Params`, `decompose_retirement`,
  `population_s_house`, `compensation_for`, `feasibility_frontier`.
- `src/stage4_v3_interventions.py` — `lease_topup_99yr`, `universal_sers`,
  `decoupling`, `supply_only`, `annuity_only`, `score_stage6`.
- `notebooks/18_stage6_decoupling.py` — driver; regenerates all tables
  and figures in this writeup and writeup 14.
- `notebooks/figures/18_s_house_vs_A.png` — figure 1.
- `notebooks/figures/18_feasibility_frontier.png` — figure 2.
- `notebooks/figures/18_intervention_scatter.png` — figure 3 (writeup 14).
