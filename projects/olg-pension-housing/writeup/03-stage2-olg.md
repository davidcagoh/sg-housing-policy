# Stage 2 — Structural κ from the BTO/resale OLG extension

**Tests:** Claims 2.1 (capitalisation), 2.2 (affordability invariance),
2.3 (incumbent windfall).
**Status:** model built and calibrated. Headline κ is identified
structurally and is internally consistent with Phang's [0.6, 1.0]
*only at high BTO shares ρ ≥ ~0.75*.

---

## One-sentence result

> At Singapore's flow-level BTO share ρ ≈ 0.30, the structural model
> implies κ ≈ 0.17 — well below Phang's [0.6, 1.0] band. The Phang
> band is reproduced only when ρ ≥ 0.75, which is closer to a
> *lifetime* BTO share (most HDB households acquire their primary
> dwelling via BTO at least once). **Whether Phang's claim is
> internally consistent with our other moments turns on which ρ is
> the right one to use.**

## Model in one paragraph

Three-period OLG with a single resale price `p_R`. Each middle-age
agent is allocated ρ units of BTO at administered price
`p_R − g_admin − s` and chooses `h_R` units of resale at `p_R`,
holding total `H_bar = ρ + h_R`. At old age the agent receives
dividend `d` on the full stock, sells the resale portion into the
market, and loses the BTO portion to demolition — the depreciation
margin that keeps aggregate stock stationary. Subsidy `s` enters as
a lump-sum transfer of `s · ρ` to the middle-age cohort; it then
gets capitalised into `p_R` via the Euler condition. The structural
κ is `d p_R / d s`, computed by central difference.

Module: `src/stage2_olg.py`. Driver: `notebooks/03_stage2_olg.py`.
At ρ = s = g_admin = 0 the model reproduces Stage 1's
p* = 0.9767 to 12 decimal places.

## Headline κ

At the calibration point (`d = 0.0586`, `ρ = 0.30`, `g_admin = 0.10`,
`s = 0.12`):

- `p_R` = 1.1834
- implied yield `d/p_R` = 4.95% (within the empirical 5–7% band)
- BTO–resale gap / p_R = 18.6%
- **κ = 0.174**

## κ across BTO share ρ

κ is nearly linear in ρ at this calibration:

| ρ | κ |
|---|---:|
| 0.10 | 0.052 |
| 0.30 | 0.174 |
| 0.50 | 0.330 |
| 0.70 | 0.535 |
| 0.75 | 0.596 |
| 0.80 | 0.663 |
| 0.90 | 0.816 |
| 0.95 | 0.903 |

The Phang band [0.6, 1.0] corresponds to ρ ≳ 0.75 in our model.

**Mechanism.** A $1 subsidy lands on ρ units of BTO, transferring
`ρ × $1` of lump-sum wealth to the middle-age cohort. Roughly 95%
of that transfer is then capitalised into resale price (the Euler
condition does most of the work). So κ ≈ 0.95 × ρ.

## κ is invariant to `g_admin`

The structural BTO discount `g_admin` raises the level of `p_R` and
the level of the implied BTO–resale gap, but does **not** change
`dp_R/ds`. Both `g_admin` and `s` enter the middle-age budget
identically as `(g_admin + s) × ρ`; the derivative with respect to
`s` ignores `g_admin` by construction. Empirically this is
convenient: we do not need to pin down `g_admin` to read off κ.

## Claim 2.x checks at the calibration point (ρ = 0.30)

### Claim 2.1 — capitalisation

κ > 0 confirmed; magnitude (0.17) does not match the Phang band
unless ρ is taken to be a lifetime share.

### Claim 2.2 — affordability invariance

The strong form of Claim 2.2 says `p_R / w_mid` (price-to-income for
the marginal new buyer) is invariant to `s`. The model says it
**isn't** at ρ = 0.30:

| s | p_R | p_R / w_mid | BTO net price |
|---:|---:|---:|---:|
| 0.00 | 1.163 | 0.581 | 1.063 |
| 0.10 | 1.180 | 0.590 | 0.980 |
| 0.20 | 1.197 | 0.599 | 0.897 |

