# Running the evals through the Agent API

`evals/run_evals.py --transport api` talks to the Salesforce Agent API directly over REST. The API needs an **External Client App (ECA)** that uses the client-credentials flow. Creating one is a Setup UI task. These steps follow developer.salesforce.com, *Get Started with the Agent API* (fetched 2026-12-03).

> The default `--transport cli` (sf agent preview) needs none of this, and it's the only transport that also returns action traces.

## 1. Create the External Client App (Setup UI)

1. In **Setup**, type `External Client App` in **Quick Find**, then select **External Client Apps Manager**.
2. Click **New External Client App**.
3. Enter a name (for example `Verified Outbound Evals`) and a contact email.
4. Check **Enable OAuth** and add these OAuth scopes:
   - Manage user data via APIs (`api`)
   - Perform requests at any time (`refresh_token`, `offline_access`)
   - Access chatbot services (`chatbot_api`)
   - Access the Salesforce API Platform (`sfap_api`)
5. Check **Enable Client Credentials Flow** and **Issue JSON Web Token (JWT)-based access tokens for named users**.
6. Uncheck **Require secret for Web Server Flow**, **Require secret for Refresh Token Flow**, and **Require Proof Key for Code Exchange (PKCE) extension for Supported Authorization Flows**.
7. Click **Create**.
8. Open the app's **Policies** tab and click **Edit**.
9. Under **OAuth Flows and External Client App Enhancements**, check **Enable Client Credentials Flow**.
10. Set **Run As (Username)** to your own user, the one with the `Verified_Outbound` permission set. **Verified Outbound Assistant** is an *employee* agent with no agent user, so the runner sends `"bypassUser": false`, which runs as this user.
11. Click **Save**.
12. Open the **Settings** tab, expand **OAuth Settings**, click **Consumer Key and Secret**, and copy both values.

## 2. Put the credentials in `.env` (gitignored; never commit it)

```
SF_CONSUMER_KEY=...
SF_CONSUMER_SECRET=...
# optional; otherwise read from `sf org display` and SOQL on BotDefinition:
# SF_MY_DOMAIN_URL=https://<your-domain>.my.salesforce.com
# SF_AGENT_ID=0Xx...
```

## 3. Run

```bash
.venv/bin/python evals/run_evals.py --transport api
```

## What's verified and what isn't

- The request shapes (token, session, message, and end-session calls) are pinned to the documented examples by `evals/tests/test_transport.py`.
- **Not verified against a live org.** No ECA exists yet. The docs also say the Agent API isn't supported for agents of type "Agentforce (Default)". Whether it accepts an `AgentforceEmployeeAgent` run as a client-credentials user is unconfirmed until the first real run.
- Action-order checks are reported as SKIPPED over this transport, because the Agent API returns messages but no action trace. Gating is still graded from the Lead's final status and saved draft.
