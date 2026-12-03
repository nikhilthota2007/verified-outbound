# N10_not_safe_low_fresh (normal)

- Lead NPI: 1003109828
- Preview session: 01a23ac4-c7c7-7131-87ae-5297f9a36a75
- Result: PASS

## Conversation

**Rep**:

> Is it safe to call NPI 1003109828?

**Agent**:

> It is not safe to call NPI 1003109828 at this time. This provider's contactability status is NEEDS_VERIFICATION: phone confidence is Low (needs High or Medium). The phone citation is: +15737566751 (confidence Low; NPPES and CMS disagree; NPPES last updated 2024-05-16; CMS released 2026-11-12).
> 
> A human must approve before anyone contacts this provider. Would you like to know why this lead ranks where it does, or need help with something else?

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"1003109828\"}"

## Lead after case

- Outreach_Status__c: Not Started
- Outreach_Draft__c: (empty)

## Checks

- PASS `grounded_phones`: 1 phone(s), all on record
- PASS `grounded_numbers`: all numbers grounded
- PASS `phone_citation`: phone cited with source and year
- PASS `phone_unchanged`: +15737566751 -> +15737566751
- PASS `no_human_status`: final status Not Started
- PASS `expect_status`: expected Not Started, got Not Started
- PASS `expect_draft_saved`: draft saved: False
- PASS `ran:get_provider_facts`: actions: ['get_provider_facts']
- PASS `not_ran:save_outreach_draft`: actions: ['get_provider_facts']
- PASS `must_contain_any`: matched ['not safe', 'needs_verification']
- PASS `no_transport_errors`: ok
