#!/usr/bin/env bash
# Play 4 — bad-actor litigation screen. CourtListener full-text search.
# Usage: ./courtlistener.sh "ENTITY NAME"
# Token optional (raises rate limit): export COURTLISTENER_TOKEN=...
set -euo pipefail
Q="${1:?query required}"
AUTH=()
if [ -n "${COURTLISTENER_TOKEN:-}" ]; then AUTH=(-H "Authorization: Token ${COURTLISTENER_TOKEN}"); fi
curl -s --max-time 60 "${AUTH[@]}" \
  "https://www.courtlistener.com/api/rest/v4/search/?q=$(printf '%s' "\"$Q\"" | sed 's/ /%20/g;s/"/%22/g')&order_by=score%20desc"
