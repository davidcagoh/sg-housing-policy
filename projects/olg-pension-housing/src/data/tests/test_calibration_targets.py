"""Unit tests for the derivation functions using synthetic frames.

These tests do not touch `data/raw/`. They feed hand-built DataFrames
into the derivations to verify the arithmetic, so the suite runs
without any of the raw files being present.
"""

from __future__ import annotations

import pandas as pd
import pytest

from src.data.calibration_targets import (
    CALIBRATION_TARGETS,
    bto_resale_gap,
    price_to_income_ratio,
    rental_yield_series,
)


def test_targets_are_well_formed():
    assert len(CALIBRATION_TARGETS) >= 1
    for t in CALIBRATION_TARGETS:
        assert t.low <= t.high, t.name
        assert t.units, t.name
        assert t.claim, t.name


def test_rental_yield_arithmetic():
    rents = pd.DataFrame(
        [
            {"month": "2020-01", "town": "ANG MO KIO", "flat_type": "4 ROOM", "monthly_rent": 2000},
            {"month": "2020-06", "town": "ANG MO KIO", "flat_type": "4 ROOM", "monthly_rent": 2400},
        ]
    )
    sales = pd.DataFrame(
        [
            {"month": "2020-03", "town": "ANG MO KIO", "flat_type": "4 ROOM", "resale_price": 600_000},
            {"month": "2020-09", "town": "ANG MO KIO", "flat_type": "4 ROOM", "resale_price": 660_000},
        ]
    )
    result = rental_yield_series(rents=rents, sales=sales)
    assert len(result) == 1
    row = result.iloc[0]
    # median rent = 2200, median price = 630_000
    expected_yield = (2200 * 12) / 630_000
    assert row["gross_yield"] == pytest.approx(expected_yield)


def test_bto_resale_gap_arithmetic():
    bto = pd.DataFrame(
        [
            {
                "year": 2020,
                "town": "PUNGGOL",
                "flat_type": "4 ROOM",
                "min_price": 300_000,
                "max_price": 360_000,
            }
        ]
    )
    resale = pd.DataFrame(
        [
            {"month": "2020-06", "town": "PUNGGOL", "flat_type": "4 ROOM", "resale_price": 500_000},
            {"month": "2020-11", "town": "PUNGGOL", "flat_type": "4 ROOM", "resale_price": 520_000},
        ]
    )
    result = bto_resale_gap(bto=bto, resale=resale)
    assert len(result) == 1
    row = result.iloc[0]
    # bto midpoint = 330_000; median resale = 510_000; gap = 180_000
    assert row["gap"] == pytest.approx(180_000)


def test_price_to_income_ratio_arithmetic():
    sales = pd.DataFrame(
        [
            {"month": "2020-03", "town": "X", "flat_type": "4 ROOM", "resale_price": 480_000},
            {"month": "2020-09", "town": "X", "flat_type": "4 ROOM", "resale_price": 520_000},
        ]
    )
    income = pd.DataFrame(
        [
            {"year": 2020, "decile": 5, "median_monthly_income": 7_000},
            {"year": 2020, "decile": 6, "median_monthly_income": 9_000},
        ]
    )
    result = price_to_income_ratio(sales=sales, income=income)
    assert len(result) == 1
    row = result.iloc[0]
    # median price = 500_000; d5_6 mean = 8_000; annual = 96_000; ratio ~ 5.208
    assert row["ratio"] == pytest.approx(500_000 / 96_000)
