"""Fetch annual "Bookings for New Flats" from data.gov.sg.

This dataset (resource id d_e6079cb5bf0c2450372b1054f37e6e79) covers
FY2008-FY2024 and reports the total number of new HDB flats booked
per financial year — covering BTO, Sale of Balance Flats, and
DBSS. It is the closest publicly-released annual unit-count series
to "BTO supply per cohort" and replaces the hardcoded
BTO_LAUNCHED_PER_YEAR table in `notebooks/04_rho_candidates.py`.

The data.gov.sg `api-open` poll-download endpoint returns a
presigned S3 URL — much faster than CKAN pagination (same pattern
as `fetch_resale_history.py`).

Run from project root:
    python3 -m data.fetch_bto_bookings        # if src/ is on path
or:
    PYTHONPATH=src python3 -m data.fetch_bto_bookings
"""

from __future__ import annotations

import json
import time
import urllib.request
from pathlib import Path

DATA_ROOT = Path(__file__).resolve().parents[2] / "data"
RAW = DATA_ROOT / "raw"

POLL_DOWNLOAD = (
    "https://api-open.data.gov.sg/v1/public/api/datasets/{rid}/poll-download"
)
_USER_AGENT = "sg-housing-policy-research/0.1 (+contact via repo)"

BTO_BOOKINGS_RESOURCE_ID = "d_e6079cb5bf0c2450372b1054f37e6e79"
OUT_FILENAME = "hdb_bto_bookings_annual.csv"


def _open(url: str, *, timeout: float = 60.0):
    req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
    return urllib.request.urlopen(req, timeout=timeout)


def _poll_for_url(resource_id: str, *, max_tries: int = 10, sleep_s: float = 2.0) -> str:
    """Call poll-download until DOWNLOAD_SUCCESS returns a presigned URL."""
    url = POLL_DOWNLOAD.format(rid=resource_id)
    payload = None
    for attempt in range(max_tries):
        with _open(url) as resp:
            payload = json.load(resp)
        data = payload.get("data") or {}
        status = data.get("status")
        if status == "DOWNLOAD_SUCCESS" and data.get("url"):
            return data["url"]
        if attempt < max_tries - 1:
            time.sleep(sleep_s)
    raise RuntimeError(
        f"poll-download for {resource_id} did not yield URL after "
        f"{max_tries} tries; last payload: {payload}"
    )


def download_bto_bookings(out_dir: Path | None = None) -> Path:
    out_dir = out_dir or RAW
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / OUT_FILENAME
    download_url = _poll_for_url(BTO_BOOKINGS_RESOURCE_ID)
    with _open(download_url, timeout=180) as resp:
        out_path.write_bytes(resp.read())
    return out_path


def main() -> None:
    out = download_bto_bookings()
    print(f"[ok] wrote {out}")


if __name__ == "__main__":
    main()
