"""Field-level verification of NPPES vs CMS with provenance and confidence.

Confidence rules (deterministic, applied in this order):
  - no value in either source                      -> Low
  - both sources have a value and they disagree    -> Low  (chosen = value from newer source)
  - both agree, NPPES not stale                    -> High
  - both agree, NPPES stale                        -> Medium (only CMS is a recent confirmation)
  - only CMS has a value (CMS release is recent)   -> Medium
  - only NPPES has a value, NPPES not stale        -> Medium
  - only NPPES has a value, NPPES stale            -> Low
For CMS, "agree" means the NPPES value matches ANY of the CMS rows for that NPI, because
CMS lists one row per enrollment x practice address.
"""
from __future__ import annotations

import re
from datetime import date

from pipeline import config

# ---------------- normalizers ----------------

def normalize_phone(raw: str | None) -> str:
    """Return a US phone in E.164 (+1XXXXXXXXXX), or '' if it isn't a valid 10-digit US number."""
    if not raw:
        return ""
    digits = re.sub(r"\D", "", str(raw))
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10 or digits[0] in "01":
        return ""
    return "+1" + digits


ABBREVIATIONS = {
    "STREET": "ST", "AVENUE": "AVE", "ROAD": "RD", "DRIVE": "DR", "BOULEVARD": "BLVD",
    "LANE": "LN", "COURT": "CT", "PLACE": "PL", "PARKWAY": "PKWY", "HIGHWAY": "HWY",
    "TURNPIKE": "TPKE", "TERRACE": "TER", "CIRCLE": "CIR", "SQUARE": "SQ", "PLAZA": "PLZ",
    "SUITE": "STE", "BUILDING": "BLDG", "FLOOR": "FL", "ROUTE": "RTE", "MOUNT": "MT",
    "NORTH": "N", "SOUTH": "S", "EAST": "E", "WEST": "W",
    "NORTHEAST": "NE", "NORTHWEST": "NW", "SOUTHEAST": "SE", "SOUTHWEST": "SW",
    "APARTMENT": "APT", "CENTER": "CTR", "EXPRESSWAY": "EXPY", "FIRST": "1ST", "SECOND": "2ND",
}


def normalize_street(raw: str | None) -> str:
    if not raw:
        return ""
    s = str(raw).upper()
    s = s.replace("#", " STE ")
    s = re.sub(r"[^A-Z0-9 ]", " ", s)
    words = [ABBREVIATIONS.get(w, w) for w in s.split()]
    return " ".join(words)


UNIT_RE = re.compile(r"\b(STE|APT|UNIT|FL|RM|BLDG)\b( [A-Z0-9]+)?")


def strip_unit(street: str) -> str:
    """Drop unit designators (STE 201, FL 2, ...) so suite differences don't count as a mismatch."""
    return " ".join(UNIT_RE.sub(" ", street).split())


def normalize_zip(raw: str | None) -> str:
    digits = re.sub(r"\D", "", str(raw or ""))
    return digits[:5] if len(digits) >= 5 else ""


def normalize_address(line1: str, city: str, state: str, zip_code: str) -> str:
    """Canonical single-line address used for comparison: 'LINE1, CITY, ST ZIP5'.
    Line 2 and unit designators in line 1 (suite/floor) are excluded from matching because
    sources disagree on them constantly."""
    l1 = strip_unit(normalize_street(line1))
    if not l1:
        return ""
    c = re.sub(r"[^A-Z ]", "", str(city or "").upper()).strip()
    return f"{l1}, {c}, {str(state or '').upper().strip()} {normalize_zip(zip_code)}".strip()


# ---------------- dates ----------------

def parse_date(s: str | None) -> date | None:
    if not s:
        return None
    try:
        return date.fromisoformat(str(s)[:10])
    except ValueError:
        return None


def months_between(earlier: date, later: date) -> int:
    return (later.year - earlier.year) * 12 + (later.month - earlier.month) - (1 if later.day < earlier.day else 0)


def is_stale(nppes_last_updated: str | None, as_of: date) -> bool:
    d = parse_date(nppes_last_updated)
    if d is None:
        return True  # unknown update date is treated as stale
    return months_between(d, as_of) > config.STALE_MONTHS


