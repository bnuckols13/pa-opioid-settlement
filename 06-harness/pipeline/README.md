# Pipeline — unified, idempotent (canonical)

This Python+pandas pipeline supersedes the original PowerShell/bash harness in the parent folder. It produces the entire investigation from public sources and re-runs idempotently as the Trust's dashboard updates.

## Run it
```
PY="C:\Users\brian\AppData\Local\Programs\Python\Python312\python.exe"   # off-PATH; the bare `python` is a Store stub
$PY run_all.py --dry-run        # plan + per-stage freshness, no execution
$PY run_all.py                  # run only stale stages
$PY run_all.py --force          # rebuild everything
$PY run_all.py --from STAGE     # run STAGE and everything after it
```

## Keys
Copy `.env.example` to `.env` and fill SAM / CourtListener / OpenFEC keys (all free). `config.py` reads it. A missing key is recorded `[UNVERIFIED]`, never guessed; add it later and re-run `--from enrich_entities` (cached calls make it cheap).

## Stages
| stage | output | notes |
|---|---|---|
| extract_checkbook | checkbook.csv | ArcGIS FeatureServer; re-triggers on changed `lastEditDate` |
| extract_distributions | distributions.csv | Trust payment spreadsheets |
| build_org_map | reference/org_name_map.csv | canonical entity names (the join backbone) |
| resolve_entities | entities.csv | ProPublica 990 + category, on canonical names |
| enrich_entities | entities_enriched.csv | Plays 3-5: USASpending, CourtListener, SAM, OpenFEC |
| match_donors | donor_matches.csv | self-dealing engine (principals -> approvers) |
| crosscut | analysis/*.csv | five cross-cutting numbers |
| make_findings | findings.md | ranked findings + MHEES codes + cross-county patterns |
| make_sources | SOURCES.md | provenance manifest |

## To extend coverage
- **New entity-name variant:** add a row to `reference/org_name_overrides.csv`, then `run_all.py --from build_org_map`.
- **More recipient principals (more donor matches):** append to `reference/recipient_principals.csv`, then `run_all.py --from match_donors`.
- **More county officials:** the donor engine reads `reference/county_officials.csv` (all 67 counties' commissioners). SCA/D&A boards can be appended in the same shape.

## Correctness guards worth knowing
- Federal awards are filtered to **PA-located recipients** with a **tight (exact-normalized-key) name match** — this kills name collisions (e.g., PA "Access Services" vs the LA transit agency) but excludes out-of-state vendors (screen those separately).
- Entity normalization uses **exact normalized-key clustering plus a hand-verified override file**, never loose substring matching (which would false-merge "Nesmith"/"Rhinesmith").
- The donor engine flags `approver_link` only where the recipient holds settlement money in the matched official's county.
