# Notes (what was tried, what failed, fallbacks)

- 2026-12-03: system `python3` is 3.9.6; installed `python@3.12` via Homebrew for the venv.
- 2026-12-03: `sf project generate` is deprecated in CLI 2.160.6; used `sf template generate project`.

## Step 1 — data sources
- NPPES API `state=NJ` matches a record if *any* address/practice location is in NJ (probe: NPI 1619438355 has primary location in FL, secondary in NJ). Pipeline keeps only records whose primary LOCATION address state is NJ.
- NPPES `taxonomy_description` matches any taxonomy on the record (not only the primary), and NPPES caps a query at skip<=1000 (1,200 rows). We pull up to 1,200 per taxonomy, filter, then pick deterministically. Sampling bias: NPPES returns results in its own order, so the subset is not a random sample of NJ.
- CMS dataset discovered via catalog search `GET /provider-data/api/1/search?fulltext=national downloadable file` → 1 hit: **"National Downloadable File"** (theme: Doctors and clinicians), dataset id **`mj5m-pzi6`**, modified 2026-10-30, released 2026-11-12, distribution id `46c0315d-129f-5d11-98a6-fffcfd8a2678`.
- `GET /provider-data/api/1/datastore/query/mj5m-pzi6/0` returned **HTTP 403 (Akamai "Access Denied")** from this machine for every User-Agent tried, GET and POST. `POST /provider-data/api/1/datastore/query/{distribution_id}` and `/datastore/sql` both return 200. Pipeline uses POST query by distribution id with `npi IN [...]` conditions (lowercase db column names; display names like "Telephone Number" give "Column not found").
- CMS rows are per clinician × enrollment × group × address, so one NPI can have several rows/phones; phone can be blank.
- data.cms.gov CDN returns 403 for custom User-Agents (e.g. `verified-outbound/0.1`) on *every* endpoint, but 200 for `curl/*` and `python-requests/*` defaults. The earlier `/query/mj5m-pzi6/0` 403s were likely the same issue, not the endpoint. CMS client uses the requests default UA; no browser spoofing.
- Org has State and Country/Territory picklists enabled: Lead upsert with `State` fails with FIELD_INTEGRITY_EXCEPTION ("country/territory must be specified"). leads.csv uses `StateCode` + `CountryCode=US`. Python csv writes CRLF by default; `sf data upsert bulk --line-ending LF` rejects it, so writer uses `lineterminator="
"`.

## Step 4 — Agent Script
- developer.salesforce.com Agent Script doc pages returned HTTP 403 to automated fetch. Syntax came from (a) the CLI's bundled sample `@salesforce/templates/.../Local_Info_Agent.agent`, (b) `sf agent generate authoring-bundle --no-spec` boilerplate, and (c) Salesforce's public `forcedotcom/sf-skills` repo patterns (lifecycle-events, open-gate-routing, action-callbacks, actions-reference, employee agent example). Every construct was then checked by `sf agent validate authoring-bundle` (0 errors).
- `--no-spec` boilerplate is a *service* agent (MessagingSession linked variables, `default_agent_user`). Employee agent needs `agent_type: "AgentforceEmployeeAgent"` and no `default_agent_user`; nothing in `sf agent generate authoring-bundle --help` says so.
- `sf agent publish authoring-bundle` retrieves metadata back into the project and rewrote unrelated Apex files (stripped trailing newlines).
- `sf agent activate` must run from inside the DX project dir (`salesforce/`), otherwise InvalidProjectWorkspaceError, even though it only needs the org.
