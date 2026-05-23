"""Tests for Stage 3 v2 OLG with timing-game gaming."""

from __future__ import annotations

import numpy as np
import pytest

from src.stage3_olg import Stage3Params, solve_stage3
from src.stage3_v2_olg import (
    Stage3V2Params,
    aggregate_kappa,
    incidence_v2,
    solve_stage3_v2,
)


# --- basic structural sanity ------------------------------------------------


def test_market_clears_at_baseline() -> None:
    par = Stage3V2Params(s=0.12, q_H=0.0)
    eq = solve_stage3_v2(par)
    assert eq.aggregate_housing(par) == pytest.approx(par.H_bar, abs=1e-6)


@pytest.mark.parametrize("q_H", [0.0, 0.05, 0.15, 0.30])
def test_market_clears_across_qH(q_H: float) -> None:
    par = Stage3V2Params(s=0.12, q_H=q_H)
    eq = solve_stage3_v2(par)
    assert eq.aggregate_housing(par) == pytest.approx(par.H_bar, abs=1e-6)


def test_positive_consumption_and_housing() -> None:
    par = Stage3V2Params(s=0.12, q_H=0.20)
    eq = solve_stage3_v2(par)
    for h in (eq.h_VL, eq.h_M, eq.h_HL, eq.h_HR):
        assert h > 0
    assert eq.p_R > 0


# --- collapse to v1 at q_H = 0 ----------------------------------------------


def test_collapses_to_v1_at_qH_zero() -> None:
    """At q_H=0 the v2 model should give the same p_R, h_VL, h_M, h_H as v1."""
    par_v1 = Stage3Params(s=0.12)
    par_v2 = Stage3V2Params(s=0.12, q_H=0.0)
    eq_v1 = solve_stage3(par_v1)
    eq_v2 = solve_stage3_v2(par_v2)
    assert eq_v2.p_R == pytest.approx(eq_v1.p_R, abs=1e-6)
    assert eq_v2.h_VL == pytest.approx(eq_v1.h_VL, abs=1e-6)
    assert eq_v2.h_M == pytest.approx(eq_v1.h_M, abs=1e-6)
    # at q_H=0, HR equals the v1 single-H type
    assert eq_v2.h_HR == pytest.approx(eq_v1.h_H, abs=1e-6)


# --- kappa is composition-invariant (Stage 2 structural result) -------------


@pytest.mark.parametrize("q_H", [0.0, 0.10, 0.25])
def test_kappa_stable_in_qH(q_H: float) -> None:
    """Aggregate kappa is set by rho_total (Stage 2 structural law)
    and should be approximately independent of q_H — gaming reshuffles
    *who* captures, not how much price moves per dollar of subsidy."""
    par = Stage3V2Params(s=0.05, q_H=q_H)
    k = aggregate_kappa(par)
    # Stage 2 structural value at rho_total=0.30 is ~0.174.
    assert 0.10 < k < 0.30


# --- gaming shifts capture from lifetime-M to lifetime-H --------------------


def test_gaming_shifts_capture_to_lifetime_H() -> None:
    """As q_H rises, lifetime-H capture-share rises and lifetime-M's
    falls. Total capture across lifetime types stays roughly stable
    (price-channel windfall + direct grant are conserved)."""
    par_lo_b = Stage3V2Params(s=0.05, q_H=0.0)
    par_lo_a = Stage3V2Params(s=0.15, q_H=0.0)
    par_hi_b = Stage3V2Params(s=0.05, q_H=0.20)
    par_hi_a = Stage3V2Params(s=0.15, q_H=0.20)

    inc_lo = incidence_v2(par_lo_b, par_lo_a)
    inc_hi = incidence_v2(par_hi_b, par_hi_a)

    # lifetime-H captures more under gaming
    assert inc_hi.welfare_lifeH > inc_lo.welfare_lifeH
    # lifetime-M per-agent capture falls (b_elig is diluted)
    assert inc_hi.welfare_lifeM < inc_lo.welfare_lifeM


def test_gaming_does_not_help_VL() -> None:
    """VL never gets BTO; their welfare change is pure price-channel
    windfall, which barely moves with q_H."""
    inc_lo = incidence_v2(
        Stage3V2Params(s=0.05, q_H=0.0), Stage3V2Params(s=0.15, q_H=0.0)
    )
    inc_hi = incidence_v2(
        Stage3V2Params(s=0.05, q_H=0.20), Stage3V2Params(s=0.15, q_H=0.20)
    )
    # |Δ| small relative to M's response
    delta_VL = abs(inc_hi.welfare_lifeVL - inc_lo.welfare_lifeVL)
    delta_M = abs(inc_hi.welfare_lifeM - inc_lo.welfare_lifeM)
    assert delta_VL < delta_M


# --- guard rails ------------------------------------------------------------


def test_invalid_qH_rejected() -> None:
    with pytest.raises(ValueError):
        Stage3V2Params(q_H=-0.1)
    with pytest.raises(ValueError):
        Stage3V2Params(q_H=1.1)


def test_incidence_requires_qH_match() -> None:
    with pytest.raises(ValueError):
        incidence_v2(
            Stage3V2Params(s=0.05, q_H=0.0),
            Stage3V2Params(s=0.15, q_H=0.10),
        )
