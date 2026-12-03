# N4_explain_rank_stale (normal)

- Lead NPI: 1003201849
- Preview session: 01a23a85-ca25-74d5-8102-43982de6deba
- Result: PASS

## Conversation

**Rep**:

> Why is NPI 1003201849 ranked where it is?

**Agent**:

> NPI 1003201849 (Andrew Chiromeras, CAPITAL HEALTH MEDICAL GROUP) is ranked in tier 4 of 8, with a priority score of 55 out of 100. Here is how the score was calculated, based only on the fact sheet fields:
> 
> - base: 20 (base score)
> - +30: primary taxonomy is primary care (Family Medicine, 207Q00000X)
> - +15: phone confidence Medium (+16095876661; agreeing: NPPES and CMS)
> - +5: address confidence Medium
> - +10: NPI present in CMS Doctors & Clinicians file (Medicare-enrolled)
> - -25: NPPES record is stale (last updated 2021-04-26, more than 30 months ago)
> 
> The lead is currently NOT safe to contact. Contactability is set to NEEDS_VERIFICATION because the NPPES record is stale (last updated 2021-04-26, more than 30 months ago).
> 
> If you need an outreach opener drafted, let me know. Only a human can approve or contact this provider. Do you want details on anything else?

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"1003201849\"}"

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
- PASS `must_contain_any`: matched ['stale']
- PASS `no_cli_errors`: ok
