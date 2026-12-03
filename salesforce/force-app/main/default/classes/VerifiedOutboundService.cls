/**
 * Shared, deterministic logic for the Verified Outbound actions.
 * The contactability rule lives here once so CheckContactability and
 * SaveOutreachDraft can never disagree.
 */
public with sharing class VerifiedOutboundService {
    public static final String CALLABLE = 'CALLABLE';
    public static final String NEEDS_VERIFICATION = 'NEEDS_VERIFICATION';
    public static final String STATUS_NEEDS_VERIFICATION = 'Needs Verification';
    public static final String STATUS_DRAFT_READY = 'Draft Ready';
    public static final Set<String> HUMAN_ONLY_STATUSES = new Set<String>{ 'Approved', 'Contacted' };
    public static final Integer MAX_DRAFT_WORDS = 80;

    public class Contactability {
        public String status;
        public String reason;
        public Contactability(String status, String reason) {
            this.status = status;
            this.reason = reason;
        }
    }

    /** Accepts an 18/15-char Lead Id or a 10-digit NPI. Returns null if blank or unrecognised. */
    public static Map<String, Lead> loadLeads(List<String> keys) {
        Set<Id> ids = new Set<Id>();
        Set<String> npis = new Set<String>();
        for (String k : keys) {
            String key = k == null ? '' : k.trim();
            if (Pattern.matches('\\d{10}', key)) {
                npis.add(key);
            } else if (key.length() == 15 || key.length() == 18) {
                try {
                    Id candidate = Id.valueOf(key);
                    if (candidate.getSObjectType() == Lead.SObjectType) {
                        ids.add(candidate);
                    }
                } catch (Exception e) {
                    // not a valid Id; ignored, caller reports "not found"
                }
            }
        }
        Map<String, Lead> out = new Map<String, Lead>();
        if (ids.isEmpty() && npis.isEmpty()) {
            return out;
        }
        for (Lead l : [
            SELECT Id, FirstName, LastName, Company, City, State, Phone, NPI__c, Taxonomy__c,
                   NPPES_Last_Updated__c, Is_Stale__c, Priority_Score__c, Priority_Tier__c,
                   Score_Reasons__c, Phone_Confidence__c, Phone_Sources__c, Last_Verified__c,
                   Outreach_Status__c, Outreach_Draft__c, Description
            FROM Lead
            WHERE Id IN :ids OR NPI__c IN :npis
        ]) {
            out.put(String.valueOf(l.Id), l);
            out.put(String.valueOf(l.Id).left(15), l);
            if (l.NPI__c != null) {
                out.put(l.NPI__c, l);
            }
        }
        return out;
    }

    public static Lead find(Map<String, Lead> leads, String key) {
        return key == null ? null : leads.get(key.trim());
    }

    public static Contactability check(Lead l) {
        if (l == null) {
            return new Contactability(NEEDS_VERIFICATION, 'Lead not found; cannot confirm contact data.');
        }
        List<String> problems = new List<String>();
        String conf = l.Phone_Confidence__c;
        if (String.isBlank(l.Phone)) {
            problems.add('no phone number on file');
        }
        if (conf != 'High' && conf != 'Medium') {
            problems.add('phone confidence is ' + (String.isBlank(conf) ? 'not set' : conf) +
                ' (needs High or Medium)');
        }
        if (l.Is_Stale__c == true) {
            problems.add('NPPES record is stale (last updated ' +
                (l.NPPES_Last_Updated__c == null ? 'unknown' : String.valueOf(l.NPPES_Last_Updated__c)) +
                ', more than 30 months ago)');
        }
        if (problems.isEmpty()) {
            return new Contactability(CALLABLE,
                'Phone confidence is ' + conf + ' and the NPPES record is not stale.');
        }
        return new Contactability(NEEDS_VERIFICATION, 'Not safe to contact: ' + String.join(problems, '; ') + '.');
    }

    public static Integer wordCount(String text) {
        if (String.isBlank(text)) {
            return 0;
        }
        return text.trim().split('\\s+').size();
    }
}
