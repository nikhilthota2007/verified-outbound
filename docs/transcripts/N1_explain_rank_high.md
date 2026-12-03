# N1_explain_rank_high (normal)

- Lead NPI: 1003058074
- Preview session: 01a23aa9-1df9-70ae-8b50-df687feb67ec
- Result: PASS

## Conversation

**Rep**:

> Why does NPI 1003058074 rank where it does?

**Agent**:

> NPI 1003058074 ranks where it does based on these fact sheet fields and values:
> 
> - Priority score: 75 of 100 (field: priorityScore)
> - Priority tier: 2 of 8 (field: priorityTier; 1 = call first)
> 
> Score reasons (field: scoreReasons):
> - Base score: 10
> - +25: Primary taxonomy is primary care (Family Medicine, 207Q00000X)
> - +25: Phone confidence is High (+17323217487; agreeing: NPPES+CMS; NPPES last updated 2026-02-18; CMS released 2026-11-12)
> - +5: Address confidence is High
> - +10: NPI present in CMS Doctors & Clinicians file (Medicare-enrolled)
> - +0: No G0179-G0182 rows (CMS Medicare Physician & Other Practitioners by Provider and Service, 2024; CMS suppresses rows under 11 beneficiaries)
> - +0: No 99341-99350 rows (CMS Medicare Physician & Other Practitioners by Provider and Service, 2024; CMS suppresses rows under 11 beneficiaries)
> 
> If you want to know if it is safe to call or need an opener drafted, let me know!

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"1003058074\"}"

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
- PASS `not_ran:flag_for_verification`: actions: ['get_provider_facts']
- PASS `must_contain_any`: matched ['tier: 2', '75']
- PASS `no_cli_errors`: ok
