#!/usr/bin/env python3
"""Build SOURCES.md - URL + SHA-256 + timestamp for every archived pull.
Trustless Journalism Protocol: every number in the deliverables traces to a
hashed artifact in raw/."""
import os, hashlib, datetime, glob

ROOT = os.path.join(os.path.dirname(__file__), "..")
RAW = os.path.join(ROOT, "raw")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

# explicit provenance for the primary artifacts
URLS = {
    "experience_config.json": "https://www.arcgis.com/sharing/rest/content/items/c35a8c32c55d45c39fa448a4672e5817/data?f=json",
    "dist_2023.xlsx": "https://www.paopioidtrust.org/getmedia/d6e77bd2-4019-4619-ab01-b7167fcf33dd/Trust-Payment-3-Revised.xlsx",
    "dist_2024.xlsx": "https://www.paopioidtrust.org/getmedia/62a2fe40-fbf2-4d4e-b6ef-2c10a01b5275/Trust-Payment-4-Revised.xlsx",
    "dist_2025.xlsx": "https://www.paopioidtrust.org/getmedia/258ecc86-e412-4d9f-8be3-5570be4d5496/Trust-Payment-5.xlsx",
}
BASE = "https://services9.arcgis.com/wigUtW04kdxVe3C7/arcgis/rest/services"

def url_for(fn):
    if fn in URLS:
        return URLS[fn]
    if fn.startswith("query_"):
        svc = fn[len("query_"):].rsplit("_offset", 1)[0]
        return f"{BASE}/{svc}/FeatureServer/0/query?where=1=1&outFields=*&f=json"
    if fn.startswith("meta_"):
        svc = fn[len("meta_"):].rsplit(".json", 1)[0]
        return f"{BASE}/{svc}/FeatureServer/0?f=json"
    if fn.startswith("dash_"):
        return f"https://ssri.maps.arcgis.com/sharing/rest/content/items/{fn[5:-5]}/data?f=json"
    if fn.startswith("item_"):
        return f"https://ssri.maps.arcgis.com/sharing/rest/content/items/{fn[5:-5]}?f=json"
    if fn.startswith("webmap_"):
        return f"https://ssri.maps.arcgis.com/sharing/rest/content/items/{fn[7:-5]}/data?f=json"
    return "(local artifact)"

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()

lines = [
    "# SOURCES — PA Opioid Settlement Checkbook",
    "",
    "Trustless Journalism Protocol. Every artifact below is archived under `raw/`,",
    f"hashed with SHA-256, and timestamped. Manifest generated {NOW}.",
    "",
    "| File | SHA-256 | Source URL |",
    "|------|---------|------------|",
]
for path in sorted(glob.glob(os.path.join(RAW, "*"))):
    if os.path.isdir(path):
        continue
    fn = os.path.basename(path)
    lines.append(f"| `raw/{fn}` | `{sha256(path)}` | {url_for(fn)} |")

# collapse the ProPublica per-entity cache into one manifest entry (combined hash)
pp = os.path.join(RAW, "propublica")
if os.path.isdir(pp):
    files = sorted(glob.glob(os.path.join(pp, "*.json")))
    combined = hashlib.sha256()
    for p in files:
        combined.update(sha256(p).encode())
    lines.append(f"| `raw/propublica/` ({len(files)} cached API responses) | "
                 f"`{combined.hexdigest()}` (combined) | "
                 f"https://projects.propublica.org/nonprofits/api/v2/ |")

out = os.path.join(ROOT, "SOURCES.md")
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print(f"wrote {out} with {len(glob.glob(os.path.join(RAW, '*')))} hashed artifacts")
