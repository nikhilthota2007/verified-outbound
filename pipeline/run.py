"""End-to-end pipeline: NPPES pull -> CMS cross-check -> verify -> score -> CSVs + summary.

    python -m pipeline.run --state NJ --limit 500 --out data/out/
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

from pipeline import cms, medicare, nppes
from pipeline.score import is_callable, score_provider
from pipeline.verify import normalize_address, verify_provider

LEAD_COLUMNS = [
    "NPI__c", "FirstName", "LastName", "Company", "Phone", "Street", "City", "StateCode", "PostalCode", "CountryCode",
    "Taxonomy__c", "NPPES_Last_Updated__c", "Is_Stale__c", "Priority_Score__c", "Priority_Tier__c",
    "Score_Reasons__c", "Phone_Confidence__c", "Phone_Sources__c", "Last_Verified__c", "LeadSource",
]
VERIFICATION_COLUMNS = [
    "npi", "field", "chosen_value", "value_nppes", "value_cms", "sources_agreeing",
    "source_dates", "confidence", "reason", "is_stale",
]


def _address_parts(p: dict, rows: list[dict], chosen_norm: str) -> dict:
    """Return street/city/state/zip/facility for the chosen address (NPPES if it matches, else CMS row)."""
    nppes_norm = normalize_address(p["nppes_address_1"], p["nppes_city"], p["nppes_state"], p["nppes_zip"])
    facility = ""
    match_row = None
    for r in rows:
        if normalize_address(r["address_1"], r["city"], r["state"], r["zip"]) == chosen_norm:
            match_row = r
            break
    facility = (match_row or {}).get("facility_name") or next((r["facility_name"] for r in rows if r["facility_name"]), "")
    if (chosen_norm and chosen_norm == nppes_norm) or match_row is None:
        street = " ".join(x for x in [p["nppes_address_1"], p["nppes_address_2"]] if x)
        return {"street": street, "city": p["nppes_city"], "state": p["nppes_state"], "zip": p["nppes_zip"][:5], "facility": facility}
    street = " ".join(x for x in [match_row["address_1"], match_row["address_2"]] if x)
    return {"street": street, "city": match_row["city"], "state": match_row["state"], "zip": match_row["zip"][:5], "facility": facility}


def build(providers: list[dict], cms_by_npi: dict[str, list[dict]], cms_release: str, as_of: date, run_ts: str,
          claims: dict[str, dict] | None = None, claims_year: str = ""):
    leads, verifs, stats = [], [], []
    for p in providers:
        rows = cms_by_npi.get(p["npi"], [])
        v = verify_provider(p, rows, cms_release, as_of)
        s = score_provider(p, v, (claims or {}).get(p["npi"]), claims_year)
        addr = _address_parts(p, rows, v["address"]["chosen_value"])
        ph = v["phone"]
        phone_sources = (
            f"chosen={ph['chosen_value'] or 'none'} | NPPES={ph['value_nppes'] or 'none'} | "
            f"CMS={ph['value_cms'] or 'none'} | agreeing={ph['sources_agreeing'] or 'none'} | "
            f"{ph['source_dates']} | {ph['reason']}"
        )
        leads.append({
            "NPI__c": p["npi"],
            "FirstName": p["first_name"].title(),
            "LastName": p["last_name"].title() or "Unknown",
            "Company": addr["facility"] or "Not available",
            "Phone": ph["chosen_value"],
            "Street": addr["street"],
            "City": addr["city"].title(),
            "StateCode": addr["state"],          # org has State/Country picklists enabled
            "PostalCode": addr["zip"],
            "CountryCode": "US",
            "Taxonomy__c": f"{p['taxonomy_desc']} ({p['taxonomy_code']})",
            "NPPES_Last_Updated__c": p["nppes_last_updated"],
            "Is_Stale__c": "true" if v["is_stale"] else "false",
            "Priority_Score__c": s["priority_score"],
            "Priority_Tier__c": s["priority_tier"],
            "Score_Reasons__c": s["score_reasons"],
            "Phone_Confidence__c": ph["confidence"],
            "Phone_Sources__c": phone_sources,
            "Last_Verified__c": run_ts,
            "LeadSource": "Public data (NPPES + CMS)",
        })
        for f in ("phone", "address"):
            verifs.append({"npi": p["npi"], **{k: v[f][k] for k in VERIFICATION_COLUMNS[1:-1]}, "is_stale": v["is_stale"]})
        stats.append({"stale": v["is_stale"], "differs": v["cms_differs_phone"], "tier": s["priority_tier"],
                      "phone_conf": ph["confidence"], "in_cms": bool(rows),
                      "callable": is_callable(ph["chosen_value"], ph["confidence"], v["is_stale"]),
                      "hh_cert": bool((claims or {}).get(p["npi"], {}).get("hh_cert")),
                      "home_visit": bool((claims or {}).get(p["npi"], {}).get("home_visit"))})
    return leads, verifs, stats


def summarize(stats: list[dict], meta: dict, state: str, as_of: date, medicare_meta: dict | None = None) -> dict:
    n = len(stats)
    compared = [s for s in stats if s["differs"] is not None]
    differs = sum(1 for s in compared if s["differs"])
    return {
        "run_date": as_of.isoformat(),
        "state": state,
        "provider_count": n,
        "pct_stale": round(100 * sum(s["stale"] for s in stats) / n, 1) if n else 0.0,
        "providers_in_cms": sum(s["in_cms"] for s in stats),
        "phones_compared": len(compared),
        "phones_cms_differs": differs,
        "pct_phone_cms_differs": round(100 * differs / len(compared), 1) if compared else 0.0,
        "callable": sum(s.get("callable", False) for s in stats),
        "with_hh_cert_claims": sum(s.get("hh_cert", False) for s in stats),
        "with_home_visit_claims": sum(s.get("home_visit", False) for s in stats),
        "phone_confidence": dict(sorted(Counter(s["phone_conf"] for s in stats).items())),
        "tier_distribution": {str(t): c for t, c in sorted(Counter(s["tier"] for s in stats).items())},
        "cms_dataset": meta,
        "medicare_dataset": medicare_meta,
    }


def write_csv(path: Path, rows: list[dict], cols: list[str]) -> None:
    with path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main(argv: list[str] | None = None) -> dict:
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default="NJ")
    ap.add_argument("--limit", type=int, default=500)
    ap.add_argument("--out", default="data/out/")
    ap.add_argument("--raw", default="data/raw/")
    ap.add_argument("--as-of", default=None, help="Reference date YYYY-MM-DD (default: today)")
    args = ap.parse_args(argv)

    as_of = date.fromisoformat(args.as_of) if args.as_of else date.today()
    run_ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out, raw = Path(args.out), Path(args.raw)
    out.mkdir(parents=True, exist_ok=True)

    providers = nppes.pull(args.state, args.limit, raw)
    meta, cms_by_npi = cms.pull([p["npi"] for p in providers], raw)
    mc_meta, claims = medicare.pull(args.state, raw)
    leads, verifs, stats = build(providers, cms_by_npi, meta.get("released") or meta.get("modified"), as_of, run_ts,
                                 claims, mc_meta["data_year"])

    write_csv(out / "leads.csv", leads, LEAD_COLUMNS)
    write_csv(out / "verifications.csv", verifs, VERIFICATION_COLUMNS)
    summary = summarize(stats, meta, args.state, as_of, mc_meta)
    (out / f"summary_{as_of.isoformat()}.json").write_text(json.dumps(summary, indent=2))

    print(f"Providers: {summary['provider_count']} ({args.state}, NPI-1, {', '.join(nppes.config.NPPES_TAXONOMIES)})")
    print(f"In CMS Doctors & Clinicians: {summary['providers_in_cms']}")
    print(f"Stale (NPPES >30 months): {summary['pct_stale']}%")
    print(f"CMS phone differs from NPPES: {summary['pct_phone_cms_differs']}% "
          f"({summary['phones_cms_differs']}/{summary['phones_compared']} providers with a phone in both)")
    print(f"Phone confidence: {summary['phone_confidence']}; CALLABLE: {summary['callable']}")
    print(f"Medicare {mc_meta['data_year']}: {summary['with_hh_cert_claims']} with G0179-G0182 rows, "
          f"{summary['with_home_visit_claims']} with 99341-99350 rows ({mc_meta['rows_pulled']} {args.state} rows pulled)")
    print(f"Tier distribution: {summary['tier_distribution']}")
    print(f"CMS dataset: {meta['dataset_title']} [{meta['dataset_id']}] released {meta.get('released')}")
    return summary


if __name__ == "__main__":
    main()
