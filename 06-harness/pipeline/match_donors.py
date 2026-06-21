#!/usr/bin/env python3
"""Statewide self-dealing engine: recipient principals/companies -> PA political
contributions -> the county officials who approve their settlement funding.

Generalizes the PrimeCare -> Chester loop across all 67 counties. A match is
flagged approver_link=Y only where the donor's recipient actually holds
settlement money in the matched official's county (the airtight test).

Inputs : checkbook.csv (+ org_name_map), reference/recipient_principals.csv,
         reference/county_officials.csv, plays/extract/{contrib,filer}_YYYY.txt
Output : donor_matches.csv  (+ raw provenance already hashed via SOURCES-plays.md)
"""
import os, sys, csv, re, glob
from collections import defaultdict
sys.path.insert(0, os.path.dirname(__file__))
import config
from lib import normalize

csv.field_size_limit(10_000_000)
YEARS = ["2022", "2023", "2024", "2025"]
EXTRACT = config.ROOT / "plays" / "extract"

def despace(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())

def ptokens(name):
    return [t for t in re.split(r"[^a-z0-9]+", (name or "").lower()) if len(t) > 2]

def county_norm(c):
    return re.sub(r"\s+county$", "", (c or "").strip().lower()).strip()

# ---- 1. canonical recipient -> settlement counties (apply org_name_map) ----
canon = {}
mp = config.ref("org_name_map.csv")
if os.path.exists(mp):
    for r in csv.DictReader(open(mp, encoding="utf-8")):
        canon[r["raw_name"]] = r["canonical_name"]
def C(o): return canon.get((o or "").strip(), (o or "").strip())

recip_counties = defaultdict(set)
for r in csv.DictReader(open(config.ROOT / "checkbook.csv", encoding="utf-8")):
    org = C(r["managing_org"])
    if r.get("county"):
        recip_counties[org].add(county_norm(r["county"]))

# ---- 2. donor terms: principals (full-name token-subset) + company cores ----
principals = []  # (canonical_org, [tokens], display)
if os.path.exists(config.ref("recipient_principals.csv")):
    for r in csv.DictReader(open(config.ref("recipient_principals.csv"), encoding="utf-8")):
        toks = ptokens(r["principal_name"])
        if toks:
            principals.append((r["canonical_org"].strip(), toks, r["principal_name"].strip()))

# company cores: every for-profit/vendor recipient (despaced normkey, len>=6)
companies = []  # (canonical_org, core)
ent_path = config.ROOT / "entities.csv"
forprofit = set()
if os.path.exists(ent_path):
    for r in csv.DictReader(open(ent_path, encoding="utf-8")):
        if r.get("category") == "for_profit_or_unregistered":
            forprofit.add(r["managing_org"])
for org in forprofit:
    core = despace(normalize.normkey(org))
    if len(core) >= 6:
        companies.append((org, core))

# ---- 3. approvers: officials per county ----
officials = []  # (first_tok, last_tok, county_norm, name, role)
op = config.ref("county_officials.csv")
if os.path.exists(op):
    for r in csv.DictReader(open(op, encoding="utf-8")):
        toks = ptokens(r.get("official_name", ""))
        if not toks:
            continue
        officials.append((toks[0], toks[-1], county_norm(r.get("county", "")),
                          r.get("official_name", "").strip(), r.get("role", "").strip()))
print(f"recipients w/ counties: {len(recip_counties)} | principals: {len(principals)} | "
      f"company cores: {len(companies)} | officials: {len(officials)}")

# ---- 4. stream contrib files, collect donor hits ----
hits = []  # dict per matched contribution
def scan(path, year):
    with open(path, encoding="utf-8", errors="replace") as f:
        rd = csv.reader(f)
        next(rd, None)  # header
        for row in rd:
            if len(row) < 22:
                continue
            filerid, contributor, occupation, ename = row[1], row[6], row[12], row[13]
            cset = set(ptokens(contributor))
            d_contrib, d_emp = despace(contributor), despace(ename)
            matched_orgs, mtype = set(), ""
            # principal full-name match (all name tokens present in contributor)
            for org, toks, disp in principals:
                if set(toks) <= cset:
                    matched_orgs.add(org); mtype = "principal"
            # company core in contributor OR employer
            for org, core in companies:
                if core in d_contrib or core in d_emp:
                    matched_orgs.add(org); mtype = mtype or "company"
            if not matched_orgs:
                continue
            try:
                amt = float(row[20] or 0)
            except ValueError:
                amt = 0.0
            hits.append({"year": year, "filerid": filerid, "contributor": contributor,
                         "occupation": occupation, "employer": ename, "amount": amt,
                         "date": row[19], "orgs": matched_orgs, "mtype": mtype})

for y in YEARS:
    for cand in (EXTRACT / y / f"contrib_{y}.txt", EXTRACT / f"contrib_{y}.txt"):
        if cand.exists():
            scan(cand, y); break
print(f"donor contribution hits: {len(hits)}")

# ---- 5. filerid -> committee (FILERNAME, OFFICE, COUNTY) ----
filers = {}
for y in YEARS:
    for cand in (EXTRACT / y / f"filer_{y}.txt", EXTRACT / f"filer_{y}.txt"):
        if cand.exists():
            with open(cand, encoding="utf-8", errors="replace") as f:
                rd = csv.reader(f); next(rd, None)
                for row in rd:
                    if len(row) > 17 and row[1] not in filers:
                        filers[row[1]] = (row[8], row[9], row[17])
            break

# ---- 6. resolve committee -> approving official + flag approver_link ----
out = []
for h in hits:
    fname, office, fcounty = filers.get(h["filerid"], ("", "", ""))
    cset = set(ptokens(fname)); fcty = county_norm(fcounty)
    matched_official = matched_county = matched_role = ""
    for first, last, octy, name, role in officials:
        name_hit = (last in cset) or (first in cset)
        county_hit = (octy and (octy in cset or octy == fcty))
        if name_hit and county_hit:
            matched_official, matched_county, matched_role = name, octy, role
            break
    for org in sorted(h["orgs"]):
        in_county = matched_county in recip_counties.get(org, set())
        out.append({
            "recipient": org, "match_type": h["mtype"], "contributor": h["contributor"],
            "title_occupation": h["occupation"], "employer": h["employer"],
            "amount": h["amount"], "date": h["date"], "year": h["year"],
            "committee": fname, "committee_office": office,
            "official_matched": matched_official, "official_county": matched_county,
            "official_role": matched_role,
            "settlement_in_that_county": "Y" if in_county else "",
            "approver_link": "Y" if (matched_official and in_county) else "",
        })

out.sort(key=lambda r: (r["approver_link"] != "Y", -r["amount"]))
cols = ["recipient","match_type","contributor","title_occupation","employer","amount",
        "date","year","committee","committee_office","official_matched","official_county",
        "official_role","settlement_in_that_county","approver_link"]
dest = config.ROOT / "donor_matches.csv"
with open(dest, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(out)

links = [r for r in out if r["approver_link"] == "Y"]
print(f"wrote {dest}: {len(out)} contribution rows, {len(links)} approver-linked")
seen = set()
for r in links:
    k = (r["recipient"], r["official_matched"])
    if k in seen: continue
    seen.add(k)
    print(f"  APPROVER LINK: {r['recipient']} -> {r['official_matched']} "
          f"({r['official_county']}, {r['official_role']}) via {r['committee']!r}")
