#!/usr/bin/env bash
# Trustless Protocol archiver: fetch a URL, save body, append URL+SHA256+UTC to SOURCES-plays.md
# Usage: ./archive.sh URL outfile.ext
set -euo pipefail
URL="${1:?url}"; OUT="${2:?outfile}"
DIR="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$DIR/raw"
DEST="$DIR/raw/$OUT"
curl -sL --max-time 90 "$URL" -o "$DEST"
HASH="$(sha256sum "$DEST" | awk '{print $1}')"
TS="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
printf '| %s | `raw/%s` | `%s` | %s |\n' "$URL" "$OUT" "$HASH" "$TS" >> "$DIR/SOURCES-plays.md"
echo "archived $OUT  sha256=$HASH"
