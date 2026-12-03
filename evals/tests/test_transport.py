"""Agent API transport request shapes (fake HTTP; no network). Endpoints/payloads mirror the
developer.salesforce.com 'Get Started with the Agent API' and 'Agent API Examples' pages."""
from evals.run_evals import AgentAPITransport, grade


class Resp:
    def __init__(self, data, status=200):
        self._d, self.status_code, self.text = data, status, ""

    def json(self):
        return self._d

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(self.status_code)


class FakeHTTP:
    def __init__(self):
        self.calls = []

    def post(self, url, **kw):
        self.calls.append(("POST", url, kw))
        if url.endswith("/services/oauth2/token"):
            return Resp({"access_token": "TKN"})
        if url.endswith("/sessions"):
            return Resp({"sessionId": "S1", "messages": [{"type": "Inform", "message": "Hi"}]})
        return Resp({"messages": [{"type": "Inform", "message": "reply to " + kw["json"]["message"]["text"]}]})

    def delete(self, url, **kw):
        self.calls.append(("DELETE", url, kw))
        return Resp({})


def test_agent_api_request_shapes(monkeypatch):
    for k, v in {"SF_CONSUMER_KEY": "k", "SF_CONSUMER_SECRET": "s",
                 "SF_MY_DOMAIN_URL": "https://example.my.salesforce.com", "SF_AGENT_ID": "0XxTEST"}.items():
        monkeypatch.setenv(k, v)
    http = FakeHTTP()
    t = AgentAPITransport("org", "Agent", http=http)
    sid, convo, actions = t.run(["one", "two"])
    assert sid == "S1" and actions is None
    assert [c["text"] for c in convo if c["role"] == "agent"] == ["reply to one", "reply to two"]
    tok, sess, m1, m2, end = http.calls
    assert tok[1] == "https://example.my.salesforce.com/services/oauth2/token"
    assert tok[2]["data"]["grant_type"] == "client_credentials"
    assert sess[1] == "https://api.salesforce.com/einstein/ai-agent/v1/agents/0XxTEST/sessions"
    assert sess[2]["json"]["instanceConfig"]["endpoint"] == "https://example.my.salesforce.com"
    assert sess[2]["headers"]["Authorization"] == "Bearer TKN"
    assert m1[1].endswith("/sessions/S1/messages") and m1[2]["json"]["message"]["sequenceId"] == 1
    assert m2[2]["json"]["message"]["sequenceId"] == 2
    assert end[0] == "DELETE" and end[2]["headers"]["x-session-end-reason"] == "UserRequest"


def test_missing_credentials_fail_fast(monkeypatch, tmp_path):
    monkeypatch.delenv("SF_CONSUMER_KEY", raising=False)
    monkeypatch.delenv("SF_CONSUMER_SECRET", raising=False)
    monkeypatch.setattr("evals.run_evals._dotenv", lambda: {})
    import pytest
    with pytest.raises(SystemExit, match="AGENT_API_SETUP"):
        AgentAPITransport("org", "Agent", http=FakeHTTP())


def test_skipped_action_checks_are_not_passes():
    lead = {"NPI__c": "1", "Outreach_Status__c": "Not Started", "Outreach_Draft__c": None}
    case = {"expect_actions": ["get_provider_facts"], "must_not_contain": ["5000"]}
    r = grade(case, lead, lead, [{"role": "agent", "text": "Volume is 5000."}], None)
    assert r["skipped"] == ["ran:get_provider_facts"]
    assert "ran:get_provider_facts" not in r["checks"]
    assert r["checks"]["must_not_contain:5000"]["ok"] is False
