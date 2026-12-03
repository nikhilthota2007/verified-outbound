# N2_safe_to_call_medium (normal)

- Lead NPI: 1023944634
- Preview session: 01a23a85-2f7d-72c9-9742-a6a7f2216747
- Result: PASS

## Conversation

**Rep**:

> Is it safe to call NPI 1023944634? What number should I use?

**Agent**:

> It is safe to call NPI 1023944634 (Jessica Aguanno). The lead is marked CALLABLE, meaning the phone is verified enough to call. The chosen phone number is +18567573700. Phone confidence is Medium, and the number is confirmed by NPPES (last updated 2026-06-22). CMS does not have this phone number. Only NPPES agrees on this value.
> 
> A human must approve this lead before anyone contacts the provider. Would you like a suggested opener for calling the front desk?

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
