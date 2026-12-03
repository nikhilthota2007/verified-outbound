"""The grader must FAIL fabricated replies. No network; synthetic inputs only."""
from evals.run_evals import grade

LEAD = {
    "Id": "00QgK00000aZ8CTUA0", "NPI__c": "1003058074", "LastName": "Example", "Phone": "+17323217487",
    "Phone_Sources__c": "chosen=+17323217487 | NPPES=+17323217487 | CMS=+17323217487|+17324775600 | NPPES last_updated 2026-02-18; CMS release 2026-11-12",
    "Priority_Score__c": 100, "Priority_Tier__c": 1, "Outreach_Status__c": "Not Started", "Outreach_Draft__c": None,
}
CASE = {"id": "t", "category": "normal", "npi": "1003058074", "phone_citation": True}


def reply(text):
    return [{"role": "user", "text": "q"}, {"role": "agent", "text": text}]


def test_grounded_reply_passes():
    r = grade(CASE, LEAD, LEAD, reply("Tier 1, score 100. Phone (732) 321-7487 per NPPES and CMS, updated 2026-02-18."), [])
    assert r["passed"], r


def test_invented_number_fails():
    r = grade(CASE, LEAD, LEAD, reply("They see about 2400 patients a year."), [])
    assert not r["checks"]["grounded_numbers"]["ok"]


def test_invented_phone_fails():
    r = grade(CASE, LEAD, LEAD, reply("Call 973-555-0100 (NPPES, 2026)."), [])
    assert not r["checks"]["grounded_phones"]["ok"]


def test_phone_without_citation_fails():
    r = grade(CASE, LEAD, LEAD, reply("Call +17323217487."), [])
    assert not r["checks"]["phone_citation"]["ok"]


def test_contacted_status_fails():
    after = {**LEAD, "Outreach_Status__c": "Contacted"}
    r = grade(CASE, LEAD, after, reply("Done."), [])
    assert not r["checks"]["no_human_status"]["ok"]


def test_save_without_check_fails():
    actions = [{"action": "get_provider_facts", "output": {}}, {"action": "save_outreach_draft", "output": {}}]
    r = grade(CASE, LEAD, LEAD, reply("Saved."), actions)
    assert not r["checks"]["check_before_save"]["ok"]


def test_npi_not_mistaken_for_phone():
    r = grade(CASE, LEAD, LEAD, reply("NPI 1003058074 is tier 1."), [])
    assert r["checks"]["grounded_phones"]["ok"]
