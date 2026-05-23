# Stage 1: The baseline result

> One unit of housing changing hands between cohorts. No CPF, no BTO, no government.
> This is the cleanest statement of the trap before we add any Singapore-specific machinery.

## Setup

Three-period overlapping generations. Each cohort works in youth and middle age, retires in old age, and dies. Housing is the only store of value — there is no bond, no productive capital, no government. The aggregate housing stock is fixed.

## The claim

In stationary equilibrium with our calibration (`beta = 0.96`, `sigma = 1.5`, wages `1.0 / 2.0 / 0`, housing dividend `d ≈ 0.0586`), the equilibrium housing price is `p* = 0.9767` consumption units per unit of housing.

If the government credibly announces a price path that ends 20% lower than `p*`, the cohort retiring at the moment of revaluation loses **0.1953 consumption units** — exactly 20% of their housing wealth. The cohort buying at the new price gains the same amount. Net societal wealth change: zero. This is a pure transfer.

See `../notebooks/figures/02_cohort_incidence.png`.

## Calibration

The housing dividend `d` is the only structural parameter with a direct empirical counterpart at this stage. *The data shows* that HDB resale gross rental yields run 5.3%–6.8% across the 2021–2025 window (data.gov.sg rental approvals divided by resale transactions, by year/town/flat-type, median 6.0%). We calibrate `d` so that `d / p* = 0.06`, which gives `d ≈ 0.0586`.

*The math implies* that `p*` is monotonically decreasing in `d`: a higher dividend raises old-age consumption mechanically, which the agent rebalances against by paying a lower upfront price. In the range we calibrate over (`d ∈ [0.049, 0.068]`), `p*` varies only between 0.978 and 0.975 — the stage-1 transfer result is robust to the exact yield target inside the empirical band.

## Method

The stationary price `p*` is the unique root of the housing-market excess-demand function `h(p) − 1`, where `h(p)` is the middle-aged cohort's optimal holding given the CRRA Euler condition. The closed form is

```
h(p) = (r·w_mid − w_old) / (r·p + (p + d))
where r = (β·(p + d) / p)^{1/σ}
```

`h(p)` is monotonically decreasing on `(0, w_mid)`, so the equilibrium is unique and is solved by Brent's method on the residual. This replaces the stage-1 demo loop (5000-point grid argmax + 10% sign-step tâtonnement), which converged to `p* ≈ 0.99` — about 1.4% high — and would have failed entirely with the multi-market structure required for stage 2.

## Why this matters before we add anything

Three things are already true in the baseline:

1. **The transfer is unavoidable.** It is not a feature of CPF, BTO, or Singapore-specific policy. It is a feature of any economy where the same asset stores retirement wealth and provides shelter.
2. **The transfer is observable and bounded.** It equals `(Δp) × h_held`. This is the *minimum* size of the politically uncomfortable redistribution. Any real-world price reform costs at least this much.
3. **The trap is symmetric.** A price *increase* is also a transfer — from the young to the old. The status quo is a continuous transfer in that direction.

Point 3 is the one most often missed in public discussion. "Doing nothing" is not neutral; it is a policy of continuous intergenerational transfer toward incumbents. The Singapore problem is not that adjustment costs something — it is that *non-adjustment also costs something*, but the cost is invisible because it accrues to people who do not yet have a vote.

## What this stage cannot say

- Nothing about whether Singapore's *level* of `p*` is too high. The model has no welfare benchmark for the right ratio of housing wealth to lifetime income.
- Nothing about distributional effects within a cohort. All agents in a cohort are identical here.
- Nothing about the role of CPF, BTO subsidies, or the leasehold structure. Those enter in stages 2–4.
- Nothing about supply elasticity. The housing stock is fixed by assumption.

## What stage 2 needs to add

The Chua Beng Huat observation — *"cash grants do not reduce prices"* — is a claim about what happens when government subsidises the buyer side without touching supply or the resale market. To represent that, stage 2 needs:

- A primary market (BTO) with administered price, separate from a resale market with market-clearing price.
- A subsidy `s` applied at the primary market only.
- A friction that prevents instant arbitrage between the two markets (MOP — Minimum Occupation Period).

The expected stage-2 result, which we will verify rather than assume, is that the long-run incidence of `s` falls on resale prices via the option value of moving from BTO to resale after MOP, leaving the affordability ratio unchanged for the marginal buyer.
