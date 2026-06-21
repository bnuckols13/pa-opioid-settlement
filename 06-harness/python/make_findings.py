#!/usr/bin/env python3
"""Assemble findings.md - ranked outliers from checkbook.csv + entities.csv.

Computable now (Plays 1-2): mission-drift / non-treatment vendors with amounts,
high officer-comp nonprofits, Trust-flagged unusual spending, top spenders.
Plays 3-5 (double-dipping / bad-actor / self-dealing) are marked PENDING until
the USASpending / SAM.gov / CourtListener / OpenFEC pulls run.
"""
import csv, os, re

ROOT = os.path.join(os.path.dirname(__file__), "..")

def load(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))

cb = load("checkbook.csv")
# prefer my API-enriched entities (Plays 3-5) when available; never read the
# parallel run's entities_enriched.csv (different schema, not mine to consume)
_enriched = os.path.exists(os.path.join(ROOT, "entities_api_enriched.csv"))
ent = load("entities_api_enriched.csv" if _enriched else "entities.csv")
ent_by_org = {e["managing_org"]: e for e in ent}

def fnum(x):
    try:
        return float(x)
    except (ValueError, TypeError):
        return 0.0

def usd(x):
    return f"${fnum(x):,.0f}"

# named non-treatment / mission-drift candidates from the assignment brief
WATCH = ["luceo images", "biobot", "walk it out", "reset bc", "freedom healthcare",
         "special equestrians", "sweatshirt of hope", "danny's ride", "danny", "equestrian"]

def src(r):
    return r["source_layer_url"]

lines = ["# FINDINGS — PA Opioid Settlement Checkbook", ""]
lines += [
    "Ranked outliers from the June 2025 Trust snapshot. Dollar figures are exact",
    "from the ArcGIS `TotalSpent` field; nonprofit metrics from latest IRS 990 via",
    "ProPublica. `[PENDING]` items require the remaining external pulls.",
    "",
    f"- Programs in ledger: **{len(cb)}**",
    f"- Total funds spent: **{usd(sum(fnum(r['funds_spent']) for r in cb))}**",
    f"- Unique recipient orgs: **{len({r['managing_org'] for r in cb if r['managing_org']})}**",
    "",
]

# (A) mission-drift / non-treatment vendors
lines += ["## (a) Mission-drift / non-treatment vendors", ""]
hits = []
for r in cb:
    org = r["managing_org"].lower()
    name = r["program_name"].lower()
    if any(w in org or w in name for w in WATCH):
        hits.append(r)
# also surface explicit for-profit entities by spend
forprofit_orgs = {e["managing_org"] for e in ent if e["category"] == "for_profit_or_unregistered"}
for r in cb:
    if r["managing_org"] in forprofit_orgs and r not in hits:
        hits.append(r)
hits.sort(key=lambda r: fnum(r["funds_spent"]), reverse=True)
if hits:
    lines += ["| Recipient | County | Program | Spent | Type |", "|---|---|---|---|---|"]
    for r in hits[:40]:
        lines.append(f"| {r['managing_org']} | {r['county']} | {r['program_name']} | "
                     f"{usd(r['funds_spent'])} | {r['program_type']} |")
lines.append("")

# (B) high officer-comp nonprofits
lines += ["## (b) High officer-compensation nonprofits", "",
          "Officer comp as a share of total revenue (latest 990). Flagged where ratio > 0.15.", ""]
nps = [e for e in ent if e["category"] == "nonprofit_990" and fnum(e["officer_comp_to_revenue"]) > 0]
nps.sort(key=lambda e: fnum(e["officer_comp_to_revenue"]), reverse=True)
lines += ["| Recipient | Settlement spent | 990 revenue | Officer comp | Comp/Rev | EIN |",
          "|---|---|---|---|---|---|"]
for e in nps[:25]:
    flag = " ⚠️" if fnum(e["officer_comp_to_revenue"]) > 0.15 else ""
    lines.append(f"| {e['managing_org']}{flag} | {usd(e['total_funds_spent'])} | "
                 f"{usd(e['totrevenue'])} | {usd(e['compnsatncurrofcr'])} | "
                 f"{fnum(e['officer_comp_to_revenue']):.1%} | {e['ein']} |")
lines.append("")

