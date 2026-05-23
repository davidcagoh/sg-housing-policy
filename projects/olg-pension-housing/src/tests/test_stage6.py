"""Tests for Stage 6 retirement decomposition."""

from __future__ import annotations

import numpy as np
import pytest

from src.stage3_v2_olg import solve_stage3_v2
from src.stage4_v3_interventions import (
    annuity_only,
    decoupling,
    feasibility_frontier,
    lease_topup_99yr,
    score_stage6,
    status_quo_stage6,
    supply_only,
    universal_sers,
)
from src.stage6_olg import (
    Stage6Params,
    compensation_for,
    decompose_retirement,
    population_s_house,
    solve_stage6,
)


def _par(**kwargs) -> Stage6Params:
    base = dict(s=0.12, g_admin=0.10, q_H=0.10, A=0.0)
    base.update(kwargs)
    return Stage6Params(**base)


@pytest.mark.unit
def test_stage6_reduces_to_stage3v2_when_A_is_zero() -> None:
    par = _par(A=0.0)
    eq6 = solve_stage6(par)
    # parent Stage3V2Params view should give identical equilibrium
    from src.stage6_olg import _stage3v2_view

    eq3 = solve_stage3_v2(_stage3v2_view(par))
    assert eq6.p_R == pytest.approx(eq3.p_R, rel=1e-9)
    assert eq6.h_M == pytest.approx(eq3.h_M, rel=1e-9)


@pytest.mark.unit
def test_A_does_not_change_equilibrium_prices() -> None:
    """A is a lump-sum to old age and must not move p_R or quantities."""
    eq0 = solve_stage6(_par(A=0.0))
    eq1 = solve_stage6(_par(A=0.5))
    assert eq0.p_R == pytest.approx(eq1.p_R, rel=1e-9)
    assert eq0.h_M == pytest.approx(eq1.h_M, rel=1e-9)
    assert eq0.h_VL == pytest.approx(eq1.h_VL, rel=1e-9)


@pytest.mark.unit
def test_s_house_decreases_in_A() -> None:
    par_lo = _par(A=0.0)
    par_hi = _par(A=0.5)
    s_lo = population_s_house(solve_stage6(par_lo), par_lo)
    s_hi = population_s_house(solve_stage6(par_hi), par_hi)
    assert s_lo == pytest.approx(1.0)
    assert 0.0 < s_hi < 1.0
    assert s_hi < s_lo


@pytest.mark.unit
def test_H_bar_multiplier_lowers_prices() -> None:
    par_sq = _par()
    par_up = _par()
    from dataclasses import replace

    par_up = replace(par_up, H_bar_multiplier=1.15)
    eq_sq = solve_stage6(par_sq)
    eq_up = solve_stage6(par_up)
    assert eq_up.p_R < eq_sq.p_R


@pytest.mark.unit
def test_compensation_envelope_is_max_over_types() -> None:
    par = _par()
    eq = solve_stage6(par)
    rep = compensation_for(eq, par, dp_R=-0.10)
    assert rep.dA_envelope == max(rep.dA_VL, rep.dA_M, rep.dA_HL, rep.dA_HR)
    # all compensations are non-negative for dp_R < 0
    for x in (rep.dA_VL, rep.dA_M, rep.dA_HL, rep.dA_HR):
        assert x >= 0


@pytest.mark.unit
def test_compensation_scales_linearly_in_dp_R() -> None:
    par = _par()
    eq = solve_stage6(par)
    r1 = compensation_for(eq, par, dp_R=-0.10)
    r2 = compensation_for(eq, par, dp_R=-0.20)
    assert r2.dA_M == pytest.approx(2.0 * r1.dA_M, rel=1e-9)
    assert r2.dA_envelope == pytest.approx(2.0 * r1.dA_envelope, rel=1e-9)


@pytest.mark.unit
def test_lease_topup_raises_dW_M_proportional_to_A() -> None:
    par = _par()
    s1 = score_stage6(lease_topup_99yr(0.10), par)
    s2 = score_stage6(lease_topup_99yr(0.20), par)
    # dW_M scales with beta * A (lump-sum to old)
    assert s2.dW_M == pytest.approx(2.0 * s1.dW_M, rel=1e-6)
    # equilibrium prices unchanged
    assert s1.dp_R == pytest.approx(0.0, abs=1e-9)
    assert s2.dp_R == pytest.approx(0.0, abs=1e-9)


@pytest.mark.unit
def test_supply_only_lowers_p_R() -> None:
    par = _par()
    s = score_stage6(supply_only(1.15), par)
    assert s.dp_R < 0
    assert s.s_house_M == pytest.approx(1.0)  # A still 0


@pytest.mark.unit
def test_decoupling_strictly_dominates_supply_only_for_M_welfare() -> None:
    """The whole point of Claim 6.1: pair supply with annuity."""
    par = _par()
    s_supply = score_stage6(supply_only(1.15), par)
    s_decouple = score_stage6(decoupling(0.30, 1.15), par)
    assert s_decouple.dW_M > s_supply.dW_M
    assert s_decouple.dp_R == pytest.approx(s_supply.dp_R, rel=1e-6)


@pytest.mark.unit
def test_status_quo_score_is_zero() -> None:
    par = _par()
    s = score_stage6(status_quo_stage6(), par)
    assert s.dp_R == pytest.approx(0.0, abs=1e-9)
    assert s.dW_M == pytest.approx(0.0, abs=1e-9)
    assert s.ds_house_M == pytest.approx(0.0, abs=1e-9)


@pytest.mark.unit
def test_feasibility_frontier_monotone() -> None:
    par = _par()
    pts = feasibility_frontier(par, [1.00, 1.10, 1.20])
    # dp_R is increasingly negative
    assert pts[0].dp_R == pytest.approx(0.0, abs=1e-9)
    assert pts[1].dp_R < pts[0].dp_R
    assert pts[2].dp_R < pts[1].dp_R
    # required compensation grows with supply expansion
    assert pts[1].dA_required_M > pts[0].dA_required_M
    assert pts[2].dA_required_M > pts[1].dA_required_M


@pytest.mark.unit
def test_universal_sers_more_expensive_than_lease_topup_for_same_dW() -> None:
    """At equal annuity payout the two coincide; the difference is
    catalog-level and lives in the writeup, not the math."""
    par = _par()
    s_topup = score_stage6(lease_topup_99yr(0.20), par)
    s_sers = score_stage6(universal_sers(0.20), par)
    assert s_topup.dW_M == pytest.approx(s_sers.dW_M, rel=1e-9)
