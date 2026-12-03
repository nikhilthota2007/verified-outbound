from pipeline import nppes
from pipeline.cms import group_by_npi
from pipeline.verify import verify_field, verify_provider

from .conftest import AS_OF, CMS_RELEASE

D_N, D_C = "2026-06-01", CMS_RELEASE


def vf(n, c, stale=False, recent=True, nd=D_N, cd=D_C):
    return verify_field("phone", n, c, nd, cd, stale, recent)


def test_agree_recent_is_high():
    r = vf("+19735550100", ["+19735550100", "+19735559999"])
    assert r["confidence"] == "High"
    assert r["chosen_value"] == "+19735550100"
    assert r["sources_agreeing"] == "NPPES+CMS"
    assert "agree" in r["reason"]


def test_agree_but_stale_is_medium():
    r = vf("+19735550100", ["+19735550100"], stale=True)
    assert r["confidence"] == "Medium"
    assert "stale" in r["reason"]


def test_disagree_is_low_and_picks_newer_source():
    r = vf("+19735550100", ["+16095550123"], nd="2015-01-01")
    assert r["confidence"] == "Low"
    assert r["chosen_value"] == "+16095550123"   # CMS release newer than NPPES date
    assert r["sources_agreeing"] == ""
    assert "disagree" in r["reason"]


def test_disagree_nppes_newer_picks_nppes():
    r = vf("+19735550100", ["+16095550123"], nd="2026-11-30")
    assert r["chosen_value"] == "+19735550100"
    assert r["confidence"] == "Low"


def test_only_cms_is_medium():
    r = vf("", ["+16095550123"])
    assert (r["confidence"], r["sources_agreeing"]) == ("Medium", "CMS")


def test_only_nppes_recent_medium_stale_low():
    assert vf("+19735550100", [])["confidence"] == "Medium"
    assert vf("+19735550100", [], stale=True)["confidence"] == "Low"


def test_neither_is_low_and_empty():
    r = vf("", ["", ""])
    assert r["confidence"] == "Low" and r["chosen_value"] == ""


def test_select_filters_out_of_state_primary_location(nppes_records):
    chosen = nppes.select_providers({"Family Medicine": nppes_records}, "NJ", 10)
    assert [p["npi"] for p in chosen] == ["1000000001", "1000000002"]


def test_verify_provider_end_to_end(nppes_records, cms_rows):
    providers = {p["npi"]: p for p in nppes.select_providers({"x": nppes_records}, "NJ", 10)}
    cms = group_by_npi(cms_rows)
    good = verify_provider(providers["1000000001"], cms["1000000001"], CMS_RELEASE, AS_OF)
    assert good["is_stale"] is False
    assert good["phone"]["confidence"] == "High"
    assert good["address"]["confidence"] == "High"     # suite + abbreviation differences ignored
    assert good["cms_differs_phone"] is False

    old = verify_provider(providers["1000000002"], cms["1000000002"], CMS_RELEASE, AS_OF)
    assert old["is_stale"] is True
    assert old["phone"]["confidence"] == "Low"         # 609-555-0199 vs CMS 609-555-0123
    assert old["cms_differs_phone"] is True
    assert old["address"]["confidence"] == "Medium"    # matches 2nd CMS row, but NPPES stale
    assert old["cms_rows"] == 2


def test_provider_missing_from_cms(nppes_records):
    p = nppes.flatten(nppes_records[0])
    r = verify_provider(p, [], CMS_RELEASE, AS_OF)
    assert r["phone"]["sources_agreeing"] == "NPPES"
    assert r["cms_differs_phone"] is None
