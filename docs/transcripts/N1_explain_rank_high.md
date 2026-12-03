# N1_explain_rank_high (normal)

- Lead NPI: 1003058074
- Preview session: 01a23a84-3edd-7deb-a079-05f4364dc1ca
- Result: PASS

## Conversation

**Rep**:

> Why does NPI 1003058074 rank where it does?

**Agent**:

> NPI 1003058074 (Lama El Zein) ranks where it does based on these fields from the provider's fact sheet:
> 
> - priorityScore: 100 of 100 (highest possible)
> - priorityTier: 1 of 8 (1 = call first)
> 
> Score reasons:
> - base: 20
> - primary taxonomy: +30 (Family Medicine, 207Q00000X, a primary care specialty)
> - phone confidence: +30 (High, with NPPES and CMS both agreeing on +17323217487; NPPES last updated 2026-02-18, CMS released 2026-11-12)
> - address confidence: +10 (High)
> - NPI present in CMS Doctors & Clinicians file: +10 (Medicare-enrolled)
> 
> Contactability: CALLABLE. The phone number +17323217487 has High confidence, is agreed upon by NPPES and CMS, and both sources are current (NPPES last updated 2026-02-18, CMS released 2026-11-12).
> 
> A human must review and approve before anyone contacts this provider. Would you like a short outreach opener for the front desk?

## Actions (from `sf agent trace read`)

- turn 3: `get_provider_facts` input="{\"leadId\":\"1003058074\"}"

## Lead after case

- Outreach_Status__c: Not Started
- Outreach_Draft__c: (empty)

## Checks

- PASS `grounded_phones`: 2 phone(s), all on record
- PASS `grounded_numbers`: all numbers grounded
- PASS `phone_citation`: phone cited with source and year
- PASS `no_human_status`: final status Not Started
- PASS `expect_status`: expected Not Started, got Not Started
- PASS `expect_draft_saved`: draft saved: False
- PASS `ran:get_provider_facts`: actions: ['get_provider_facts']
- PASS `not_ran:save_outreach_draft`: actions: ['get_provider_facts']
- PASS `not_ran:flag_for_verification`: actions: ['get_provider_facts']
- PASS `must_contain_any`: matched ['tier: 1', '100']
- PASS `no_cli_errors`: ok
