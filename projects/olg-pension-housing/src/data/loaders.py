"""Typed loaders for empirical inputs.

Every loader follows the same shape:

    1. Resolve the expected absolute path under `data/raw/`.
    2. If the file is missing, raise `MissingDataFile` with download
       instructions sourced from `data/README.md`.
    3. Read the CSV with explicit dtypes and a schema check.
    4. Return a `pandas.DataFrame` with stable column names.

Loaders never write to `data/processed/` themselves. Derivations live in
`calibration_targets.py`.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import pandas as pd

# project root is three levels up from this file:
#   src/data/loaders.py -> src/data -> src -> project root
DATA_ROOT = Path(__file__).resolve().parents[2] / "data"
RAW = DATA_ROOT / "raw"


class MissingDataFile(FileNotFoundError):
    """Raised when a required raw file is not present.

    The message includes the expected path and a pointer to the section
    of `data/README.md` that explains where to get it.
    """


@dataclass(frozen=True)
class _Spec:
    """Schema descriptor for a raw CSV.

    `name` is the README section header so the error message can point
    users to the right place.
    """

    filename: str
    required_columns: tuple[str, ...]
    readme_section: str


_SPECS: dict[str, _Spec] = {
    "resale_price_index": _Spec(
        filename="hdb_resale_price_index.csv",
        required_columns=("quarter", "index"),
        readme_section="1. HDB resale price index",
    ),
    "resale_transactions": _Spec(
        filename="hdb_resale_transactions.csv",
        required_columns=("month", "town", "flat_type", "resale_price"),
        readme_section="2. HDB resale transactions",
    ),
    "rental_contracts": _Spec(
        # data.gov.sg ships this with `rent_approval_date` instead of `month`
        # and flat types like "4-ROOM" instead of "4 ROOM". `load_rental_contracts`
        # normalises both so downstream code sees one schema.
        filename="hdb_rental_contracts.csv",
        required_columns=("rent_approval_date", "town", "flat_type", "monthly_rent"),
        readme_section="3. HDB rental contracts",
    ),
    "bto_launches": _Spec(
        # HDB ships this annually by financial year. `load_bto_launches`
        # renames columns to the project's standard schema and produces
        # both raw and post-grant (AHG/SHG) price columns. Room types
        # like "4-room" are also normalised to "4 ROOM".
        filename="hdb_bto_launches.csv",
        required_columns=(
            "financial_year", "town", "room_type",
            "min_selling_price", "max_selling_price",
        ),
        readme_section="4. BTO launch prices",
    ),
    "income_deciles": _Spec(
        # SingStat ships this in wide form (rows = deciles, columns = years,
        # first column "Dollar" labelling the decile). `load_income_deciles`
        # pivots to the long form (year, decile, median_monthly_income) the
        # rest of the project expects. Despite the filename, the upstream
        # value is mean (average) employment income, not median.
        filename="median_household_income_deciles.csv",
        required_columns=("Dollar",),
        readme_section="5. Median household income by decile",
    ),
    "bto_bookings_annual": _Spec(
        # data.gov.sg dataset d_e6079cb5bf0c2450372b1054f37e6e79 ships
        # annual aggregate BTO bookings (FY2008-FY2024). Two columns:
        # financial_year, no_of_units. Bookings (≤ launches) is the
        # tightest publicly-released proxy for cohort BTO supply.
        filename="hdb_bto_bookings_annual.csv",
        required_columns=("financial_year", "no_of_units"),
        readme_section="7. BTO bookings (annual aggregate)",
    ),
    "grant_takeup": _Spec(
        # The public dataset breaks grants down by scheme, not income band.
        # Schemes (AHG, SHG, Family Grant, etc.) are themselves
        # income-targeted, so this serves as a coarse proxy for stage 3
        # incidence work. True income-band breakdowns require FOI / HDB
        # annual reports.
        filename="grant_takeup_by_income.csv",
        required_columns=(
            "financial_year", "housing_grant_scheme", "type_of_grant", "no_of_hh",
        ),
        readme_section="6. Grant take-up by income",
    ),
}


def _resolve(key: str) -> Path:
    spec = _SPECS[key]
    path = RAW / spec.filename
    if not path.exists():
        raise MissingDataFile(
            f"Expected raw file not found: {path}\n"
            f"See `data/README.md` section '{spec.readme_section}' for "
            f"the source URL and the columns it must contain."
        )
    return path


def _read_with_schema(key: str) -> pd.DataFrame:
    spec = _SPECS[key]
    path = _resolve(key)
    df = pd.read_csv(path)
    missing = _missing_columns(df.columns, spec.required_columns)
    if missing:
        raise ValueError(
            f"{path.name} is missing required columns: {missing}. "
            f"See `data/README.md` section '{spec.readme_section}'."
        )
    return df


def _missing_columns(present: Iterable[str], required: Iterable[str]) -> list[str]:
    present_set = set(present)
    return [c for c in required if c not in present_set]


# ---- public loaders --------------------------------------------------------


def load_resale_price_index() -> pd.DataFrame:
    """Quarterly HDB resale price index (base = 100 at a given quarter)."""
    return _read_with_schema("resale_price_index")


def load_resale_transactions() -> pd.DataFrame:
    """Per-transaction resale prices by month, town, and flat type."""
    return _read_with_schema("resale_transactions")


_HISTORICAL_RESALE_FILES: tuple[str, ...] = (
    "hdb_resale_transactions_1990_1999.csv",
    "hdb_resale_transactions_2000_2012feb.csv",
    "hdb_resale_transactions_2012mar_2014.csv",
    "hdb_resale_transactions_2015_2016.csv",
)


def load_resale_transactions_full() -> pd.DataFrame:
    """All HDB resale transactions back to 1990.

    Concatenates the four pre-2017 era CSVs (downloaded by
    `data.fetch_resale_history`) with the 2017+ file. All files are
    harmonised on the common-subset schema (month, town, flat_type,
    resale_price) so they stack cleanly. Town casing is normalised
    to upper-case to match the 2017+ file's convention.
    """
    frames: list[pd.DataFrame] = []
    for fname in _HISTORICAL_RESALE_FILES:
        path = RAW / fname
        if not path.exists():
            raise MissingDataFile(
                f"Historical resale file not found: {path}. "
                f"Run `python3 -m data.fetch_resale_history` from src/ to download."
            )
        df = pd.read_csv(path, usecols=list(COMMON_RESALE_COLUMNS))
        frames.append(df)
    # 2017+ already covered by `load_resale_transactions`
    current = load_resale_transactions()[list(COMMON_RESALE_COLUMNS)]
    frames.append(current)
    full = pd.concat(frames, ignore_index=True)
    full["town"] = full["town"].astype(str).str.strip().str.upper()
    full["flat_type"] = full["flat_type"].astype(str).str.strip().str.upper()
    full["resale_price"] = pd.to_numeric(full["resale_price"], errors="coerce")
    return full.dropna(subset=["resale_price"]).reset_index(drop=True)


COMMON_RESALE_COLUMNS = ("month", "town", "flat_type", "resale_price")


def load_rental_contracts() -> pd.DataFrame:
    """Approved HDB rental contracts by month, town, and flat type.

    Normalises two upstream quirks: renames `rent_approval_date` → `month`
    and rewrites flat types like `"4-ROOM"` → `"4 ROOM"` so the column
    aligns with the resale-transactions frame.
    """
    df = _read_with_schema("rental_contracts")
    return df.rename(columns={"rent_approval_date": "month"}).assign(
        flat_type=df["flat_type"].str.replace("-", " ", regex=False)
    )


def load_bto_bookings_annual() -> pd.DataFrame:
    """Annual aggregate BTO bookings from data.gov.sg.

    Returns columns: ``year`` (int, FY start), ``no_of_units`` (int).
    Bookings (rather than launches) is the publicly-released annual
    series; it covers FY2008-FY2024 in the current snapshot.
    """
    df = _read_with_schema("bto_bookings_annual")
    out = pd.DataFrame(
        {
            "year": df["financial_year"].astype(int),
            "no_of_units": pd.to_numeric(df["no_of_units"], errors="raise").astype(int),
        }
    )
    return out.sort_values("year").reset_index(drop=True)


def load_bto_launches() -> pd.DataFrame:
    """BTO launch price ranges by financial year, town, and flat type.

    Normalises HDB's wide schema:
      `financial_year`             -> `year` (int, FY start year)
      `room_type` "4-room"         -> `flat_type` "4 ROOM"
      `min_selling_price`          -> `min_price`
      `max_selling_price`          -> `max_price`
      `*_less_ahg_shg` (post-grant) -> `min_price_post_grant` / `max_price_post_grant`

    Post-grant prices are zero in years where AHG/SHG had not yet been
    introduced; callers should filter accordingly.
    """
    df = _read_with_schema("bto_launches")
    # Some cells are literal "-" for missing values; coerce to NaN.
    price_cols = (
        "min_selling_price",
        "max_selling_price",
        "min_selling_price_less_ahg_shg",
        "max_selling_price_less_ahg_shg",
    )
    for c in price_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    out = pd.DataFrame(
        {
            "year": df["financial_year"].astype(int),
            "town": df["town"].str.strip(),
            "flat_type": (
                df["room_type"].str.strip().str.replace("-", " ", regex=False).str.upper()
            ),
            "min_price": df["min_selling_price"],
            "max_price": df["max_selling_price"],
            "min_price_post_grant": df["min_selling_price_less_ahg_shg"],
            "max_price_post_grant": df["max_selling_price_less_ahg_shg"],
        }
    )
    return out.dropna(subset=["min_price", "max_price"]).reset_index(drop=True)


_DECILE_LABELS = {
    "1st (Lowest)": 1, "2nd": 2, "3rd": 3, "4th": 4, "5th": 5,
    "6th": 6, "7th": 7, "8th": 8, "9th": 9, "10th (Highest)": 10,
}


def load_income_deciles() -> pd.DataFrame:
    """Mean monthly household employment income by decile and year (long form).

    SingStat ships the file in wide format with rows per decile and a column
    per year. We pivot to long form (`year` int, `decile` int 1-10,
    `median_monthly_income` float) so the schema matches the rest of the
    project. The `Total` and `Average` rows are dropped.

    NB: the upstream value is the mean (average), not the median. The column
    is named `median_monthly_income` for cross-project consistency; the
    distinction matters for stage-3 incidence work and will be revisited
    there.
    """
    df = _read_with_schema("income_deciles")
    df = df[df["Dollar"].isin(_DECILE_LABELS)].copy()
    df["decile"] = df["Dollar"].map(_DECILE_LABELS).astype(int)
    long = df.drop(columns=["Dollar"]).melt(
        id_vars=["decile"], var_name="year", value_name="median_monthly_income"
    )
    long["year"] = long["year"].astype(int)
    long["median_monthly_income"] = pd.to_numeric(
        long["median_monthly_income"], errors="coerce"
    )
    return long.dropna(subset=["median_monthly_income"]).reset_index(drop=True)


def load_grant_takeup() -> pd.DataFrame:
    """CPF Housing Grant awards by year, scheme, and grant type.

    Returns the dataset as-shipped with one renaming for project consistency:
    `financial_year` → `year` (int). `no_of_hh` (string with possible "na")
    is coerced to numeric with NaN for missing.
    """
    df = _read_with_schema("grant_takeup")
    return df.rename(columns={"financial_year": "year"}).assign(
        year=df["financial_year"].astype(int),
        no_of_hh=pd.to_numeric(df["no_of_hh"], errors="coerce"),
    )
