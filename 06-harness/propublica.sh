#!/usr/bin/env bash
# Play 1/2 — nonprofit scrutiny. Resolve org -> EIN, pull latest 990 metrics.
# Usage: ./propublica.sh "ORG NAME"   (prints search hits)
#        ./propublica.sh --ein 123456789   (prints org filing JSON)
set -euo pipefail
if [ "${1:-}" = "--ein" ]; then
  EIN="${2:?ein required}"
  curl -s --max-time 60 "https://projects.propublica.org/nonprofits/api/v2/organizations/${EIN}.json"
else
  Q="${1:?org name required}"
  curl -s --max-time 60 "https://projects.propublica.org/nonprofits/api/v2/search.json?q=$(printf '%s' "$Q" | sed 's/ /%20/g')"
fi
