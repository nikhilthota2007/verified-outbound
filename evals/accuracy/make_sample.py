"""Draw a stratified sample for hand-labeling: phone confidence x stale, equal per non-empty stratum.

    .venv/bin/python -m evals.accuracy.make_sample [--n 60] [--seed 20261203]

Writes evals/accuracy/labels.csv. Refuses to overwrite a file that already has labels.
"""
from __future__ import annotations

import argparse
import csv
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEADS = ROOT / "data" / "out" / "leads.csv"
VERIFS = ROOT / "data" / "out" / "verifications.csv"
OUT = Path(__file__).resolve().parent / "labels.csv"

LABEL_COLUMNS = ["label_phone_reaches_practice", "label_nppes_phone_reaches_practice", "label_correct_phone_if_different",
                 "label_provider_practices_here", "label_method", "label_date", "label_notes"]
COLUMNS = ["npi", "stratum", "name", "practice", "city", "chosen_phone", "nppes_phone", "cms_phones",
           "phone_confidence", "is_stale", "nppes_last_updated", "priority_tier"] + LABEL_COLUMNS


def stratified(leads: list[dict], n: int, seed: int) -> list[dict]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in leads:
        key = f"{r['Phone_Confidence__c']}|{'stale' if r['Is_Stale__c'] == 'true' else 'fresh'}"
        groups[key].append(r)
    keys = sorted(k for k, v in groups.items() if v)
    per, extra = divmod(n, len(keys))
    rng = random.Random(seed)
    picked = []
    for i, k in enumerate(keys):
        pool = sorted(groups[k], key=lambda r: r["NPI__c"])
        take = min(len(pool), per + (1 if i < extra else 0))
        picked += [(k, r) for r in rng.sample(pool, take)]
    return [{"stratum": k, **r} for k, r in picked]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=60)
    ap.add_argument("--seed", type=int, default=20261203)
    args = ap.parse_args()
    if OUT.exists():
        with OUT.open() as fh:
            if any(any(row.get(c, "").strip() for c in LABEL_COLUMNS) for row in csv.DictReader(fh)):
                raise SystemExit(f"{OUT} already has labels; refusing to overwrite.")
    leads = list(csv.DictReader(LEADS.open()))
    phones = {r["npi"]: r for r in csv.DictReader(VERIFS.open()) if r["field"] == "phone"}
    rows = []
    for r in stratified(leads, args.n, args.seed):
        v = phones[r["NPI__c"]]
        rows.append({
            "npi": r["NPI__c"], "stratum": r["stratum"], "name": f"{r['FirstName']} {r['LastName']}",
            "practice": r["Company"], "city": r["City"], "chosen_phone": r["Phone"],
            "nppes_phone": v["value_nppes"], "cms_phones": v["value_cms"],
            "phone_confidence": r["Phone_Confidence__c"], "is_stale": r["Is_Stale__c"],
            "nppes_last_updated": r["NPPES_Last_Updated__c"], "priority_tier": r["Priority_Tier__c"],
            **{c: "" for c in LABEL_COLUMNS},
        })
    with OUT.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    counts = defaultdict(int)
    for r in rows:
        counts[r["stratum"]] += 1
    print(f"Wrote {len(rows)} rows to {OUT.relative_to(ROOT)}; per stratum: {dict(sorted(counts.items()))}")


if __name__ == "__main__":
    main()
