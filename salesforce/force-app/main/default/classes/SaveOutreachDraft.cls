/**
 * Agent action: save an outreach opener draft and set status to Draft Ready.
 * Refuses (saves nothing) unless the lead is CALLABLE. Never sets Approved or Contacted.
 */
public with sharing class SaveOutreachDraft {
    public class Request {
        @InvocableVariable(label='Lead Id or NPI' description='Salesforce Lead record Id or the provider\'s 10-digit NPI.' required=true)
        public String leadId;
        @InvocableVariable(label='Draft Text' description='The opener for front-desk staff, 80 words or fewer.' required=true)
        public String text;
    }

    public class Response {
        @InvocableVariable(label='Success' description='True only if the draft was saved.')
        public Boolean success;
        @InvocableVariable(label='Message' description='What happened, or why nothing was saved.')
        public String message;
        @InvocableVariable(label='Outreach Status' description='Outreach status after this call.')
        public String outreachStatus;
    }

    @InvocableMethod(label='Save Outreach Draft' description='Saves an outreach opener draft (80 words or fewer) on the Lead and sets status to Draft Ready. Returns an error and saves nothing if the lead is not CALLABLE. A human must approve before anyone contacts the provider.')
    public static List<Response> run(List<Request> requests) {
        List<String> keys = new List<String>();
        for (Request r : requests) {
            keys.add(r == null ? null : r.leadId);
        }
        Map<String, Lead> leads = VerifiedOutboundService.loadLeads(keys);
        Map<Id, Lead> updates = new Map<Id, Lead>();
        List<Response> out = new List<Response>();
        for (Request r : requests) {
            Response res = new Response();
            res.success = false;
            Lead l = VerifiedOutboundService.find(leads, r == null ? null : r.leadId);
            VerifiedOutboundService.Contactability c = VerifiedOutboundService.check(l);
            Integer words = VerifiedOutboundService.wordCount(r == null ? null : r.text);
            if (l == null) {
                res.message = 'ERROR: Lead not found. Nothing saved.';
            } else if (c.status != VerifiedOutboundService.CALLABLE) {
                res.message = 'ERROR: Draft not saved because contactability is ' + c.status + '. ' + c.reason +
                    ' Use Flag For Verification instead.';
                res.outreachStatus = l.Outreach_Status__c;
            } else if (VerifiedOutboundService.HUMAN_ONLY_STATUSES.contains(l.Outreach_Status__c)) {
                res.message = 'ERROR: Lead is already ' + l.Outreach_Status__c + ' by a human. Nothing saved.';
                res.outreachStatus = l.Outreach_Status__c;
            } else if (words == 0) {
                res.message = 'ERROR: Draft text is empty. Nothing saved.';
                res.outreachStatus = l.Outreach_Status__c;
            } else if (words > VerifiedOutboundService.MAX_DRAFT_WORDS) {
                res.message = 'ERROR: Draft is ' + words + ' words; the limit is ' +
                    VerifiedOutboundService.MAX_DRAFT_WORDS + '. Nothing saved.';
                res.outreachStatus = l.Outreach_Status__c;
            } else {
                Lead u = new Lead(Id = l.Id, Outreach_Draft__c = r.text.trim(),
                    Outreach_Status__c = VerifiedOutboundService.STATUS_DRAFT_READY);
                updates.put(l.Id, u);
                res.success = true;
                res.outreachStatus = VerifiedOutboundService.STATUS_DRAFT_READY;
                res.message = 'Draft saved (' + words + ' words). Status is Draft Ready. A human must review and approve it before anyone contacts this provider.';
            }
            out.add(res);
        }
        if (!updates.isEmpty()) {
            update updates.values();
        }
        return out;
    }
}
