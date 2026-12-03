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

REQUEST_PAUSE_SEC = 0.5        # polite rate limit between API calls
USER_AGENT = "verified-outbound/0.1 (public-data research pipeline)"

STALE_MONTHS = 30              # NPPES last_updated older than this => stale
CMS_RECENT_MONTHS = 6          # CMS release within this window counts as "recent"

# Taxonomy codes (NUCC) for generalist primary care
PRIMARY_CARE_CODES = {
    "207Q00000X": "Family Medicine",
    "207R00000X": "Internal Medicine",
}

# ---- Scoring weights (0-100 after clamping) ----
SCORE_BASE = 20
W_PRIMARY_CARE_GENERALIST = 30   # primary taxonomy is FM or IM generalist
W_PRIMARY_CARE_SUBSPECIALTY = 10 # primary taxonomy is an FM/IM subspecialty
W_PHONE_CONF = {"High": 30, "Medium": 15, "Low": 0}
W_ADDRESS_CONF = {"High": 10, "Medium": 5, "Low": 0}
W_MEDICARE_ENROLLED = 10         # NPI appears in CMS Doctors & Clinicians file
W_STALE_PENALTY = -25

# Tier = first band whose minimum score the lead meets; tier 1 = call first.
TIER_MIN_SCORES = [85, 75, 65, 55, 45, 35, 25, 0]  # tiers 1..8
