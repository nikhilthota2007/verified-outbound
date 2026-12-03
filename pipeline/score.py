"""Deterministic priority score (0-100) and tier (1-8). Weights come from pipeline.config."""
from __future__ import annotations

from pipeline import config


def score_provider(p: dict, v: dict) -> dict:
    """p: flattened NPPES provider; v: output of verify.verify_provider."""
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
    reasons.append(f"+{w} phone confidence {pc} ({v['phone']['chosen_value'] or 'no phone'}; agreeing: {v['phone']['sources_agreeing'] or 'none'})")

    ac = v["address"]["confidence"]
    w = config.W_ADDRESS_CONF[ac]
    score += w
    reasons.append(f"+{w} address confidence {ac}")

    if v.get("cms_rows", 0) > 0:
        score += config.W_MEDICARE_ENROLLED
        reasons.append(f"+{config.W_MEDICARE_ENROLLED} NPI present in CMS Doctors & Clinicians file (Medicare-enrolled)")
    else:
        reasons.append("+0 NPI not found in CMS Doctors & Clinicians file")

    if v["is_stale"]:
        score += config.W_STALE_PENALTY
        reasons.append(
            f"{config.W_STALE_PENALTY} NPPES record stale (last_updated {p.get('nppes_last_updated') or 'unknown'}, >{config.STALE_MONTHS} months)"
        )

    score = max(0, min(100, score))
    tier = tier_for(score)
    return {"priority_score": score, "priority_tier": tier, "score_reasons": "; ".join(reasons)}


def tier_for(score: int) -> int:
    for i, minimum in enumerate(config.TIER_MIN_SCORES, start=1):
        if score >= minimum:
            return i
    return len(config.TIER_MIN_SCORES)
