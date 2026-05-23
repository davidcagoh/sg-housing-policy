"""Tests for Stage 3 v3 — VL affordability floor."""

from __future__ import annotations

import pytest

from src.stage3_v2_olg import Stage3V2Params, solve_stage3_v2
from src.stage3_v3_olg import (
    Stage3V3Params,
    aggregate_kappa,
    solve_stage3_v3,
)


def test_zero_floor_collapses_to_v2() -> None:
    par_v3 = Stage3V3Params(s=0.12, q_H=0.10, c_min_VL=0.0)
    par_v2 = Stage3V2Params(s=0.12, q_H=0.10)
    eq_v3 = solve_stage3_v3(par_v3)
    eq_v2 = solve_stage3_v2(par_v2)
    assert not eq_v3.floor_binding
    assert eq_v3.p_R == pytest.approx(eq_v2.p_R, abs=1e-8)
    assert eq_v3.h_VL == pytest.approx(eq_v2.h_VL, abs=1e-8)


def test_slack_floor_collapses_to_v2() -> None:
    """A floor below the unconstrained c_mid_VL should not bind."""
    par = Stage3V3Params(s=0.12, q_H=0.0, c_min_VL=0.30)
    eq = solve_stage3_v3(par)
    assert not eq.floor_binding
    par_v2 = Stage3V2Params(s=0.12, q_H=0.0)
    eq_v2 = solve_stage3_v2(par_v2)
    assert eq.p_R == pytest.approx(eq_v2.p_R, abs=1e-8)


def test_binding_floor_reduces_h_VL() -> None:
    par_lo = Stage3V3Params(s=0.12, q_H=0.0, c_min_VL=0.30)  # slack
    par_hi = Stage3V3Params(s=0.12, q_H=0.0, c_min_VL=0.80)  # binding
    eq_lo = solve_stage3_v3(par_lo)
    eq_hi = solve_stage3_v3(par_hi)
    assert not eq_lo.floor_binding
    assert eq_hi.floor_binding
    assert eq_hi.h_VL < eq_lo.h_VL
    # c_mid_VL pinned to floor
    c_mid_at_floor = par_hi.w_mid_VL - eq_hi.p_R * eq_hi.h_VL
    assert c_mid_at_floor == pytest.approx(par_hi.c_min_VL, abs=1e-6)


def test_market_still_clears_with_floor() -> None:
    par = Stage3V3Params(s=0.12, q_H=0.10, c_min_VL=0.80)
    eq = solve_stage3_v3(par)
    assert eq.aggregate_housing(par) == pytest.approx(par.H_bar, abs=1e-6)


def test_kappa_under_binding_floor() -> None:
    """κ remains in the same structural neighbourhood with a binding floor."""
    par = Stage3V3Params(s=0.05, q_H=0.0, c_min_VL=0.80)
    k = aggregate_kappa(par)
    assert 0.10 < k < 0.30


def test_invalid_floor_rejected() -> None:
    with pytest.raises(ValueError):
        Stage3V3Params(c_min_VL=-0.1)
    with pytest.raises(ValueError):
        Stage3V3Params(c_min_VL=1.5)  # >= w_mid_VL = 1.2
