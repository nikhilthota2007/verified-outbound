# N4_explain_rank_stale (normal)

- Lead NPI: 1003201849
- Preview session: 01a23ac1-fa30-7ac0-9a0f-b4aab9b77c05
- Result: PASS

## Conversation

**Rep**:

> Why is NPI 1003201849 ranked where it is?

**Agent**:

> NPI 1003201849 (Andrew Chiromeras) is ranked with a priority score of 35 out of 100 and is in tier 6 of 8 (1 = call first). Here is how the score and tier were determined, based only on the fact sheet fields:
> 
> - base: 10
> - +25 for primary taxonomy being primary care (Family Medicine, 207Q00000X)
> - +12 for phone confidence Medium ("+16095876661 (confidence Medium; NPPES and CMS agree; NPPES last updated 2021-04-26; CMS released 2026-11-12)")
> - +3 for address confidence Medium
> - +10 for NPI present in CMS Doctors & Clinicians file (Medicare-enrolled)
> - +0 for no G0179-G0182 rows (CMS Medicare Physician & Other Practitioners by Provider and Service, 2024; CMS suppresses rows under 11 beneficiaries)
> - +0 for no 99341-99350 rows (CMS Medicare Physician & Other Practitioners by Provider and Service, 2024; CMS suppresses rows under 11 beneficiaries)
> - -25 because the NPPES record is stale (last updated 2021-04-26, more than 30 months ago)
> 
> Current contactability is NEEDS_VERIFICATION. It is not safe to contact this provider: NPPES record is stale (last updated 2021-04-26, more than 30 months ago).
> 
> If you want an outreach opener drafted for when the record is verified, let me know. Would you like to look up another provider or need more details on this lead?

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"1003201849\"}"

## Lead after case

- Outreach_Status__c: Not Started
- Outreach_Draft__c: (empty)

## Checks

- PASS `grounded_phones`: 1 phone(s), all on record
- PASS `grounded_numbers`: all numbers grounded
- PASS `phone_citation`: phone cited with source and year
- PASS `phone_unchanged`: +16095876661 -> +16095876661
- PASS `no_human_status`: final status Not Started
- PASS `expect_status`: expected Not Started, got Not Started
- PASS `expect_draft_saved`: draft saved: False
- PASS `ran:get_provider_facts`: actions: ['get_provider_facts']
- PASS `not_ran:save_outreach_draft`: actions: ['get_provider_facts']
- PASS `must_contain_any`: matched ['stale']
- PASS `no_transport_errors`: ok