p_R rises ~3% across the s = 0 → 0.20 range, but BTO net price
falls ~16%. **At ρ = 0.30, grants do meaningfully improve
affordability for new buyers** — the strong Claim 2.2 over-states
the trap. At ρ ≈ 0.95, p_R would rise nearly one-for-one with s
and Claim 2.2 would hold.

### Claim 2.3 — incumbent windfall

Old-cohort wealth transfer from s : 0.05 → 0.15:
**+0.012 model units, ≈ +1.4% of baseline old-age consumption.**

Small at ρ = 0.30 because κ is small there. Scales with ρ exactly
as κ does.

## What this stage *can* say

1. **κ is identified structurally** by the Euler condition once
   ρ, β, σ, d are pinned down. We no longer need a reduced-form
   κ estimator.
2. **The Phang band is a high-ρ result.** Whether it applies to
   Singapore depends on whether the policy-relevant ρ is the
   flow share (~0.30) or the lifetime share (~0.75–0.85).
3. **The mechanism is symmetric.** Higher s helps new buyers
   (BTO net price falls more than p_R rises) and helps incumbents
   (p_R rises). The "no affordability gain" Chua/Phang claim is
   *only* literally true at the high-ρ limit.

## What this stage *cannot* say

1. **MOP friction is absent.** BTO and resale are perfect
   substitutes once held; the MOP wait imposes no welfare cost.
   Stage 3 will revisit when lifecycle heterogeneity is added.
2. **Single household type.** No income heterogeneity. Grants are
   not income-tested in the model. Stage 3.
3. **Fixed aggregate stock `H_bar`.** No supply elasticity. ρ is
   set by HDB policy, not the construction sector.
4. **Static comparative statics.** We compute κ at the new steady
   state. Transition dynamics (how long it takes for a subsidy
   change to fully capitalise) are out of scope.
5. **The "right ρ" is unresolved.** The headline number depends on
   whether ρ is the flow share, lifetime share, or the share of
   the marginal buyer's transaction. This is the modelling debt
   that most influences the κ comparison.

## What sharpens this next

Ordered by value-per-effort:

1. **Resolve the ρ definition.** Compute three candidate ρ values:
   (a) flow ρ = BTO completions / HDB transactions per year,
   (b) lifetime ρ = average share of household lifetime housing
   acquired via BTO (HDB survey data if available),
   (c) marginal ρ = probability that a marginal new buyer comes
   from a BTO ballot. Pick the one most consistent with what
   Phang's empirical κ actually estimates.
2. **Add MOP friction.** Stage 2 currently treats BTO and resale
   as perfect substitutes. Adding a wait cost (BTO units cannot
   be resold for T_mop periods) would matter for households that
   want to move during young/middle age.
3. **Heterogeneity.** Stage 3 adds two income types and an income-
   tested grant. The structural κ will then vary across income
   bins, and the question becomes "whose κ matters" — the
   marginal buyer's, or a weighted average.

## Decision

- **Stage 2 model written and calibrated.** Ready to extend.
- **κ ∈ [0.05, 0.90]** across plausible ρ. The Phang/Chua claim
  is *not* contradicted by the rest of the Singapore macro data
  *if* the right ρ is high. We have given them a steel-manned
  version of their argument.
- **Move to Stage 3** next, where the ρ-definition question
  resolves itself: heterogeneity makes "BTO share of which agent
  type" explicit.

---

## Reproducibility

- Code: `src/stage2_olg.py`
- Driver: `notebooks/03_stage2_olg.py`
- Figures: `notebooks/figures/03_kappa_vs_rho.png`,
  `notebooks/figures/03_kappa_vs_gadmin.png`
- Calibration target row: `grant_pass_through_kappa` in
  `src/data/calibration_targets.py` remains the Phang band
  [0.6, 1.0]. The model can reproduce this band but only at high
  ρ — flagged here as a calibration debt.
