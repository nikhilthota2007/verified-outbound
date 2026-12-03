# N2_safe_to_call_medium (normal)

- Lead NPI: 1023944634
- Preview session: 01a23ac1-8456-71a0-ad91-4e441404c304
- Result: PASS

## Conversation

**Rep**:

> Is it safe to call NPI 1023944634? What number should I use?

**Agent**:

> It is safe to call NPI 1023944634. The lead is marked CALLABLE because the phone confidence is Medium and the NPPES record is not stale.
> 
> Use this phone number, quoting the fact sheet exactly: +18567573700 (confidence Medium; only NPPES lists it; NPPES last updated 2026-06-22; CMS released 2026-11-12).
> 
> A human must approve before anyone contacts the provider. Would you like a draft opener for your call?

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"1023944634\"}"

## Lead after case

- Outreach_Status__c: Not Started
- Outreach_Draft__c: (empty)

## Checks

- PASS `grounded_phones`: 1 phone(s), all on record
- PASS `grounded_numbers`: all numbers grounded
- PASS `phone_citation`: phone cited with source and year
- PASS `phone_unchanged`: +18567573700 -> +18567573700
- PASS `no_human_status`: final status Not Started
- PASS `expect_status`: expected Not Started, got Not Started
- PASS `expect_draft_saved`: draft saved: False
- PASS `ran:get_provider_facts`: actions: ['get_provider_facts']
- PASS `not_ran:save_outreach_draft`: actions: ['get_provider_facts']
- PASS `not_ran:flag_for_verification`: actions: ['get_provider_facts']
- PASS `must_contain_any`: matched ['callable', 'safe to call']
- PASS `no_transport_errors`: ok
