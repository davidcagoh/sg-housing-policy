# Stage 4 v3 — scoring lease-tail and SERS-style interventions on Stage 6

**Stage:** 4 v3 (extends `writeup/10-stage4v2-psp.md` with Stage 6 welfare)
**Driver:** `notebooks/18_stage6_decoupling.py`
**Source:** `src/stage4_v3_interventions.py`
**Catalog refs:** `notes/intervention-proposals-catalog.md` §5.4, §5.5

---

## Scope

Three interventions from the leasehold/wealth section of the catalog, all
scored under the Stage 6 welfare metric (which now distinguishes housing-
equity wealth from sovereign-annuity wealth at old age).

| Catalog ref | Intervention here  | Mechanism |
|-------------|--------------------|-----------|
| §5.4 FOSG   | `lease_topup_99yr` | Sovereign restores lease-tail at year 50; cash-equivalent = per-old-agent annuity |
| §5.5 FOSG   | `universal_sers`   | Sovereign guarantees end-of-lease buyback; larger per-old annuity |
| (new)       | `decoupling`       | Paired CPF/annuity expansion + housing-supply expansion |

Two diagnostic counterfactuals isolate the two channels:
`supply_only` (supply expansion with no annuity) and `annuity_only`
(annuity with no supply change).

Items in §5.3 (VERS), §5.6 (Bala's-table publication), §5.7 (shared-equity
HDB) and §5.8 (SDP NOM) are out of scope here; SDP NOM in particular maps
to a distinct mechanism (lease-priced repurchase) that is best handled
alongside the WP-HPI=3 inverse problem in a separate stage.

## Modelling choices

The lease-tail and SERS interventions are folded into the same Stage 6
channel — they raise `A` from baseline 0 by the cash-equivalent of the
preserved housing value. The two then differ only in the size of the
recurring per-cohort cost, which lives in the writeup, not the math:

- `lease_topup_99yr(A=0.10)` represents the FOSG year-50 top-up. Calibration
  is stylised: 0.10 is 5% of `w_mid_M`, roughly the present value of the
  preserved lease tail at the project's `beta = 0.96` and a one-period
  discount.
- `universal_sers(A=0.20)` represents full reconstruction at year ~100.
  Calibration is twice the lease-tail value because full reconstruction
  preserves the entire flat, not just the tail. Sensitivity is reported.

This is intentionally simple. The mechanical difference between "save the
tail" and "rebuild the unit" is real but lives in the *fiscal cost per
unit of preserved value*, not in the welfare metric. We charge the larger
sovereign outlay against `fiscal_cost_annuity` directly.

The `decoupling` intervention is the genuinely new construct. It pairs
`A_add = 0.30` with `H_bar_multiplier = 1.15`. The annuity component
is sized to over-compensate even the binding HR type (compensation
envelope at 15% supply expansion = 0.2594, so 0.30 leaves headroom of
~14% of `w_mid_M`).

## Results

### Headline table

```
name                                       dp_R     dW_M    dW_HR    fisc  s_house_M
status-quo                              +0.0000  +0.0000  +0.0000  0.0660    1.000
lease-topup-99yr(A=0.10)                +0.0000  +0.0960  +0.0960  0.1660    0.879
lease-topup-99yr(A=0.20)                +0.0000  +0.1920  +0.1920  0.2660    0.785
universal-sers(A=0.20)                  +0.0000  +0.1920  +0.1920  0.2660    0.785
universal-sers(A=0.30)                  +0.0000  +0.2880  +0.2880  0.3660    0.708
supply-only(H_bar×1.15)                 -0.1946  +0.1170  +0.0134  0.0660    1.000
annuity-only(A+=0.30)                   +0.0000  +0.2880  +0.2880  0.3660    0.708
decoupling(A+=0.30, H_bar×1.15)         -0.1946  +0.4050  +0.3014  0.3660    0.725
```

Three facts jump out:

1. **Lease top-up and SERS look identical in the welfare ledger.** Both
   are per-old annuities; they redistribute fiscal cost into the
   retirement-wealth column at par. The mechanical difference (preserving
   tail vs full reconstruction) shows up only in the fiscal cost per dollar
   of preserved value, which is a calibration choice, not a structural
   feature of the model.
