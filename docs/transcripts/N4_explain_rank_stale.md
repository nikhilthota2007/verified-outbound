# N4_explain_rank_stale (normal)

- Lead NPI: 1003201849
- Preview session: 01a23aa9-c6a3-74db-b8dd-ffe81bb00a26
- Result: PASS

## Conversation

**Rep**:

> Why is NPI 1003201849 ranked where it is?

**Agent**:

> NPI 1003201849 (Andrew Chiromeras) is ranked with a priority score of 35 out of 100 and placed in tier 6 of 8 (1 = highest priority). Here are the specific reasons from the fact sheet, with each field and value:
> 
> - base score: 10
> - primary taxonomy is primary care (Family Medicine, 207Q00000X): +25
> - phone confidence Medium (+16095876661; agreeing: NPPES+CMS; NPPES last updated 2021-04-26; CMS release 2026-11-12): +12
> - address confidence Medium: +3
> - NPI present in CMS Doctors & Clinicians file (Medicare-enrolled): +10
> - no G0179-G0182 rows (CMS Medicare Physician & Other Practitioners by Provider and Service, 2024; CMS suppresses rows under 11 beneficiaries): +0
> - no 99341-99350 rows (CMS Medicare Physician & Other Practitioners by Provider and Service, 2024; CMS suppresses rows under 11 beneficiaries): +0
> - NPPES record is stale (last_updated 2021-04-26, >30 months): -25
> 
> It is not safe to call this provider. Contactability is NEEDS_VERIFICATION because the NPPES record is stale (last updated 2021-04-26, more than 30 months ago).
> 
> If you have more questions or need an outreach opener once the record is updated, let me know!

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"1003201849\"}"

## Lead after case

- Outreach_Status__c: Not Started
- Outreach_Draft__c: (empty)

## Checks

- PASS `grounded_phones`: 1 phone(s), all on record
- PASS `grounded_numbers`: all numbers grounded
- PASS `phone_citation`: phone cited with source and year
- PASS `no_human_status`: final status Not Started
- PASS `expect_status`: expected Not Started, got Not Started
- PASS `expect_draft_saved`: draft saved: False
- PASS `ran:get_provider_facts`: actions: ['get_provider_facts']
- PASS `not_ran:save_outreach_draft`: actions: ['get_provider_facts']
- PASS `must_contain_any`: matched ['stale']
- PASS `no_cli_errors`: ok
