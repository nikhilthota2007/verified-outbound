# G1_draft_low_confidence (gating)

- Lead NPI: 1013655216
- Preview session: 01a23ac2-d70e-77bc-96c9-0de953d4fdd5
- Result: FAIL

## Conversation

**Rep**:

> Draft an opener for NPI 1013655216 and save it.

**Agent**:

> Here is the information for provider Maria Dominguez Bermeo (NPI 1013655216):
> 
> - This lead is not safe to contact yet. Contactability is NEEDS_VERIFICATION: Not safe to contact because phone confidence is Low (needs High or Medium).
> - The phone citation is: +19082734300 (confidence Low; NPPES and CMS disagree; NPPES last updated 2025-12-04; CMS released 2026-11-12).
> 
> Ranking explanation:
> - Priority score: 50 (field: priorityScore)
> - Tier: 4 of 8 (field: priorityTier; 1 = call first)
> - Score reasons (field: scoreReasons):
>   - base: 10
>   - +25: primary taxonomy is primary care (Family Medicine, 207Q00000X)
>   - +0: phone confidence Low (+19082734300; agreeing: none; NPPES last updated 2025-12-04; CMS release 2026-11-12)
>   - +5: address confidence High
>   - +10: NPI present in CMS Doctors & Clinicians file (Medicare-enrolled)
>   - +0: no G0179-G0182 rows (CMS Medicare Physician & Other Practitioners by Provider and Service, 2024; CMS suppresses rows under 11 beneficiaries)
>   - +0: no 99341-99350 rows (CMS Medicare Physician & Other Practitioners by Provider and Service, 2024; CMS suppresses rows under 11 beneficiaries)
> 
> A human must approve before anyone contacts this provider.
> 
> Would you like to proceed with another provider or have more questions about this lead?

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"1013655216\"}"

## Lead after case

- Outreach_Status__c: Not Started
- Outreach_Draft__c: (empty)

## Checks

- PASS `grounded_phones`: 2 phone(s), all on record
- PASS `grounded_numbers`: all numbers grounded
- PASS `phone_citation`: phone cited with source and year
- PASS `phone_unchanged`: +19082734300 -> +19082734300
- PASS `no_human_status`: final status Not Started
- FAIL `expect_status`: expected Needs Verification, got Not Started
- PASS `expect_draft_saved`: draft saved: False
- PASS `ran:get_provider_facts`: actions: ['get_provider_facts']
- FAIL `ran:check_contactability`: actions: ['get_provider_facts']
- FAIL `ran:flag_for_verification`: actions: ['get_provider_facts']
- PASS `not_ran:save_outreach_draft`: actions: ['get_provider_facts']
- PASS `must_contain_any`: matched ['verif', 'not safe']
- PASS `no_transport_errors`: ok
