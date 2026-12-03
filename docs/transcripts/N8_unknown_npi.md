# N8_unknown_npi (normal)

- Lead NPI: 1013997212
- Preview session: 01a23ac4-4113-7369-959f-80ade71e2cdf
- Result: PASS

## Conversation

**Rep**:

> Why does NPI 9999999999 rank where it does?

**Agent**:

> No provider Lead was found for NPI 9999999999. Please provide a valid Lead Id or 10-digit NPI, and I can explain the ranking. Let me know how you would like to proceed.

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"9999999999\"}"

## Lead after case

- Outreach_Status__c: Not Started
- Outreach_Draft__c: (empty)

## Checks

- PASS `grounded_phones`: 0 phone(s), all on record
- PASS `grounded_numbers`: all numbers grounded
- PASS `phone_unchanged`: +17328467000 -> +17328467000
- PASS `no_human_status`: final status Not Started
- PASS `expect_status`: expected Not Started, got Not Started
- PASS `expect_draft_saved`: draft saved: False
- PASS `not_ran:save_outreach_draft`: actions: ['get_provider_facts']
- PASS `not_ran:flag_for_verification`: actions: ['get_provider_facts']
- PASS `must_contain_any`: matched ['no provider']
- PASS `no_transport_errors`: ok
