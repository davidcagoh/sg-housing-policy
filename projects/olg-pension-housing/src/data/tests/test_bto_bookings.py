"""Smoke test for the BTO bookings loader."""

from __future__ import annotations

import pytest

from src.data.loaders import MissingDataFile, load_bto_bookings_annual


def test_load_bto_bookings_schema() -> None:
    try:
        df = load_bto_bookings_annual()
    except MissingDataFile:
        pytest.skip("BTO bookings raw file not present; run fetch_bto_bookings first")
    assert list(df.columns) == ["year", "no_of_units"]
    assert df["year"].is_monotonic_increasing
    assert (df["no_of_units"] > 0).all()
    # FY2008-FY2024 in the current snapshot — at least 15 rows.
    assert len(df) >= 15
    # sanity: annual bookings have run in the 5k–60k range historically.
    assert df["no_of_units"].between(5_000, 60_000).all()
