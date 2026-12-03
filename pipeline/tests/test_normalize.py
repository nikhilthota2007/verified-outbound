from datetime import date

import pytest

from pipeline.verify import is_stale, months_between, normalize_address, normalize_phone, normalize_street, normalize_zip


@pytest.mark.parametrize("raw,expected", [
    ("(973) 555-0100", "+19735550100"),
    ("973-555-0100", "+19735550100"),
    ("1-973-555-0100", "+19735550100"),
    ("9735550100", "+19735550100"),
    ("555-0100", ""),          # too short
    ("073-555-0100", ""),      # invalid area code
    ("", ""),
    (None, ""),
])
def test_normalize_phone(raw, expected):
    assert normalize_phone(raw) == expected


def test_normalize_street_abbreviations():
    assert normalize_street("100 Main Street, Suite 2") == "100 MAIN ST STE 2"
    assert normalize_street("100 Main St #2") == "100 MAIN ST STE 2"
    assert normalize_street("5 Oak Avenue") == "5 OAK AVE"
    assert normalize_street("12 North Broad Street") == "12 N BROAD ST"


def test_normalize_zip():
    assert normalize_zip("071021234") == "07102"
    assert normalize_zip("07102-1234") == "07102"
    assert normalize_zip("0710") == ""
    assert normalize_zip(None) == ""


def test_normalize_address_ignores_suite_and_case():
    a = normalize_address("100 Main Street Suite 2", "Newark", "nj", "071021234")
    b = normalize_address("100 MAIN ST", "NEWARK", "NJ", "07102")
    assert a == b == "100 MAIN ST, NEWARK, NJ 07102"


def test_normalize_address_empty():
    assert normalize_address("", "Newark", "NJ", "07102") == ""


def test_months_between_and_stale():
    as_of = date(2026, 12, 3)
    assert months_between(date(2024, 6, 3), as_of) == 30
    assert is_stale("2024-06-03", as_of) is False   # exactly 30 months: not stale
    assert is_stale("2024-05-04", as_of) is False   # 30 full months (31st not yet complete)
    assert is_stale("2024-05-03", as_of) is True    # 31 full months
    assert is_stale("2015-01-10", as_of) is True
    assert is_stale("", as_of) is True               # unknown date => stale
    assert is_stale("garbage", as_of) is True
