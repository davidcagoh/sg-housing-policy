"""Derived calibration targets — moments the model should match.

Pure functions of the raw loaders. Nothing here writes to disk. Callers
that want to cache results should write to `data/processed/` themselves
so the provenance stays explicit.

Each derivation corresponds to a row in the "empirical moments" table
in `RESEARCH-QUESTIONS.md`.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from .loaders import (
    load_bto_launches,
    load_income_deciles,
    load_rental_contracts,
    load_resale_transactions,
)


@dataclass(frozen=True)
class CalibrationTarget:
    """A single empirical moment the model is expected to reproduce.

    `low` and `high` bracket the acceptable range. A model run that
    falls outside `[low, high]` is a falsification signal for the
    associated claim.
    """

    name: str
    low: float
    high: float
    units: str
    claim: str
    source: str


CALIBRATION_TARGETS: tuple[CalibrationTarget, ...] = (
    CalibrationTarget(
        # Originally guessed [0.030, 0.040] from private-condo intuition; the
        # actual HDB resale yield computed from data.gov.sg "Renting Out of
        # Flats" + "Resale Flat Prices" (2021-2025 overlap) runs ~5-7%.
        # HDB renters have fewer substitutes than condo renters, so rent does
        # not scale down as fast as sale price relative to private units.
        name="hdb_resale_gross_rental_yield",
        low=0.050,
        high=0.070,
        units="ratio (annual rent / sale price)",
        claim="1.1 — d/p* should match empirical yield",
        source="data.gov.sg HDB rental approvals / HDB resale transactions, 2021-2025",
    ),
    CalibrationTarget(
        name="grant_pass_through_kappa",
        low=0.6,
        high=1.0,
        units="dimensionless",
        claim="2.1 — capitalisation of grants into resale prices",
        source="Phang Sock-Yong and related literature",
    ),
    CalibrationTarget(
        # Originally guessed [4.5, 6.0] from headline affordability discourse.
        # Computed value (median resale / 12 * mean income of deciles 5+6),
        # 2017-2024, is 3.5-4.3 (median 3.95). Stage-1 OLG cannot match this
        # because the model has no savings vehicle besides housing, which
        # inflates p* relative to income. Tagged for stages 2+, when CPF and
        # other savings options enter.
        name="price_to_income_ratio_national",
        low=3.5,
        high=4.3,
        units="ratio (median resale price / annual mean income, deciles 5-6)",
        claim="2.2, 4.x — affordability levels (stage 2+ only)",
        source="data.gov.sg HDB resale + SingStat household income by decile, 2017-2024",
    ),
)


# ---- derivations -----------------------------------------------------------


def rental_yield_series(
    *,
    rents: pd.DataFrame | None = None,
    sales: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Annualised gross rental yield by (year, town, flat_type).

    yield = (median monthly rent * 12) / median sale price

    Parameters allow injection of pre-loaded frames for testing; default
    is to call the loaders. Returns a long-form DataFrame; callers can
    aggregate further.
    """
    rents = load_rental_contracts() if rents is None else rents
    sales = load_resale_transactions() if sales is None else sales

    rents = _with_year(rents, month_col="month")
    sales = _with_year(sales, month_col="month")

    rent_med = (
        rents.groupby(["year", "town", "flat_type"], as_index=False)["monthly_rent"]
        .median()
    )
    sale_med = (
        sales.groupby(["year", "town", "flat_type"], as_index=False)["resale_price"]
        .median()
    )
    merged = rent_med.merge(sale_med, on=["year", "town", "flat_type"], how="inner")
    merged = merged.assign(
        gross_yield=(merged["monthly_rent"] * 12.0) / merged["resale_price"]
    )
    return merged


def bto_resale_gap(
    *,
    bto: pd.DataFrame | None = None,
    resale: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Average BTO–resale price gap by year, town, and flat type.

    `bto` defaults to `load_bto_launches()` (post-loader schema with
    `year`, `town`, `flat_type`, `min_price`, `max_price`).
    `resale` defaults to `load_resale_transactions()`.

    Returns columns: `year, town, flat_type, bto_midpoint, resale_price, gap`.
    The town/flat-type join can be sparse — many BTO towns do not have
    contemporaneous resale activity for the same flat type.

    NB: HDB ships BTO town names as e.g. "Punggol", and resale transactions
    as "PUNGGOL" — we upper-case town on the join key.
    """
    bto = load_bto_launches() if bto is None else bto
    resale = load_resale_transactions() if resale is None else resale

    bto = bto.assign(
        bto_midpoint=(bto["min_price"] + bto["max_price"]) / 2.0,
        town=bto["town"].str.upper(),
    )
    resale = _with_year(resale, month_col="month")

    bto_avg = (
        bto.groupby(["year", "town", "flat_type"], as_index=False)["bto_midpoint"]
        .mean()
    )
    resale_med = (
        resale.groupby(["year", "town", "flat_type"], as_index=False)["resale_price"]
        .median()
    )
    merged = bto_avg.merge(resale_med, on=["year", "town", "flat_type"], how="inner")
    return merged.assign(gap=merged["resale_price"] - merged["bto_midpoint"])


def price_to_income_ratio(
    *,
    sales: pd.DataFrame | None = None,
    income: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """National-level price-to-income ratio by year.

    Uses median resale price across all transactions and median household
    income (decile 5–6 midpoint).
    """
    sales = load_resale_transactions() if sales is None else sales
    income = load_income_deciles() if income is None else income

    sales = _with_year(sales, month_col="month")
    sale_med = sales.groupby("year", as_index=False)["resale_price"].median()

    income_median = (
        income[income["decile"].isin([5, 6])]
        .groupby("year", as_index=False)["median_monthly_income"]
        .mean()
        .rename(columns={"median_monthly_income": "median_monthly_income_d5_6"})
    )
    merged = sale_med.merge(income_median, on="year", how="inner")
    return merged.assign(
        ratio=merged["resale_price"]
        / (merged["median_monthly_income_d5_6"] * 12.0)
    )


# ---- helpers ---------------------------------------------------------------


def _with_year(df: pd.DataFrame, *, month_col: str) -> pd.DataFrame:
    """Append a `year` column derived from a month-string column.

    Returns a new frame; does not mutate input.
    """
    return df.assign(year=pd.to_datetime(df[month_col]).dt.year)
