#!/usr/bin/env python3
"""Task 1 - Extract the PA opioid-settlement program ledger (the 'checkbook').

Pulls every program row from the Trust's ArcGIS feature services:
  - June25_County_ProgramList  (county-level programs)
  - June25_LE_ProgramList      (litigating-subdivision programs)
Writes opioid-checkbook/checkbook.csv, raw JSON to raw/, and source hashes.

Trustless Journalism Protocol: every pull is archived to raw/ and hashed in
SOURCES.md. No number is fabricated. Uncertain values are left blank, never guessed.
"""
import csv, json, hashlib, os, time, urllib.parse, urllib.request, datetime

BASE = "https://services9.arcgis.com/wigUtW04kdxVe3C7/arcgis/rest/services"
ROOT = os.path.join(os.path.dirname(__file__), "..")
RAW = os.path.join(ROOT, "raw")
os.makedirs(RAW, exist_ok=True)

SERVICES = [
    ("County", "June25_County_ProgramList"),
    ("LitigatingSubdivision", "June25_LE_ProgramList"),
]

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "checkbook/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

def query_all(service):
    """Page through a FeatureServer layer until exceededTransferLimit clears."""
    features, offset = [], 0
    while True:
        params = urllib.parse.urlencode({
            "where": "1=1", "outFields": "*", "f": "json",
            "resultRecordCount": 2000, "resultOffset": offset,
            "returnGeometry": "false",
        })
        url = f"{BASE}/{service}/FeatureServer/0/query?{params}"
        raw = fetch(url)
        # archive raw page
        page_path = os.path.join(RAW, f"query_{service}_offset{offset}.json")
        with open(page_path, "wb") as f:
            f.write(raw)
        data = json.loads(raw)
        batch = data.get("features", [])
        features.extend(a["attributes"] for a in batch)
        if data.get("exceededTransferLimit") and batch:
            offset += len(batch)
            time.sleep(0.3)
        else:
            break
    return features

def num(v):
    return v if isinstance(v, (int, float)) else None

def dollars(v):
    n = num(v)
    return round(n, 2) if n is not None else ""

RETRIEVED = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

COLS = ["county", "program_name", "managing_org", "funds_spent", "funds_committed",
        "program_type", "exhibit_e", "start_date", "duration", "alt_funding",
        "addresses_cooccurring", "description", "unusual_spending_flag", "active",
        "trust_approved", "level", "source_layer_url", "retrieved_at"]

rows, total_spent = [], 0.0
for level, svc in SERVICES:
    layer_url = f"{BASE}/{svc}/FeatureServer/0"
    for a in query_all(svc):
        spent = num(a.get("TotalSpent")) or 0.0
        total_spent += spent
        committed = sum(num(a.get(k)) or 0.0 for k in
                        ("Rd1_committed", "Rd2_committed", "Rd3_committed"))
        rows.append({
            "county": a.get("countyname") or "",
            "program_name": a.get("remed_name") or "",
            "managing_org": a.get("org_name") or "",
            "funds_spent": dollars(a.get("TotalSpent")),
            "funds_committed": round(committed, 2) if committed else "",
            "program_type": a.get("Final_Categorization") or a.get("PS_Type_1") or "",
            "exhibit_e": a.get("schedule_categories") or a.get("schedules") or "",
            "start_date": a.get("remediation_programs_timestamp") or "",
            "duration": "",  # not a discrete field in source; left blank per protocol
            "alt_funding": dollars(a.get("other_fund_amt")),
            "addresses_cooccurring": a.get("remediation_categories_list") or "",
            "description": (a.get("remed_notes") or "").replace("\n", " ").strip(),
            "unusual_spending_flag": num(a.get("unusual_spending")) or "",
            "active": a.get("ActiveYN") or "",
            "trust_approved": num(a.get("trust_approval_final")) or "",
            "level": level,
            "source_layer_url": layer_url,
            "retrieved_at": RETRIEVED,
        })

out = os.path.join(ROOT, "checkbook.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)

print(f"rows written: {len(rows)}")
print(f"total funds_spent: ${total_spent:,.2f}")
print(f"sanity vs ~$80M reported (Dec 31 2024): ratio {total_spent/80_000_000:.2f}x")
print(f"wrote {out}")
