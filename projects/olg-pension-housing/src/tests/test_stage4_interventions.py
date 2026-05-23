"""Smoke tests for Stage 4 intervention scoring."""

from __future__ import annotations

from dataclasses import replace

import pytest

from src.stage3_v2_olg import Stage3V2Params
from src.stage4_interventions import (
    larger_subsidy,
    leasehold_accounting,
    primary_market_cap,
    score,
    sovereign_top_up,
    stage4_library,
    status_quo,
    tighter_eligibility,
)


SQ = Stage3V2Params(s=0.12, q_H=0.10)


def test_status_quo_has_zero_dp_R() -> None:
    sc = score(status_quo(), SQ)
    assert sc.dp_R == pytest.approx(0.0, abs=1e-10)


def test_larger_subsidy_raises_p_R() -> None:
    sc = score(larger_subsidy(0.20), SQ)
    assert sc.dp_R > 0


def test_primary_market_cap_raises_p_R_via_wealth_effect() -> None:
    """Stage 2 says κ = dp_R/ds is invariant in g_admin, but the LEVEL
    of p_R rises with g_admin: eligible agents have more middle-age
    cash, so housing demand and price rise."""
    sc = score(primary_market_cap(0.30), SQ)
    assert sc.dp_R > 0


def test_sovereign_top_up_helps_all_lifetime_types() -> None:
    sc = score(sovereign_top_up(0.10), SQ)
    assert sc.dW_VL > 0
    assert sc.dW_M > 0
    assert sc.dW_lifeH > 0


def test_tighter_eligibility_reduces_q_H() -> None:
    sc_loose = score(status_quo(), SQ)
    sc_tight = score(tighter_eligibility(c_lo=0.15, c_hi=0.30), SQ)
    # tighter eligibility forces endogenous q_H below the exogenous baseline 0.10
    assert sc_tight.q_H_realised < sc_loose.q_H_realised


def test_leasehold_accounting_runs_and_redistributes() -> None:
    """Reducing d redistributes wealth: lower old-age dividend hurts
    asset-rich types (M, H) and helps savings-poor types differently.
    The directional sign on p_R depends on the substitution-vs-income
    balance — we just check the score is computable and welfare moves."""
    sc = score(leasehold_accounting(0.04), SQ)
    # at least one welfare delta is non-zero
    assert any(abs(x) > 1e-4 for x in (sc.dW_VL, sc.dW_M, sc.dW_HL, sc.dW_HR))


def test_full_library_runs() -> None:
    lib = stage4_library()
    for iv in lib:
        sc = score(iv, SQ)
        assert sc.name == iv.name
        assert sc.fiscal_cost >= 0


# ---- PSP Affordable Homes (with land-lien clawback) -----------------------


def test_psp_at_zero_clawback_matches_primary_market_cap() -> None:
    """λ=0 PSP is identical to primary-market cap at the same g_admin."""
    from src.stage4_interventions import primary_market_cap, psp_affordable_homes
    sc_psp = score(psp_affordable_homes(g_admin=0.30, clawback_lambda=0.0), SQ)
    sc_pmc = score(primary_market_cap(0.30), SQ)
    assert sc_psp.p_R == pytest.approx(sc_pmc.p_R, abs=1e-9)
    assert sc_psp.dW_M == pytest.approx(sc_pmc.dW_M, abs=1e-9)


def test_psp_clawback_recovers_fiscal_cost() -> None:
    """λ=1 PSP at g_admin=0.30 fully recovers the deeper discount.

    Fiscal cost = subsidy_bill (only). Since SQ has g_admin=0.10
    *uncovered*, the PSP λ=1 regime is actually *cheaper* than SQ
    by 0.10·ρ = 0.030. That's a policy finding worth its own test."""
    from src.stage4_interventions import psp_affordable_homes
    sc_sq = score(status_quo(), SQ)
    sc_psp_full = score(psp_affordable_homes(g_admin=0.30, clawback_lambda=1.0), SQ)
    # PSP λ=1 only pays the cash subsidy bill (s·ρ); structural
    # discount is fully recovered.
    expected = SQ.s * SQ.rho_total
    assert sc_psp_full.fiscal_cost == pytest.approx(expected, abs=1e-9)
    # And it's cheaper than SQ because SQ's 0.10 g_admin discount
    # is not recovered.
    assert sc_psp_full.fiscal_cost < sc_sq.fiscal_cost


def test_psp_clawback_monotone_reduces_eligible_welfare() -> None:
    """Bigger λ means more clawback at old age, so eligible agents
    (M, HL) end up worse off — welfare in λ is monotone decreasing."""
    from src.stage4_interventions import psp_affordable_homes
    sc_lo = score(psp_affordable_homes(g_admin=0.30, clawback_lambda=0.0), SQ)
    sc_hi = score(psp_affordable_homes(g_admin=0.30, clawback_lambda=1.0), SQ)
    assert sc_hi.dW_M < sc_lo.dW_M
    # HL is also eligible
    assert sc_hi.dW_HL < sc_lo.dW_HL


def test_psp_clawback_invalid_rejected() -> None:
    from src.stage3_v2_olg import Stage3V2Params
    with pytest.raises(ValueError):
        Stage3V2Params(clawback_lambda=-0.1)
    with pytest.raises(ValueError):
        Stage3V2Params(clawback_lambda=1.5)
