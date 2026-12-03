"""Medicare claim-count signals from CMS "Medicare Physician & Other Practitioners - by Provider
and Service" (data.cms.gov data API).

The dataset is discovered from https://data.cms.gov/data.json (latest data year), never hard-coded.
Rows are pulled per HCPCS code filtered to one state; no bulk CSV download.
CMS suppresses rows with fewer than 11 beneficiaries, so a missing row means "0 or suppressed",
not "zero".
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import requests

from pipeline import config


def _get(session: requests.Session, url: str, params: dict | None = None, timeout: int = 120):
    last = None
    for attempt in range(3):
        try:
            r = session.get(url, params=params, timeout=timeout)
            r.raise_for_status()
            return r
        except requests.RequestException as e:  # slow/flaky endpoint: retry politely
            last = e
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"GET {url} failed after 3 tries: {last}")


def discover_dataset(session: requests.Session, raw_dir: Path) -> dict:
    meta_path = raw_dir / "medicare" / "dataset_meta.json"
    resp = _get(session, config.CMS_DATA_JSON)
    catalog = resp.json()
    candidates = []
    for ds in catalog.get("dataset", []):
        if not ds.get("title", "").startswith(config.MEDICARE_DATASET_TITLE):
            continue
        temporal = ds.get("temporal") or []
        end = temporal[0].get("endDate", "") if temporal and isinstance(temporal[0], dict) else str(temporal)
        apis = sorted(
            d.get("accessURL", "") for d in ds.get("distribution", [])
            if (d.get("format") or "").upper() == "API" and d.get("accessURL")
        )
        if apis:
            candidates.append({"title": ds["title"], "data_year_end": end, "modified": ds.get("modified"),
                               "api_url": apis[0], "api_urls_listed": apis})
    if not candidates:
        raise RuntimeError(f"No '{config.MEDICARE_DATASET_TITLE}' dataset with an API distribution in data.json")
    latest = max(candidates, key=lambda c: c["data_year_end"])
    latest["data_year"] = latest["data_year_end"][:4]
    meta_path.parent.mkdir(parents=True, exist_ok=True)
    meta_path.write_text(json.dumps(latest, indent=2))
    return latest


def fetch_code(session: requests.Session, api_url: str, state: str, code: str, raw_dir: Path, year: str) -> list[dict]:
    path = raw_dir / "medicare" / f"{year}_{state}_{code}.json"
    if path.exists():
        return json.loads(path.read_text())
    rows: list[dict] = []
    offset = 0
    while True:
        params = {"filter[Rndrng_Prvdr_State_Abrvtn]": state, "filter[HCPCS_Cd]": code,
                  "size": config.MEDICARE_PAGE_SIZE, "offset": offset}
        page = _get(session, api_url, params).json()
        rows.extend({k: r.get(k) for k in ("Rndrng_NPI", "HCPCS_Cd", "Tot_Benes", "Tot_Srvcs", "Place_Of_Srvc")}
                    for r in page)
        time.sleep(config.REQUEST_PAUSE_SEC)
        if len(page) < config.MEDICARE_PAGE_SIZE:
            break
        offset += config.MEDICARE_PAGE_SIZE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows))
    return rows


def aggregate(rows: list[dict]) -> dict[str, dict]:
    """Per NPI: total services per signal group and per code."""
    out: dict[str, dict] = {}
    for r in rows:
        npi, code = str(r.get("Rndrng_NPI") or ""), str(r.get("HCPCS_Cd") or "")
        try:
            srv = int(float(r.get("Tot_Srvcs") or 0))
        except ValueError:
            continue
        group = ("hh_cert" if code in config.HH_CERT_CODES
                 else "home_visit" if code in config.HOME_VISIT_CODES else None)
        if not npi or group is None:
            continue
        rec = out.setdefault(npi, {"hh_cert": 0, "home_visit": 0, "codes": {}})
        rec[group] += srv
        rec["codes"][code] = rec["codes"].get(code, 0) + srv
    return out


def pull(state: str, raw_dir: Path) -> tuple[dict, dict[str, dict]]:
    session = requests.Session()  # default UA: data.cms.gov rejects custom UAs (NOTES.md)
    meta = discover_dataset(session, raw_dir)
    rows: list[dict] = []
    for code in config.HH_CERT_CODES + config.HOME_VISIT_CODES:
        rows.extend(fetch_code(session, meta["api_url"], state, code, raw_dir, meta["data_year"]))
    meta["rows_pulled"] = len(rows)
    return meta, aggregate(rows)
