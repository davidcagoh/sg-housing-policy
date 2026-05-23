# Stage 2 follow-ups — ρ calibration and MOP invariance

This writeup closes two open items from `writeup/03-stage2-olg.md`:
which ρ to use, and whether MOP friction changes κ.

---

## Part 1 — Three candidate ρ values

The Stage 2 model gives `κ ≈ 0.95 · ρ`. We compute ρ three ways:

| Definition | What it measures | ρ | Implied κ | In Phang [0.6, 1.0]? |
|---|---|---:|---:|:---:|
| **Flow ρ** | BTO bookings / (BTO + resale transactions), annual average 2017-2024 | **0.48** | **0.31** | below |
| **Stock ρ** | HDB residency share (≈ share of stock that originated from BTO) | **0.78** | **0.64** | yes |
| **Cohort ρ** | First-time-buyer share × BTO-take-up rate among FTBs | **0.43** | **0.27** | below |

Driver: `notebooks/04_rho_candidates.py`. Resale counts from data
`hdb_resale_transactions.csv`. BTO unit counts now come from
data.gov.sg dataset `d_e6079cb5bf0c2450372b1054f37e6e79`
("Bookings for New Flats, Annual"; FY2008-FY2024). Loader:
`src/data/loaders.load_bto_bookings_annual`. Fetcher:
`src/data/fetch_bto_bookings.py`. The earlier hardcoded
"launches" table is replaced; flow ρ rose ~0.05 because actual
bookings include cleared backlog from earlier launches.

### The interpretation that matters

Three different policy questions use three different ρ:

- **Affordability for new buyers (Claim 2.2).** The marginal new
  buyer's first acquisition is what binds. Use **cohort ρ ≈ 0.43**.
  Implied κ ≈ 0.27 → grants *do* meaningfully improve affordability
  (BTO net price falls much faster than p_R rises). **The strong
  form of Claim 2.2 is false at this ρ.**
- **Incumbent windfall (Claim 2.3).** The wealth held by current
  middle-aged owners is what gets repriced. Stock-based ρ is the
  right one. Use **stock ρ ≈ 0.78**. Implied κ ≈ 0.64 → incumbents
  capture roughly $0.64 of every $1 of new subsidy as a windfall.
- **Macro affordability trend (price-to-income over decades).**
  Flow ρ matters because each cohort accumulates housing at the
  flow rate. Use **flow ρ ≈ 0.48**. Implied κ ≈ 0.31.

### Punchline

Phang's [0.6, 1.0] band is **internally consistent with our
Singapore moments at the stock-ρ interpretation but not at the
flow- or cohort-ρ interpretation**. Different policy claims need
different κ. The Chua/Phang "grants buy nothing for new buyers"
claim implicitly uses stock-ρ semantics; we find it overstated
by a factor of roughly 2 when applied to the marginal new buyer.

## Part 2 — κ is invariant to MOP friction

The MOP (Minimum Occupation Period) prevents BTO buyers from
re-selling for ~5 years. In the Stage 2 model, this is a utility
cost on BTO holders during the MOP period — structurally equivalent
to a wedge in the BTO net price, which is exactly what `g_admin`
captures.

We already showed `κ = dp_R/ds` is **invariant to `g_admin`** by
construction: both `g_admin` and `s` enter the middle-age budget
linearly through `(g_admin + s) · ρ`, so the derivative with respect
to `s` doesn't see `g_admin`. Numerical verification at ρ = 0.78:

| g_admin | p_R | κ |
|---:|---:|---:|
| 0.00 | 1.667 | 0.6358 |
| 0.05 | 1.698 | 0.6359 |
| 0.10 | 1.730 | 0.6359 |
| 0.20 | 1.794 | 0.6359 |
| 0.30 | 1.857 | 0.6359 |
| 0.40 | 1.921 | 0.6359 |

κ is constant to four decimal places across this range.

### What this means

In the current Stage 2 model, **MOP friction doesn't change the
capitalisation rate**. The MOP friction can be made to bind on agent
welfare (by adding it as an exogenous utility cost), but it cannot
change how a marginal $1 of subsidy propagates into resale prices,
because:

1. ρ is exogenous — the agent doesn't choose whether to take BTO.
2. The MOP cost is sunk conditional on ρ.
3. Resale demand `h_R = H_bar − ρ` is also exogenous.
4. The Euler FOC pins `p_R` from the *marginal* trade-off between
   middle-age and old-age consumption; the level of MOP cost is
   absorbed in c_mid as a lump-sum.

### When MOP would matter

MOP starts to matter for κ only if **BTO take-up becomes
endogenous** — i.e. agents choose whether to apply for BTO,
trading off the subsidy against the MOP friction. Then changes in
`s` shift the BTO-application threshold, change effective ρ at the
population level, and change κ.

This requires lifecycle heterogeneity (some agents value moving
mid-life more than others, or income shocks drive forced moves).
That's Stage 3 territory by design.

## Decision

- **The "right" ρ is policy-question-specific.** Report κ at all
  three ρ values when discussing any Stage 4 intervention.
- **MOP friction is a microfoundation for `g_admin`, not a new
  margin for κ.** Skip implementing it as a separate model
  component until Stage 3 makes BTO take-up endogenous.
- **Move to Stage 3.** The income-heterogeneity layer simultaneously
  resolves (a) which ρ applies to whom, (b) the timing-game caveat
  in `RESEARCH-QUESTIONS.md`, and (c) the conditions under which
  MOP friction starts to bite on κ.

---

## Reproducibility

- ρ candidates: `notebooks/04_rho_candidates.py`
- MOP invariance: re-run `notebooks/03_stage2_olg.py` (the existing
  g_admin sensitivity output covers this)
- Data: `data/raw/hdb_resale_transactions.csv` for resale counts;
  BTO unit counts inlined in driver (HDB Annual Reports, cited)
