"""Pull individual (NPI-1) providers from the NPPES NPI Registry API, with raw JSON cache."""
from __future__ import annotations

import json
import time
from pathlib import Path

import requests

from pipeline import config


def _cache_path(raw_dir: Path, state: str, taxonomy: str, skip: int) -> Path:
    slug = taxonomy.lower().replace(" ", "_")
    return raw_dir / "nppes" / f"{state}_{slug}_skip{skip}.json"


def fetch_page(state: str, taxonomy: str, skip: int, raw_dir: Path, session: requests.Session) -> dict:
    path = _cache_path(raw_dir, state, taxonomy, skip)
    if path.exists():
        return json.loads(path.read_text())
    params = {
        "version": "2.1",
        "state": state,
        "enumeration_type": "NPI-1",
        "taxonomy_description": taxonomy,
        "limit": config.NPPES_PAGE_SIZE,
        "skip": skip,
    }
    resp = session.get(config.NPPES_API, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    if "Errors" in data:
        raise RuntimeError(f"NPPES error for {params}: {data['Errors']}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))
    time.sleep(config.REQUEST_PAUSE_SEC)
    return data


def fetch_taxonomy(state: str, taxonomy: str, raw_dir: Path, session: requests.Session) -> list[dict]:
    out: list[dict] = []
    skip = 0
    while skip <= config.NPPES_MAX_SKIP:
        data = fetch_page(state, taxonomy, skip, raw_dir, session)
        results = data.get("results", [])
        out.extend(results)
        if len(results) < config.NPPES_PAGE_SIZE:
            break
        skip += config.NPPES_PAGE_SIZE
    return out


def location_address(rec: dict) -> dict:
    for a in rec.get("addresses", []):
        if a.get("address_purpose") == "LOCATION":
            return a
    return {}


def primary_taxonomy(rec: dict) -> dict:
    taxes = rec.get("taxonomies", [])
    for t in taxes:
        if t.get("primary"):
            return t
    return taxes[0] if taxes else {}


def flatten(rec: dict) -> dict:
    """Reduce an NPPES result to the fields the pipeline uses."""
    basic = rec.get("basic", {})
    loc = location_address(rec)
    tax = primary_taxonomy(rec)
    return {
        "npi": rec.get("number", ""),
        "first_name": basic.get("first_name", ""),
        "last_name": basic.get("last_name", ""),
        "credential": basic.get("credential", ""),
        "taxonomy_code": tax.get("code", ""),
        "taxonomy_desc": tax.get("desc", ""),
        "nppes_last_updated": basic.get("last_updated", ""),
        "nppes_phone": loc.get("telephone_number", ""),
        "nppes_address_1": loc.get("address_1", ""),
        "nppes_address_2": loc.get("address_2", ""),
        "nppes_city": loc.get("city", ""),
        "nppes_state": loc.get("state", ""),
        "nppes_zip": loc.get("postal_code", ""),
    }


def select_providers(records_by_taxonomy: dict[str, list[dict]], state: str, limit: int) -> list[dict]:
    """Keep active records whose primary LOCATION is in `state`, dedupe, and split
    the limit evenly across taxonomies (sorted by NPI for determinism)."""
    per_tax = limit // max(len(records_by_taxonomy), 1)
    seen: set[str] = set()
    chosen: list[dict] = []
    pools = {}
    for tax, recs in records_by_taxonomy.items():
        pool = []
        for r in recs:
            if r.get("basic", {}).get("status", "A") != "A":
                continue
            if location_address(r).get("state") != state:
                continue
            pool.append(flatten(r))
        pools[tax] = sorted({p["npi"]: p for p in pool}.values(), key=lambda p: p["npi"])
    for tax, pool in pools.items():
        taken = 0
        for p in pool:
            if taken >= per_tax:
                break
            if p["npi"] in seen:
                continue
            seen.add(p["npi"])
            chosen.append(p)
            taken += 1
    # top up from any pool if one taxonomy was short
    for pool in pools.values():
        for p in pool:
            if len(chosen) >= limit:
                break
            if p["npi"] not in seen:
                seen.add(p["npi"])
                chosen.append(p)
    return chosen[:limit]


def pull(state: str, limit: int, raw_dir: Path) -> list[dict]:
    session = requests.Session()
    session.headers["User-Agent"] = config.USER_AGENT
    by_tax = {t: fetch_taxonomy(state, t, raw_dir, session) for t in config.NPPES_TAXONOMIES}
    return select_providers(by_tax, state, limit)
