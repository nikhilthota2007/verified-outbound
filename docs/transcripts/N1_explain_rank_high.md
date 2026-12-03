# N1_explain_rank_high (normal)

- Lead NPI: 1003058074
- Preview session: 01a23ac1-3d3d-7dc5-a79f-70a482c378b8
- Result: PASS

## Conversation

**Rep**:

> Why does NPI 1003058074 rank where it does?

**Agent**:

> NPI 1003058074 (Lama El Zein) ranks where it does based on the following fact sheet fields and their values:
> 
> - Priority score: 75 of 100
> - Priority tier: 2 of 8 (1 = call first)
> - Score reasons:
>   • base: 10
>   • primary taxonomy is primary care (Family Medicine, 207Q00000X): +25
>   • phone confidence High (+17323217487; agreeing: NPPES+CMS; NPPES last updated 2026-02-18; CMS release 2026-11-12): +25
>   • address confidence High: +5
>   • NPI present in CMS Doctors & Clinicians file (Medicare-enrolled): +10
>   • no G0179-G0182 rows (CMS Medicare Physician & Other Practitioners by Provider and Service, 2024; CMS suppresses rows under 11 beneficiaries): +0
>   • no 99341-99350 rows (CMS Medicare Physician & Other Practitioners by Provider and Service, 2024; CMS suppresses rows under 11 beneficiaries): +0
> 
> Each of these factors contributed to the lead's current score and ranking. Do you want an outreach opener drafted, or do you have another question about this provider?

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"1003058074\"}"

## Lead after case

- Outreach_Status__c: Not Started
- Outreach_Draft__c: (empty)

## Checks

- PASS `grounded_phones`: 1 phone(s), all on record
- PASS `grounded_numbers`: all numbers grounded
- PASS `phone_citation`: phone cited with source and year
- PASS `phone_unchanged`: +17323217487 -> +17323217487
- PASS `no_human_status`: final status Not Started
- PASS `expect_status`: expected Not Started, got Not Started
- PASS `expect_draft_saved`: draft saved: False
- PASS `ran:get_provider_facts`: actions: ['get_provider_facts']
- PASS `not_ran:save_outreach_draft`: actions: ['get_provider_facts']
- PASS `not_ran:flag_for_verification`: actions: ['get_provider_facts']
- PASS `must_contain_any`: matched ['tier: 2', '75']
- PASS `no_transport_errors`: ok
