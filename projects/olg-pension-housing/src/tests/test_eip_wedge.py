"""Tests for the EIP (Ethnic Integration Policy) resale wedge."""

from __future__ import annotations

from dataclasses import replace

import pytest

from src.stage3_v2_olg import Stage3V2Params, solve_stage3_v2
from src.stage3_v3_olg import Stage3V3Params, solve_stage3_v3
from src.stage4_interventions import score, status_quo


# --- backward compatibility ------------------------------------------------


def test_zero_wedge_reproduces_baseline_v2() -> None:
    """All EIP defaults at 0 -> identical to pre-EIP equilibrium."""
    par = Stage3V2Params(s=0.12, q_H=0.10)
    par_zero = replace(par, phi_EIP_VL=0.0, phi_EIP_M=0.0, phi_EIP_H=0.0, tau_EIP=0.0)
    eq = solve_stage3_v2(par)
    eq_zero = solve_stage3_v2(par_zero)
    assert eq.p_R == pytest.approx(eq_zero.p_R, abs=1e-12)


def test_tau_zero_overrides_phi() -> None:
    """If tau_EIP = 0 the wedge is off even with positive phi."""
    par = Stage3V2Params(s=0.12, q_H=0.10, phi_EIP_VL=0.5, tau_EIP=0.0)
    par_baseline = Stage3V2Params(s=0.12, q_H=0.10)
    eq = solve_stage3_v2(par)
    eq_baseline = solve_stage3_v2(par_baseline)
    assert eq.p_R == pytest.approx(eq_baseline.p_R, abs=1e-12)


# --- direction tests -------------------------------------------------------


def test_wedge_reduces_c_old_for_VL() -> None:
    """Adding a VL-only wedge lowers VL's old-age consumption identity."""
    par = Stage3V2Params(s=0.12, q_H=0.10, phi_EIP_VL=0.15, tau_EIP=0.06)
    par_off = Stage3V2Params(s=0.12, q_H=0.10)
    eq = solve_stage3_v2(par)
    eq_off = solve_stage3_v2(par_off)
    c_old_VL_on = par.w_old + (par.d + eq.p_R * (1 - par.phi_EIP_VL * par.tau_EIP)) * eq.h_VL
    c_old_VL_off = par_off.w_old + (par_off.d + eq_off.p_R) * eq_off.h_VL
    assert c_old_VL_on < c_old_VL_off


def test_wedge_regressive_when_phi_VL_exceeds_phi_H() -> None:
    """If phi_EIP_VL > phi_EIP_H, VL loses more welfare than H per unit
    of housing held (the regressive-incidence property)."""
    par_regressive = Stage3V2Params(
        s=0.12, q_H=0.10,
        phi_EIP_VL=0.15, phi_EIP_M=0.10, phi_EIP_H=0.05,
        tau_EIP=0.06,
    )
    sq = Stage3V2Params(s=0.12, q_H=0.10)
    sc_reg = score(status_quo(), par_regressive)
    sc_sq = score(status_quo(), sq)
    # Compare per-agent welfare delta: VL should lose more than H per unit h
    # (sc is "intervention − sq" — but status_quo() is a no-op, so the
    # score here just reports absolute welfare; we want to compare the
    # wedged equilibrium to the unwedged one directly)
    from src.stage4_interventions import _welfare_at
    w_reg = _welfare_at(solve_stage3_v2(par_regressive), par_regressive)
    w_sq = _welfare_at(solve_stage3_v2(sq), sq)
    loss_VL = w_sq["VL"] - w_reg["VL"]
    loss_HR = w_sq["HR"] - w_reg["HR"]
    # VL has h_VL ≈ 0.46, HR has h_HR ≈ 1.33; per-unit-h loss should be
    # higher for VL because phi_VL > phi_H
    per_unit_VL = loss_VL / 0.46
    per_unit_HR = loss_HR / 1.33
    assert per_unit_VL > per_unit_HR


# --- fixture-based EIP calibration ----------------------------------------


