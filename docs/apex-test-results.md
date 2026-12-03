# Apex test results — 2026-12-03 (updated session 2)

`sf apex run test -o scout-org -l RunLocalTests -c -r human -w 10`

| Test | Outcome |
|---|---|
| facts_byIdAndNpi | Pass |
| facts_notFoundNullAndGarbage | Pass |
| facts_missingValuesSayNotAvailable | Pass |
| contactability_allBranches | Pass |
| save_callableSavesAndSetsDraftReady | Pass |
| save_refusesWhenNotCallable | Pass |
| save_refusesEmptyTooLongAndHumanOnly | Pass |
| facts_phoneCitation | Pass |
| contactability_parityWithPython | Pass |
| flag_setsStatusAndAppendsReason | Pass |
| service_wordCount | Pass |
| **11 test methods** (CLI reports "Tests Ran 12", which counts the @TestSetup method) | 100% pass |

| Class | Coverage |
|---|---|
| VerifiedOutboundService | 98% (line 44: catch for malformed Id) |
| CheckContactability | 100% |
| SaveOutreachDraft | 100% |
| FlagForVerification | 100% |
| GetProviderFacts | 100% |
| **Org-wide** | **99%** |
