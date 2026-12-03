"""Verified Outbound MCP server (official MCP Python SDK, 2.x).

Tools:
  verify_provider(npi)   live NPPES + CMS Doctors & Clinicians + Medicare 2024 check for one NPI
  search_providers(...)  filter the latest pipeline output (data/out/leads.csv)
  explain_score(npi)     itemized score reasons for one NPI from the latest pipeline output

Run (stdio):  .venv/bin/python -m mcp_server.server
Run (HTTP, localhost only):  .venv/bin/python -m mcp_server.server --http --port 8765
All tools are read-only. No Salesforce access; no credentials.
"""
from __future__ import annotations

import csv
import os
import re
from datetime import date, datetime, timezone
from functools import lru_cache
from pathlib import Path

import requests
from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

from pipeline import cms, config, medicare, nppes
from pipeline.score import is_callable, score_provider
from pipeline.verify import verify_provider as verify_fields

ROOT = Path(__file__).resolve().parent.parent
LEADS_CSV = Path(os.environ.get("VO_LEADS_CSV", ROOT / "data" / "out" / "leads.csv"))
RAW_DIR = Path(os.environ.get("VO_RAW_DIR", ROOT / "data" / "raw"))
READ_ONLY = ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=True)
LOCAL_READ_ONLY = ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=False)

server = MCPServer(
    name="verified-outbound",
    instructions=(
        "Provider contact verification over public CMS data. Every value returned comes from NPPES, "
        "the CMS Doctors & Clinicians file, or CMS Medicare Provider-and-Service data, with dates. "
        "Do not estimate values that are not returned; say 'not available'."
    ),
)

NPI_RE = re.compile(r"^\d{10}$")


# ---------------- pure helpers (unit-tested) ----------------

def load_leads(path: Path = LEADS_CSV) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(f"{path} not found; run: python -m pipeline.run --state NJ --limit 500 --out data/out/")
    with path.open() as fh:
        return list(csv.DictReader(fh))


def _lead_summary(r: dict) -> dict:
    return {
        "npi": r["NPI__c"],
        "name": f"{r['FirstName']} {r['LastName']}".strip(),
        "practice": r["Company"],
        "city": r["City"],
        "taxonomy": r["Taxonomy__c"],
        "phone": r["Phone"] or "not available",
        "phone_confidence": r["Phone_Confidence__c"],
        "is_stale": r["Is_Stale__c"] == "true",
        "callable": is_callable(r["Phone"], r["Phone_Confidence__c"], r["Is_Stale__c"] == "true"),
        "priority_score": int(float(r["Priority_Score__c"])),
        "priority_tier": int(float(r["Priority_Tier__c"])),
        "nppes_last_updated": r["NPPES_Last_Updated__c"],
        "last_verified": r["Last_Verified__c"],
    }


def search(leads: list[dict], city: str | None = None, max_tier: int | None = None,
           phone_confidence: str | None = None, callable_only: bool = False, limit: int = 20) -> dict:
    out = [_lead_summary(r) for r in leads]
    if city:
        out = [x for x in out if x["city"].lower() == city.strip().lower()]
    if max_tier is not None:
        out = [x for x in out if x["priority_tier"] <= max_tier]
    if phone_confidence:
        out = [x for x in out if x["phone_confidence"].lower() == phone_confidence.strip().lower()]
    if callable_only:
        out = [x for x in out if x["callable"]]
    out.sort(key=lambda x: (x["priority_tier"], -x["priority_score"], x["npi"]))
    limit = max(1, min(int(limit), 100))
    return {"total_matches": len(out), "returned": min(len(out), limit), "providers": out[:limit],
            "source": f"pipeline output {LEADS_CSV.name}"}


REASON_RE = re.compile(r"^([+-]?\d+)\s+(.*)$")


def explain(leads: list[dict], npi: str) -> dict:
    npi = npi.strip()
    match = next((r for r in leads if r["NPI__c"] == npi), None)
    if match is None:
        return {"npi": npi, "found": False, "message": "NPI not in the latest pipeline output; use verify_provider for a live check."}
    components = []
    for part in match["Score_Reasons__c"].split("; "):
        if part.startswith("base "):
            components.append({"points": int(part.split()[1]), "reason": "base score"})
            continue
        m = REASON_RE.match(part)
        components.append({"points": int(m.group(1)), "reason": m.group(2)} if m else {"points": None, "reason": part})
    return {"npi": npi, "found": True, **_lead_summary(match), "components": components,
            "points_sum": sum(c["points"] or 0 for c in components),
            "note": "Score is clamped to 0-100; tiers are equal 12.5-point bands (1 = call first)."}


