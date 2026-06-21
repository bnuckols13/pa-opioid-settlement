#!/usr/bin/env bash
# pull_batch.sh — Falsifiable-Pull batch for the PA opioid-settlement case.
# Fills the GAP: the existing 06-harness/usaspending.sh pulled ASSISTANCE only
# (award types 02-05). This also pulls CONTRACTS (A,B,C,D), the pre-committed
# test for "service contractors with undisclosed federal procurement."
#
# No API key. Lands dated JSON in ./pulls/ — a folder Claude (Cowork) can read.
# Run from this folder:  bash pull_batch.sh
set -uo pipefail
cd "$(dirname "$0")"
mkdir -p pulls
DATE="$(date +%F)"
API='https://api.usaspending.gov/api/v2/search/spending_by_award/'
slug(){ echo "$1" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]\+/-/g; s/^-//; s/-$//'; }

pull(){ # $1=name $2=label $3=types(json array body)
  local name="$1" label="$2" types="$3" s; s="$(slug "$name")"
  local out="pulls/usaspending_${label}_${s}_${DATE}.json"
  printf '{"filters":{"keywords":["%s"],"time_period":[{"start_date":"2007-10-01","end_date":"%s"}],"award_type_codes":%s},"fields":["Award ID","Recipient Name","Award Amount","Awarding Agency","Awarding Sub Agency","Start Date","End Date","Description"],"page":1,"limit":100,"sort":"Award Amount","order":"desc"}' \
    "$name" "$DATE" "$types" > /tmp/body.json
  local code; code=$(curl -s --max-time 60 -o "$out" -w '%{http_code}' \
    -H 'Content-Type: application/json' -X POST "$API" --data @/tmp/body.json)
  local n; n=$(grep -o '"Award ID"' "$out" 2>/dev/null | wc -l | tr -d ' ')
  printf '  %-34s %-10s http=%s  rows~%s -> %s\n' "$name" "$label" "$code" "$n" "$out"
}

echo "== CONTRACTS (A,B,C,D) — the gap test ==" 
while IFS= read -r e; do [ -z "$e" ] && continue; pull "$e" contracts '["A","B","C","D"]'; done < entities.txt
echo "== ASSISTANCE (02-05) — refresh/parity with existing data =="
while IFS= read -r e; do [ -z "$e" ] && continue; pull "$e" assistance '["02","03","04","05"]'; done < entities.txt

echo ""
echo "Done. Raw JSON in ./pulls/  ($(ls pulls | wc -l | tr -d ' ') files)."
echo "Next: tell Cowork 'read 08-source-toolkit/pulls and update the join matrix + PULL-SPECS verdicts.'"
