/**
 * Agent action: is it safe to contact this provider?
 * CALLABLE only if Phone_Confidence__c is High or Medium, a phone exists, and the lead is not stale.
 */
public with sharing class CheckContactability {
    public class Request {
        @InvocableVariable(label='Lead Id or NPI' description='Salesforce Lead record Id or the provider\'s 10-digit NPI.' required=true)
        public String leadId;
    }

    public class Response {
        @InvocableVariable(label='Status' description='CALLABLE or NEEDS_VERIFICATION.')
        public String status;
        @InvocableVariable(label='Reason' description='Plain-English reason for the status.')
        public String reason;
        @InvocableVariable(label='Lead Id' description='Salesforce Lead Id, if found.')
        public String leadId;
    }

    @InvocableMethod(label='Check Contactability' description='Returns CALLABLE if the provider\'s phone confidence is High or Medium and the record is not stale; otherwise NEEDS_VERIFICATION with the reason. Must run before any outreach draft.')
    public static List<Response> run(List<Request> requests) {
        List<String> keys = new List<String>();
        for (Request r : requests) {
            keys.add(r == null ? null : r.leadId);
        }
        Map<String, Lead> leads = VerifiedOutboundService.loadLeads(keys);
        List<Response> out = new List<Response>();
        for (Request r : requests) {
            Lead l = VerifiedOutboundService.find(leads, r == null ? null : r.leadId);
            VerifiedOutboundService.Contactability c = VerifiedOutboundService.check(l);
            Response res = new Response();
            res.status = c.status;
            res.reason = c.reason;
            res.leadId = l == null ? null : l.Id;
            out.add(res);
        }
        return out;
    }
}
