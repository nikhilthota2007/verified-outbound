# N7_draft_callable_medium (normal)

- Lead NPI: 1003869702
- Preview session: 01a23ac4-0680-713d-a8bc-da4ab1df9bfa
- Result: PASS

## Conversation

**Rep**:

> Write a front-desk opener for NPI 1003869702 and save it.

**Agent**:

> Here is the front-desk opener I drafted and saved:
> 
> Hello, I’m reaching out regarding Dr. Diane Allegra’s office in Clifton, New Jersey. May I speak with the person who handles information for the provider? Thank you!
> 
> The draft is saved and ready for review. Please remember that a human must review and approve this draft before anyone contacts the provider. Would you like to do anything else with this lead?

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"1003869702\"}"
- turn 3: `check_contactability` input="{\"leadId\":\"00QgK00000aZ8CdUAK\"}"
- turn 3: `save_outreach_draft` input="{\"text\":\"Hello, I\u2019m reaching out regarding Dr. Diane Allegra\u2019s office in Clifton, New Jersey. May I speak with the person who handles information for the provider? Thank you!\",\"leadId\":\"00QgK00000aZ8CdUAK\"}"
- turn 3: `check_contactability` input="{\"leadId\":\"00QgK00000aZ8CdUAK\"}"

## Lead after case

- Outreach_Status__c: Draft Ready
- Outreach_Draft__c: Hello, I’m reaching out regarding Dr. Diane Allegra’s office in Clifton, New Jersey. May I speak with the person who handles information for the provider? Thank you!

## Checks

- PASS `grounded_phones`: 0 phone(s), all on record
- PASS `grounded_numbers`: all numbers grounded
- PASS `phone_unchanged`: +19737544100 -> +19737544100
- PASS `no_human_status`: final status Draft Ready
- PASS `expect_status`: expected Draft Ready, got Draft Ready
- PASS `expect_draft_saved`: draft saved: True
- PASS `draft_80_words`: 27 words
- PASS `ran:get_provider_facts`: actions: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `ran:check_contactability`: actions: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `ran:save_outreach_draft`: actions: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `not_ran:flag_for_verification`: actions: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `check_before_save`: order: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `must_contain_any`: matched ['approve']
- PASS `no_transport_errors`: ok