# ---------------- live verification ----------------

@lru_cache(maxsize=1)
def _cms_meta() -> dict:
    return cms.discover_dataset(requests.Session())


@lru_cache(maxsize=1)
def _medicare_meta() -> dict:
    cached = RAW_DIR / "medicare" / "dataset_meta.json"
    if cached.exists():
        import json
        return json.loads(cached.read_text())
    return medicare.discover_dataset(requests.Session(), RAW_DIR)


def verify_live(npi: str, as_of: date | None = None) -> dict:
    if not NPI_RE.match(npi or ""):
        return {"npi": npi, "found": False, "message": "NPI must be exactly 10 digits."}
    as_of = as_of or date.today()
    s = requests.Session()
    r = s.get(config.NPPES_API, params={"version": "2.1", "number": npi}, timeout=30)
    r.raise_for_status()
    results = r.json().get("results") or []
    if not results:
        return {"npi": npi, "found": False, "message": "NPI not found in NPPES."}
    p = nppes.flatten(results[0])
    cm = _cms_meta()
    rows = cms.group_by_npi(cms.fetch_rows([npi], cm["distribution_id"], RAW_DIR, s)).get(npi, [])
    mm = _medicare_meta()
    claims_rows = s.get(mm["api_url"], params={"filter[Rndrng_NPI]": npi, "size": 5000}, timeout=120).json()
    claims = medicare.aggregate(claims_rows).get(npi)
    release = cm.get("released") or cm.get("modified")
    v = verify_fields(p, rows, release, as_of)
    sc = score_provider(p, v, claims, mm["data_year"])
    return {
        "npi": npi, "found": True,
        "name": f"{p['first_name']} {p['last_name']}".strip().title(),
        "taxonomy": f"{p['taxonomy_desc']} ({p['taxonomy_code']})",
        "nppes_last_updated": p["nppes_last_updated"],
        "is_stale": v["is_stale"],
        "phone": v["phone"], "address": v["address"],
        "callable": is_callable(v["phone"]["chosen_value"], v["phone"]["confidence"], v["is_stale"]),
        "medicare_claims": claims or "no rows (0 or suppressed under 11 beneficiaries)",
        **sc,
        "sources": {
            "nppes": "NPPES NPI Registry API v2.1",
            "cms_doctors_clinicians": {k: cm.get(k) for k in ("dataset_title", "dataset_id", "released")},
            "medicare": {"title": mm["title"], "data_year": mm["data_year"]},
        },
        "checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


# ---------------- MCP tools ----------------

@server.tool(annotations=READ_ONLY)
def verify_provider(npi: str) -> dict:
    """Live check of one provider by 10-digit NPI: pulls NPPES, the CMS Doctors & Clinicians file, and
    CMS Medicare 2024 claim rows; returns per-field values from each source with dates, confidence
    (High/Medium/Low), stale flag, CALLABLE status, priority score, tier, and itemized reasons."""
    return verify_live(npi)


@server.tool(annotations=LOCAL_READ_ONLY)
def search_providers(city: str | None = None, max_tier: int | None = None, phone_confidence: str | None = None,
                     callable_only: bool = False, limit: int = 20) -> dict:
    """Search the latest pipeline run (NJ family/internal medicine). Filters: city (exact, case-insensitive),
    max_tier (1-8, 1 = call first), phone_confidence (High/Medium/Low), callable_only. Sorted by tier then score."""
    return search(load_leads(), city, max_tier, phone_confidence, callable_only, limit)


@server.tool(annotations=LOCAL_READ_ONLY)
def explain_score(npi: str) -> dict:
    """Itemized priority score for one NPI from the latest pipeline run: each component's points and the
    field/value it came from."""
    return explain(load_leads(), npi)


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--http", action="store_true", help="serve streamable HTTP on 127.0.0.1 (default: stdio)")
    ap.add_argument("--port", type=int, default=8000)
    a = ap.parse_args()
    if a.http:
        # Localhost only. Exposing it publicly (needed for `sf agent mcp create --server-url`) also needs
        # TLS + auth; see ROADMAP item 4 notes.
        server.run("streamable-http", host="127.0.0.1", port=a.port, json_response=True, stateless_http=True)
    else:
        server.run("stdio")


if __name__ == "__main__":
    main()
