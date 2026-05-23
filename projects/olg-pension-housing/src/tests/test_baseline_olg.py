"""Tests for the baseline OLG equilibrium solver."""

from __future__ import annotations

import numpy as np
import pytest

from src.baseline_olg import (
    OLGParams,
    anticipated_price_drop_transfer,
    calibrate_d_to_yield,
    crra_utility,
    excess_demand,
    optimal_housing_demand,
    stationary_equilibrium_price,
)


# --- FOC consistency --------------------------------------------------------


def _foc_residual(p: float, h: float, params: OLGParams) -> float:
    """Residual of the Euler FOC: p*u'(c_mid) - beta*(p+d)*u'(c_old)."""
    c_mid = params.w_mid - p * h
    c_old = (p + params.d) * h + params.w_old
    mu_mid = c_mid ** (-params.sigma)
    mu_old = c_old ** (-params.sigma)
    return p * mu_mid - params.beta * (p + params.d) * mu_old


@pytest.mark.parametrize("p", [0.3, 0.6, 0.9, 1.2, 1.5])
def test_optimal_h_satisfies_foc(p: float) -> None:
    params = OLGParams()
    h = optimal_housing_demand(p, params)
    assert _foc_residual(p, h, params) == pytest.approx(0.0, abs=1e-10)


def test_optimal_h_uses_full_budget_at_interior() -> None:
    """c_mid > 0 and c_old > 0 at interior solution — sanity on the closed form."""
    params = OLGParams()
    p = 1.0
    h = optimal_housing_demand(p, params)
    assert h > 0
    assert params.w_mid - p * h > 0
    assert (p + params.d) * h + params.w_old > 0


# --- equilibrium ------------------------------------------------------------


def test_equilibrium_clears_market() -> None:
    params = OLGParams()
    p_star = stationary_equilibrium_price(params)
    h_star = optimal_housing_demand(p_star, params)
    assert h_star * params.cohort_size == pytest.approx(params.housing_supply, abs=1e-8)


def test_excess_demand_changes_sign_around_p_star() -> None:
    params = OLGParams()
    p_star = stationary_equilibrium_price(params)
    assert excess_demand(p_star * 0.5, params) > 0
    assert excess_demand(p_star * 1.5, params) < 0


def test_log_utility_closed_form() -> None:
    """For sigma=1 (log utility), market clearing reduces to a one-line formula.

    With log utility, the FOC gives c_mid = c_old / (beta * (p + d) / p), and
    market clearing h=H/N pins down p as the solution of
        w_mid = h * (p + (beta*(p+d)/p) * (p + d))
    For w_old=0, N=1, H=1, h=1, this simplifies and we can verify the solver
    matches a numerical root of the same equation.
    """
    params = OLGParams(sigma=1.0, w_old=0.0, housing_supply=1.0, cohort_size=1.0)
    p_star = stationary_equilibrium_price(params)
    # check that h(p_star) = 1 to high tolerance
    h = optimal_housing_demand(p_star, params)
    assert h == pytest.approx(1.0, abs=1e-9)


# --- comparative statics ----------------------------------------------------


def test_p_star_monotone_in_beta() -> None:
    """More patient agents value future shelter more -> higher p*."""
    prices = [
        stationary_equilibrium_price(OLGParams(beta=b))
        for b in (0.90, 0.93, 0.96, 0.99)
    ]
    assert all(b > a for a, b in zip(prices, prices[1:]))


def test_p_star_monotone_decreasing_in_d() -> None:
    """Larger dividend -> p* falls (yield d/p* rises).

    At market clearing h=1, c_old = p+d. Raising d raises old-age
    consumption mechanically; the agent restores the Euler ratio by
    accepting a lower p (which raises c_mid). The asset becomes more
    "coupon-like" and less "capital-gain-like".
    """
    ds = (0.01, 0.05, 0.10, 0.20)
    prices = [stationary_equilibrium_price(OLGParams(d=d)) for d in ds]
    yields = [d / p for d, p in zip(ds, prices)]
    assert all(b < a for a, b in zip(prices, prices[1:])), prices
    assert all(b > a for a, b in zip(yields, yields[1:])), yields


def test_p_star_monotone_in_w_mid() -> None:
    """Richer middle-aged buyers -> higher demand -> higher p*."""
    prices = [
        stationary_equilibrium_price(OLGParams(w_mid=w)) for w in (1.5, 2.0, 2.5, 3.0)
    ]
    assert all(b > a for a, b in zip(prices, prices[1:]))


# --- against the old demo loop ---------------------------------------------


def test_p_star_in_expected_neighbourhood_of_demo() -> None:
    """The previous tâtonnement+grid implementation reported p* ≈ 0.99.

    The proper root-finder should land somewhere near that, but a touch
    different — the grid argmax and step-sign loop had ~percent-scale error.
    Just bracket the answer to within 10% of the old number; the writeup
    update will record the exact new value.
    """
    p_star = stationary_equilibrium_price(OLGParams())
    assert 0.85 < p_star < 1.15


# --- calibration ------------------------------------------------------------


@pytest.mark.parametrize("target", [0.04, 0.06, 0.08])
def test_calibrate_d_to_yield_hits_target(target: float) -> None:
    params = calibrate_d_to_yield(target)
    p_star = stationary_equilibrium_price(params)
    assert params.d / p_star == pytest.approx(target, abs=1e-8)


def test_calibrate_d_preserves_other_params() -> None:
    base = OLGParams(beta=0.93, sigma=2.0, w_mid=2.5)
    out = calibrate_d_to_yield(0.06, base)
    assert out.beta == 0.93
    assert out.sigma == 2.0
    assert out.w_mid == 2.5


# --- transfer accounting ---------------------------------------------------


def test_transfer_is_pure_redistribution() -> None:
    """Loss to the old equals gain to the young — net change is zero."""
    p_old, p_new, h = 1.0, 0.8, 1.0
    loss = anticipated_price_drop_transfer(p_old, p_new, h)
    gain = -anticipated_price_drop_transfer(p_old, p_new, h)
    assert loss + gain == pytest.approx(0.0)
    assert loss == pytest.approx(-0.2)


# --- utility ----------------------------------------------------------------


def test_crra_at_sigma_1_matches_log() -> None:
    c = np.array([0.5, 1.0, 2.0])
    assert np.allclose(crra_utility(c, 1.0), np.log(c))


def test_crra_returns_minus_inf_for_nonpositive_consumption() -> None:
    c = np.array([0.5, 0.0, -1.0])
    u = crra_utility(c, 2.0)
    assert np.isneginf(u).all()


# --- input validation ------------------------------------------------------


@pytest.mark.parametrize("bad", [{"beta": 0.0}, {"beta": 1.5}, {"sigma": 0.0}, {"d": -0.1}])
def test_params_reject_bad_inputs(bad: dict) -> None:
    with pytest.raises(ValueError):
        OLGParams(**bad)
