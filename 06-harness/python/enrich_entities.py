#!/usr/bin/env python3
"""Task 3 Plays 3-5 - cross-reference every recipient against federal data.

Play 3 double-dipping : USASpending.gov assistance + procurement awards by name.
Play 4 bad-actor      : CourtListener litigation (party search) + SAM.gov exclusions.
Play 5 self-dealing   : OpenFEC contributions by the for-profit/vendor recipients.

Every API response cached under raw/ for the Trustless audit trail. Rate-limited
endpoints get polite sleeps and 429 backoff; anything a missing API key blocks is
recorded honestly as UNVERIFIED, never guessed. Writes entities_enriched.csv.
"""
import csv, os, json, time, urllib.parse, urllib.request, urllib.error, hashlib, datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

ROOT = os.path.join(os.path.dirname(__file__), "..")
def cdir(*p):
    d = os.path.join(ROOT, "raw", *p); os.makedirs(d, exist_ok=True); return d
USA, CL, FEC, SAM = cdir("usaspending"), cdir("courtlistener"), cdir("fec"), cdir("sam")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def slug(s): return hashlib.sha1(s.lower().encode()).hexdigest()[:16]

def http(url, data=None, headers=None, timeout=45, retries=3):
    hdr = {"User-Agent": "checkbook/1.0"}; hdr.update(headers or {})
    body = json.dumps(data).encode() if data is not None else None
    if body is not None: hdr["Content-Type"] = "application/json"
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, data=body, headers=hdr)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(8 * (attempt + 1)); continue
            return {"_error": f"HTTP {e.code}"}
        except Exception as e:
            if attempt == retries - 1:
                return {"_error": str(e)}
            time.sleep(2)
    return {"_error": "retries exhausted"}

def cached(path, fn):
    if os.path.exists(path):
        try: return json.load(open(path, encoding="utf-8"))
        except Exception: pass
    data = fn()
    with open(path, "w", encoding="utf-8") as f: json.dump(data, f)
    return data

# ---- Play 3: USASpending (assistance + procurement) ----
def usaspending(org):
    out = {"count": 0, "total": 0.0, "top_agency": "", "top_amount": 0.0}
    for grp in (["02","03","04","05"], ["A","B","C","D"]):
        payload = {"filters": {"recipient_search_text": [org], "award_type_codes": grp},
                   "fields": ["Recipient Name","Award Amount","Awarding Agency"],
                   "limit": 100, "page": 1, "sort": "Award Amount", "order": "desc"}
        key = f"{slug(org)}_{grp[0]}"
        d = cached(os.path.join(USA, key + ".json"), lambda: http(
            "https://api.usaspending.gov/api/v2/search/spending_by_award/", data=payload))
        for r in d.get("results", []) or []:
            amt = r.get("Award Amount") or 0
            out["count"] += 1; out["total"] += amt
            if amt > out["top_amount"]:
                out["top_amount"] = amt; out["top_agency"] = r.get("Awarding Agency","")
        time.sleep(0.25)
    return out

# ---- Play 4a: CourtListener ----
def courtlistener(org):
    key = slug(org)
    d = cached(os.path.join(CL, key + ".json"), lambda: http(
        "https://www.courtlistener.com/api/rest/v4/search/?" +
        urllib.parse.urlencode({"q": f'"{org}"', "type": "o"})))
    time.sleep(1.0)
    res = d.get("results", []) or []
    top = res[0].get("caseName", "") if res else ""
    return {"count": d.get("count", 0), "top_case": top}

# ---- Play 4b: SAM.gov exclusions (key-gated; best effort) ----
def sam_excluded(org):
    key = slug(org)
    def fetch():
        url = ("https://api.sam.gov/entity-information/v3/exclusions?" +
               urllib.parse.urlencode({"exclusionName": org, "api_key": "DEMO_KEY"}))
        return http(url)
    d = cached(os.path.join(SAM, key + ".json"), fetch)
    if "_error" in d or "error" in d or d.get("errorMessage"):
        return {"status": "UNVERIFIED_needs_key"}
    n = d.get("totalRecords", d.get("totalrecords", 0))
    return {"status": "excluded" if n else "clear", "records": n}

# ---- Play 5: OpenFEC contributions (for-profit/vendor recipients only) ----
def fec_contribs(org):
    key = slug(org)
    def fetch():
        url = ("https://api.open.fec.gov/v1/schedules/schedule_a/?" +
               urllib.parse.urlencode({"contributor_name": org, "per_page": 20,
                                       "api_key": "DEMO_KEY", "sort": "-contribution_receipt_amount"}))
        return http(url)
    d = cached(os.path.join(FEC, key + ".json"), fetch)
    time.sleep(2.0)
    if "_error" in d:
        return {"status": "UNVERIFIED_rate_or_key", "count": 0, "total": 0.0}
    res = d.get("results", []) or []
    total = sum((r.get("contribution_receipt_amount") or 0) for r in res)
    recips = {r.get("committee", {}).get("name", "") for r in res if r.get("committee")}
    return {"status": "ok", "count": d.get("pagination", {}).get("count", len(res)),
            "total": round(total, 2), "committees": "; ".join(sorted(c for c in recips if c))[:200]}

# ---- run ----
with open(os.path.join(ROOT, "entities.csv"), encoding="utf-8") as f:
    ents = list(csv.DictReader(f))

extra_cols = ["fed_award_count","fed_award_total","fed_top_agency","fed_top_amount",
              "courtlistener_count","courtlistener_top_case","sam_status",
              "fec_status","fec_contrib_count","fec_contrib_total","fec_committees"]
total = len(ents)
done = {"n": 0}
lock = threading.Lock()

def enrich_one(e):
    org = e["managing_org"]
    us = usaspending(org)
    cl = courtlistener(org)
    e["fed_award_count"] = us["count"]; e["fed_award_total"] = round(us["total"], 2)
    e["fed_top_agency"] = us["top_agency"]; e["fed_top_amount"] = round(us["top_amount"], 2)
    e["courtlistener_count"] = cl["count"]; e["courtlistener_top_case"] = cl["top_case"]
    e["sam_status"] = "UNVERIFIED_needs_key"  # handled via bulk extract in scripts/match_sam.py
    if e["category"] == "for_profit_or_unregistered":
        fc = fec_contribs(org)
        e["fec_status"] = fc["status"]; e["fec_contrib_count"] = fc.get("count", 0)
        e["fec_contrib_total"] = fc.get("total", 0.0); e["fec_committees"] = fc.get("committees", "")
    else:
        e["fec_status"] = "not_screened"; e["fec_contrib_count"] = ""
        e["fec_contrib_total"] = ""; e["fec_committees"] = ""
    with lock:
        done["n"] += 1
        if done["n"] % 25 == 0:
            print(f"  {done['n']}/{total} enriched", flush=True)

with ThreadPoolExecutor(max_workers=6) as ex:
    list(ex.map(enrich_one, ents))

out = os.path.join(ROOT, "entities_api_enriched.csv")  # distinct from the parallel run's entities_enriched.csv
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(ents[0].keys()))
    w.writeheader(); w.writerows(ents)
print(f"DONE wrote {out} ({total} entities)", flush=True)
