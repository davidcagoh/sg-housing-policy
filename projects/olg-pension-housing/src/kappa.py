"""Estimation of the grant pass-through coefficient κ (Claim 2.1).

The dataset gives us BTO launch prices with and without AHG/SHG grants
from FY2010 onward. Resale transactions are observed contemporaneously
per town and flat type. We want κ in:

    P_resale_long_run = baseline + κ · s

where s is the per-unit explicit grant. Because the panel is short
relative to the 5-year MOP cycle, contemporaneous regressions mix
short-run substitution (resale demand falls when BTO gets cheaper)
with long-run capitalisation. The cleanest first-cut estimator here
is the long-difference across flat types within town:

    ΔP_resale_{town,flat} = α_town + κ · Δs_flat + ε

Cross-flat-type variation in Δs_flat (e.g. 4-ROOM grants jumped from
$10K to $80K over 2010-2024, while 5-ROOM moved only from $0 to $55K)
identifies κ. Town fixed effects absorb level shifts in the resale
market common across flat types within a town.

Limitations are listed in writeup/02-grant-capitalisation.md.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from data.calibration_targets import _with_year
from data.loaders import (
    load_bto_launches,
    load_resale_transactions,
    load_resale_transactions_full,
)


# ---- grant aggregation -----------------------------------------------------


def annual_grant_by_flat_type(
    *,
    bto: pd.DataFrame | None = None,
    fill_missing_as_zero: bool = True,
) -> pd.DataFrame:
    """Mean explicit AHG/SHG grant by (year, flat_type).

    Grant per launch = (gross BTO midpoint) − (post-AHG/SHG midpoint),
    averaged across launches in (year, flat_type). With
    `fill_missing_as_zero=True` (default), any (year, flat_type) cell
    not appearing in the launches data is treated as grant = 0 — the
    correct counterfactual for years where AHG/SHG did not apply.
    Non-positive per-launch grants are also clamped to 0 before
    averaging.

    Returns columns: `year, flat_type, grant_mean`.
    """
    bto = load_bto_launches() if bto is None else bto
    b = bto.dropna(subset=["min_price_post_grant", "max_price_post_grant"]).copy()
    b["gross_mid"] = (b["min_price"] + b["max_price"]) / 2.0
    b["post_mid"] = (b["min_price_post_grant"] + b["max_price_post_grant"]) / 2.0
    # In the upstream data, post-grant prices of 0 mean "AHG/SHG not
    # applicable for this launch" (e.g. pre-2010 rows, or flat types
    # outside scheme eligibility). Treat those as grant = 0, NOT as
    # grant = gross. Real grants leave both min and max post-grant
    # strictly positive.
    no_grant_applicable = (b["min_price_post_grant"] <= 0) | (b["max_price_post_grant"] <= 0)
    b["grant_per_launch"] = (b["gross_mid"] - b["post_mid"]).clip(lower=0.0)
    b.loc[no_grant_applicable, "grant_per_launch"] = 0.0
    agg = (
        b.groupby(["year", "flat_type"], as_index=False)["grant_per_launch"]
        .mean()
        .rename(columns={"grant_per_launch": "grant_mean"})
    )
    if not fill_missing_as_zero:
        return agg

    years = sorted(b["year"].unique())
    flats = sorted(b["flat_type"].unique())
    grid = pd.MultiIndex.from_product([years, flats], names=["year", "flat_type"])
    return (
        agg.set_index(["year", "flat_type"])
        .reindex(grid, fill_value=0.0)
        .reset_index()
    )


def median_resale_by_town_flat_year(
    *,
    resale: pd.DataFrame | None = None,
    full_history: bool = False,
) -> pd.DataFrame:
    """Median resale price per (year, town, flat_type).

    `full_history=True` uses the concatenated 1990-onwards series
    (requires `data.fetch_resale_history` to have been run).
    """
    if resale is None:
        resale = (
            load_resale_transactions_full() if full_history
            else load_resale_transactions()
        )
    resale = _with_year(resale, month_col="month")
    return (
        resale.groupby(["year", "town", "flat_type"], as_index=False)["resale_price"]
        .median()
        .rename(columns={"resale_price": "resale_med"})
    )


# ---- long-difference panel -------------------------------------------------


@dataclass(frozen=True)
class LongDifferenceWindow:
    """Two windows of years averaged to form the long-difference endpoints.

    Averaging within a window dampens year-to-year noise in resale
    medians (small towns have thin samples in some years) and absorbs
    short-run substitution noise from any single policy event.
    """

    start_years: tuple[int, ...]
    end_years: tuple[int, ...]

    @property
    def label(self) -> str:
        return (
            f"{min(self.start_years)}-{max(self.start_years)}"
            f" → {min(self.end_years)}-{max(self.end_years)}"
        )


DEFAULT_WINDOW = LongDifferenceWindow(
    start_years=(2017, 2018),
    end_years=(2023, 2024),
)


# Long-history window made available by the pre-2017 historical resale
# pull. BTO post-grant data only starts in 2008, so the start endpoint
# can't precede that. 2008-2010 is the "AHG-modest, SHG-not-yet" baseline:
# average grant in those years was ≈ $0 for 4-5 ROOM and $10-46K for the
# smaller flats.
LONG_HISTORY_WINDOW = LongDifferenceWindow(
    start_years=(2008, 2009, 2010),
    end_years=(2022, 2023, 2024),
)


def long_difference_panel(
    *,
    bto: pd.DataFrame | None = None,
    resale: pd.DataFrame | None = None,
    window: LongDifferenceWindow = DEFAULT_WINDOW,
    full_history: bool = False,
) -> pd.DataFrame:
    """Build the long-difference panel for κ estimation.

    For each (town, flat_type) observed in both windows, compute:
      - `delta_resale`: end-window mean median resale − start-window mean
      - `delta_grant`: end-window mean grant − start-window mean (varies
        across flat types but not towns, by construction)
      - `flat_type`, `town`: identifiers for fixed effects.
    """
    grant = annual_grant_by_flat_type(bto=bto)
    resale_med = median_resale_by_town_flat_year(
        resale=resale, full_history=full_history
    )

    def _mean_over(df: pd.DataFrame, years: tuple[int, ...], value_col: str,
                   group_cols: list[str]) -> pd.DataFrame:
        sub = df[df["year"].isin(years)]
        return (
            sub.groupby(group_cols, as_index=False)[value_col].mean()
            .rename(columns={value_col: f"{value_col}_avg"})
        )

    grant_start = _mean_over(grant, window.start_years, "grant_mean", ["flat_type"])
    grant_end = _mean_over(grant, window.end_years, "grant_mean", ["flat_type"])
    grant_diff = grant_start.merge(grant_end, on="flat_type", suffixes=("_start", "_end"))
    grant_diff["delta_grant"] = (
        grant_diff["grant_mean_avg_end"] - grant_diff["grant_mean_avg_start"]
    )

    resale_start = _mean_over(
        resale_med, window.start_years, "resale_med", ["town", "flat_type"]
    )
    resale_end = _mean_over(
        resale_med, window.end_years, "resale_med", ["town", "flat_type"]
    )
    resale_diff = resale_start.merge(
        resale_end, on=["town", "flat_type"], suffixes=("_start", "_end")
    )
    resale_diff["delta_resale"] = (
        resale_diff["resale_med_avg_end"] - resale_diff["resale_med_avg_start"]
    )

    panel = resale_diff.merge(grant_diff[["flat_type", "delta_grant"]], on="flat_type")
    return panel.reset_index(drop=True)


# ---- OLS with town fixed effects and White (HC0) SEs ----------------------


@dataclass(frozen=True)
class OLSResult:
    """Minimal OLS result container.

    `kappa` is the coefficient on `delta_grant`. `kappa_se` is the
    HC0 (White) heteroskedasticity-robust standard error.
    """

    kappa: float
    kappa_se: float
    n_obs: int
    n_groups_town: int
    r2: float
    residuals: np.ndarray


def fit_kappa(panel: pd.DataFrame) -> OLSResult:
    """Long-difference OLS: Δresale = α_town + κ·Δgrant + ε.

    Implements OLS via `numpy.linalg.lstsq` with town dummies and a
    constant. HC0 standard errors computed manually so we can stay
    within the stdlib/numpy/scipy/pandas budget (no statsmodels).
    """
    if panel.empty:
        raise ValueError("Empty panel — cannot fit κ.")

    y = panel["delta_resale"].to_numpy(dtype=float)
    town_dummies = pd.get_dummies(panel["town"], prefix="town", drop_first=True)
    X_df = pd.concat(
        [
            pd.Series(1.0, index=panel.index, name="const"),
            panel["delta_grant"].astype(float),
            town_dummies.astype(float),
        ],
        axis=1,
    )
    X = X_df.to_numpy(dtype=float)
    n, k = X.shape

    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta

    # HC0 robust SE: (X'X)^{-1} X' diag(e^2) X (X'X)^{-1}
    XtX_inv = np.linalg.inv(X.T @ X)
    meat = X.T @ (resid[:, None] ** 2 * X)
    cov = XtX_inv @ meat @ XtX_inv

    idx_grant = X_df.columns.get_loc("delta_grant")
    kappa = float(beta[idx_grant])
    kappa_se = float(np.sqrt(cov[idx_grant, idx_grant]))

    ss_tot = float(((y - y.mean()) ** 2).sum())
    ss_res = float((resid ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan")

    return OLSResult(
        kappa=kappa,
        kappa_se=kappa_se,
        n_obs=n,
        n_groups_town=int(town_dummies.shape[1] + 1),
        r2=r2,
        residuals=resid,
    )


# ---- robustness ------------------------------------------------------------


def leave_one_flat_out(panel: pd.DataFrame) -> dict[str, OLSResult]:
    """Fit κ on the panel with each flat type dropped in turn.

    Identifies whether the headline result is driven by a single
    flat type (5 ROOM is the suspect — biggest Δgrant in the
    available window). Returns a mapping flat_type → OLSResult for
    the regression *excluding* that flat type.
    """
    return {
        dropped: fit_kappa(panel[panel["flat_type"] != dropped].reset_index(drop=True))
        for dropped in sorted(panel["flat_type"].unique())
    }


def mop_lagged_panel(
    *,
    bto: pd.DataFrame | None = None,
    resale: pd.DataFrame | None = None,
    lag_years: int = 5,
    full_history: bool = True,
) -> pd.DataFrame:
    """First-differenced panel with grant lagged by `lag_years`.

    For each (town, flat_type, year) with year in the resale series,
    pair Δresale_t = resale_{t} − resale_{t-1} with Δgrant_{t−L} =
    grant_{t−L} − grant_{t−L−1}, where L = lag_years. The MOP is
    typically 5 years for BTO buyers; this proxies the long-run
    capitalisation channel (grant → BTO purchase → MOP → resale
    transaction) better than the contemporaneous specification.
    """
    grant = annual_grant_by_flat_type(bto=bto).sort_values(["flat_type", "year"])
    grant["d_grant"] = grant.groupby("flat_type")["grant_mean"].diff()
    grant["d_grant_lagged_year"] = grant["year"] + lag_years
    g_lag = grant.dropna(subset=["d_grant"])[
        ["flat_type", "d_grant_lagged_year", "d_grant"]
    ].rename(columns={"d_grant_lagged_year": "year", "d_grant": "delta_grant"})

    resale_med = median_resale_by_town_flat_year(
        resale=resale, full_history=full_history
    ).sort_values(["town", "flat_type", "year"])
    resale_med["delta_resale"] = (
        resale_med.groupby(["town", "flat_type"])["resale_med"].diff()
    )
    r = resale_med.dropna(subset=["delta_resale"])[
        ["town", "flat_type", "year", "delta_resale"]
    ]

    return r.merge(g_lag, on=["flat_type", "year"], how="inner").reset_index(drop=True)
