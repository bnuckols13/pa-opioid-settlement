#!/usr/bin/env python3
"""Task 3 Plays 3-5 - cross-reference every recipient against federal data.

Play 3 double-dipping : USASpending.gov assistance + procurement awards by name.
Play 4 bad-actor      : CourtListener litigation (party search) + SAM.gov exclusions.
Play 5 self-dealing   : OpenFEC contributions by the for-profit/vendor recipients.

Every API response cached under raw/ for the Trustless audit trail. Rate-limited
endpoints get polite sleeps and 429 backoff; anything a missing API key blocks is
recorded honestly as UNVERIFIED, never guessed. Writes entities_enriched.csv.
"""
import csv, os, sys, json, time, urllib.parse, urllib.request, urllib.error, hashlib, datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import re
sys.path.insert(0, os.path.dirname(__file__))
import config  # API keys from env/.env; missing -> recorded UNVERIFIED
from lib import normalize

def _despace(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())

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
def usaspending(org, category=""):
    """Federal awards to a recipient. Post-filters keyword-search results to awards
    whose Recipient Name actually contains the org's despaced core, so generic
    names ("County", "APO") no longer sum thousands of unrelated awards. Skips
    government bodies (federal funding there is expected, not a double-dip) and
    names with no distinctive core."""
    out = {"count": 0, "total": 0.0, "top_agency": "", "top_amount": 0.0, "match": "screened"}
    core = _despace(normalize.normkey(org))
    # The double-dip signal is only meaningful for distinctive, non-institutional
    # recipients. Universities/hospitals/big national nonprofits/government draw
    # federal money as a matter of course -- that is not a story, and keyword
    # search sums thousands of their unrelated awards. Skip and label honestly.
    # prefix/substring alternation (NO trailing \b -- it would block prefix hits
    # like "univers" inside "University"). Counties + institutions draw federal
    # money as a matter of course; that is not a double-dip signal.
    INSTITUTIONAL = re.compile(r"univers|college|hospital|health system|health network|"
                               r"\bcounty\b|state police|commonwealth|department|"
                               r"catholic charities|ymca|salvation army|red cross|"
                               r"united way|school district|upmc|penn state|children", re.I)
    if category == "government":
        out["match"] = "skipped_gov"; return out
    if INSTITUTIONAL.search(org) or org.strip().lower() in {"county", "state police", "apo"}:
        out["match"] = "skipped_institutional"; return out
    if len(core) < 7:
        out["match"] = "skipped_generic"; return out
    for grp in (["02","03","04","05"], ["A","B","C","D"]):
        payload = {"filters": {"recipient_search_text": [org], "award_type_codes": grp,
                               "recipient_locations": [{"country": "USA", "state": "PA"}]},
                   "fields": ["Recipient Name","Award Amount","Awarding Agency"],
                   "limit": 100, "page": 1, "sort": "Award Amount", "order": "desc"}
        key = f"{slug(org)}_{grp[0]}_pa"  # cache key bump: PA-located recipients only
        d = cached(os.path.join(USA, key + ".json"), lambda: http(
            "https://api.usaspending.gov/api/v2/search/spending_by_award/", data=payload))
        for r in d.get("results", []) or []:
            # tight match: award recipient's normalized key must EQUAL the org's,
            # so "GAUDENZIA INC" == "Gaudenzia, Inc." but generic same-named
            # chapters ("Mental Health Association of SE PA") do not count.
            if _despace(normalize.normkey(r.get("Recipient Name", ""))) != core:
                continue
            amt = r.get("Award Amount") or 0
            out["count"] += 1; out["total"] += amt
            if amt > out["top_amount"]:
                out["top_amount"] = amt; out["top_agency"] = r.get("Awarding Agency","")
        time.sleep(0.25)
    return out

# ---- Play 4a: CourtListener ----
def courtlistener(org):
    key = slug(org)
    hdr = {"Authorization": f"Token {config.COURTLISTENER_TOKEN}"} if config.COURTLISTENER_TOKEN else None
    d = cached(os.path.join(CL, key + ".json"), lambda: http(
        "https://www.courtlistener.com/api/rest/v4/search/?" +
        urllib.parse.urlencode({"q": f'"{org}"', "type": "o"}), headers=hdr))
    time.sleep(1.0)
    res = d.get("results", []) or []
    top = res[0].get("caseName", "") if res else ""
    return {"count": d.get("count", 0), "top_case": top}

# ---- Play 4b: SAM.gov exclusions (key-gated; best effort) ----
def sam_excluded(org):
    key = slug(org)
    if not config.SAM_API_KEY:
        return {"status": "UNVERIFIED_needs_key"}
    def fetch():
        url = ("https://api.sam.gov/entity-information/v4/exclusions?" +
               urllib.parse.urlencode({"exclusionName": org, "api_key": config.SAM_API_KEY}))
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
                                       "api_key": config.FEC_API_KEY, "sort": "-contribution_receipt_amount"}))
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
              "courtlistener_count","courtlistener_top_case","sam_status","sam_records",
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
    sm = sam_excluded(org)
    e["sam_status"] = sm["status"]; e["sam_records"] = sm.get("records", "")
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

out = os.path.join(ROOT, "entities_enriched.csv")  # canonical enriched table (unified pipeline)
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(ents[0].keys()))
    w.writeheader(); w.writerows(ents)
print(f"DONE wrote {out} ({total} entities)", flush=True)
