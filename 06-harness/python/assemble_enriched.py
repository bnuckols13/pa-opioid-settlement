#!/usr/bin/env python3
"""Assemble the comprehensive 493/479-entity enriched table from CACHED API
responses only (no network). Deterministic and immune to the concurrent run.

Reads entities.csv + raw/{usaspending,courtlistener,fec}/ caches and writes
entities_api_enriched_full.csv with Plays 3-5 columns. Missing cache -> blank.
"""
import csv, os, json, hashlib

ROOT = os.path.join(os.path.dirname(__file__), "..")
def slug(s): return hashlib.sha1(s.lower().encode()).hexdigest()[:16]
def rd(path):
    try: return json.load(open(path, encoding="utf-8"))
    except Exception: return None

USA, CL, FEC = (os.path.join(ROOT, "raw", x) for x in ("usaspending", "courtlistener", "fec"))

import re
_STOP = {"inc", "llc", "the", "of", "and", "co", "corp", "company", "services",
         "service", "pa", "pennsylvania", "incorporated", "ltd", "lp"}
def _toks(s):
    return {t for t in re.sub(r"[^a-z0-9 ]", " ", s.lower()).split() if t and t not in _STOP}

def usaspending(org):
    """Count federal awards ONLY where the award's Recipient Name genuinely matches
    the entity. USASpending recipient_search_text is a loose contains-match, so
    common names ('County', 'State Police') otherwise pull thousands of unrelated
    awards. We require the org's significant tokens to be a subset of the result's."""
    out = {"count": 0, "total": 0.0, "top_agency": "", "top_amount": 0.0,
           "have": False, "name_match": False}
    otok = _toks(org)
    if not otok:
        return out
    for grp0 in ("02", "A"):  # assistance, procurement
        d = rd(os.path.join(USA, f"{slug(org)}_{grp0}.json"))
        if d is None: continue
        out["have"] = True
        for r in d.get("results", []) or []:
            rtok = _toks(r.get("Recipient Name", ""))
            if not otok.issubset(rtok):   # require all significant org tokens present
                continue
            out["name_match"] = True
            amt = r.get("Award Amount") or 0
            out["count"] += 1; out["total"] += amt
            if amt > out["top_amount"]:
                out["top_amount"] = amt; out["top_agency"] = r.get("Awarding Agency", "")
    return out

def courtlistener(org):
    d = rd(os.path.join(CL, f"{slug(org)}.json"))
    if d is None: return {"count": "", "top_case": ""}
    res = d.get("results", []) or []
    return {"count": d.get("count", 0), "top_case": res[0].get("caseName", "") if res else ""}

def fec(org):
    d = rd(os.path.join(FEC, f"{slug(org)}.json"))
    if d is None: return {"status": "UNVERIFIED_rate_or_key", "count": 0, "total": 0.0, "committees": ""}
    if "_error" in d: return {"status": "UNVERIFIED_rate_or_key", "count": 0, "total": 0.0, "committees": ""}
    res = d.get("results", []) or []
    total = sum((r.get("contribution_receipt_amount") or 0) for r in res)
    recips = {r.get("committee", {}).get("name", "") for r in res if r.get("committee")}
    return {"status": "ok", "count": d.get("pagination", {}).get("count", len(res)),
            "total": round(total, 2), "committees": "; ".join(sorted(c for c in recips if c))[:200]}

with open(os.path.join(ROOT, "entities.csv"), encoding="utf-8") as f:
    ents = list(csv.DictReader(f))

extra = ["fed_award_count","fed_award_total","fed_top_agency","fed_top_amount",
         "courtlistener_count","courtlistener_top_case","sam_status",
         "fec_status","fec_contrib_count","fec_contrib_total","fec_committees"]
miss_usa = miss_cl = 0
for e in ents:
    org = e["managing_org"]
    us = usaspending(org); cl = courtlistener(org)
    if not us["have"]: miss_usa += 1
    if cl["count"] == "": miss_cl += 1
    e["fed_award_count"] = us["count"]; e["fed_award_total"] = round(us["total"], 2)
    e["fed_top_agency"] = us["top_agency"]; e["fed_top_amount"] = round(us["top_amount"], 2)
    e["courtlistener_count"] = cl["count"]; e["courtlistener_top_case"] = cl["top_case"]
    e["sam_status"] = "UNVERIFIED_needs_key"
    if e["category"] == "for_profit_or_unregistered":
        fc = fec(org)
        e["fec_status"] = fc["status"]; e["fec_contrib_count"] = fc["count"]
        e["fec_contrib_total"] = fc["total"]; e["fec_committees"] = fc["committees"]
    else:
        e["fec_status"] = "not_screened"; e["fec_contrib_count"] = ""
        e["fec_contrib_total"] = ""; e["fec_committees"] = ""

out = os.path.join(ROOT, "entities_api_enriched_full.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(ents[0].keys()))
    w.writeheader(); w.writerows(ents)

def fnum(x):
    try: return float(x)
    except: return 0.0
dd = [e for e in ents if fnum(e["fed_award_total"]) > 0 and e["category"] != "government"]
lit = [e for e in ents if fnum(e["courtlistener_count"]) > 0]
fecpos = [e for e in ents if e["fec_status"] == "ok" and fnum(e["fec_contrib_total"]) > 0]
print(f"entities: {len(ents)} | missing USA cache: {miss_usa} | missing CL cache: {miss_cl}")
print(f"double-dippers (non-gov w/ federal $): {len(dd)}")
print(f"recipients w/ litigation hits: {len(lit)}")
print(f"for-profits w/ FEC contributions: {len(fecpos)}")
print(f"wrote {out}")
