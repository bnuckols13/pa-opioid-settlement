#!/usr/bin/env python3
"""Cross-cutting analyses (ports crosscut.ps1 + refine.ps1 to pandas, on canonical orgs).

Outputs analysis/*.csv: category mix, concentration, spend-down, geographic equity,
carceral + mission-drift screens, money-in vs money-out per county.
"""
import os, sys, re, csv
sys.path.insert(0, os.path.dirname(__file__))
import config
import pandas as pd

A = config.ROOT / "analysis"; A.mkdir(exist_ok=True)

# canonical map
canon = {}
mp = config.ref("org_name_map.csv")
if os.path.exists(mp):
    for r in csv.DictReader(open(mp, encoding="utf-8")):
        canon[r["raw_name"]] = r["canonical_name"]

ck = pd.read_csv(config.ROOT / "checkbook.csv", dtype=str).fillna("")
ck["org"] = ck["managing_org"].str.strip().map(lambda o: canon.get(o, o))
ck["sp"] = pd.to_numeric(ck["funds_spent"].str.replace(r"[$,]", "", regex=True), errors="coerce").fillna(0)
ck["cm"] = pd.to_numeric(ck["funds_committed"].str.replace(r"[$,]", "", regex=True), errors="coerce").fillna(0)
ck["tot"] = ck["sp"] + ck["cm"]
ck["cty"] = ck["county"].str.replace(r"\s+County$", "", regex=True).str.strip()
TOT, SPENT = ck["tot"].sum(), ck["sp"].sum()

def bucket(row):
    t, e = row["addresses_cooccurring"], row["exhibit_e"]
    if re.search(r"B-I\. First Responders", e): return "First Responders"
    if re.search(r"A-F\. Treatment for Incarcerated|B-D\. Address the Needs of Criminal", e): return "Criminal-Justice / Jails"
    if t.startswith("Data Collection") or ("A-I." in e and "Data" in t): return "Data/Surveillance"
    if t.startswith("Infrastructure"): return "Infrastructure"
    if t.startswith("Treatment"): return "Treatment"
    if t.startswith("Recovery"): return "Recovery Support"
    if t.startswith("Harm Reduction"): return "Harm Reduction"
    if t.startswith(("Prevention", "Family", "Stigma")): return "Prevention/Education"
    if t.startswith("Not Specified") or not t: return "Not Specified"
    return "Other/Mixed"
ck["bucket"] = ck.apply(bucket, axis=1)

# CC1 category mix
mix = ck.groupby("bucket").agg(programs=("bucket", "size"), dollars=("tot", "sum")).reset_index()
mix["pct"] = (100 * mix["dollars"] / TOT).round(1)
mix.sort_values("dollars", ascending=False).to_csv(A / "category_mix.csv", index=False)

# CC3 concentration (canonical orgs)
byorg = ck.groupby("org").agg(programs=("org", "size"), spent=("sp", "sum"),
                              committed=("cm", "sum"), total=("tot", "sum")).reset_index()
byorg = byorg.sort_values("total", ascending=False)
byorg.to_csv(A / "by_org.csv", index=False)
top10 = byorg.head(10)["total"].sum()

# carceral + mission-drift name screens
carc = re.compile(r"(?i)prison|correctional|jail|probation|sheriff|district attorney|\bDA\b|prosecut|police|warden|detention")
drift = re.compile(r"(?i)\bLLC\b|media|marketing|images|creative|equestrian|sweatshirt|solutions group")
byorg_c = byorg[byorg["org"].str.contains(carc)]
byorg_d = byorg[byorg["org"].str.contains(drift)]
byorg_c.to_csv(A / "carceral_recipients.csv", index=False)
byorg_d.to_csv(A / "missiondrift_watch.csv", index=False)

# CC4 geographic equity (money-in vs money-out vs deaths)
dist = pd.read_csv(config.ROOT / "distributions.csv", dtype=str).fillna("")
dist["amt"] = pd.to_numeric(dist["grand_total"].str.replace(r"[$,]", "", regex=True), errors="coerce").fillna(0)
money_in = dist.groupby(dist["recipient"].str.strip())["amt"].sum()
od_path = config.ROOT / "plays" / "ref" / "overdose_deaths_by_county.csv"
od = pd.read_csv(od_path, dtype=str).fillna("") if od_path.exists() else pd.DataFrame(columns=["county", "deaths"])
od["c"] = od["county"].str.replace(r"\s+County$", "", regex=True).str.strip()
deaths = dict(zip(od["c"], pd.to_numeric(od["deaths"], errors="coerce").fillna(0)))
spent_by = ck.groupby("cty")["sp"].sum()
rows = []
for c in sorted(set(spent_by.index) | set(money_in.index)):
    mi = float(money_in.get(c, 0)); sp = float(spent_by.get(c, 0)); dd = float(deaths.get(c, 0))
    rows.append({"county": c, "money_in": round(mi), "spent": round(sp),
                 "pct_spent": round(100 * sp / mi, 1) if mi else "",
                 "deaths_2023": int(dd) if dd else "",
                 "in_per_death": round(mi / dd) if dd else ""})
mio = pd.DataFrame(rows).sort_values("spent", ascending=False)
mio.to_csv(A / "money_in_out_by_county.csv", index=False)

stats = {
    "total_spent": round(SPENT), "total_committed": round(ck["cm"].sum()),
    "total_spent_plus_committed": round(TOT),
    "statewide_money_in": round(dist["amt"].sum()),
    "spend_down_pct": round(100 * SPENT / dist["amt"].sum(), 1),
    "unique_recipients_canonical": byorg.shape[0],
    "top10_share_pct": round(100 * top10 / TOT, 1),
    "carceral_recipients": int(byorg_c.shape[0]),
    "carceral_total": round(byorg_c["total"].sum()),
}
pd.DataFrame([stats]).to_csv(A / "headline_stats.csv", index=False)
print("CROSS-CUT (canonical):")
for k, v in stats.items():
    print(f"  {k:32} {v:,}" if isinstance(v, (int, float)) else f"  {k:32} {v}")
print(f"\nwrote {A}/category_mix.csv, by_org.csv, carceral_recipients.csv, "
      f"missiondrift_watch.csv, money_in_out_by_county.csv, headline_stats.csv")
