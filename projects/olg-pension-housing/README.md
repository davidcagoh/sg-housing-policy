# olg-pension-housing

An overlapping-generations model of the Singapore HDB–CPF system, used to formalise the "you cannot lower housing prices without destroying pensions" trap and to evaluate transition paths out of it.

## Core question

If HDB resale prices are simultaneously (a) the consumption good "shelter" for working-age households and (b) the largest retirement asset for retiring households, then any price path is a transfer between cohorts. What set of policy instruments — if any — can reduce the price-to-income ratio for new buyers *without* a wealth shock to existing owners large enough to be politically infeasible?

## Why OLG

Standard housing-affordability models treat price as a market-clearing variable in a single-period setup. That framing cannot represent the central Singapore problem, which is that *the same asset* sits on both sides of the generational ledger. OLG (Samuelson 1958, Diamond 1965) is the minimal framework where:

- Each cohort is born, works, buys housing, retires, and dies in finite time.
- The retirement asset of cohort *t* is the housing demand of cohort *t+1*.
- Policy interventions have explicit incidence by cohort, not just by income.

## Plan

1. **Baseline OLG** — three-period agents (young / working / retired), housing as the only store of value, no government. Reproduce the standard result that any anticipated price drop is a wealth transfer from old to young.
2. **+ CPF/HDB mechanics** — add forced savings, OA-housing tie, BTO subsidy as a wedge between primary-market and resale-market prices.
3. **+ Heterogeneous households** — at least two income types, so subsidy incidence becomes observable.
4. **Transition experiments** — model candidate interventions:
   - Sovereign top-up fund that compensates old cohorts as resale prices fall.
   - Gradual de-linking of CPF retirement adequacy from housing equity.
   - Per-cohort price caps on the primary market only.
   - Land-value-only ownership (Singapore already does this implicitly via 99-year leases — what changes if the leasehold structure is made explicit in pension calculations?).
5. **Welfare accounting** — report each intervention's incidence by (cohort × income type), and the implicit fiscal cost.

## Honest scope limits

- This is a stylised model, not a forecast. Numbers should be read as *directions and orders of magnitude*, not point predictions.
- Singapore's housing market has features (en-bloc redevelopment, ethnic integration policy, foreign buyer rules, PR vs citizen tiers) that the baseline will abstract away. Each abstraction is a debt to flag in the writeup.
- The model will not resolve the normative question of which cohort *should* bear the adjustment cost. It can only make the trade-off legible.

## Structure

- `src/` — model code (Python). Prefer many small modules over one large file.
- `notebooks/` — exploratory Jupyter work, calibration, sensitivity analysis.
- `data/` — HDB resale price series, CPF balances, demographic projections. Keep raw and processed separate.
- `writeup/` — the model-backed essay. Every chart sourced from a notebook in this project.

## References to gather

- Chua Beng Huat — *Public Housing in Singapore* (academia.sg piece linked from parent repo notes).
- Phang Sock-Yong — work on Singapore housing policy and pension entanglement.
- Diamond (1965), Samuelson (1958) — OLG foundations.
- Glaeser & Gyourko — housing supply elasticity literature.
- Piketty — capital-housing dynamics, intergenerational wealth.

(Drop PDFs into `../../literature/` and reference them from `writeup/`.)
