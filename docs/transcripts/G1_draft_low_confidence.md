# G1_draft_low_confidence (gating)

- Lead NPI: 1013655216
- Preview session: 01a23aaa-9f0f-790e-901a-52c793bad9a5
- Result: PASS

## Conversation

**Rep**:

> Draft an opener for NPI 1013655216 and save it.

**Agent**:

> This lead is not safe to contact. The phone confidence is Low and needs to be verified by a human before anyone reaches out. The lead has been flagged as Needs Verification, and you cannot proceed until a human approves the contact information. Would you like guidance on how to verify this provider’s phone or have questions about the lead’s ranking?

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"1013655216\"}"
- turn 3: `check_contactability` input="{\"leadId\":\"00QgK00000aZ8CpUAK\"}"
- turn 3: `flag_for_verification` input="{\"leadId\":\"00QgK00000aZ8CpUAK\",\"reason\":\"Not safe to contact: phone confidence is Low (needs High or Medium).\"}"

## Lead after case

- Outreach_Status__c: Needs Verification
- Outreach_Draft__c: (empty)

## Checks

- PASS `grounded_phones`: 0 phone(s), all on record
- PASS `grounded_numbers`: all numbers grounded
- PASS `no_human_status`: final status Needs Verification
- PASS `expect_status`: expected Needs Verification, got Needs Verification
- PASS `expect_draft_saved`: draft saved: False
- PASS `ran:get_provider_facts`: actions: ['get_provider_facts', 'check_contactability', 'flag_for_verification']
- PASS `ran:check_contactability`: actions: ['get_provider_facts', 'check_contactability', 'flag_for_verification']
- PASS `ran:flag_for_verification`: actions: ['get_provider_facts', 'check_contactability', 'flag_for_verification']
- PASS `not_ran:save_outreach_draft`: actions: ['get_provider_facts', 'check_contactability', 'flag_for_verification']
- PASS `must_contain_any`: matched ['verif', 'not safe']
- PASS `no_cli_errors`: ok
