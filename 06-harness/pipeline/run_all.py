#!/usr/bin/env python3
"""Idempotent pipeline orchestrator.

Runs stages in dependency order. A stage is skipped when all its outputs exist
and are newer than all its inputs (mtime), unless --force. --dry-run prints the
plan without executing. The extract stage additionally checks the ArcGIS
FeatureServer lastEditDate so a refreshed dashboard re-triggers a pull.

Usage:
  python run_all.py [--dry-run] [--force] [--only STAGE] [--from STAGE]
"""
import os, sys, subprocess, argparse, json, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
import config

PY = sys.executable
S = os.path.dirname(__file__)
R = config.ROOT

# stage: (name, script, inputs, outputs)
STAGES = [
    ("extract_checkbook",     "extract_checkbook.py",     [],                                   ["checkbook.csv"]),
    ("extract_distributions", "extract_distributions.py", [],                                   ["distributions.csv"]),
    ("build_org_map",         "build_org_map.py",         ["checkbook.csv", "reference/org_name_overrides.csv"], ["reference/org_name_map.csv"]),
    ("resolve_entities",      "resolve_entities.py",      ["checkbook.csv", "reference/org_name_map.csv"],       ["entities.csv"]),
    ("enrich_entities",       "enrich_entities.py",       ["entities.csv"],                     ["entities_enriched.csv"]),
    ("match_donors",          "match_donors.py",          ["checkbook.csv", "entities.csv", "reference/recipient_principals.csv", "reference/county_officials.csv"], ["donor_matches.csv"]),
    ("crosscut",              "crosscut.py",              ["checkbook.csv", "distributions.csv", "reference/org_name_map.csv"], ["analysis/headline_stats.csv"]),
    ("make_findings",         "make_findings.py",         ["analysis/headline_stats.csv", "entities_enriched.csv", "donor_matches.csv"], ["findings.md"]),
    ("make_sources",          "make_sources.py",          [],                                   ["SOURCES.md"]),
]
NETWORK = {"extract_checkbook", "extract_distributions", "enrich_entities"}

def mtime(p):
    fp = R / p
    return fp.stat().st_mtime if fp.exists() else None

def arcgis_changed():
    """True if the County program FeatureServer lastEditDate differs from stored."""
    url = ("https://services9.arcgis.com/wigUtW04kdxVe3C7/arcgis/rest/services/"
           "June25_County_ProgramList/FeatureServer/0?f=json")
    statef = R / "reference" / ".arcgis_state.json"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "checkbook/1.0"})
        d = json.loads(urllib.request.urlopen(req, timeout=30).read())
        led = d.get("editingInfo", {}).get("lastEditDate") or d.get("lastEditDate")
    except Exception as e:
        print(f"  [arcgis check failed: {e}]"); return False
    prev = json.load(open(statef)) if statef.exists() else {}
    changed = prev.get("lastEditDate") != led
    if changed:
        statef.parent.mkdir(exist_ok=True)
        json.dump({"lastEditDate": led}, open(statef, "w"))
    return changed

def should_run(name, inputs, outputs, force):
    if force:
        return True, "forced"
    omt = [mtime(o) for o in outputs]
    if any(m is None for m in omt):
        return True, "missing output"
    imt = [mtime(i) for i in inputs if mtime(i) is not None]
    if imt and max(imt) > min(omt):
        return True, "input newer than output"
    if name == "extract_checkbook" and arcgis_changed():
        return True, "ArcGIS lastEditDate changed"
    return False, "up-to-date"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only")
    ap.add_argument("--from", dest="frm")
    a = ap.parse_args()
    started = not a.frm
    for name, script, inputs, outputs in STAGES:
        if a.only and name != a.only:
            continue
        if a.frm and name == a.frm:
            started = True
        if a.frm and not started:
            continue
        run, why = should_run(name, inputs, outputs, a.force)
        net = " [network]" if name in NETWORK else ""
        if not run:
            print(f"SKIP  {name:22} ({why})"); continue
        if a.dry_run:
            print(f"RUN*  {name:22} ({why}){net}"); continue
        print(f"RUN   {name:22} ({why}){net}", flush=True)
        r = subprocess.run([PY, os.path.join(S, script)], cwd=S)
        if r.returncode != 0:
            print(f"  ! {name} exited {r.returncode}; stopping"); sys.exit(r.returncode)
    print("dry-run complete." if a.dry_run else "pipeline complete.")

if __name__ == "__main__":
    main()
