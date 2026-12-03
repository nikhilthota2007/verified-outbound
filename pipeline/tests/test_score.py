from pipeline import config, nppes
from pipeline.cms import group_by_npi
from pipeline.run import build, summarize
from pipeline.score import score_provider, tier_for
from pipeline.verify import verify_provider

from .conftest import AS_OF, CMS_RELEASE


def _scored(nppes_records, cms_rows, npi):
    p = {x["npi"]: x for x in nppes.select_providers({"x": nppes_records}, "NJ", 10)}[npi]
    v = verify_provider(p, group_by_npi(cms_rows)[npi], CMS_RELEASE, AS_OF)
    return score_provider(p, v)


def test_max_possible_score_is_exactly_100():
    top = (config.SCORE_BASE + config.W_PRIMARY_CARE_GENERALIST + max(config.W_PHONE_CONF.values())
           + max(config.W_ADDRESS_CONF.values()) + config.W_MEDICARE_ENROLLED + config.W_HH_CERT + config.W_HOME_VISITS)
    assert top == 100


def test_best_case_without_claims(nppes_records, cms_rows):
    s = _scored(nppes_records, cms_rows, "1000000001")
    assert s["priority_score"] == 100 - config.W_HH_CERT - config.W_HOME_VISITS
    assert s["priority_tier"] == 2
    assert "Family Medicine" in s["score_reasons"]
    assert "phone confidence High (+19735550100" in s["score_reasons"]


def test_stale_subspecialty_penalized(nppes_records, cms_rows):
    s = _scored(nppes_records, cms_rows, "1000000002")
    expected = (config.SCORE_BASE + config.W_PRIMARY_CARE_SUBSPECIALTY + config.W_PHONE_CONF["Low"]
                + config.W_ADDRESS_CONF["Medium"] + config.W_MEDICARE_ENROLLED + config.W_STALE_PENALTY)
    assert s["priority_score"] == expected
    assert "stale (last_updated 2015-01-10" in s["score_reasons"]
    assert "Cardiovascular Disease" in s["score_reasons"]


def test_score_is_deterministic(nppes_records, cms_rows):
    assert _scored(nppes_records, cms_rows, "1000000002") == _scored(nppes_records, cms_rows, "1000000002")


def test_tier_bands():
    assert tier_for(100) == 1 and tier_for(88) == 1
    assert tier_for(87) == 2 and tier_for(75) == 2
    assert tier_for(25) == 6 and tier_for(13) == 7 and tier_for(12) == 8
    assert tier_for(0) == 8
    assert all(1 <= tier_for(s) <= 8 for s in range(0, 101))


def test_score_clamped_non_negative():
    p = {"taxonomy_code": "", "taxonomy_desc": "", "nppes_last_updated": ""}
    v = {"is_stale": True, "cms_rows": 0,
         "phone": {"confidence": "Low", "chosen_value": "", "sources_agreeing": "", "source_dates": "NPPES last_updated unknown; CMS release unknown"},
         "address": {"confidence": "Low"}}
    s = score_provider(p, v)
    assert s["priority_score"] == 0 and s["priority_tier"] == 8
    assert "not primary care (not available" in s["score_reasons"]


def test_build_and_summary(nppes_records, cms_rows):
    providers = nppes.select_providers({"x": nppes_records}, "NJ", 10)
    leads, verifs, stats = build(providers, group_by_npi(cms_rows), CMS_RELEASE, AS_OF, "2026-12-03T00:00:00Z")
    assert len(leads) == 2 and len(verifs) == 4
    assert leads[0]["Company"] == "MAIN ST FAMILY PRACTICE"
    assert leads[0]["Phone"] == "+19735550100"
    summ = summarize(stats, {"dataset_id": "x"}, "NJ", AS_OF)
    assert summ["provider_count"] == 2
    assert summ["pct_stale"] == 50.0
    assert summ["pct_phone_cms_differs"] == 50.0
