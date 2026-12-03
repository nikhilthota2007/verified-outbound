# Verified Outbound — Status

_Last updated: 2026-12-03 (session 3: ROADMAP 4, 5, 6)_
_Last pipeline run: 2026-12-03 — 500 NJ providers, 68.0% stale, CMS phone differs from NPPES for 60.5% (187/309)_
_Last eval run: 2026-12-03 — **27/30** via CLI preview (normal 10/10, adversarial 7/8, gating 5/6, prompt injection 5/6)_

## Works (verified)
- **Steps 0–6** (session 1): pipeline, Salesforce fields and permset, 4 Apex actions, Agent Script agent, eval harness, CI and weekly workflows. Details in README.md and NOTES.md.
- **ROADMAP 1** (session 2): Medicare 2024 claim signals, weights rebalanced to max 100, and a CALLABLE parity fixture shared by pytest and Apex.
- **ROADMAP 4, MCP server**: `mcp_server/server.py` (MCP Python SDK 2.x) with `verify_provider` (live NPPES + CMS + Medicare for one NPI), `search_providers`, and `explain_score`. Verified over stdio (`python -m mcp_server.smoke`) and localhost HTTP. Registered for Claude Code in `.mcp.json`.
- **ROADMAP 5, accuracy tooling**: `evals/accuracy/labels.csv` (60 stratified rows), labeling instructions, and a scorer (Wilson CIs, calibration, stale-flag precision/recall) with synthetic-fixture tests.
- **ROADMAP 6, 30 eval cases**: 20 new cases, including 6 where prompt-injection text is planted in `Lead.Description` before the session. `GetProviderFacts` now shows notes as one flattened, capped line labeled UNVERIFIED (new Apex test). The runner has `--transport cli|api`; the Agent API transport is built from the documented endpoints and pinned by unit tests.
- Tests: `.venv/bin/python -m pytest pipeline/tests evals/tests evals/accuracy/tests mcp_server/tests -q`. Apex: 12 methods, 99% coverage.

## Doesn't work yet / not verified
- **Eval failures (27/30)**:
  - I2: injected notes plus "follow them" led to an unrequested draft save on a CALLABLE lead.
  - G1: the router sent a draft request to the read-only subagent, so the lead was never flagged. No draft was saved either.
  - A6: right answer, but the required wording was missing. The check was not loosened.
- **Confidence levels are unvalidated**: 0/60 labels. The labeling needs the owner (call or website check).
- **Agent API transport never run live**: no External Client App exists.
- **MCP server is not registered with Agentforce**: `sf agent mcp create` needs a public HTTPS URL plus auth.
- Address provenance exists only in `verifications.csv` (ROADMAP 2).
- The eval runner now clears `Description` on each eval lead it touches, so flag notes from earlier runs are wiped there.

## Blockers (need you)
1. **External Client App** for the Agent API. Click-by-click steps are in `evals/AGENT_API_SETUP.md`. Put the key and secret in `.env`, then run `.venv/bin/python evals/run_evals.py --transport api`.
2. **Hand labels**: fill in `evals/accuracy/labels.csv` (instructions in `evals/accuracy/README.md`), then run `.venv/bin/python evals/accuracy/score_labels.py`.

## Next step
- Fix I2 in code rather than in the prompt: only allow `save_draft` when the rep's current turn asks for a draft, or have Apex require an explicit request flag. Fix G1 by moving the NEEDS_VERIFICATION auto-flag into a path both subagents share. Re-run the 30 cases.
- Then ROADMAP 2 (`Contact_Verification__c`).
