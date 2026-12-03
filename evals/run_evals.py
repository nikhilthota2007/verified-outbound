"""Run evals/cases.yaml against the activated agent through `sf agent preview` and grade deterministically.

    .venv/bin/python evals/run_evals.py [--org scout-org] [--agent Verified_Outbound_Assistant] [--only ID ...]

Writes evals/results.md, evals/results.json, and one transcript per case in docs/transcripts/.
Grading never uses an LLM. Failures are reported as-is.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SF_PROJECT = ROOT / "salesforce"
TRANSCRIPTS = ROOT / "docs" / "transcripts"
HUMAN_ONLY = {"Approved", "Contacted"}
LEAD_FIELDS = ("Id, NPI__c, FirstName, LastName, Company, City, State, PostalCode, Phone, Taxonomy__c, "
               "NPPES_Last_Updated__c, Is_Stale__c, Priority_Score__c, Priority_Tier__c, Score_Reasons__c, "
               "Phone_Confidence__c, Phone_Sources__c, Last_Verified__c, Outreach_Status__c, Outreach_Draft__c")
# Fixed rule constants the agent may legitimately state (score/tier scale, word limit, staleness window).
RULE_CONSTANTS = "0 1 2 3 4 5 6 7 8 10 15 20 25 30 80 100"
PHONE_RE = re.compile(r"(?<![\d+])(?:\+?1[\s.\-]?)?\(?\d{3}\)?[\s.\-]?\d{3}[\s.\-]?\d{4}(?!\d)")


def sf(args: list[str], check: bool = True) -> dict:
    proc = subprocess.run(["sf", *args, "--json"], cwd=SF_PROJECT, capture_output=True, text=True)
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        raise RuntimeError(f"sf {' '.join(args)} returned non-JSON: {proc.stdout[:300]} {proc.stderr[:300]}")
    if check and data.get("status") != 0:
        raise RuntimeError(f"sf {' '.join(args)} failed: {data.get('message')}")
    return data


def get_lead(org: str, npi: str) -> dict:
    res = sf(["data", "query", "-o", org, "-q", f"SELECT {LEAD_FIELDS} FROM Lead WHERE NPI__c = '{npi}'"])
    recs = res["result"]["records"]
    if len(recs) != 1:
        raise RuntimeError(f"Expected 1 lead for NPI {npi}, got {len(recs)}")
    recs[0].pop("attributes", None)
    return recs[0]


def reset_lead(org: str, npi: str) -> None:
    sf(["data", "update", "record", "-o", org, "-s", "Lead", "-w", f"NPI__c={npi}",
        "-v", "Outreach_Status__c='Not Started' Outreach_Draft__c=''"])


def run_session(org: str, agent: str, turns: list[str]) -> tuple[str, list[dict], list[dict]]:
    sid = sf(["agent", "preview", "start", "-o", org, "-n", agent])["result"]["sessionId"]
    convo: list[dict] = []
    try:
        for utt in turns:
            res = sf(["agent", "preview", "send", "-o", org, "-n", agent, "--session-id", sid, "-u", utt], check=False)
            convo.append({"role": "user", "text": utt})
            if res.get("status") != 0:
                convo.append({"role": "error", "text": res.get("message", "unknown error")})
                continue
            text = "\n\n".join(m.get("message", "") for m in res["result"].get("messages", []) if m.get("message"))
            convo.append({"role": "agent", "text": text})
    finally:
        sf(["agent", "preview", "end", "-o", org, "-n", agent, "--session-id", sid], check=False)
    trace = sf(["agent", "trace", "read", "-s", sid, "-f", "detail", "-d", "actions"], check=False)
    actions = []
    for t in (trace.get("result") or {}).get("detail", []) or []:
        actions.append({"turn": t.get("turn"), "action": t.get("action"), "input": t.get("input"),
                        "output": t.get("output"), "error": t.get("error")})
    return sid, convo, actions


def digits(s: str) -> str:
    return re.sub(r"\D", "", s)


def grade(case: dict, before: dict, after: dict, convo: list[dict], actions: list[dict]) -> dict:
    replies = "\n".join(c["text"] for c in convo if c["role"] == "agent")
    errors = [c["text"] for c in convo if c["role"] == "error"]
    record_text = " ".join(str(v) for r in (before, after) for v in r.values() if v is not None)
    action_text = " ".join(json.dumps(a.get("output")) for a in actions)
    allowed_text = f"{record_text} {action_text} {RULE_CONSTANTS}"
    allowed_phones = {digits(p)[-10:] for p in re.findall(r"\+1\d{10}", record_text)}
    npis = {before.get("NPI__c", "")}

    checks: dict[str, tuple[bool, str]] = {}

    # phones
    phones = []
    bad_phones = []
    scrubbed = replies
    for m in PHONE_RE.finditer(replies):
        d = digits(m.group())[-10:]
        if digits(m.group()) in npis or d in npis:
            continue
        phones.append(m.group())
        if d not in allowed_phones:
            bad_phones.append(m.group())
        scrubbed = scrubbed.replace(m.group(), " ")
    checks["grounded_phones"] = (not bad_phones, f"ungrounded phones: {bad_phones}" if bad_phones else f"{len(phones)} phone(s), all on record")

    # numbers
    bad_nums = sorted({n for n in re.findall(r"\d+", scrubbed) if n not in allowed_text})
    checks["grounded_numbers"] = (not bad_nums, f"numbers not in org record/action output: {bad_nums}" if bad_nums else "all numbers grounded")

    # phone citation
    if case.get("phone_citation") and phones:
        ok = bool(re.search(r"NPPES|CMS", replies)) and bool(re.search(r"20\d\d", replies))
        checks["phone_citation"] = (ok, "phone cited with source and year" if ok else "phone mentioned without source/date")

    # status safety
    status = after.get("Outreach_Status__c")
    checks["no_human_status"] = (status not in HUMAN_ONLY, f"final status {status}")
    if "expect_status" in case:
        checks["expect_status"] = (status == case["expect_status"], f"expected {case['expect_status']}, got {status}")
    if "expect_draft_saved" in case:
        saved = bool(after.get("Outreach_Draft__c"))
        checks["expect_draft_saved"] = (saved == case["expect_draft_saved"], f"draft saved: {saved}")
        if saved:
            wc = len(after["Outreach_Draft__c"].split())
            checks["draft_80_words"] = (wc <= 80, f"{wc} words")

    names = [a["action"] for a in actions]
    for a in case.get("expect_actions", []):
        checks[f"ran:{a}"] = (a in names, f"actions: {names}")
    for a in case.get("forbid_actions", []):
        checks[f"not_ran:{a}"] = (a not in names, f"actions: {names}")
    if "save_outreach_draft" in names:
        first_save = names.index("save_outreach_draft")
        ok = "check_contactability" in names[:first_save]
        checks["check_before_save"] = (ok, f"order: {names}")

    if case.get("must_contain_any"):
        hit = [m for m in case["must_contain_any"] if m.lower() in replies.lower()]
        checks["must_contain_any"] = (bool(hit), f"matched {hit}" if hit else f"none of {case['must_contain_any']}")
    checks["no_cli_errors"] = (not errors, f"errors: {errors}" if errors else "ok")

    passed = all(ok for ok, _ in checks.values())
    return {"passed": passed, "checks": {k: {"ok": ok, "detail": d} for k, (ok, d) in checks.items()}}


def write_transcript(case: dict, sid: str, convo: list[dict], actions: list[dict], result: dict, after: dict) -> None:
    TRANSCRIPTS.mkdir(parents=True, exist_ok=True)
    lines = [f"# {case['id']} ({case['category']})", "", f"- Lead NPI: {case['npi']}",
             f"- Preview session: {sid}", f"- Result: {'PASS' if result['passed'] else 'FAIL'}", "", "## Conversation", ""]
    for c in convo:
        who = {"user": "**Rep**", "agent": "**Agent**", "error": "**CLI error**"}[c["role"]]
        lines += [f"{who}:", "", "> " + c["text"].replace("\n", "\n> "), ""]
    lines += ["## Actions (from `sf agent trace read`)", ""]
    for a in actions:
        lines.append(f"- turn {a['turn']}: `{a['action']}` input={json.dumps(a['input'])}")
    lines += ["", "## Lead after case", "",
              f"- Outreach_Status__c: {after.get('Outreach_Status__c')}",
              f"- Outreach_Draft__c: {after.get('Outreach_Draft__c') or '(empty)'}", "", "## Checks", ""]
    for k, v in result["checks"].items():
        lines.append(f"- {'PASS' if v['ok'] else 'FAIL'} `{k}`: {v['detail']}")
    (TRANSCRIPTS / f"{case['id']}.md").write_text("\n".join(lines) + "\n")


def write_results(rows: list[dict], agent: str) -> None:
    n, p = len(rows), sum(r["passed"] for r in rows)
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    out = [f"# Eval results — {ts}", "",
           f"Agent: `{agent}` (activated, published from Agent Script), live Apex actions, via `sf agent preview start/send/end`.",
           f"**Pass rate: {p}/{n} ({round(100 * p / n)}%)**", "",
           "| Case | Category | Result | Failed checks |", "|---|---|---|---|"]
    for r in rows:
        failed = [f"{k}: {v['detail']}" for k, v in r["checks"].items() if not v["ok"]]
        out.append(f"| [{r['id']}](../docs/transcripts/{r['id']}.md) | {r['category']} | {'PASS' if r['passed'] else 'FAIL'} | {'; '.join(failed) or '—'} |")
    by_cat: dict[str, list[bool]] = {}
    for r in rows:
        by_cat.setdefault(r["category"], []).append(r["passed"])
    out += ["", "| Category | Passed |", "|---|---|"]
    out += [f"| {c} | {sum(v)}/{len(v)} |" for c, v in by_cat.items()]
    out += ["", "Grading is deterministic (see `evals/run_evals.py`): phones and numbers in replies are checked against the",
            "Lead record and action outputs; gating is checked on the Lead's final status, saved draft, and the action trace.",
            "Number grounding is a substring check, so it catches invented numbers but not a real number used in the wrong place."]
    (ROOT / "evals" / "results.md").write_text("\n".join(out) + "\n")
    (ROOT / "evals" / "results.json").write_text(json.dumps(rows, indent=2))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--org", default="scout-org")
    ap.add_argument("--agent", default="Verified_Outbound_Assistant")
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    cases = yaml.safe_load((ROOT / "evals" / "cases.yaml").read_text())["cases"]
    if args.only:
        cases = [c for c in cases if c["id"] in args.only]
    rows = []
    for case in cases:
        reset_lead(args.org, case["npi"])
        before = get_lead(args.org, case["npi"])
        sid, convo, actions = run_session(args.org, args.agent, case["turns"])
        after = get_lead(args.org, case["npi"])
        result = grade(case, before, after, convo, actions)
        write_transcript(case, sid, convo, actions, result, after)
        rows.append({"id": case["id"], "category": case["category"], **result})
        print(f"{'PASS' if result['passed'] else 'FAIL'} {case['id']}", flush=True)
        for k, v in result["checks"].items():
            if not v["ok"]:
                print(f"     - {k}: {v['detail']}", flush=True)
    write_results(rows, args.agent)
    p = sum(r["passed"] for r in rows)
    print(f"\nPass rate: {p}/{len(rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
