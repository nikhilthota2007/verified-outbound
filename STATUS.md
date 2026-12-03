# Verified Outbound — Status

_Last updated: 2026-12-03 (session 2)_
_Last pipeline run: 2026-12-03 — 500 NJ providers, 68.0% stale, CMS phone differs from NPPES for 60.5% (187/309)_
_Last eval run: 2026-12-03 — 10/10 pass (agent v2; earlier runs 9/10 v1, 8/10 v2 before data fix)_

## Works (verified tonight)
- **Step 0**: sf CLI 2.160.6 (Agent Script authoring + programmatic preview built in), org `scout-org` (API 68.0), Python 3.12 venv (`/opt/homebrew/bin/python3.12`; system python3 is 3.9). DX project in `salesforce/`.
- **Step 1, pipeline**: `.venv/bin/python -m pipeline.run --state NJ --limit 500 --out data/out/` pulls NPPES (NJ, NPI-1, Family + Internal Medicine), cross-checks the CMS National Downloadable File (`mj5m-pzi6`, released 2026-11-12, discovered via catalog search) by NPI-filtered API queries, writes `leads.csv`, `verifications.csv`, `summary_<date>.json`. Raw cache: 3.9 MB in `data/raw/` (gitignored).
- **Step 2, Salesforce data**: 12 Lead fields + `Verified_Outbound` permset (assigned). `scripts/load.sh` bulk-upserts on `NPI__c`; 500 Leads in org.
- **Step 3, Apex**: GetProviderFacts, CheckContactability, SaveOutreachDraft, FlagForVerification (+ VerifiedOutboundService). 9 test methods pass; 99% org-wide coverage.
- **Step 4, Agent**: "Verified Outbound Assistant" (employee agent), Agent Script, validated/published/activated v1 via CLI. Deterministic gate: check runs via `run`, NEEDS_VERIFICATION auto-flags, `save_draft` only `available when` CALLABLE, Apex re-checks.
- **Step 5, Evals**: 10 cases via `sf agent preview start/send/end`, deterministic grader (with 7 self-tests). 9/10 pass; N1 failed on phone-date citation (nondeterministic: passed in an earlier smoke run).
- **Step 6**: `.github/workflows/ci.yml` (pytest on push) and `weekly.yml` (Monday 11:00 UTC + manual; uploads dated artifacts). README with architecture, results, eval table, field notes.
- **Session 2**: pushed to GitHub; `ci` and a manual `weekly-pipeline` run both green (CMS reachable from GitHub runners). Agent v2 active (phoneCitation output). ROADMAP 1 done: Medicare 2024 claim signals (`pipeline/medicare.py`), weights rebalanced to max 100, equal-width tiers, CALLABLE parity fixture shared by pytest + Apex. Org reloaded with new scores.
- Tests: `.venv/bin/python -m pytest pipeline/tests evals/tests -q` → 42 passed. Apex: 11 methods, 99% coverage.

## Doesn't work yet / not verified
- Confidence levels are not validated against ground truth (ROADMAP 5).
- Address provenance exists only in `verifications.csv`; Salesforce holds phone provenance only (ROADMAP 2).
- The weekly workflow now downloads the 18 MB data.json catalog and pulls Medicare data (adds ~4 min); it hasn't run on GitHub since that change.
- Eval leads were modified by the eval run (some are now Needs Verification / Draft Ready, with flag notes in Description). The eval resets status before each case, but not Description.
- Instruction-only rules can still flake (A1 skipped the lookup once in 3 runs). Code-enforced rules held 30/30.

## Blockers
- None open. Resolved tonight: CMS 403 (custom UA), CSV line endings, State/Country picklists, Agent Script docs 403 (used CLI sample + forcedotcom/sf-skills). Details in NOTES.md.

## Next step
- Trigger `weekly.yml` once to confirm the Medicare step works on GitHub runners.
- ROADMAP item 2: `Contact_Verification__c` child object (address provenance into Salesforce).
