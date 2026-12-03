#!/usr/bin/env bash
# Repeatable bulk upsert of pipeline output into Salesforce Leads, keyed on NPI__c.
# Usage: scripts/load.sh [target-org-alias] [csv]
set -euo pipefail
ORG="${1:-scout-org}"
CSV="${2:-data/out/leads.csv}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

[[ -f "$CSV" ]] || { echo "Missing $CSV — run: python -m pipeline.run --state NJ --limit 500 --out data/out/"; exit 1; }
ROWS=$(( $(wc -l < "$CSV") - 1 ))
echo "Upserting $ROWS rows from $CSV into Lead on NPI__c (org: $ORG)"

sf data upsert bulk -o "$ORG" -s Lead -i NPI__c -f "$CSV" --line-ending LF -w 10

echo "Records with NPI__c in org:"
sf data query -o "$ORG" -q "SELECT COUNT() FROM Lead WHERE NPI__c != null"
