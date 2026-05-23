# sg-housing-policy — Project Conventions

Read this before editing anything in this subdirectory.

## What this project is

Model-backed writeups on Singapore HDB policy. Every quantitative claim in a writeup must be backed by runnable code in the same project. Prose without a model is fine in `notes/`; it is not fine in `writeup/`.

## Directory contract

```
sg-housing-policy/
├── literature/      # PDFs + REFERENCES.md (annotated)
├── notes/           # working notes, half-formed ideas
├── wiki/            # _index.md, learnings.md — synthesised state
└── projects/<name>/
    ├── README.md    # the question, the plan, the scope limits
    ├── src/         # model code, many small modules
    ├── notebooks/   # driver scripts (.py preferred, jupytext-convertible)
    ├── data/        # raw/ and processed/ kept separate
    └── writeup/     # one .md per stage; each chart traceable to a notebook
```

## House style

- **Python.** Plain stdlib + numpy + scipy + matplotlib + pandas. No new dependencies without a reason in the writeup.
- **Notebooks as `.py`.** Drivers live as `.py` files so diffs are reviewable. Convert to `.ipynb` only on demand via `jupytext`.
- **Many small files.** Cap individual source files at ~400 lines. Split before that becomes painful.
- **Pure functions, frozen dataclasses for parameters.** Mutation is the enemy of reproducible policy claims.
- **Figures are products.** Every figure committed under `notebooks/figures/` must be regenerable by running the driver script that produced it. No hand-edited PNGs.

## Writeup discipline

- **One writeup per modelling stage.** `writeup/01-...`, `writeup/02-...`. Each writeup states what the stage *can* and *cannot* say. The "cannot" list is mandatory.
- **Honest about debt.** If a numerical result depends on a free parameter, name the parameter and link it to the corresponding entry in `wiki/learnings.md` under "Modelling Debts."
- **Distinguish three voices.** *The math implies* (provable from the model). *The data shows* (citation required). *I believe* (clearly flagged as opinion). Mixing these silently is the failure mode.

## What this project will not do

- It will not produce point forecasts of HDB prices. Stylised models give directions and magnitudes, not predictions.
- It will not take a normative position on which cohort *should* bear adjustment costs. It will make the trade-off legible; the choice is political.
- It will not abstract over Singapore-specific features (ethnic integration policy, PR vs citizen tiers, en-bloc) without an explicit debt entry.

## Commands

```bash
# From sg-housing-policy/
python3 projects/olg-pension-housing/notebooks/01_baseline_olg.py
```

No build system, no test suite yet. Add `pytest` once a model becomes load-bearing.
