import json
import shutil
from pathlib import Path

from pipeline import config, nppes
from pipeline.cms import group_by_npi
from pipeline.medicare import aggregate
from pipeline.score import is_callable, score_provider
from pipeline.verify import verify_provider

from .conftest import AS_OF, CMS_RELEASE, FIX

ROOT = Path(__file__).resolve().parents[2]
APEX_COPY = ROOT / "salesforce/force-app/main/default/staticresources/ContactabilityParity.json"


def test_aggregate_groups_codes_and_ignores_others():
    agg = aggregate(json.loads((FIX / "medicare_rows.json").read_text()))
    assert agg["1000000001"] == {"hh_cert": 63, "home_visit": 61, "codes": {"G0180": 49, "G0179": 14, "99348": 61}}
    assert agg["1000000002"]["hh_cert"] == 0 and agg["1000000002"]["home_visit"] == 30
    assert "" not in agg


def test_claims_add_weights_with_reasons(nppes_records, cms_rows):
    p = {x["npi"]: x for x in nppes.select_providers({"x": nppes_records}, "NJ", 10)}["1000000002"]
    v = verify_provider(p, group_by_npi(cms_rows)["1000000002"], CMS_RELEASE, AS_OF)
    agg = aggregate(json.loads((FIX / "medicare_rows.json").read_text()))
    base = score_provider(p, v)["priority_score"]
    s = score_provider(p, v, agg.get("1000000002"), "2024")
    assert s["priority_score"] == base + config.W_HOME_VISITS
    assert "99350 x30" in s["score_reasons"] and "2024" in s["score_reasons"]
    assert "no G0179-G0182 rows" in s["score_reasons"] and "suppresses" in s["score_reasons"]


def test_all_signals_reach_100_without_clamping(nppes_records, cms_rows):
    p = {x["npi"]: x for x in nppes.select_providers({"x": nppes_records}, "NJ", 10)}["1000000001"]
    v = verify_provider(p, group_by_npi(cms_rows)["1000000001"], CMS_RELEASE, AS_OF)
    agg = aggregate(json.loads((FIX / "medicare_rows.json").read_text()))
    s = score_provider(p, v, agg["1000000001"], "2024")
    assert s["priority_score"] == 100
    assert "clamped" not in s["score_reasons"]
    assert s["priority_tier"] == 1
    assert "CMS release 2026-11-12" in s["score_reasons"]  # phone reason carries source dates


def test_contactability_parity_fixture():
    cases = json.loads((FIX / "contactability_parity.json").read_text())
    for c in cases:
        assert is_callable(c["phone"], c["confidence"], c["stale"]) == c["callable"], c


def test_apex_uses_identical_parity_fixture():
    """The Apex test reads the static resource copy; it must be byte-identical to this fixture."""
    assert APEX_COPY.read_bytes() == (FIX / "contactability_parity.json").read_bytes()
