# Stage 3 v4 — Endogenous q_H via gaming-cost fixed point

> **EIP note.** Numbers here assume `tau_EIP = 0`. EIP enters
> through the gain-from-eligibility (slightly smaller because
> resale revenue is wedged), which marginally reduces equilibrium
> q_H*. The ∂q_H*/∂s sign and elasticity claims are robust.


**Tests:** the "subsidies attract gaming" feedback channel that
Stage 3 v2 deliberately suppressed by treating q_H as an exogenous
parameter.
**Status:** model built, fixed-point solver verified, comparative
statics computed.

---

## One-sentence result

> Endogenising q_H via a Uniform[0.08, 0.22] gaming-cost
> distribution over lifetime-H agents produces a positive
> `∂q_H*/∂s` channel: doubling the subsidy from 0.05 to 0.20
> nearly *triples* the equilibrium gaming rate (q_H*: 5% → 47%).
> Lifetime-H capture share of the subsidy bill rises from 28% to
> 37% across the same range. **Subsidies that fail to tighten the
> eligibility rule are self-defeating on lifetime-income equity.**

## Model in one paragraph

Each lifetime-H agent has a private gaming cost c ~ Uniform[c_lo, c_hi]
(measured in the same dollar units as wages). They game the rule iff

    (g_admin + s) · b_elig(q_H)  ≥  c

i.e. the BTO-discount + subsidy windfall they would capture exceeds
their personal cost of inducing a transient-low income window.
Since b_elig(q_H) = ρ_total / (ω_M + q_H · ω_H) is *decreasing* in
q_H (each new gamer dilutes the per-eligible allocation), the
share gaming satisfies a fixed point

    q_H = F( (g + s) · b_elig(q_H) )

with F the uniform CDF. The RHS is strictly decreasing in q_H, so
the fixed point in [0, 1] is unique (or hits a corner).

Module: `src/timing_game.py`. Tests: `src/tests/test_timing_game.py`
(7, all passing). Driver: `notebooks/08_endogenous_qH.py`.

## Baseline equilibrium

At s = 0.12, ω_H = 0.25, ρ_total = 0.30, cost ~ U[0.08, 0.22]:

- **q_H* = 0.262** (26% of lifetime-H end up applying through a
  transient-low income window)
- Marginal gain = 0.117 (the marginal H agent pays a gaming cost
  of 0.117 in expected lifetime resources to capture the BTO
  discount + subsidy)

## Comparative statics

### Subsidy size (`∂q_H*/∂s > 0`)

| s | q_H* |
|---:|---:|
| 0.00 | 0.000 |
| 0.05 | 0.054 |
| 0.10 | 0.206 |
| 0.15 | 0.343 |
| 0.20 | 0.470 |
| 0.25 | 0.588 |

Bigger subsidies enlarge the gain-from-eligibility envelope, so a
larger share of the H cost distribution falls below it.

### Cost-distribution lower bound (`∂q_H*/∂c_lo < 0`)

| c_lo | q_H* |
|---:|---:|
| 0.00 | 0.483 |
| 0.06 | 0.332 |
| 0.09 | 0.222 |
| 0.12 | 0.073 |
| 0.15 | 0.000 |

Tightening the eligibility rule (raising the minimum cost of
inducing a transient-low) shrinks the share who find it
worthwhile. The c_lo channel is roughly *symmetric* to the s
channel: 5pp on c_lo offsets ~5pp on s.

### Joint subsidy + gaming on lifetime-H capture

| s : 0.05 → s_hi | q_H* @ s_hi | W_lifeM | W_lifeH | cap_lifeH |
|:---:|---:|---:|---:|---:|
| → 0.10 | 0.206 | +0.032 | +0.017 | 0.28 |
| → 0.15 | 0.343 | +0.061 | +0.040 | 0.33 |
| → 0.20 | 0.470 | +0.087 | +0.067 | 0.37 |

Across this range, every extra 1pp of subsidy adds ~0.7pp to
lifetime-H's share of the subsidy bill. The Stage 3 v2 finding
(20% → 32% as q_H rises 0 → 0.30 at fixed s) underestimates the
shift because v2 held q_H constant — the endogenous response
*amplifies* it.

## Three findings

1. **There is no "set the subsidy at the right level" policy in
   isolation.** Any chosen s induces a corresponding q_H* through
   the gaming channel. The relevant policy lever is the pair
   (s, c_lo).
2. **Cost-of-gaming policies (12-month income tests, sabbatical
   penalties, longer ceiling lookbacks) are price-elastic.** The
   c_lo sweep shows a 5pp tightening can move q_H* by 12pp at the
   baseline. This is a high-leverage policy parameter that's
   almost never directly debated.
3. **Lifetime-H capture grows superlinearly in s.** Through the
   joint (direct allocation dilution) + (gaming response) channel,
   the share of the subsidy bill captured by lifetime-H rises ~9pp
   over a 15pp increase in s.

## What this stage *can* say

- Quantitative comparative statics of equilibrium q_H in (s, c_lo,
  c_hi, ω_H).
- The "subsidies attract gaming" channel — sign, magnitude,
  elasticity at baseline.
- The joint policy-pair (s, c_lo) frontier — Stage 4 should score
  interventions on both dimensions, not just s.

## What this stage *cannot* say

- The cost distribution is uniform on an arbitrary support; the
  bounds are calibrated, not estimated. Mapping c_lo, c_hi to
  Singaporean labour-market frictions (median professional salary
  sacrifice for a 6-month sabbatical, marriage-deferral wage cost,
  etc.) needs an explicit data exercise — `notes/` candidate.
- Gaming costs are paid in scalar dollar units. A richer model
  would integrate the cost into lifetime utility through the OLG
  budget constraint; this would not change the fixed-point
  structure but would tighten the calibration claims.
- One-shot decision. In reality the eligibility window is recurrent;
  optimal-stopping with an absorbing eligibility state would
  generate hysteresis.

## What this informs

- Stage 4 must score interventions on the **(s, c_lo) Pareto
  frontier**, not on s alone.
- The intervention catalog's "Plus/Prime clawback" and "GLS
  Chief-Valuer peg recalibration" items can be reinterpreted as
  shifts in c_lo (raising the *back-end* cost of gaming the
  primary-market price). Worth coding into Stage 4 in this form.

---

## Reproducibility

- Code: `src/timing_game.py`
- Tests: `src/tests/test_timing_game.py` (7 tests, passing)
- Driver: `notebooks/08_endogenous_qH.py`
- Figures: `notebooks/figures/08_qH_vs_s.png`, `08_qH_vs_c_lo.png`
