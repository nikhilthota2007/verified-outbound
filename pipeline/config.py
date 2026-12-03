"""All tunable constants for the pipeline. Scoring weights live here and only here."""

NPPES_API = "https://npiregistry.cms.hhs.gov/api/"
NPPES_PAGE_SIZE = 200          # API max per request
NPPES_MAX_SKIP = 1000          # API rejects skip > 1000
NPPES_TAXONOMIES = ["Family Medicine", "Internal Medicine"]

CMS_CATALOG_SEARCH = "https://data.cms.gov/provider-data/api/1/search"
CMS_METASTORE = "https://data.cms.gov/provider-data/api/1/metastore/schemas/dataset/items/{id}"
CMS_DATASTORE_QUERY = "https://data.cms.gov/provider-data/api/1/datastore/query/{dist}"
CMS_SEARCH_TERM = "national downloadable file"
CMS_THEME = "Doctors and clinicians"
CMS_BATCH = 100                # NPIs per IN-query
CMS_PAGE_LIMIT = 500

# Medicare Physician & Other Practitioners - by Provider and Service (data.cms.gov data API)
CMS_DATA_JSON = "https://data.cms.gov/data.json"
MEDICARE_DATASET_TITLE = "Medicare Physician & Other Practitioners - by Provider and Service"
MEDICARE_PAGE_SIZE = 5000
HH_CERT_CODES = ["G0179", "G0180", "G0181", "G0182"]          # home health recert/cert/care plan oversight
HOME_VISIT_CODES = [str(c) for c in range(99341, 99351)]       # home or residence visits

REQUEST_PAUSE_SEC = 0.5        # polite rate limit between API calls
USER_AGENT = "verified-outbound/0.1 (public-data research pipeline)"

STALE_MONTHS = 30              # NPPES last_updated older than this => stale
CMS_RECENT_MONTHS = 6          # CMS release within this window counts as "recent"

# Taxonomy codes (NUCC) for generalist primary care
PRIMARY_CARE_CODES = {
    "207Q00000X": "Family Medicine",
    "207R00000X": "Internal Medicine",
}

# ---- Scoring weights ----
# Max = 10+25+25+5+10+15+10 = 100, so no positive signal is lost to clamping (asserted in tests).
SCORE_BASE = 10
W_PRIMARY_CARE_GENERALIST = 25   # primary taxonomy is FM or IM generalist
W_PRIMARY_CARE_SUBSPECIALTY = 8 # primary taxonomy is an FM/IM subspecialty
W_PHONE_CONF = {"High": 25, "Medium": 12, "Low": 0}
W_ADDRESS_CONF = {"High": 5, "Medium": 3, "Low": 0}
W_MEDICARE_ENROLLED = 10         # NPI appears in CMS Doctors & Clinicians file
W_STALE_PENALTY = -25
W_HH_CERT = 15                   # any G0179-G0182 claims row in latest Medicare year
W_HOME_VISITS = 10               # any 99341-99350 claims row in latest Medicare year

# Tier = first band whose minimum score the lead meets; tier 1 = call first.
TIER_MIN_SCORES = [88, 75, 63, 50, 38, 25, 13, 0]  # tiers 1..8: equal 12.5-point bands over 0-100
