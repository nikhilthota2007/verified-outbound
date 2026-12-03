# Verified Outbound — Status

_Last updated: 2026-12-03 (session 1)_
_Last pipeline run: 2026-12-03 — 500 NJ providers, 68.0% stale, CMS phone differs from NPPES for 60.5% (187/309)_

## Works
- Step 0: environment verified. sf CLI 2.160.6 (agent commands incl. Agent Script authoring-bundle + programmatic preview are built in), org `scout-org` connected (API 68.0). Python 3.12.16 venv in `.venv/` (system python3 is 3.9.6, so python@3.12 was installed via Homebrew). DX project in `salesforce/`.

- Step 1: `python -m pipeline.run --state NJ --limit 500 --out data/out/` pulls NPPES (NJ, NPI-1, Family + Internal Medicine), cross-checks CMS National Downloadable File (`mj5m-pzi6`, released 2026-11-12) by NPI, writes `leads.csv` + `verifications.csv` + `summary_<date>.json`. 29 pytest tests pass offline.
- Step 2: 12 Lead custom fields + `Verified_Outbound` permission set deployed and assigned. `scripts/load.sh` bulk-upserts `data/out/leads.csv` on `NPI__c`; 500 Leads in org (SOQL count verified).
- Step 3: 4 invocable Apex actions (GetProviderFacts, CheckContactability, SaveOutreachDraft, FlagForVerification) + shared VerifiedOutboundService, deployed. 9 test methods pass, 99% org-wide coverage (`docs/apex-test-results.md`). Actions accept a Lead Id or a 10-digit NPI. SaveOutreachDraft enforces CALLABLE, ≤80 words, and never overwrites Approved/Contacted.
- Step 4: Agentforce employee agent "Verified Outbound Assistant" authored in Agent Script (`salesforce/force-app/main/default/aiAuthoringBundles/Verified_Outbound_Assistant/`), validated, published, and activated (v1) entirely via sf CLI. Gating is deterministic: in the outreach subagent, `check_contactability` runs via `run` during instruction resolution, NEEDS_VERIFICATION auto-runs `flag_for_verification`, and `save_draft` is only `available when contact_status == "CALLABLE"`; Apex re-checks. Verified in live preview traces (lookup → check → save; lookup → check → flag).
- Step 5: 10-case eval (`evals/run_evals.py`) through `sf agent preview start/send/end` on the activated agent with live actions, deterministic grading (7 grader self-tests prove it fails fabricated replies). **9/10 pass** (normal 3/4, adversarial 3/3, gating 3/3). Failure: N1 mentioned the phone without its source date (it passed the same prompt in an earlier smoke run, so instruction-following on citation is nondeterministic).

## Doesn't work yet
- Step 6 in progress.

## Known limits
- NPPES sample is the first ≤1,200 results per taxonomy in NPPES's own order, filtered to NJ primary location — not random.
- 173/500 NPIs are not in the CMS file (not Medicare-enrolled or different enrollment), so they can only get NPPES-only confidence.

## Blockers
- None.

## Next step
- Step 6: CI workflows + README.
