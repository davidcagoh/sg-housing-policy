"""Tests for the timing-game fixed-point solver."""

from __future__ import annotations

from dataclasses import replace

import pytest

from src.stage3_v2_olg import Stage3V2Params
from src.timing_game import (
    TimingGameParams,
    equilibrium_q_H,
    gain_from_eligibility,
)


def test_corner_no_gaming_when_cost_floor_dominates() -> None:
    """If c_lo exceeds the gain at q_H = 0, nobody games."""
    par = Stage3V2Params(s=0.12, q_H=0.0)
    # gain at q_H=0 is (g+s) * rho/omega_M = 0.22 * 0.6 = 0.132
    tg = TimingGameParams(c_lo=0.20, c_hi=0.40)
    assert equilibrium_q_H(par, tg) == 0.0


def test_corner_everyone_games_when_cost_ceiling_below_gain() -> None:
    """If c_hi is below the gain at q_H = 1, everyone games."""
    par = Stage3V2Params(s=0.12, q_H=0.0)
    tg = TimingGameParams(c_lo=0.0, c_hi=0.001)
    assert equilibrium_q_H(par, tg) == 1.0


def test_interior_fixed_point() -> None:
    """At a moderate cost distribution there's an interior q_H."""
    par = Stage3V2Params(s=0.12, q_H=0.0)
    tg = TimingGameParams(c_lo=0.08, c_hi=0.20)
    q = equilibrium_q_H(par, tg)
    assert 0.0 < q < 1.0


def test_q_H_monotone_increasing_in_subsidy() -> None:
    """Bigger subsidies attract more gaming."""
    tg = TimingGameParams(c_lo=0.05, c_hi=0.25)
    q_lo = equilibrium_q_H(Stage3V2Params(s=0.05, q_H=0.0), tg)
    q_md = equilibrium_q_H(Stage3V2Params(s=0.12, q_H=0.0), tg)
    q_hi = equilibrium_q_H(Stage3V2Params(s=0.20, q_H=0.0), tg)
    assert q_lo <= q_md <= q_hi


def test_q_H_monotone_decreasing_in_cost_floor() -> None:
    """Raising the lowest gaming cost reduces gaming."""
    par = Stage3V2Params(s=0.12, q_H=0.0)
    q_loose = equilibrium_q_H(par, TimingGameParams(c_lo=0.05, c_hi=0.25))
    q_tight = equilibrium_q_H(par, TimingGameParams(c_lo=0.12, c_hi=0.25))
    assert q_loose >= q_tight


def test_gain_invariant_in_q_H_via_b_elig_only() -> None:
    """gain_from_eligibility uses q_H only through b_elig."""
    par = Stage3V2Params(s=0.12, q_H=0.0)
    g0 = gain_from_eligibility(par, 0.0)
    g_high = gain_from_eligibility(par, 0.5)
    # b_elig falls when q_H rises -> gain falls
    assert g_high < g0


def test_invalid_tg_rejected() -> None:
    with pytest.raises(ValueError):
        TimingGameParams(c_lo=-0.01, c_hi=0.1)
    with pytest.raises(ValueError):
        TimingGameParams(c_lo=0.20, c_hi=0.10)
