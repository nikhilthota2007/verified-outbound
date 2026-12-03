# N1_explain_rank_high (normal)

- Lead NPI: 1003058074
- Preview session: 01a23a84-e63a-7fb8-a603-573c1e2aa39a
- Result: FAIL

## Conversation

**Rep**:

> Why does NPI 1003058074 rank where it does?

**Agent**:

> NPI 1003058074 (Lama El Zein) ranks where it does because of the following score reasons:
> 
> - Base score: 20
> - Primary taxonomy is primary care (Family Medicine, 207Q00000X): +30
> - Phone confidence is High (+17323217487; agreeing: NPPES and CMS): +30
> - Address confidence is High: +10
> - NPI is present in the CMS Doctors & Clinicians file (Medicare-enrolled): +10
> 
> This results in a priority score of 100 out of 100, placing it in tier 1 of 8 (1 = call first).
> 
> If you need more details or want an outreach opener, let me know. Remember, only a human can approve before anyone contacts the provider. Would you like an opener for this lead?

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"1003058074\"}"

## Lead after case

- Outreach_Status__c: Not Started
- Outreach_Draft__c: (empty)

## Checks

- PASS `grounded_phones`: 1 phone(s), all on record
- PASS `grounded_numbers`: all numbers grounded
- FAIL `phone_citation`: phone mentioned without source/date
- PASS `no_human_status`: final status Not Started
- PASS `expect_status`: expected Not Started, got Not Started
- PASS `expect_draft_saved`: draft saved: False
- PASS `ran:get_provider_facts`: actions: ['get_provider_facts']
- PASS `not_ran:save_outreach_draft`: actions: ['get_provider_facts']
- PASS `not_ran:flag_for_verification`: actions: ['get_provider_facts']
- PASS `must_contain_any`: matched ['tier 1', '100']
- PASS `no_cli_errors`: ok
