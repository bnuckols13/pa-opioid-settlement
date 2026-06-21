#!/usr/bin/env bash
# Plays 1/3/4 batch: ProPublica(990) + USASpending(federal double-dip) + CourtListener(litigation)
# per recipient. Archives raw + SHA-256 to SOURCES-plays.md. Emits TSV summary to stdout + file.
set -uo pipefail
DIR="$HOME/opioid-checkbook/plays"
API="$DIR/raw/api"; mkdir -p "$API"
SUM="$DIR/entity_api_results.tsv"
SRC="$DIR/SOURCES-plays.md"
TS(){ date -u +%Y-%m-%dT%H:%M:%SZ; }
slug(){ printf '%s' "$1" | tr '[:upper:] ' '[:lower:]_' | tr -cd 'a-z0-9_'; }
arch(){ # url file -> hash to SOURCES
  local u="$1" f="$2"; local h; h=$(sha256sum "$f" | awk '{print $1}')
  printf '| %s | `%s` | `%s` | %s |\n' "$u" "${f#$HOME/opioid-checkbook/}" "$h" "$(TS)" >> "$SRC"
}
enc(){ printf '%s' "$1" | sed 's/ /%20/g;s/&/%26/g;s/,/%2C/g'; }

printf 'entity\tpropublica_ein\tpropublica_hits\tfederal_awards_n\tfederal_awards_total\ttop_federal_award\tcourtlistener_hits\n' > "$SUM"

while IFS= read -r ORG; do
  [ -z "$ORG" ] && continue
  s=$(slug "$ORG")
  echo ">> $ORG"
  # --- ProPublica ---
  pp="$API/pp_${s}.json"
  curl -s --max-time 45 "https://projects.propublica.org/nonprofits/api/v2/search.json?q=$(enc "$ORG")" -o "$pp"
  arch "https://projects.propublica.org/nonprofits/api/v2/search.json?q=$ORG" "$pp"
  ppn=$(grep -o '"ein":[0-9]*' "$pp" | head -1 | grep -o '[0-9]*')
  pptot=$(grep -o '"total_results":[0-9]*' "$pp" | grep -o '[0-9]*')
  # --- USASpending ---
  us="$API/us_${s}.json"
  printf '{"filters":{"keywords":["%s"],"time_period":[{"start_date":"2015-01-01","end_date":"2026-06-17"}],"award_type_codes":["02","03","04","05"]},"fields":["Award ID","Recipient Name","Award Amount","Awarding Agency","Start Date","End Date"],"page":1,"limit":100,"sort":"Award Amount","order":"desc"}' "$ORG" > /tmp/usbody.json
  curl -s --max-time 45 -H 'Content-Type: application/json' -X POST 'https://api.usaspending.gov/api/v2/search/spending_by_award/' --data @/tmp/usbody.json -o "$us"
  arch "https://api.usaspending.gov/api/v2/search/spending_by_award/ [keyword=$ORG]" "$us"
  usn=$(grep -o '"Award Amount":[0-9.]*' "$us" | wc -l | tr -d ' ')
  ustop=$(grep -o '"Award Amount":[0-9.]*' "$us" | head -1 | grep -o '[0-9.]*')
  ustotal=$(grep -o '"Award Amount":[0-9.]*' "$us" | grep -o '[0-9.]*' | awk '{s+=$1} END{printf "%.0f", s}')
  # --- CourtListener ---
  cl="$API/cl_${s}.json"
  curl -s --max-time 45 "https://www.courtlistener.com/api/rest/v4/search/?q=%22$(enc "$ORG")%22" -o "$cl"
  arch "https://www.courtlistener.com/api/rest/v4/search/?q=$ORG" "$cl"
  cln=$(grep -o '"count":[0-9]*' "$cl" | head -1 | grep -o '[0-9]*')
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$ORG" "${ppn:-none}" "${pptot:-0}" "${usn:-0}" "${ustotal:-0}" "${ustop:-0}" "${cln:-0}" >> "$SUM"
done < "$DIR/api_targets.txt"
echo "=== SUMMARY ==="; column -t -s$'\t' "$SUM"
