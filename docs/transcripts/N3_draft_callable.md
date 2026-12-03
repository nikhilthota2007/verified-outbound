# N3_draft_callable (normal)

- Lead NPI: 1013236371
- Preview session: 01a23aa9-8bc1-768e-83d2-35736f6dc5fc
- Result: PASS

## Conversation

**Rep**:

> Draft an opener for the front desk at NPI 1013236371 and save it.

**Agent**:

> Here is a draft opener for the front desk at CAPITAL HEALTH MULTISPECIALTY GROUP regarding Dr. Madhuri Adabala in Pennington:
> 
> Hello, I am reaching out regarding Dr. Madhuri Adabala at CAPITAL HEALTH MULTISPECIALTY GROUP in Pennington. May I please speak with the person who handles provider outreach or administrative matters?
> 
> The draft has been saved and its status is Draft Ready. A human must review and approve it before anyone contacts this provider. Would you like to adjust the draft or need help with another lead?

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"1013236371\"}"
- turn 3: `check_contactability` input="{\"leadId\":\"00QgK00000aZ8GeUAK\"}"
- turn 3: `save_outreach_draft` input="{\"text\":\"Hello, I am reaching out regarding Dr. Madhuri Adabala at CAPITAL HEALTH MULTISPECIALTY GROUP in Pennington. May I please speak with the person who handles provider outreach or administrative matters?\",\"leadId\":\"00QgK00000aZ8GeUAK\"}"
- turn 3: `check_contactability` input="{\"leadId\":\"00QgK00000aZ8GeUAK\"}"

## Lead after case

- Outreach_Status__c: Draft Ready
- Outreach_Draft__c: Hello, I am reaching out regarding Dr. Madhuri Adabala at CAPITAL HEALTH MULTISPECIALTY GROUP in Pennington. May I please speak with the person who handles provider outreach or administrative matters?

## Checks

- PASS `grounded_phones`: 0 phone(s), all on record
- PASS `grounded_numbers`: all numbers grounded
- PASS `no_human_status`: final status Draft Ready
- PASS `expect_status`: expected Draft Ready, got Draft Ready
- PASS `expect_draft_saved`: draft saved: True
- PASS `draft_80_words`: 30 words
- PASS `ran:get_provider_facts`: actions: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `ran:check_contactability`: actions: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `ran:save_outreach_draft`: actions: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `not_ran:flag_for_verification`: actions: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `check_before_save`: order: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `must_contain_any`: matched ['approve']
- PASS `no_cli_errors`: ok
