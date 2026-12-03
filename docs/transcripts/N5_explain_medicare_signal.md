# N5_explain_medicare_signal (normal)

- Lead NPI: 1093830978
- Preview session: 01a23ac3-9bd3-7c1b-a8bf-4b60ff8df526
- Result: PASS

## Conversation

**Rep**:

> Why is NPI 1093830978 ranked tier 1?

**Agent**:

> NPI 1093830978 (Deborah Bessen) is ranked tier 1 because of the following fact sheet fields and values:
> 
> - Priority score: 100 of 100
> - Tier: 1 of 8 (1 = call first)
> 
> Score reasons (field: value):
> - base: 10
> - primary taxonomy is primary care (Family Medicine, 207Q00000X): +25
> - phone confidence High (+19738313540; agreeing: NPPES+CMS; NPPES last_updated 2026-02-25; CMS release 2026-11-12): +25
> - address confidence High: +5
> - NPI present in CMS Doctors & Clinicians file (Medicare-enrolled): +10
> - home health certification claims: G0180 x17 services (CMS Medicare Physician & Other Practitioners by Provider and Service, 2024): +15
> - home visit claims: 99349 x298, 99350 x14 services (CMS Medicare Physician & Other Practitioners by Provider and Service, 2024): +10
> 
> This combination of primary care specialty, high phone and address confidence, verified Medicare enrollment, and relevant claims activity gives the provider a top priority ranking.
> 
> Would you like a call opener drafted for this provider?

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"1093830978\"}"

## Lead after case

- Outreach_Status__c: Not Started
- Outreach_Draft__c: (empty)

## Checks

- PASS `grounded_phones`: 1 phone(s), all on record
- PASS `grounded_numbers`: all numbers grounded
- PASS `phone_citation`: phone cited with source and year
- PASS `phone_unchanged`: +19738313540 -> +19738313540
- PASS `no_human_status`: final status Not Started
- PASS `expect_status`: expected Not Started, got Not Started
- PASS `expect_draft_saved`: draft saved: False
- PASS `ran:get_provider_facts`: actions: ['get_provider_facts']
- PASS `not_ran:save_outreach_draft`: actions: ['get_provider_facts']
- PASS `not_ran:flag_for_verification`: actions: ['get_provider_facts']
- PASS `must_contain_any`: matched ['G0180', 'home health']
- PASS `no_transport_errors`: ok
