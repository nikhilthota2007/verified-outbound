"""CMS Doctors and Clinicians National Downloadable File, via Provider Data Catalog API.

The dataset id is discovered from the catalog search, never hard-coded. Rows are pulled
with NPI-filtered API queries (no national bulk download).
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import requests

from pipeline import config


def _session() -> requests.Session:
    # data.cms.gov's CDN returns 403 for custom User-Agent strings but accepts the
    # requests library default (see NOTES.md), so we keep the default UA here.
    return requests.Session()


def discover_dataset(session: requests.Session) -> dict:
    """Find the Doctors & Clinicians national file in the catalog and return its metadata."""
    resp = session.get(
        config.CMS_CATALOG_SEARCH,
        params={"fulltext": config.CMS_SEARCH_TERM, "page-size": 20},
        timeout=30,
    )
    resp.raise_for_status()
    results = resp.json().get("results", {})
    items = results.values() if isinstance(results, dict) else results
    matches = [
        i for i in items
        if config.CMS_THEME in (i.get("theme") or [])
        and "national downloadable file" in (i.get("title") or "").lower()
    ]
    if len(matches) != 1:
        raise RuntimeError(f"Expected 1 catalog match, got {len(matches)}: {[m.get('title') for m in matches]}")
    ds_id = matches[0]["identifier"]
    meta = session.get(
        config.CMS_METASTORE.format(id=ds_id), params={"show-reference-ids": "true"}, timeout=30
    )
    meta.raise_for_status()
    m = meta.json()
    return {
        "dataset_title": m.get("title"),
        "dataset_id": ds_id,
        "distribution_id": m["distribution"][0]["identifier"],
        "modified": m.get("modified"),
        "released": m.get("released"),
        "issued": m.get("issued"),
    }


def fetch_rows(npis: list[str], dist_id: str, raw_dir: Path, session: requests.Session) -> list[dict]:
    rows: list[dict] = []
    for i in range(0, len(npis), config.CMS_BATCH):
        batch = sorted(npis[i:i + config.CMS_BATCH])
        key = hashlib.sha1((dist_id + ",".join(batch)).encode()).hexdigest()[:16]
        path = raw_dir / "cms" / f"batch_{key}.json"
        if path.exists():
            rows.extend(json.loads(path.read_text()))
            continue
        batch_rows: list[dict] = []
        offset = 0
        while True:
            body = {
                "limit": config.CMS_PAGE_LIMIT,
                "offset": offset,
                "conditions": [{"property": "npi", "value": batch, "operator": "in"}],
            }
            resp = session.post(config.CMS_DATASTORE_QUERY.format(dist=dist_id), json=body, timeout=60)
            resp.raise_for_status()
            page = resp.json().get("results", [])
            batch_rows.extend(page)
            time.sleep(config.REQUEST_PAUSE_SEC)
            if len(page) < config.CMS_PAGE_LIMIT:
                break
            offset += config.CMS_PAGE_LIMIT
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(batch_rows))
        rows.extend(batch_rows)
    return rows


def group_by_npi(rows: list[dict]) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for r in rows:
        out.setdefault(str(r.get("npi", "")), []).append({
            "phone": r.get("telephone_number", "") or "",
            "address_1": r.get("adr_ln_1", "") or "",
            "address_2": r.get("adr_ln_2", "") or "",
            "city": r.get("citytown", "") or "",
            "state": r.get("state", "") or "",
            "zip": r.get("zip_code", "") or "",
            "facility_name": r.get("facility_name", "") or "",
        })
    return out


def pull(npis: list[str], raw_dir: Path) -> tuple[dict, dict[str, list[dict]]]:
    session = _session()
    meta = discover_dataset(session)
    (raw_dir / "cms").mkdir(parents=True, exist_ok=True)
    (raw_dir / "cms" / "dataset_meta.json").write_text(json.dumps(meta, indent=2))
    rows = fetch_rows(npis, meta["distribution_id"], raw_dir, session)
    return meta, group_by_npi(rows)
