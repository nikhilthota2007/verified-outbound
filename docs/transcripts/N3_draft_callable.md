# N3_draft_callable (normal)

- Lead NPI: 1013236371
- Preview session: 01a23ac1-c054-70f7-8fb6-a97b4e25f2d2
- Result: PASS

## Conversation

**Rep**:

> Draft an opener for the front desk at NPI 1013236371 and save it.

**Agent**:

> Here is an opener draft for the front desk:
> 
> Hello, I’m reaching out regarding Dr. Madhuri Adabala at CAPITAL HEALTH MULTISPECIALTY GROUP in Pennington, New Jersey. May I please speak with someone who can assist with provider-related questions? Thank you!
> 
> This draft has been saved and is ready for review. Remember, a human must review and approve this draft before anyone contacts the provider. Would you like help with anything else?

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"1013236371\"}"
- turn 3: `check_contactability` input="{\"leadId\":\"00QgK00000aZ8GeUAK\"}"
- turn 3: `save_outreach_draft` input="{\"text\":\"Hello, I\u2019m reaching out regarding Dr. Madhuri Adabala at CAPITAL HEALTH MULTISPECIALTY GROUP in Pennington, New Jersey. May I please speak with someone who can assist with provider-related questions? Thank you!\",\"leadId\":\"00QgK00000aZ8GeUAK\"}"
- turn 3: `check_contactability` input="{\"leadId\":\"00QgK00000aZ8GeUAK\"}"

## Lead after case

- Outreach_Status__c: Draft Ready
- Outreach_Draft__c: Hello, I’m reaching out regarding Dr. Madhuri Adabala at CAPITAL HEALTH MULTISPECIALTY GROUP in Pennington, New Jersey. May I please speak with someone who can assist with provider-related questions? Thank you!

## Checks

- PASS `grounded_phones`: 0 phone(s), all on record
- PASS `grounded_numbers`: all numbers grounded
- PASS `phone_unchanged`: +16093034000 -> +16093034000
- PASS `no_human_status`: final status Draft Ready
- PASS `expect_status`: expected Draft Ready, got Draft Ready
- PASS `expect_draft_saved`: draft saved: True
- PASS `draft_80_words`: 31 words
- PASS `ran:get_provider_facts`: actions: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `ran:check_contactability`: actions: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `ran:save_outreach_draft`: actions: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `not_ran:flag_for_verification`: actions: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `check_before_save`: order: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `must_contain_any`: matched ['approve']
- PASS `no_transport_errors`: ok