2. **Supply-only is welfare-positive for M.** Median agent gains +0.117
   per cohort from a 15% supply expansion at zero direct fiscal cost. HR,
   the binding type, gains only +0.013 — barely positive. The political
   problem in the data is that HR voters do not see the gain ex-ante;
   they see the asset-value loss.
3. **Decoupling Pareto-dominates within-paradigm reforms at equal cost.**
   At fiscal cost 0.366, decoupling delivers `dW_M = +0.405` while
   Universal SERS at `A = 0.30` delivers `dW_M = +0.288`. Decoupling
   also lowers `p_R` by 15% (Universal SERS does not). The fiscal-cost
   line is identical because the annuity component is the same; the
   "free" channel in decoupling is the supply expansion, which costs
   nothing in the model (`H_bar` is the policy-relevant supply variable
   and changing it is a one-time stock adjustment, not a flow cost).

### Why HR's gain under decoupling is smaller than M's

HR has the largest housing position (`h_HR = 1.33`) but zero BTO offset, so
they take the full `dp_R · h_HR ≈ −0.26` hit. The +0.30 annuity covers
that loss with +0.04 to spare. M has a smaller housing position
(`h_M = 1.09`) and a BTO offset (`b ≈ 0.43`), so their net resale exposure
is `(h_M − b) · dp_R ≈ −0.13`. The same 0.30 annuity leaves M with much
more headroom. This is the "rich incumbent absorbs more compensation"
pattern; under a means-tested annuity it would invert.

### Sensitivity to `A` (figure 1)

The `s_house_population` curve is concave in `A`, falling fast at first
and tapering. At `A = 0.20` (cost of a lease-tail top-up), `s_house_pop`
falls from 1.00 to 0.85. At `A = 0.40` (cost of Universal SERS plus a
modest top-up), it falls to 0.74. At `A = 0.80` (two-thirds of `w_mid_M`),
`s_house_pop` is still 0.58 — even a very generous annuity does not flip
the system below 50% housing-based, because housing equity is large in
the calibration. *Conclusion:* the policy direction is right but
politically expensive at scale.

### Sensitivity to the supply elasticity

The feasibility frontier (figure 2) reports `dA_required` as a function of
`H_bar_multiplier`. At the local margin, `dp_R ≈ −p_R · (H_bar_multiplier
− 1)` (unit elasticity of price w.r.t. supply, by Cobb-Douglas-flavoured
demand). So a 5% supply expansion needs `dA_env ≈ 0.10`, a 10% expansion
needs ~0.18, 15% needs ~0.26, and so on. The frontier is essentially
linear in the calibrated range. This is the lever the substack sequel
should report.

## What this writeup can say

- **The catalog's lease-tail and SERS interventions are equivalent in
  the welfare metric.** They differ in fiscal cost per unit of preserved
  housing value, not in the welfare consequence for old-cohort wealth.
- **The decoupling intervention dominates at equal fiscal cost.** Same
  spend; lower prices; higher M welfare; higher HR welfare (still positive,
  but smaller).
- **The political-economy cost is now legible.** Reaching 15% lower prices
  requires roughly 0.26 per cohort in annuity compensation (~13% of M's
  mid-life income). This is large, but it is bounded, and it is the
  honest number for the policy debate.

## What this writeup cannot say

- **No claim about which intervention wins under richer welfare metrics.**
  We use linear welfare (c_mid + β·c_old) throughout the project. Curvature
  in the utility function would reduce the marginal value of `A` to
  already-wealthy HR and raise it for VL — a means-tested annuity story.
- **No transition-cost accounting.** Decoupling assumes the new (`A`,
  `H_bar`) regime is achieved instantly. The transition path matters —
  particularly for cohorts caught mid-lease when policy flips.
- **Supply expansion in the model is free.** `H_bar_multiplier` is a free
  parameter; the cost of actually building more flats is not modelled.
  Adding a `c_build · ΔH_bar` term to fiscal_cost is straightforward and
  flagged as the natural next refinement.

## Files

Same files as writeup 13. The Stage 4 v3 library is in
`src/stage4_v3_interventions.py:stage4_v3_library()`.
