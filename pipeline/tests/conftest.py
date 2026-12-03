import json
from datetime import date
from pathlib import Path

import pytest

FIX = Path(__file__).parent / "fixtures"
AS_OF = date(2026, 12, 3)
CMS_RELEASE = "2026-11-12"


@pytest.fixture
def nppes_records():
    return json.loads((FIX / "nppes_sample.json").read_text())["results"]


@pytest.fixture
def cms_rows():
    return json.loads((FIX / "cms_rows.json").read_text())