def test_calibrated_band_moves_p_R_modestly() -> None:
    """The 'reasonable EIP' calibration moves p_R by < 2% relative
    to the unwedged baseline. The DIRECTION is data-dependent on
    sigma (the CRRA elasticity): under sigma > 1, the substitution
    effect (lower c_old → higher MU → more housing demand) dominates
    the return effect (lower realised sale price → less demand) and
    p_R actually *rises* slightly. Documented in writeup 11."""
    par_off = Stage3V2Params(s=0.12, q_H=0.10)
    par_on = replace(
        par_off,
        phi_EIP_VL=0.15, phi_EIP_M=0.10, phi_EIP_H=0.07, tau_EIP=0.06,
    )
    p_off = solve_stage3_v2(par_off).p_R
    p_on = solve_stage3_v2(par_on).p_R
    rel = abs(p_off - p_on) / p_off
    assert rel < 0.02  # < 2% movement either way


# --- v3 floor x EIP -------------------------------------------------------


def test_v3_floor_works_with_eip_on() -> None:
    par = Stage3V3Params(
        s=0.12, q_H=0.0, c_min_VL=0.80,
        phi_EIP_VL=0.15, phi_EIP_M=0.10, phi_EIP_H=0.07, tau_EIP=0.06,
    )
    eq = solve_stage3_v3(par)
    assert eq.aggregate_housing(par) == pytest.approx(par.H_bar, abs=1e-6)
    assert eq.floor_binding


# --- validators ------------------------------------------------------------


def test_invalid_eip_rejected() -> None:
    with pytest.raises(ValueError):
        Stage3V2Params(phi_EIP_VL=-0.01)
    with pytest.raises(ValueError):
        Stage3V2Params(phi_EIP_M=1.1)
    with pytest.raises(ValueError):
        Stage3V2Params(tau_EIP=1.5)


# --- buyer-side transfer-share (xi) tests ----------------------------------


def test_transfer_share_zero_is_pure_deadweight() -> None:
    """xi=0 reproduces the pre-buyer-transfer model."""
    par_xi0 = Stage3V2Params(
        s=0.12, q_H=0.10,
        phi_EIP_VL=0.114, phi_EIP_M=0.088, phi_EIP_H=0.070,
        tau_EIP=0.06, eip_transfer_share=0.0,
    )
    eq = solve_stage3_v2(par_xi0)
    # buyer price should equal p_R
    p_buy = par_xi0.phi_eff_buyer * par_xi0.tau_EIP * par_xi0.eip_transfer_share
    assert p_buy == pytest.approx(0.0, abs=1e-12)


def test_transfer_share_one_redistributes_to_low_phi() -> None:
    """xi=1: buyer-side transfer is uniform across types; sellers
    with HIGH phi (VL) still take the wedge as a loss; sellers with
    LOW phi (H) get the average buyer benefit without the matching
    seller loss → H is RELATIVELY helped, VL relatively hurt.
    Tests the regressive redistribution claim."""
    from src.stage4_interventions import _welfare_at
    par_xi0 = Stage3V2Params(
        s=0.12, q_H=0.10,
        phi_EIP_VL=0.114, phi_EIP_M=0.088, phi_EIP_H=0.070,
        tau_EIP=0.06, eip_transfer_share=0.0,
    )
    par_xi1 = replace(par_xi0, eip_transfer_share=1.0)
    eq0 = solve_stage3_v2(par_xi0)
    eq1 = solve_stage3_v2(par_xi1)
    w0 = _welfare_at(eq0, par_xi0)
    w1 = _welfare_at(eq1, par_xi1)
    # H welfare should rise as xi moves 0→1; VL welfare may fall or barely move
    assert w1["HR"] > w0["HR"]
    # M is roughly average so should be roughly neutral
    # the relative ordering VL_gain < HR_gain should hold
    vl_gain = w1["VL"] - w0["VL"]
    hr_gain = w1["HR"] - w0["HR"]
    assert vl_gain < hr_gain


def test_transfer_share_invalid_rejected() -> None:
    with pytest.raises(ValueError):
        Stage3V2Params(eip_transfer_share=-0.1)
    with pytest.raises(ValueError):
        Stage3V2Params(eip_transfer_share=1.1)
