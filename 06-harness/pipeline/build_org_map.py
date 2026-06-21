#!/usr/bin/env python3
"""Generate reference/org_name_map.csv (raw managing_org -> canonical name).

Auto-merges exact normalized-key clusters; applies hand-verified overrides from
reference/org_name_overrides.csv; prints token-subset review candidates so the
ambiguous merges (PrimeCare / PrimeCare Medical) get confirmed by hand, not code.
Idempotent.
"""
import os, sys, csv
from collections import Counter
sys.path.insert(0, os.path.dirname(__file__))
import config
from lib import normalize

import pandas as pd

ck = pd.read_csv(config.ROOT / "checkbook.csv", dtype=str).fillna("")
counts = Counter(o.strip() for o in ck["managing_org"] if o.strip())
names = list(counts)

clusters = normalize.cluster(names)
overrides = normalize.load_overrides(config.ref("org_name_overrides.csv"))

rows = []
for n in sorted(names):
    k = normalize.normkey(n)
    variants = clusters[k]
    if n in overrides:
        canon, via = overrides[n], "override"
    else:
        canon, via = normalize.choose_canonical(variants, counts), "auto"
    rows.append({
        "raw_name": n, "canonical_name": canon, "normkey": k,
        "cluster_size": len(variants), "programs": counts[n], "via": via,
    })

out = config.ref("org_name_map.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["raw_name", "canonical_name", "normkey",
                                      "cluster_size", "programs", "via"])
    w.writeheader(); w.writerows(rows)

n_raw = len(names)
n_canon = len({r["canonical_name"] for r in rows})
merged = sum(1 for r in rows if r["cluster_size"] > 1)
print(f"raw names: {n_raw} -> canonical: {n_canon}  ({merged} names in multi-variant clusters)")
print(f"overrides applied: {sum(1 for r in rows if r['via']=='override')}")

# review candidates: likely-same entities left for manual override
cands = normalize.review_candidates(clusters)
covered = {normalize.normkey(k): v for k, v in overrides.items()}
if cands:
    print(f"\nREVIEW CANDIDATES ({len(cands)} token-subset pairs) -- add to org_name_overrides.csv if same entity:")
    for sub, sup in sorted(set(cands))[:40]:
        ex_sub = clusters[sub][0]
        ex_sup = clusters[sup][0]
        print(f"  [{counts.get(ex_sub,0)+0:>2}] {ex_sub!r}  (key={sub!r})")
        print(f"       <?same?> {ex_sup!r}  (key={sup!r})")
print(f"\nwrote {out}")
