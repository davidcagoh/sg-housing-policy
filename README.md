# sg-housing-policy

Applied-math investigations of Singapore's HDB system, with a focus on the
structural traps that emerge when public housing doubles as the national
retirement vehicle.

This repository is the supporting code, data, and writeups behind a
[Substack series](https://davidcagoh.substack.com/) on Singapore housing
policy. The runnable model produces every quantitative claim in those
pieces; the writeups under `projects/olg-pension-housing/writeup/` document
each modelling stage in detail.

## Premise

HDB is not just a housing programme — it is functionally the asset side
of the CPF retirement system. This entanglement creates a class of policy
problems that cannot be solved by housing reform alone, because every
lever that affects HDB prices also moves household retirement balance
sheets.

The headline findings from the current model:

- **Cash grants capitalise into prices.** At the calibration we prefer,
  the long-run pass-through is `κ ≈ 0.95 · ρ`, where ρ is the BTO share
  of total housing turnover. The structural law is invariant to the
  BTO administrative discount.
- **Subsidy incidence is non-monotone in income.** Middle-income
  households capture the largest share of grant spending; high-income
  households capture more than their share through realised-income
  gaming of the eligibility rule; very-low-income households are
  excluded by quality constraints, not by capture.
- **Supply is politically inelastic, by construction.** Once the flat
  is the retirement, no incumbent coalition will form behind a policy
  that lowers prices. Every within-paradigm reform on the political
  menu therefore solves a different problem than affordability.
- **There is exactly one Pareto-improving affordability lever in the
  model.** Pair a housing-supply expansion with a sovereign-annuity
  expansion sized to compensate the binding old-cohort type. A 15%
  supply expansion needs annuity compensation of ~5% of median mid-life
  income to hold the median voter at least nondecreasing, or 10–16% to
  hold *every* representative household nondecreasing.

## Repository layout

```
sg-housing-policy/
├── literature/           # PDFs + REFERENCES.md (annotated bibliography)
├── notes/                # working notes, memos, intervention catalogue
└── projects/
    └── olg-pension-housing/
        ├── README.md     # project-level question, scope, contract
        ├── RESEARCH-QUESTIONS.md  # falsifiable claims by stage
        ├── src/          # model code + tests
        ├── notebooks/    # driver scripts (.py) and rendered figures
        ├── data/         # raw/ (HDB, MOM, Singstat) and processed/
        └── writeup/      # one .md per modelling stage
```

The internal `wiki/` and blog-draft files under `notes/` are excluded
from this public repository (they are working state, not part of the
supporting code). The intervention catalogue and the lived-experience
audit under `notes/` are tracked because they are reusable reference
material.

## What's in `olg-pension-housing`

A stylised overlapping-generations model of HDB purchase, holding, and
sale, with three lifetime-income types, an income-gamed BTO eligibility
rule, an EIP resale wedge, and a sovereign-annuity layer.

Stages, in order of construction:

| Stage | Writeup | Headline result |
|-------|---------|-----------------|
| 1 | `01-baseline-result.md` | The transfer mechanism: any anticipated `Δp` is welfare-equivalent to an old→young transfer in the cleanest setting |
| 2 | `03-stage2-olg.md`      | Structural pass-through law: `κ ≈ 0.95 · ρ`, invariant to the BTO admin discount |
| 2 | `04-rho-and-mop.md`     | Calibration of ρ from data.gov.sg series (stock-ρ reproduces Phang's [0.6, 1.0] band) |
| 3 | `05-stage3-incidence.md`, `06-stage3v2-timing-game.md`, `07-stage3v3-vl-floor.md`, `08-endogenous-qH.md` | Non-monotone-in-income incidence; timing-game gaming reshuffles capture but not capitalisation |
| 4 | `09-stage4-frontier.md`, `10-stage4v2-psp.md` | Intervention frontier; PSP λ=1 fiscally dominates SQ; only the sovereign top-up is a clean Pareto improvement |
| 5 | `11-eip-wedge.md`, `12-eip-relaxations.md` | EIP wedge as deadweight (default) vs partial buyer-transfer; qualitative findings robust across the published calibration band |
| 6 | `13-stage6-retirement-decomposition.md`, `14-stage4v3-lease-and-sers.md` | Old-age wealth decomposed into housing + sovereign annuity; Claim 6.1 quantifies the political-feasibility frontier of supply elasticity; decoupling Pareto-dominates within-paradigm reforms at equal fiscal cost |

## Reproducing the figures and tables

Set up a Python 3.10+ environment and install dependencies:

```bash
pip install -r requirements.txt
```

Run the tests:

```bash
cd projects/olg-pension-housing
pytest src/tests/ -q
```

84 tests at last count.

Each notebook script regenerates the figures for its writeup:

```bash
cd projects/olg-pension-housing
python3 notebooks/01_baseline_olg.py        # Stage 1
python3 notebooks/03_stage2_olg.py          # Stage 2
python3 notebooks/05_stage3_incidence.py    # Stage 3
python3 notebooks/09_stage4_frontier.py     # Stage 4
python3 notebooks/11_eip_wedge.py           # Stage 5
python3 notebooks/13_sankey_grant_flows.py  # main public-facing figure
python3 notebooks/18_stage6_decoupling.py   # Stage 6
```

All figures are written to `projects/olg-pension-housing/notebooks/figures/`.

## Data sources

All data under `projects/olg-pension-housing/data/raw/` is from public
Singapore government sources:

- **HDB resale transactions, BTO bookings, BTO launches, rental
  contracts, resale price index** — [data.gov.sg](https://data.gov.sg/)
- **Median household income deciles** — [Singstat](https://www.singstat.gov.sg/)
- **Grant takeup by income** — derived from HDB Annual Reports and
  Parliamentary Questions

Processed parquet/CSV under `data/processed/` is regenerated by
preprocessing notebooks not shipped here (the raw files are sufficient
to reproduce them with the data-processing scripts in the project, but
the originals are bundled for convenience).

## House style

- **Python.** Plain stdlib + numpy + scipy + matplotlib + pandas. No new
  dependencies without a reason in the writeup.
- **Notebooks as `.py`.** Drivers live as `.py` files so diffs are
  reviewable; convert to `.ipynb` only on demand via `jupytext`.
- **Pure functions, frozen dataclasses for parameters.** Mutation is the
  enemy of reproducible policy claims.
- **Figures are products.** Every figure committed under
  `notebooks/figures/` is regenerable by running the driver script that
  produced it. No hand-edited PNGs.
- **One writeup per modelling stage.** Each writeup states what the
  stage *can* and *cannot* say. The "cannot" list is mandatory.

## What this project will not do

- Produce point forecasts of HDB prices. Stylised models give directions
  and magnitudes, not predictions.
- Take a normative position on which cohort *should* bear adjustment
  costs. The model makes the trade-off legible; the choice is political.
- Abstract over Singapore-specific features (ethnic integration policy,
  PR vs citizen tiers, en-bloc) without an explicit debt entry.

## Citing

If you use this code or refer to its findings in published work,
please cite the relevant Substack piece and link back to this
repository.

## Contact

Issues, rebuttals, and corrections are welcome. Open an issue on this
repository, or reach the author via [Substack](https://davidcagoh.substack.com/).

## License

MIT — see `LICENSE`.
