"""Compute three candidate values for the structural BTO share `ρ`.

The Stage 2 OLG gives κ ≈ 0.95 · ρ (see writeup/03-stage2-olg.md), so
deciding which ρ is the policy-relevant value is the single most
important calibration choice for testing Claim 2.1.

Three candidates:

1. **Flow ρ** — annual share of newly-transacted HDB housing that
   comes from BTO. Computed as BTO supply / (BTO supply + resale
   transactions) per year.

2. **Stock ρ** — share of the *stock* of dwellings held by middle-
   aged households that originated from BTO. In Singapore, ~80% of
   households live in HDB and essentially all HDB units were
   originally sold via BTO / HDB direct-allocation. Proxied by the
   HDB ownership rate.

3. **Cohort ρ** — share of a representative cohort's *first*
   housing acquisition that comes from BTO. First-time buyers
   overwhelmingly use BTO (eligible for the largest grants);
   upgraders use resale. Approximated as:
       cohort ρ = FTB_share × FTB_BTO_share

Each ρ is then mapped through the Stage 2 model to its implied κ.

Limitations
-----------
BTO supply unit counts are not in `data/raw/`. The data.gov.sg
"BTO launches" dataset has price ranges only, not unit counts.
We use published HDB Annual Report and news-cited figures here
with explicit source comments. Replacing these with official
HDB Annual Report tables would be a clean follow-up.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from data.loaders import load_bto_bookings_annual, load_resale_transactions  # noqa: E402
from stage2_olg import Stage2Params, kappa, stationary_price  # noqa: E402


# Annual BTO bookings sourced from data.gov.sg dataset
# d_e6079cb5bf0c2450372b1054f37e6e79 (FY2008-FY2024). Bookings (rather
# than launches) is the tightest publicly-released cohort-supply proxy.
# Replaces the prior hardcoded BTO_LAUNCHED_PER_YEAR table.
def _bto_units_per_year() -> dict[int, int]:
    df = load_bto_bookings_annual()
    return dict(zip(df["year"], df["no_of_units"]))


BTO_LAUNCHED_PER_YEAR: dict[int, int] = _bto_units_per_year()

# HDB residency share (households living in HDB-built dwellings).
# Source: SingStat HDB resident households / total resident households,
# stable around 78-80% over the past decade.
HDB_RESIDENCY_SHARE = 0.78

# First-time-buyer share of HDB housing transactions. Approximated
# from HDB Annual Reports — BTO is restricted to first-timers in
# almost all schemes, and BTO ≈ resale in transaction count, so
# the FTB share of total HDB transactions is approximately 0.50.
# Upgraders almost always go resale.
FTB_SHARE_OF_TRANSACTIONS = 0.50
# Within first-time buyers, share who use BTO (vs going straight to
# resale + Family Grant). BTO has the biggest subsidies and longest
# wait — most first-timers do BTO if they can wait. We use 0.85.
FTB_BTO_SHARE = 0.85


def _annual_resale_counts() -> pd.Series:
    r = load_resale_transactions()
    r = r.assign(year=pd.to_datetime(r["month"]).dt.year)
    return r.groupby("year").size().rename("resale_transactions")


def flow_rho() -> pd.DataFrame:
    """Annual flow share of BTO in newly-transacted HDB housing."""
    resale = _annual_resale_counts()
    bto = pd.Series(BTO_LAUNCHED_PER_YEAR, name="bto_launched")
    bto.index.name = "year"
    df = pd.concat([bto, resale], axis=1).dropna()
    df = df.assign(rho_flow=df["bto_launched"] / (df["bto_launched"] + df["resale_transactions"]))
    return df


def stock_rho() -> float:
    """Single-number stock ρ proxy via HDB residency share."""
    return HDB_RESIDENCY_SHARE


def cohort_rho() -> float:
    """Per-cohort first-acquisition ρ."""
    return FTB_SHARE_OF_TRANSACTIONS * FTB_BTO_SHARE


def kappa_at(rho: float) -> float:
    """κ at ρ, holding other Stage 2 calibration fixed."""
    params = Stage2Params(d=0.0586, rho=rho, g_admin=0.10, s=0.12)
    return kappa(params)


def main() -> None:
    print("=== Flow ρ (annual basis) ===")
    flow = flow_rho()
    print(flow.round({"rho_flow": 3}).to_string())
    rho_flow_avg = flow["rho_flow"].mean()
    print(f"\n  Average flow ρ (2017-2024): {rho_flow_avg:.3f}")
    print(f"  Implied κ at flow ρ:        {kappa_at(rho_flow_avg):.3f}")

    print("\n=== Stock ρ (single number) ===")
    rho_stock = stock_rho()
    print(f"  Stock ρ (HDB residency share): {rho_stock:.3f}")
    print(f"  Implied κ at stock ρ:          {kappa_at(rho_stock):.3f}")

    print("\n=== Cohort ρ (single number) ===")
    rho_cohort = cohort_rho()
    print(
        f"  Cohort ρ = FTB_share × FTB_BTO_share = "
        f"{FTB_SHARE_OF_TRANSACTIONS} × {FTB_BTO_SHARE} = {rho_cohort:.3f}"
    )
    print(f"  Implied κ at cohort ρ:                            {kappa_at(rho_cohort):.3f}")

    print("\n=== Summary ===")
    print(f"  {'Definition':<22s}  {'ρ':>6s}  {'κ':>6s}  {'In Phang [0.6, 1.0]?':>22s}")
    print(f"  {'-'*22}  {'-'*6}  {'-'*6}  {'-'*22}")
    for label, r in [
        ("Flow ρ (annual)", rho_flow_avg),
        ("Stock ρ (HDB share)", rho_stock),
        ("Cohort ρ (FTB×BTO)", rho_cohort),
    ]:
        k = kappa_at(r)
        in_band = "yes" if 0.6 <= k <= 1.0 else ("below" if k < 0.6 else "above")
        print(f"  {label:<22s}  {r:>6.3f}  {k:>6.3f}  {in_band:>22s}")


if __name__ == "__main__":
    main()
