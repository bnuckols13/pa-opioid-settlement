#!/usr/bin/env python3
"""Assemble findings.md from the unified canonical outputs, with MHEES codes and
cross-county pattern detection. Reads analysis/*.csv, entities_enriched.csv,
donor_matches.csv. Writes findings.md.
"""
import os, sys, csv
sys.path.insert(0, os.path.dirname(__file__))
import config
from lib import mhees
import pandas as pd

A = config.ROOT / "analysis"
stats = pd.read_csv(A / "headline_stats.csv").iloc[0].to_dict()
byorg = pd.read_csv(A / "by_org.csv")
carc = pd.read_csv(A / "carceral_recipients.csv")
mio = pd.read_csv(A / "money_in_out_by_county.csv")
ent = pd.read_csv(config.ROOT / "entities_enriched.csv", dtype=str).fillna("")
dm = pd.read_csv(config.ROOT / "donor_matches.csv", dtype=str).fillna("")
dm["amt"] = pd.to_numeric(dm["amount"], errors="coerce").fillna(0)

canon = {}
for r in csv.DictReader(open(config.ref("org_name_map.csv"), encoding="utf-8")):
    canon[r["raw_name"]] = r["canonical_name"]
ck = pd.read_csv(config.ROOT / "checkbook.csv", dtype=str).fillna("")
ck["org"] = ck["managing_org"].str.strip().map(lambda o: canon.get(o, o))
ck["cty"] = ck["county"].str.replace(r"\s+County$", "", regex=True).str.strip()

ent["f"] = pd.to_numeric(ent["fed_award_total"], errors="coerce").fillna(0)
ent["cl"] = pd.to_numeric(ent["courtlistener_count"], errors="coerce").fillna(0)

def tag(**kw):
    c = mhees.classify(**kw)
    return f"{c['code']} / {c['tier']}"

out = []
w = out.append
w("# Findings — PA Opioid-Settlement Accountability (unified pipeline)\n")
w(f"Generated {config.NOW}. Canonical entities, statewide. MHEES code / EJ-1 tier per finding.\n")

w("## Headline numbers")
w(f"- Money in (2023-25): **${stats['statewide_money_in']:,}**; spent **${stats['total_spent']:,}** "
  f"= **{stats['spend_down_pct']}%** spend-down. `{tag(source_type='public_filing', n_sources=2)}`")
w(f"- Carceral recipients: **{stats['carceral_recipients']}** orgs, **${stats['carceral_total']:,}** "
  f"(spent+committed). `{tag(source_type='official_record', n_sources=1)}`")
w(f"- Concentration: top-10 = **{stats['top10_share_pct']}%** of dollars across "
  f"{stats['unique_recipients_canonical']} canonical recipients.\n")

w("## Self-dealing: recipient principals -> approving officials (donor engine)")
links = dm[dm["approver_link"] == "Y"]
if len(links):
    for (recip, off), g in links.groupby(["recipient", "official_matched"]):
        tot = g["amt"].sum(); cty = g["official_county"].iloc[0]
        w(f"- **{recip}** principals gave **${tot:,.0f}** to **{off}** "
          f"({cty.title()} Commissioner), who approves that county's settlement spending; "
          f"{recip} holds settlement money in {cty.title()}. "
          f"`{tag(source_type='public_filing', n_sources=2, subject_kind='public')}`")
else:
    w("- No approver-linked contributions found.")
w(f"\n  Engine scanned {len(dm)} principal/company contribution hits statewide; "
  f"{links[['recipient','official_matched']].drop_duplicates().shape[0]} closed approver loops.\n")

w("## Double-dipping: federal awards (PA-located, tight name match)")
for _, r in ent[ent["f"] > 0].sort_values("f", ascending=False).head(12).iterrows():
    w(f"- **{r['managing_org']}** ({r['category']}): {r['fed_award_count']} awards, "
      f"**${r['f']:,.0f}** (top: {r['fed_top_agency']}). `{tag(source_type='api', n_sources=1)}`")
w("")

w("## Bad-actor: litigation (CourtListener)")
for _, r in ent[ent["cl"] > 0].sort_values("cl", ascending=False).head(10).iterrows():
    w(f"- **{r['managing_org']}**: {int(r['cl'])} hits — top: {r['courtlistener_top_case']} "
      f"`{tag(source_type='official_record', n_sources=1)}`")
w("")

w("## Cross-county patterns")
percounty = ck.groupby("org")["cty"].nunique().sort_values(ascending=False)
w("Recipients operating across many counties (same playbook):")
for org, n in percounty[percounty >= 4].head(12).items():
    w(f"- **{org}** — {n} counties")
w("")

w("## Geographic equity: hard-hit counties sitting on money")
mio["pct"] = pd.to_numeric(mio["pct_spent"], errors="coerce")
mio["d"] = pd.to_numeric(mio["deaths_2023"], errors="coerce")
for _, r in mio[mio["d"] >= 40].sort_values("pct").head(8).iterrows():
    w(f"- **{r['county']}**: {int(r['d'])} OD deaths (2023), ${int(r['money_in']):,} in, "
      f"${int(r['spent']):,} spent ({r['pct_spent']}%). `{tag(source_type='public_filing', n_sources=2)}`")

dest = config.ROOT / "findings.md"
dest.write_text("\n".join(out), encoding="utf-8")
nloops = links[["recipient", "official_matched"]].drop_duplicates().shape[0]
print(f"wrote {dest} ({len(out)} lines)")
print(f"approver loops: {nloops} | federal double-dips: {(ent['f']>0).sum()} | "
      f"litigation: {(ent['cl']>0).sum()} | multi-county(>=4): {len(percounty[percounty>=4])}")
