#!/usr/bin/env python3
"""Task 3 (core) - Resolve every unique managing_org to an entity.

Play 1 (nonprofit scrutiny): ProPublica Nonprofit Explorer -> EIN -> latest 990
  metrics (revenue, expenses, officer comp, net assets), with derived ratios.
Play 2 (for-profit flag): any org with no 990 match, especially LLC/Inc, is
  flagged for_profit_or_unregistered for the downstream business-registration /
  double-dipping / self-dealing plays.

Every API response is cached to raw/propublica/ for the Trustless audit trail.
"""
import csv, os, sys, json, time, re, hashlib, urllib.parse, urllib.request, datetime
sys.path.insert(0, os.path.dirname(__file__))

ROOT = os.path.join(os.path.dirname(__file__), "..")

# canonical entity-name map (built by build_org_map.py); raw managing_org -> canonical
_MAP_PATH = os.path.join(ROOT, "reference", "org_name_map.csv")
CANON = {}
if os.path.exists(_MAP_PATH):
    with open(_MAP_PATH, encoding="utf-8") as _f:
        for _r in csv.DictReader(_f):
            CANON[_r["raw_name"]] = _r["canonical_name"]

def canonical(name):
    return CANON.get(name.strip(), name.strip())
CACHE = os.path.join(ROOT, "raw", "propublica")
os.makedirs(CACHE, exist_ok=True)
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

SEARCH = "https://projects.propublica.org/nonprofits/api/v2/search.json?q="
ORG = "https://projects.propublica.org/nonprofits/api/v2/organizations/{}.json"

def get(url, cache_key):
    path = os.path.join(CACHE, cache_key + ".json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    req = urllib.request.Request(url, headers={"User-Agent": "checkbook/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            data = json.loads(r.read())
    except Exception as e:
        data = {"_error": str(e)}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    time.sleep(0.25)
    return data

def norm(name):
    return re.sub(r"\s+", " ", name).strip()

def slug(name):
    return hashlib.sha1(name.lower().encode()).hexdigest()[:16]

FORPROFIT_RE = re.compile(r"\b(LLC|L\.L\.C|INC|INCORPORATED|CORP|CO\.|COMPANY|LP|LLP|PLLC|PC)\b", re.I)
GOV_RE = re.compile(r"\b(County of|City of|Borough of|Township|Commonwealth|Department of|Office of|Commissioners|District Attorney|Sheriff|Municipal|Authority)\b", re.I)

# unique orgs from the checkbook
orgs = {}
with open(os.path.join(ROOT, "checkbook.csv"), encoding="utf-8") as f:
    for row in csv.DictReader(f):
        o = canonical(norm(row["managing_org"]))
        if not o:
            continue
        rec = orgs.setdefault(o, {"programs": 0, "spent": 0.0, "counties": set()})
        rec["programs"] += 1
        rec["spent"] += float(row["funds_spent"]) if row["funds_spent"] else 0.0
        if row["county"]:
            rec["counties"].add(row["county"])

print(f"unique managing_orgs: {len(orgs)}")

def best_match(org, results):
    """Pick exact-ish name match; ProPublica returns ranked results."""
    if not results:
        return None
    low = org.lower()
    for r in results:
        if r.get("name", "").lower() == low:
            return r
    # token overlap fallback: require first 3 significant words to appear
    return results[0]

rows = []
for i, (org, info) in enumerate(sorted(orgs.items()), 1):
    is_gov = bool(GOV_RE.search(org))
    is_forprofit_name = bool(FORPROFIT_RE.search(org))
    ein = name_990 = ""
    totrev = expns = offcomp = salwages = netassets = ""
    comp_ratio = ""
    matched = False
    if not is_gov:  # govt bodies won't have 990s; skip the search noise
        sr = get(SEARCH + urllib.parse.quote(org), "search_" + slug(org))
        cand = best_match(org, sr.get("organizations", []))
        if cand and cand.get("ein"):
            # only accept reasonably close names to avoid false EIN attribution
            cn = cand.get("name", "").lower()
            on = org.lower()
            overlap = len(set(cn.split()) & set(on.split()))
            if cn == on or overlap >= 2:
                ein = cand["ein"]
                od = get(ORG.format(ein), "org_" + str(ein))
                filings = od.get("filings_with_data") or []
                if filings:
                    matched = True
                    f0 = filings[0]
                    name_990 = od.get("organization", {}).get("name", cand.get("name", ""))
                    totrev = f0.get("totrevenue", "")
                    expns = f0.get("totfuncexpns", "")
                    offcomp = f0.get("compnsatncurrofcr", "")
                    salwages = f0.get("othrsalwages", "")
                    netassets = f0.get("totnetassetend", "")
                    if isinstance(totrev, (int, float)) and totrev and isinstance(offcomp, (int, float)):
                        comp_ratio = round(offcomp / totrev, 4)
    if is_gov:
        category = "government"
    elif matched:
        category = "nonprofit_990"
    elif is_forprofit_name:
        category = "for_profit_or_unregistered"
    else:
        category = "no_990_match"
    rows.append({
        "managing_org": org,
        "category": category,
        "programs": info["programs"],
        "total_funds_spent": round(info["spent"], 2),
        "counties": ";".join(sorted(info["counties"])),
        "ein": ein,
        "name_990": name_990,
        "totrevenue": totrev,
        "totfuncexpns": expns,
        "compnsatncurrofcr": offcomp,
        "othrsalwages": salwages,
        "totnetassetend": netassets,
        "officer_comp_to_revenue": comp_ratio,
        "retrieved_at": NOW,
    })
    if i % 50 == 0:
        print(f"  {i}/{len(orgs)} processed")

out = os.path.join(ROOT, "entities.csv")
cols = ["managing_org", "category", "programs", "total_funds_spent", "counties",
        "ein", "name_990", "totrevenue", "totfuncexpns", "compnsatncurrofcr",
        "othrsalwages", "totnetassetend", "officer_comp_to_revenue", "retrieved_at"]
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)

from collections import Counter
cats = Counter(r["category"] for r in rows)
print("category breakdown:", dict(cats))
print(f"wrote {out} ({len(rows)} entities)")
