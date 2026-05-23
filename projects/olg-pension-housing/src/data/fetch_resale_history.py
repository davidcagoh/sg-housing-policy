"""Download historical HDB resale CSVs from data.gov.sg.

The existing `hdb_resale_transactions.csv` covers Jan-2017 onward.
data.gov.sg splits earlier history across four registration-date
datasets. This module fetches them via the datastore_search API
with pagination and writes one CSV per era under `data/raw/`.

Run from project root:
    python3 -m data.fetch_resale_history       # if src/ is on path
or:
    PYTHONPATH=src python3 -m data.fetch_resale_history

The resulting files harmonise on the common-subset schema
(`month, town, flat_type, resale_price`) so they concatenate cleanly
with the existing 2017+ file.
"""

from __future__ import annotations

import csv
import io
import json
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

DATA_ROOT = Path(__file__).resolve().parents[2] / "data"
RAW = DATA_ROOT / "raw"

# The open API returns a presigned S3 URL for the full CSV — much faster
# than paginating the CKAN datastore_search endpoint.
POLL_DOWNLOAD = (
    "https://api-open.data.gov.sg/v1/public/api/datasets/{rid}/poll-download"
)

COMMON_COLUMNS = ("month", "town", "flat_type", "resale_price")


@dataclass(frozen=True)
class ResaleDataset:
    """One of the data.gov.sg historical resale datasets."""

    resource_id: str
    out_filename: str
    label: str


DATASETS: tuple[ResaleDataset, ...] = (
    ResaleDataset(
        resource_id="d_ebc5ab87086db484f88045b47411ebc5",
        out_filename="hdb_resale_transactions_1990_1999.csv",
        label="1990-1999",
    ),
    ResaleDataset(
        resource_id="d_43f493c6c50d54243cc1eab0df142d6a",
        out_filename="hdb_resale_transactions_2000_2012feb.csv",
        label="Jan 2000 – Feb 2012",
    ),
    ResaleDataset(
        resource_id="d_2d5ff9ea31397b66239f245f57751537",
        out_filename="hdb_resale_transactions_2012mar_2014.csv",
        label="Mar 2012 – Dec 2014",
    ),
    ResaleDataset(
        resource_id="d_ea9ed51da2787afaf8e51f827c304208",
        out_filename="hdb_resale_transactions_2015_2016.csv",
        label="Jan 2015 – Dec 2016",
    ),
)


_USER_AGENT = "sg-housing-policy/0.1 (research; urllib)"


def _open(url: str, *, timeout: float = 60.0):
    req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
    return urllib.request.urlopen(req, timeout=timeout)


def _poll_for_url(resource_id: str, *, max_tries: int = 10, sleep_s: float = 2.0) -> str:
    """Call poll-download until it returns DOWNLOAD_SUCCESS with a presigned URL."""
    url = POLL_DOWNLOAD.format(rid=resource_id)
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


def _download_csv(presigned_url: str) -> str:
    """Fetch the presigned S3 CSV into memory as text."""
    with _open(presigned_url, timeout=180) as resp:
        return resp.read().decode("utf-8")


def fetch_dataset(ds: ResaleDataset, *, force: bool = False) -> Path:
    """Download one historical dataset to `data/raw/<filename>`.

    Pulls the full CSV via the open-API poll-download (presigned S3 URL),
    then re-emits only the common-subset columns so the result
    concatenates cleanly with the existing 2017+ file.
    """
    out = RAW / ds.out_filename
    if out.exists() and not force:
        return out

    presigned = _poll_for_url(ds.resource_id)
    csv_text = _download_csv(presigned)

    reader = csv.DictReader(io.StringIO(csv_text))
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=COMMON_COLUMNS)
        writer.writeheader()
        for row in reader:
            writer.writerow({k: row.get(k, "") for k in COMMON_COLUMNS})
    return out


def fetch_all(*, force: bool = False) -> dict[str, int]:
    """Download all historical datasets. Returns row counts per file."""
    counts: dict[str, int] = {}
    for ds in DATASETS:
        path = fetch_dataset(ds, force=force)
        with path.open() as fh:
            counts[ds.out_filename] = sum(1 for _ in fh) - 1  # minus header
        print(f"[fetched] {ds.label:25s} → {path.name}  ({counts[ds.out_filename]:,} rows)")
    return counts


if __name__ == "__main__":
    fetch_all()
