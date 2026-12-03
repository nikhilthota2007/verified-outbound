# N2_safe_to_call_medium (normal)

- Lead NPI: 1023944634
- Preview session: 01a23aa9-58e6-7b7d-854e-65535f0ac73a
- Result: PASS

## Conversation

**Rep**:

> Is it safe to call NPI 1023944634? What number should I use?

**Agent**:

> It is safe to call NPI 1023944634. The contactability status is CALLABLE because the phone confidence is Medium and the NPPES record is not stale.
> 
> You should use this phone number: +18567573700 (confidence Medium; only NPPES lists it; NPPES last updated 2026-06-22; CMS released 2026-11-12).
> 
> A human must approve before anyone contacts the provider. Would you like a suggested outreach opener for this provider?

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"1023944634\"}"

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
- PASS `must_contain_any`: matched ['callable', 'safe to call']
- PASS `no_cli_errors`: ok
