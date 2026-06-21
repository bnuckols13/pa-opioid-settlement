#!/usr/bin/env bash
# osha_pull.sh — OSHA establishment enforcement search for the facility operators.
# Keyless (saves the establishment-search HTML; readable by Cowork). The DOL Open
# Data API (free key) gives cleaner JSON — see CLAUDE-CODE-RUNBOOK.md for that path.
set -uo pipefail
cd "$(dirname "$0")"
mkdir -p pulls
DATE="$(date +%F)"
slug(){ echo "$1" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]\+/-/g; s/^-//; s/-$//'; }
while IFS= read -r name; do
  [ -z "$name" ] && continue
  s="$(slug "$name")"; out="pulls/osha_${s}_${DATE}.html"
  url="https://www.osha.gov/ords/imis/establishment.search?establishment=$(echo "$name" | sed 's/ /+/g')&State=PA&officetype=all&Office=all&p_case=all&p_violations_exist=both"
  code=$(curl -s --max-time 60 -o "$out" -w '%{http_code}' "$url")
  printf '  %-22s http=%s -> %s\n' "$name" "$code" "$out"
done < osha-targets.txt
echo "Done. OSHA HTML in ./pulls/. Then: 'read the osha_*.html and extract inspections/violations into the matrix.'"
