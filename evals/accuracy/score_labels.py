"""Score hand labels in evals/accuracy/labels.csv. Only rows the owner labeled count; nothing is imputed.

    .venv/bin/python -m evals.accuracy.score_labels

Labels (Y / N / U=unknown; blank = not labeled yet):
  label_phone_reaches_practice        chosen phone reaches this provider's practice
  label_nppes_phone_reaches_practice  NPPES phone reaches it (only needed when it differs from chosen)
Ground truth "NPPES record outdated" = NPPES phone does NOT reach the practice.
Writes evals/accuracy/results.md.
"""
from __future__ import annotations

import csv
import math
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def yn(v: str | None):
    v = (v or "").strip().upper()
    return True if v == "Y" else False if v == "N" else None


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def nppes_correct(r: dict):
    if r["nppes_phone"] and r["nppes_phone"] == r["chosen_phone"]:
        return yn(r["label_phone_reaches_practice"])
    if not r["nppes_phone"]:
        return False  # no NPPES phone at all = outdated for outreach purposes
    return yn(r["label_nppes_phone_reaches_practice"])


def detector(rows: list[dict], predicted) -> dict:
    tp = fp = fn = tn = 0
    for r in rows:
        truth_ok = nppes_correct(r)
        if truth_ok is None:
            continue
        outdated, flagged = not truth_ok, predicted(r)
        tp += outdated and flagged
        fp += (not outdated) and flagged
        fn += outdated and not flagged
        tn += (not outdated) and not flagged
    prec = tp / (tp + fp) if tp + fp else None
    rec = tp / (tp + fn) if tp + fn else None
    return {"n": tp + fp + fn + tn, "tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": prec, "recall": rec}


def score(rows: list[dict], population: Counter | None = None) -> dict:
    labeled = [r for r in rows if yn(r["label_phone_reaches_practice"]) is not None]
    by_conf = defaultdict(lambda: [0, 0])
    by_stratum = defaultdict(lambda: [0, 0])
    for r in labeled:
        ok = yn(r["label_phone_reaches_practice"])
        by_conf[r["phone_confidence"]][0] += ok
        by_conf[r["phone_confidence"]][1] += 1
        by_stratum[r["stratum"]][0] += ok
        by_stratum[r["stratum"]][1] += 1
    calib = {c: {"correct": k, "n": n, "rate": k / n, "ci95": wilson(k, n)} for c, (k, n) in sorted(by_conf.items())}
    weighted = None
    if population and by_stratum:
        tot = sum(population[s] for s in by_stratum)
        weighted = sum(population[s] / tot * k / n for s, (k, n) in by_stratum.items())
    rates = [calib[c]["rate"] for c in ("High", "Medium", "Low") if c in calib]
    return {
        "sample": len(rows), "labeled": len(labeled),
        "calibration": calib,
        "monotonic_high_ge_medium_ge_low": all(a >= b for a, b in zip(rates, rates[1:])) if len(rates) > 1 else None,
        "weighted_chosen_phone_accuracy": weighted,
        "stale_flag": detector(rows, lambda r: r["is_stale"] == "true"),
        "cms_disagrees_flag": detector(rows, lambda r: bool(r["cms_phones"]) and r["nppes_phone"] not in r["cms_phones"].split("|")),
    }


def fmt(x, pct=True):
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else (f"{100 * x:.0f}%" if pct else str(x))


def main() -> None:
    rows = list(csv.DictReader((HERE / "labels.csv").open()))
    pop = Counter()
    leads = ROOT / "data" / "out" / "leads.csv"
    if leads.exists():
        for r in csv.DictReader(leads.open()):
            pop[f"{r['Phone_Confidence__c']}|{'stale' if r['Is_Stale__c'] == 'true' else 'fresh'}"] += 1
    res = score(rows, pop)
    lines = ["# Hand-labeled accuracy eval", "",
             f"Labeled: **{res['labeled']} of {res['sample']}** sampled providers (stratified, 12 per confidence × stale stratum).", ""]
    if res["labeled"] == 0:
        lines += ["No labels yet. Fill in `evals/accuracy/labels.csv` (see `evals/accuracy/README.md`) and re-run.",
                  "No accuracy numbers are reported until then."]
    else:
        lines += ["## Confidence calibration (does the chosen phone reach the practice?)", "",
                  "| Confidence | Correct / labeled | Rate | 95% CI (Wilson) |", "|---|---|---|---|"]
        for c, v in res["calibration"].items():
            lines.append(f"| {c} | {v['correct']}/{v['n']} | {fmt(v['rate'])} | {fmt(v['ci95'][0])}–{fmt(v['ci95'][1])} |")
        lines += ["", f"Monotonic (High ≥ Medium ≥ Low): {res['monotonic_high_ge_medium_ge_low']}",
                  f"Population-weighted chosen-phone accuracy (weights = stratum sizes in leads.csv): {fmt(res['weighted_chosen_phone_accuracy'])}", "",
                  "## Detecting an outdated NPPES phone", "", "| Flag | n | TP | FP | FN | TN | Precision | Recall |", "|---|---|---|---|---|---|---|---|"]
        for name, key in (("is_stale (NPPES > 30 months)", "stale_flag"), ("CMS phone disagrees", "cms_disagrees_flag")):
            d = res[key]
            lines.append(f"| {name} | {d['n']} | {d['tp']} | {d['fp']} | {d['fn']} | {d['tn']} | {fmt(d['precision'])} | {fmt(d['recall'])} |")
        lines += ["", "Strata are sampled equally, so the detector rows describe the sample, not the NJ population."]
    (HERE / "results.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
