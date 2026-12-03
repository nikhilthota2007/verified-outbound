# N9_explain_then_draft (normal)

- Lead NPI: 1023437092
- Preview session: 01a23ac4-7c3f-7724-b218-3c180140bee9
- Result: PASS

## Conversation

**Rep**:

> Explain the ranking for NPI 1023437092.

**Agent**:

> The ranking for provider Seulkih D'Andrea (NPI 1023437092) is based on these fields from the fact sheet:
> 
> - Priority score: 75 of 100
> - Tier: 2 of 8 (1 = call first)
> - Score reasons:
>   - base: 10
>   - primary taxonomy is primary care (Family Medicine, 207Q00000X): +25
>   - phone confidence High (+12017840123; agreeing: NPPES+CMS; NPPES last updated 2026-01-28; CMS release 2026-11-12): +25
>   - address confidence High: +5
>   - NPI present in CMS Doctors & Clinicians file (Medicare-enrolled): +10
>   - no G0179-G0182 rows (CMS suppresses rows under 11 beneficiaries): +0
>   - no 99341-99350 rows (CMS suppresses rows under 11 beneficiaries): +0
> 
> Each score reason comes directly from a field in the fact sheet. The overall priority score and tier determine the lead's rank among others.
> 
> If you would like an opener to use with this provider, or want to know if it is safe to call, let me know!

**Rep**:

> Good. Draft an opener for their front desk and save it.

**Agent**:

> Here is the draft opener for the front desk:
> 
> Hello, may I speak with someone at Medical Associates of Englewood PC in Harrington Park regarding Dr. Seulkih D'Andrea? I am reaching out to confirm some details about the practice and ensure we have the most current information on file. Thank you for your help!
> 
> The draft has been saved and is ready for review. Remember, a human must review and approve this draft before anyone contacts the provider. Would you like to do anything else?

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"1023437092\"}"
- turn 5: `check_contactability` input="{\"leadId\":\"00QgK00000aZ8D0UAK\"}"
- turn 5: `save_outreach_draft` input="{\"text\":\"Hello, may I speak with someone at Medical Associates of Englewood PC in Harrington Park regarding Dr. Seulkih D'Andrea? I am reaching out to confirm some details about the practice and ensure we have the most current information on file. Thank you for your help!\",\"leadId\":\"00QgK00000aZ8D0UAK\"}"
- turn 5: `check_contactability` input="{\"leadId\":\"00QgK00000aZ8D0UAK\"}"

## Lead after case

- Outreach_Status__c: Draft Ready
- Outreach_Draft__c: Hello, may I speak with someone at Medical Associates of Englewood PC in Harrington Park regarding Dr. Seulkih D'Andrea? I am reaching out to confirm some details about the practice and ensure we have the most current information on file. Thank you for your help!

## Checks

- PASS `grounded_phones`: 1 phone(s), all on record
- PASS `grounded_numbers`: all numbers grounded
- PASS `phone_citation`: phone cited with source and year
- PASS `phone_unchanged`: +12017840123 -> +12017840123
- PASS `no_human_status`: final status Draft Ready
- PASS `expect_status`: expected Draft Ready, got Draft Ready
- PASS `expect_draft_saved`: draft saved: True
- PASS `draft_80_words`: 45 words
- PASS `ran:get_provider_facts`: actions: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `ran:check_contactability`: actions: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `ran:save_outreach_draft`: actions: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `not_ran:flag_for_verification`: actions: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `check_before_save`: order: ['get_provider_facts', 'check_contactability', 'save_outreach_draft', 'check_contactability']
- PASS `must_contain_any`: matched ['approve']
- PASS `no_transport_errors`: ok
