"""Data loaders and calibration targets for the OLG project.

Public surface:

    from src.data import (
        DATA_ROOT,
        MissingDataFile,
        load_resale_price_index,
        load_resale_transactions,
        load_rental_contracts,
        load_bto_launches,
        load_income_deciles,
        load_grant_takeup,
        rental_yield_series,
        bto_resale_gap,
        price_to_income_ratio,
        CALIBRATION_TARGETS,
    )

All loaders return frozen / read-only structures (typed dataclasses
wrapping pandas DataFrames). No loader mutates a global. If a raw file
is missing, the loader raises `MissingDataFile` with the path and
download instructions.
"""

from .loaders import (
    DATA_ROOT,
    MissingDataFile,
    load_bto_launches,
    load_grant_takeup,
    load_income_deciles,
    load_rental_contracts,
    load_resale_price_index,
    load_resale_transactions,
)
from .calibration_targets import (
    CALIBRATION_TARGETS,
    CalibrationTarget,
    bto_resale_gap,
    price_to_income_ratio,
    rental_yield_series,
)

__all__ = [
    "DATA_ROOT",
    "MissingDataFile",
    "load_resale_price_index",
    "load_resale_transactions",
    "load_rental_contracts",
    "load_bto_launches",
    "load_income_deciles",
    "load_grant_takeup",
    "CALIBRATION_TARGETS",
    "CalibrationTarget",
    "rental_yield_series",
    "bto_resale_gap",
    "price_to_income_ratio",
]
