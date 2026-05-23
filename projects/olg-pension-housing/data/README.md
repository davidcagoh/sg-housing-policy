# Data

Raw inputs go in `data/raw/`. Processed/derived files go in `data/processed/`.
Nothing in `processed/` should be hand-edited — it must be regenerable from `raw/`.

The loaders in `src/data/loaders.py` expect the filenames listed below. If a
loader raises `MissingDataFile`, the message will tell you exactly which file
to drop where and where to download it from.

## Files to obtain

### 1. HDB resale price index (quarterly)

- **File:** `raw/hdb_resale_price_index.csv`
- **Source:** data.gov.sg → "HDB Resale Price Index"
  (https://data.gov.sg/datasets?query=hdb+resale+price+index)
- **Columns expected:** `quarter` (e.g. "2024-Q1"), `index` (numeric, base 2009-Q1 = 100)
- **Used by:** rental-yield calibration (stage 1), price-to-income trajectory (stage 2/4)

### 2. HDB resale transactions (median price by flat type and town)

- **File:** `raw/hdb_resale_transactions.csv`
- **Source:** data.gov.sg → "Resale Flat Prices"
- **Columns expected:** `month`, `town`, `flat_type`, `resale_price` (numeric SGD)
- **Used by:** BTO–resale gap calibration (stage 2)

### 3. HDB rental contracts (for rental yield)

- **File:** `raw/hdb_rental_contracts.csv`
- **Source:** data.gov.sg → "Renting Out of Flats — Approved Cases"
- **Columns expected:** `month`, `town`, `flat_type`, `monthly_rent` (numeric SGD)
- **Used by:** rental-yield calibration (stage 1)

### 4. BTO launch prices

- **File:** `raw/hdb_bto_launches.csv`
- **Source:** data.gov.sg dataset `d_2d493bdcc1d9a44828b6e71cb095b88d`
  ("Price Range of HDB Flats Offered", FY2008–FY2024)
- **Native schema:** `financial_year, town, room_type,
  min_selling_price, max_selling_price, min_selling_price_less_ahg_shg,
  max_selling_price_less_ahg_shg`. The loader normalises to `year, town,
  flat_type, min_price, max_price, min_price_post_grant, max_price_post_grant`.
- **Used by:** BTO–resale gap calibration (stage 2)
- **Limitation:** annual aggregates only, not per-launch. Some rows have
  `-` for missing prices and are dropped.

### 5. Mean household income by decile

- **File:** `raw/median_household_income_deciles.csv`
  (kept the name for cross-project consistency, but the value is mean —
  see loader docstring)
- **Source:** data.gov.sg dataset `d_a0a94216a4bb495fcd8682934ce85003`
  (SingStat "Average Monthly Household Employment Income … by Deciles",
  annual 2000–2024)
- **Native schema:** wide form with rows = deciles, columns = years.
  Loader pivots to long form with columns `year, decile (1-10),
  median_monthly_income`.
- **Used by:** price-to-income ratio (stage 2+), heterogeneous types (stage 3)

### 6. Grant take-up (proxy — by scheme, not income band)

- **File:** `raw/grant_takeup_by_income.csv`
- **Source:** data.gov.sg dataset `d_a223380e5856cf06f7eac223e5902230`
  ("CPF Housing Grants Awarded by Type")
- **Caveat:** the public dataset breaks grants down by *scheme*
  (CPF Housing Grant, AHG, SHG, EHG variants) not by income band.
  Schemes are themselves income-targeted, so this serves as a coarse
  proxy for stage 3 incidence work. A true income-band breakdown
  would require an HDB FOI request.
- **Native schema:** `financial_year, housing_grant_scheme, type_of_grant,
  no_of_hh`. Loader coerces `no_of_hh` to numeric (NaN for "na").
- **Used by:** stage 3 incidence validation (with the caveat above flagged
  as a known modelling debt in the writeup)

## Note on licensing

data.gov.sg is Singapore Open Data Licence v1.0 — attribution required.
URA REALIS data is commercial; do not commit raw extracts to git.
HDB Annual Report figures are public but transcribed numbers; cite the
specific report year in the CSV header.

## Currently checked in

Nothing under `raw/` or `processed/` is committed. `.gitkeep` files preserve
the directory structure. Pull each file as needed when running the
corresponding calibration.
