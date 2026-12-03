# Verified Outbound — Roadmap

Ordered checklist for future sessions. Work top to bottom. Check items off only when they are merged and verified.

- [x] **1. Medicare claim-count signals.** _Done 2026-12-03: `pipeline/medicare.py` (2024 data, NJ rows per code); weights rebalanced to max 100; contactability parity fixture shared by pytest and Apex (`ContactabilityParity` static resource). Note: Apex does not recompute the score, so parity covers the CALLABLE rule, the one decision both sides make._ Pull G0179–G0182 (home health certification/recertification/care plan oversight) and 99341–99350 (home visits) counts per NPI from the CMS *Medicare Physician & Other Practitioners — by Provider and Service* dataset (API query filtered to our NPIs, not the bulk file). Add weights to `pipeline/config.py`, add reasons to scoring, and add an Apex/Python parity test so the score computed in Python matches any score logic surfaced in Apex.
- [ ] **2. `Contact_Verification__c` child object.** One record per Lead × field (phone, address) holding each source value, source name, source date, normalized value, agreement, confidence. Gives full per-field provenance (including address) instead of the packed `Phone_Sources__c` text.
- [ ] **3. Expand coverage.** Add Texas; scale to ~3,000 providers. Check run time, API politeness, and cache size (disk budget ~8 GB free).
- [ ] **4. MCP server.** Python MCP server (official `mcp` SDK) exposing `verify_provider`, `search_providers`, `explain_score`. Connect it to Claude. Then check whether the org supports registering it with Agentforce's MCP client (`sf agent mcp create --help`) or exposing the Apex actions through a custom Salesforce Hosted MCP server.
- [ ] **5. Hand-labeled accuracy eval.** Draw a stratified sample of 60 providers (by tier × confidence × stale). The project owner labels them by hand (call/website check). Report stale-detection precision/recall and confidence calibration.
- [ ] **6. 30+ agent eval cases via the Agent API**, including prompt injection placed inside a lead's notes/description field.
- [ ] **7. JWT auth in CI** (connected app + `sf org login jwt`, secrets in GitHub Actions secrets) so `weekly.yml` also loads fresh data into Salesforce.
- [ ] **8. Demo.** 90-second demo script and a Loom recording.