# Trust's own unusual_spending flag
flagged = [r for r in cb if r["unusual_spending_flag"] not in ("", "0", "0.0")]
lines += ["## Trust-flagged unusual spending", "",
          f"Programs the Trust's own dataset marks `unusual_spending`: **{len(flagged)}**", ""]
flagged.sort(key=lambda r: fnum(r["funds_spent"]), reverse=True)
if flagged:
    lines += ["| Recipient | County | Program | Spent |", "|---|---|---|---|"]
    for r in flagged[:25]:
        lines.append(f"| {r['managing_org']} | {r['county']} | {r['program_name']} | {usd(r['funds_spent'])} |")
lines.append("")

# (C) double-dipping — federal awards (USASpending)
lines += ["## (c) Double-dipping (federal awards via USASpending)", ""]
if _enriched:
    dd = [e for e in ent if fnum(e.get("fed_award_total")) > 0
          and e["category"] != "government"]
    dd.sort(key=lambda e: fnum(e["fed_award_total"]), reverse=True)
    lines += [f"Non-government recipients also holding federal awards: **{len(dd)}**. "
              "Settlement money may fund work already federally grant-funded.", "",
              "| Recipient | Settlement spent | Federal awards | # awards | Top federal funder |",
              "|---|---|---|---|---|"]
    for e in dd[:30]:
        lines.append(f"| {e['managing_org']} | {usd(e['total_funds_spent'])} | "
                     f"{usd(e['fed_award_total'])} | {e['fed_award_count']} | {e.get('fed_top_agency','')} |")
else:
    lines.append("`[PENDING]` — run scripts/enrich_entities.py.")
lines.append("")

# (D) bad-actor / self-dealing
lines += ["## (d) Bad-actor / self-dealing", ""]
if _enriched:
    lines += ["**SAM.gov exclusions:** `[UNVERIFIED]` — requires an api.data.gov key with "
              "SAM role; DEMO_KEY has no access. Drop a key and rerun to complete this screen.", "",
              "**Litigation (CourtListener, party-name search):**", "",
              "| Recipient | Spent | Court opinions | Top case |", "|---|---|---|---|"]
    lit = [e for e in ent if fnum(e.get("courtlistener_count")) > 0]
    lit.sort(key=lambda e: fnum(e["courtlistener_count"]), reverse=True)
    for e in lit[:20]:
        lines.append(f"| {e['managing_org']} | {usd(e['total_funds_spent'])} | "
                     f"{e['courtlistener_count']} | {e.get('courtlistener_top_case','')} |")
    lines += ["", "**Self-dealing (OpenFEC contributions by for-profit/vendor recipients):**", "",
              "| Recipient | Spent | FEC contribs | $ total | Committees |", "|---|---|---|---|---|"]
    fec = [e for e in ent if e.get("fec_status") == "ok" and fnum(e.get("fec_contrib_total")) > 0]
    fec.sort(key=lambda e: fnum(e["fec_contrib_total"]), reverse=True)
    for e in fec[:20]:
        lines.append(f"| {e['managing_org']} | {usd(e['total_funds_spent'])} | "
                     f"{e.get('fec_contrib_count','')} | {usd(e['fec_contrib_total'])} | {e.get('fec_committees','')} |")
    if not fec:
        lines.append("| _(no FEC contributions matched among for-profit recipients)_ | | | | |")
    lines += ["", "**PA state campaign finance (cfreporting.pa.gov):** `[PENDING]` — no clean API; "
              "requires the DOS bulk annual export, matched offline."]
else:
    lines.append("`[PENDING]` — run scripts/enrich_entities.py.")
lines.append("")

with open(os.path.join(ROOT, "findings.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

# top 10 lede candidates -> stdout
print("=== TOP 10 STORY-WORTHY LINE ITEMS ===")
top = sorted(cb, key=lambda r: fnum(r["funds_spent"]), reverse=True)
seen, n = set(), 0
ranked = []
# blend biggest spends + for-profit/mission-drift + high comp
for r in hits[:5]:
    ranked.append(("mission-drift/for-profit", r))
for r in top:
    if n >= 8:
        break
    key = (r["managing_org"], r["program_name"])
    if key in seen:
        continue
    seen.add(key); ranked.append(("top-spend", r)); n += 1
for i, (why, r) in enumerate(ranked[:12], 1):
    print(f"{i:>2}. [{why}] {usd(r['funds_spent'])} — {r['managing_org']} / {r['program_name']} "
          f"({r['county']})")
