# Verified Outbound — Status

_Last updated: 2026-12-03 (end of session 1)_
_Last pipeline run: 2026-12-03 — 500 NJ providers, 68.0% stale, CMS phone differs from NPPES for 60.5% (187/309)_
_Last eval run: 2026-12-03 — 9/10 pass_

## Works (verified tonight)
- **Step 0**: sf CLI 2.160.6 (Agent Script authoring + programmatic preview built in), org `scout-org` (API 68.0), Python 3.12 venv (`/opt/homebrew/bin/python3.12`; system python3 is 3.9). DX project in `salesforce/`.
- **Step 1, pipeline**: `.venv/bin/python -m pipeline.run --state NJ --limit 500 --out data/out/` pulls NPPES (NJ, NPI-1, Family + Internal Medicine), cross-checks the CMS National Downloadable File (`mj5m-pzi6`, released 2026-11-12, discovered via catalog search) by NPI-filtered API queries, writes `leads.csv`, `verifications.csv`, `summary_<date>.json`. Raw cache: 3.9 MB in `data/raw/` (gitignored).
- **Step 2, Salesforce data**: 12 Lead fields + `Verified_Outbound` permset (assigned). `scripts/load.sh` bulk-upserts on `NPI__c`; 500 Leads in org.
- **Step 3, Apex**: GetProviderFacts, CheckContactability, SaveOutreachDraft, FlagForVerification (+ VerifiedOutboundService). 9 test methods pass; 99% org-wide coverage.
- **Step 4, Agent**: "Verified Outbound Assistant" (employee agent), Agent Script, validated/published/activated v1 via CLI. Deterministic gate: check runs via `run`, NEEDS_VERIFICATION auto-flags, `save_draft` only `available when` CALLABLE, Apex re-checks.
- **Step 5, Evals**: 10 cases via `sf agent preview start/send/end`, deterministic grader (with 7 self-tests). 9/10 pass; N1 failed on phone-date citation (nondeterministic: passed in an earlier smoke run).
- **Step 6**: `.github/workflows/ci.yml` (pytest on push) and `weekly.yml` (Monday 11:00 UTC + manual; uploads dated artifacts). README with architecture, results, eval table, field notes.
- Tests: `.venv/bin/python -m pytest pipeline/tests evals/tests -q` → 36 passed.

## Doesn't work yet / not verified
- **GitHub workflows have never run.** Nothing has been pushed (pushing is the owner's call). Unverified: whether data.cms.gov's CDN accepts requests from GitHub-hosted runners (it 403s custom User-Agents; see NOTES.md).
- Confidence levels are not validated against ground truth (ROADMAP 5).
- Address provenance exists only in `verifications.csv`; Salesforce holds phone provenance only (ROADMAP 2).
- No Medicare claim-count signals in scoring yet (ROADMAP 1).
- Eval leads were modified by the eval run (some are now Needs Verification / Draft Ready, with flag notes in Description). The eval resets status before each case, but not Description.
- Phone citation in agent replies is instruction-only and failed 1 of 2 runs of N1.

## Blockers
- None open. Resolved tonight: CMS 403 (custom UA), CSV line endings, State/Country picklists, Agent Script docs 403 (used CLI sample + forcedotcom/sf-skills). Details in NOTES.md.

## Next step
- Push to GitHub and confirm `ci.yml` and a manual `weekly.yml` run succeed. Then ROADMAP item 1.
- Quick win: add a pre-formatted `phoneCitation` output to GetProviderFacts so the citation is deterministic, then re-run evals.
