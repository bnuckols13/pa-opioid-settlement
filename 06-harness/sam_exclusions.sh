#!/usr/bin/env bash
# Play 4 — debarment/exclusion screen. SAM.gov Exclusions API.
# REQUIRES an api.data.gov / SAM.gov API key: export SAM_API_KEY=...
# Get one free at https://sam.gov/content/api  (no key -> this script documents the gap)
# Usage: ./sam_exclusions.sh "ENTITY NAME"
set -euo pipefail
Q="${1:?entity name required}"
if [ -z "${SAM_API_KEY:-}" ]; then
  echo "[UNVERIFIED] SAM_API_KEY not set — exclusion screen not run for: $Q" >&2
  echo '{"_note":"NO_API_KEY","entity":"'"$Q"'"}'
  exit 0
fi
curl -s --max-time 60 \
  "https://api.sam.gov/data-services/v1/exclusions?api_key=${SAM_API_KEY}&exclusionName=$(printf '%s' "$Q" | sed 's/ /%20/g')"
