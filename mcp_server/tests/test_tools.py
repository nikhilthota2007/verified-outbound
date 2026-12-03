"""Offline tests for the MCP tool logic, using leads built by the real pipeline code from fixtures."""
import csv
import json
from pathlib import Path

import pytest

from mcp_server.server import explain, load_leads, search, verify_live
from pipeline import nppes
from pipeline.cms import group_by_npi
from pipeline.medicare import aggregate
from pipeline.run import LEAD_COLUMNS, build

FIX = Path(__file__).resolve().parents[2] / "pipeline" / "tests" / "fixtures"


@pytest.fixture
def leads(tmp_path):
    from datetime import date
    recs = json.loads((FIX / "nppes_sample.json").read_text())["results"]
    providers = nppes.select_providers({"x": recs}, "NJ", 10)
    rows = group_by_npi(json.loads((FIX / "cms_rows.json").read_text()))
    claims = aggregate(json.loads((FIX / "medicare_rows.json").read_text()))
    built, _, _ = build(providers, rows, "2026-11-12", date(2026, 12, 3), "2026-12-03T00:00:00Z", claims, "2024")
    path = tmp_path / "leads.csv"
    with path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=LEAD_COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(built)
    return load_leads(path)


def test_search_filters_and_sorts(leads):
    r = search(leads)
    assert r["total_matches"] == 2
    assert [p["npi"] for p in r["providers"]] == ["1000000001", "1000000002"]   # tier order
    assert search(leads, callable_only=True)["total_matches"] == 1
    assert search(leads, phone_confidence="low")["providers"][0]["npi"] == "1000000002"
    assert search(leads, city="NEWARK")["total_matches"] == 1
    assert search(leads, max_tier=1)["providers"][0]["priority_score"] == 100
    assert search(leads, limit=0)["returned"] == 1    # limit clamped to >= 1


def test_explain_itemizes_and_sums(leads):
    e = explain(leads, "1000000001")
    assert e["found"] and e["priority_score"] == 100
    assert e["points_sum"] == 100
    assert any("G0180 x49" in c["reason"] for c in e["components"])
    old = explain(leads, "1000000002")
    assert any(c["points"] == -25 and "stale" in c["reason"] for c in old["components"])


def test_explain_unknown_npi(leads):
    assert explain(leads, "9999999999")["found"] is False


def test_verify_rejects_bad_npi_without_network():
    assert verify_live("12345")["found"] is False
    assert verify_live("abcdefghij")["found"] is False


def test_missing_leads_file_message(tmp_path):
    with pytest.raises(FileNotFoundError, match="pipeline.run"):
        load_leads(tmp_path / "nope.csv")
