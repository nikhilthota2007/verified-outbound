"""Deterministic priority score (0-100) and tier (1-8). Weights come from pipeline.config."""
from __future__ import annotations

from pipeline import config


def _codes(rec: dict, codes: list[str]) -> str:
    return ", ".join(f"{c} x{rec['codes'][c]}" for c in codes if c in rec.get("codes", {}))


def score_provider(p: dict, v: dict, claims: dict | None = None, claims_year: str = "") -> dict:
    """p: flattened NPPES provider; v: output of verify.verify_provider;
    claims: medicare.aggregate() entry for this NPI (None = no rows / not pulled)."""
    score = config.SCORE_BASE
    reasons = [f"base {config.SCORE_BASE}"]

    code, desc = p.get("taxonomy_code", ""), p.get("taxonomy_desc", "")
    if code in config.PRIMARY_CARE_CODES:
        score += config.W_PRIMARY_CARE_GENERALIST
        reasons.append(f"+{config.W_PRIMARY_CARE_GENERALIST} primary taxonomy is primary care ({desc}, {code})")
    elif desc.startswith("Internal Medicine") or desc.startswith("Family Medicine"):
        score += config.W_PRIMARY_CARE_SUBSPECIALTY
        reasons.append(f"+{config.W_PRIMARY_CARE_SUBSPECIALTY} primary taxonomy is a primary-care subspecialty ({desc}, {code})")
    else:
        reasons.append(f"+0 primary taxonomy is not primary care ({desc or 'not available'}, {code or 'n/a'})")

    pc = v["phone"]["confidence"]
    w = config.W_PHONE_CONF[pc]
    score += w
    reasons.append(
        f"+{w} phone confidence {pc} ({v['phone']['chosen_value'] or 'no phone'}; agreeing: "
        f"{v['phone']['sources_agreeing'] or 'none'}; {v['phone']['source_dates']})"
    )

    ac = v["address"]["confidence"]
    w = config.W_ADDRESS_CONF[ac]
    score += w
    reasons.append(f"+{w} address confidence {ac}")

    if v.get("cms_rows", 0) > 0:
        score += config.W_MEDICARE_ENROLLED
        reasons.append(f"+{config.W_MEDICARE_ENROLLED} NPI present in CMS Doctors & Clinicians file (Medicare-enrolled)")
    else:
        reasons.append("+0 NPI not found in CMS Doctors & Clinicians file")

    if claims_year:
        src = f"CMS Medicare Physician & Other Practitioners by Provider and Service, {claims_year}"
        rec = claims or {"hh_cert": 0, "home_visit": 0, "codes": {}}
        if rec["hh_cert"] > 0:
            score += config.W_HH_CERT
            reasons.append(f"+{config.W_HH_CERT} home health certification claims: {_codes(rec, config.HH_CERT_CODES)} services ({src})")
        else:
            reasons.append(f"+0 no G0179-G0182 rows ({src}; CMS suppresses rows under 11 beneficiaries)")
        if rec["home_visit"] > 0:
            score += config.W_HOME_VISITS
            reasons.append(f"+{config.W_HOME_VISITS} home visit claims: {_codes(rec, config.HOME_VISIT_CODES)} services ({src})")
        else:
            reasons.append(f"+0 no 99341-99350 rows ({src}; CMS suppresses rows under 11 beneficiaries)")

    if v["is_stale"]:
        score += config.W_STALE_PENALTY
        reasons.append(
            f"{config.W_STALE_PENALTY} NPPES record stale (last_updated {p.get('nppes_last_updated') or 'unknown'}, >{config.STALE_MONTHS} months)"
        )

    raw = score
    score = max(0, min(100, score))
    if raw != score:
        reasons.append(f"clamped from {raw} to {score}")
    tier = tier_for(score)
    return {"priority_score": score, "priority_tier": tier, "score_reasons": "; ".join(reasons)}


def tier_for(score: int) -> int:
    for i, minimum in enumerate(config.TIER_MIN_SCORES, start=1):
        if score >= minimum:
            return i
    return len(config.TIER_MIN_SCORES)


def is_callable(phone: str, confidence: str, stale: bool) -> bool:
    """Mirror of Apex VerifiedOutboundService.check (parity-tested against the same fixture)."""
    return bool(phone) and confidence in ("High", "Medium") and not stale