def cms_is_recent(cms_release: str | None, as_of: date) -> bool:
    d = parse_date(cms_release)
    return d is not None and months_between(d, as_of) <= config.CMS_RECENT_MONTHS


# ---------------- verification ----------------

def verify_field(
    field: str,
    nppes_value: str,
    cms_values: list[str],
    nppes_date: str,
    cms_date: str,
    stale: bool,
    cms_recent: bool,
) -> dict:
    """nppes_value and cms_values must already be normalized. Empty strings mean missing."""
    cms_set = sorted({v for v in cms_values if v})
    has_n, has_c = bool(nppes_value), bool(cms_set)
    src_dates = f"NPPES last_updated {nppes_date or 'unknown'}; CMS release {cms_date or 'unknown'}"
    label = field

    if not has_n and not has_c:
        chosen, conf, agree = "", "Low", ""
        reason = f"No {label} in NPPES or CMS."
    elif has_n and has_c and nppes_value in cms_set:
        chosen, agree = nppes_value, "NPPES+CMS"
        if not stale and cms_recent:
            conf = "High"
            reason = f"NPPES and CMS agree on {label} {chosen}; NPPES updated {nppes_date}, CMS released {cms_date}."
        else:
            conf = "Medium"
            why = "NPPES record is stale (>%d months)" % config.STALE_MONTHS if stale else "CMS release is not recent"
            reason = f"NPPES and CMS agree on {label} {chosen}, but {why}."
    elif has_n and has_c:
        # disagreement: choose the value from the more recently dated source
        n_d, c_d = parse_date(nppes_date), parse_date(cms_date)
        cms_newer = c_d is not None and (n_d is None or c_d >= n_d)
        chosen = cms_set[0] if cms_newer else nppes_value
        conf, agree = "Low", ""
        src = "CMS" if cms_newer else "NPPES"
        reason = (
            f"Sources disagree on {label}: NPPES {nppes_value} vs CMS {', '.join(cms_set)}. "
            f"Using {src} (more recent date) but needs verification."
        )
    elif has_c:
        chosen, agree = cms_set[0], "CMS"
        conf = "Medium" if cms_recent else "Low"
        reason = f"Only CMS has {label} {chosen} (released {cms_date}); NPPES has none."
    else:
        chosen, agree = nppes_value, "NPPES"
        conf = "Low" if stale else "Medium"
        reason = (
            f"Only NPPES has {label} {chosen} (updated {nppes_date})"
            + ("; record is stale." if stale else "; provider not found with this value in CMS.")
        )

    return {
        "field": field,
        "chosen_value": chosen,
        "value_nppes": nppes_value,
        "value_cms": "|".join(cms_set),
        "sources_agreeing": agree,
        "source_dates": src_dates,
        "confidence": conf,
        "reason": reason,
    }


def verify_provider(p: dict, cms_rows: list[dict], cms_release: str, as_of: date) -> dict:
    """Return {'is_stale', 'phone': {...}, 'address': {...}, 'cms_rows': n, 'cms_differs_phone': bool|None}."""
    stale = is_stale(p.get("nppes_last_updated"), as_of)
    recent = cms_is_recent(cms_release, as_of)
    n_phone = normalize_phone(p.get("nppes_phone"))
    c_phones = [normalize_phone(r.get("phone")) for r in cms_rows]
    n_addr = normalize_address(p.get("nppes_address_1"), p.get("nppes_city"), p.get("nppes_state"), p.get("nppes_zip"))
    c_addrs = [normalize_address(r.get("address_1"), r.get("city"), r.get("state"), r.get("zip")) for r in cms_rows]
    phone = verify_field("phone", n_phone, c_phones, p.get("nppes_last_updated", ""), cms_release, stale, recent)
    address = verify_field("address", n_addr, c_addrs, p.get("nppes_last_updated", ""), cms_release, stale, recent)
    c_phone_set = {v for v in c_phones if v}
    differs = None
    if n_phone and c_phone_set:
        differs = n_phone not in c_phone_set
    return {"is_stale": stale, "phone": phone, "address": address, "cms_rows": len(cms_rows), "cms_differs_phone": differs}
