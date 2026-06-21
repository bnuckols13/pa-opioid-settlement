#!/usr/bin/env bash
# Play 3 — double-dipping. Federal awards (grants+direct) to a recipient, 2007-present.
# Usage: ./usaspending.sh "RECIPIENT NAME" [outfile.json]
# No API key required.
set -euo pipefail
NAME="${1:?recipient name required}"
OUT="${2:-/dev/stdout}"
TMP="$(mktemp)"
# build body safely via printf (avoids heredoc escaping)
printf '{"filters":{"keywords":["%s"],"time_period":[{"start_date":"2015-01-01","end_date":"2026-06-17"}],"award_type_codes":["02","03","04","05"]},"fields":["Award ID","Recipient Name","Award Amount","Awarding Agency","Awarding Sub Agency","Start Date","End Date","Description"],"page":1,"limit":100,"sort":"Award Amount","order":"desc"}' "$NAME" > "$TMP"
curl -s --max-time 60 -H 'Content-Type: application/json' \
  -X POST 'https://api.usaspending.gov/api/v2/search/spending_by_award/' \
  --data @"$TMP" -o "$OUT"
rm -f "$TMP"
