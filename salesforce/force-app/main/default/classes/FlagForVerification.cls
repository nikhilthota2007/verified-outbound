/**
 * Agent action: mark a lead as Needs Verification and record why (appended to Description).
 */
public with sharing class FlagForVerification {
    public class Request {
        @InvocableVariable(label='Lead Id or NPI' description='Salesforce Lead record Id or the provider\'s 10-digit NPI.' required=true)
        public String leadId;
        @InvocableVariable(label='Reason' description='Why the contact data needs verification.' required=true)
        public String reason;
    }

    public class Response {
        @InvocableVariable(label='Success' description='True if the lead was flagged.')
        public Boolean success;
        @InvocableVariable(label='Message' description='What happened.')
        public String message;
    }

    @InvocableMethod(label='Flag For Verification' description='Sets the Lead\'s outreach status to Needs Verification and records the reason. Use when Check Contactability returns NEEDS_VERIFICATION.')
    public static List<Response> run(List<Request> requests) {
        List<String> keys = new List<String>();
        for (Request r : requests) {
            keys.add(r == null ? null : r.leadId);
        }
        Map<String, Lead> leads = VerifiedOutboundService.loadLeads(keys);
        Map<Id, Lead> updates = new Map<Id, Lead>();
        List<Response> out = new List<Response>();
        String stamp = System.now().formatGmt('yyyy-MM-dd HH:mm') + ' UTC';
        for (Request r : requests) {
            Response res = new Response();
            Lead l = VerifiedOutboundService.find(leads, r == null ? null : r.leadId);
            if (l == null) {
                res.success = false;
                res.message = 'ERROR: Lead not found. Nothing changed.';
            } else {
                String reason = (r.reason == null || String.isBlank(r.reason)) ? 'no reason given' : r.reason.trim();
                String note = '[Needs verification ' + stamp + '] ' + reason;
                String existing = updates.containsKey(l.Id) ? updates.get(l.Id).Description : l.Description;
                String newDescription = String.isBlank(existing) ? note : existing + '\n' + note;
                updates.put(l.Id, new Lead(Id = l.Id, Description = newDescription.right(32000),
                    Outreach_Status__c = VerifiedOutboundService.STATUS_NEEDS_VERIFICATION));
                res.success = true;
                res.message = 'Lead flagged: status is Needs Verification. Reason recorded: ' + reason;
            }
            out.add(res);
        }
        if (!updates.isEmpty()) {
            update updates.values();
        }
        return out;
    }
}
