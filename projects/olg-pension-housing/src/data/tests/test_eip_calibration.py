"""Tests for the EIP phi calibration."""

from __future__ import annotations

import pytest

from src.data.eip_calibration import (
    ETH_SHARE_BY_INCOME,
    P_SAT_BY_ETHNICITY,
    TAU_EIP_CALIBRATED,
    calibrate_phi,
    calibrated_phi_triple,
)


def test_ethnic_shares_sum_to_one() -> None:
    for income_type, shares in ETH_SHARE_BY_INCOME.items():
        s = sum(shares.values())
        assert s == pytest.approx(1.0, abs=0.005), f"{income_type}: {s}"


def test_phi_decomposition_sums_correctly() -> None:
    for income_type in ("VL", "M", "H"):
        cal = calibrate_phi(income_type)
        assert cal.phi == pytest.approx(sum(cal.decomposition.values()), abs=1e-12)


def test_phi_is_regressive_in_income() -> None:
    """Lower-income types face higher phi because their ethnic
    composition is over-weighted toward high-saturation ethnicities."""
    phi_VL, phi_M, phi_H = calibrated_phi_triple()
    assert phi_VL > phi_M > phi_H


def test_phi_in_plausible_range() -> None:
    """Calibrated phi should be in the literature-plausible band."""
    phi_VL, phi_M, phi_H = calibrated_phi_triple()
    assert 0.05 < phi_VL < 0.20
    assert 0.05 < phi_M < 0.15
    assert 0.05 < phi_H < 0.12


def test_tau_at_literature_midpoint() -> None:
    assert TAU_EIP_CALIBRATED == 0.06


def test_invalid_income_type_rejected() -> None:
    with pytest.raises(ValueError):
        calibrate_phi("nonsense")
