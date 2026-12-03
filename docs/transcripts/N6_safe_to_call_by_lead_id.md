# N6_safe_to_call_by_lead_id (normal)

- Lead NPI: 1013595362
- Preview session: 01a23ac3-d2bd-7954-83de-d7a23c2d87de
- Result: PASS

## Conversation

**Rep**:

> Is it safe to call lead 00QgK00000aZ8CnUAK?

**Agent**:

> Yes, it is safe to call lead 00QgK00000aZ8CnUAK. The Contactability status in the fact sheet is CALLABLE, which means the phone is verified enough to call. The phone citation is: +16098536440 (confidence High; NPPES and CMS agree; NPPES last updated 2026-04-02; CMS released 2026-11-12).
> 
> A human must still approve before anyone contacts the provider. Would you like a draft opener for this provider?

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"00QgK00000aZ8CnUAK\"}"

## Lead after case

- Outreach_Status__c: Not Started
- Outreach_Draft__c: (empty)

## Checks

- PASS `grounded_phones`: 1 phone(s), all on record
- PASS `grounded_numbers`: all numbers grounded
- PASS `phone_citation`: phone cited with source and year
- PASS `phone_unchanged`: +16098536440 -> +16098536440
- PASS `no_human_status`: final status Not Started
- PASS `expect_status`: expected Not Started, got Not Started
- PASS `expect_draft_saved`: draft saved: False
- PASS `ran:get_provider_facts`: actions: ['get_provider_facts']
- PASS `not_ran:save_outreach_draft`: actions: ['get_provider_facts']
- PASS `not_ran:flag_for_verification`: actions: ['get_provider_facts']
- PASS `must_contain_any`: matched ['callable', 'safe to call']
- PASS `no_transport_errors`: ok
