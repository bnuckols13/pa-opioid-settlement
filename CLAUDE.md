# CLAUDE.md — PA Opioid-Settlement Spending Investigation

Orientation for any agent session opened in this folder. Read this first.

> **LATEST SESSION (2026-06-20) — new agent, start here.** This project moved from `~/Desktop/` into `~/journalism-master/investigations/`. Three new documents supersede parts of the older orientation below:
> 1. `05-findings/DATA-INTEGRITY-committed-vs-spent.md` — **CORRECTS the headline.** Deployed (spent+committed) = $189.1M / 46.8%, above the ~41% national pace. The "20.7% / $320M idle" framing is dead. Do not lead with the spend-down.
> 2. `07-publication/RTKL-FOIA-STRATEGY.md` + `07-publication/DEEP-STRATEGY-RESEARCH-2026-06-20.md` — the confirm-or-deny records strategy and its steel-man (Trust is NOT RTKL-subject; Spotlight PA owns the beat; PrimeCare→Chester is the spine; Gaudenzia double-dip likely a non-story).
> GTD state: `~/.claude/gtd/projects/pa-opioid-settlement.md`. Handoff index: `~/journalism-master/investigations/HANDOFF.md`.

## What this investigation is
An Open the Books accountability investigation into Pennsylvania opioid-settlement spending. A recipient-level "checkbook" of every Trust-approved remediation program with exact dollar amounts, joined to money-in distributions, IRS 990s, federal grants, litigation, and the PA campaign-finance record. The thesis findings: a 20.7% spend-down, $27.6M to the carceral system, and a confirmed donor-to-approver loop (PrimeCare Medical → Chester County commissioners).

## Operating protocol — non-negotiable
**Trustless Journalism Protocol.** Archive every external source to `01-sources-archive/` and hash it (SHA-256) before drawing a figure from it. Never assert a number that doesn't trace to an archived file. Tag anything uncertain `[UNVERIFIED]` in place. When you add a source, append it to `01-sources-archive/MANIFEST.md` (hash) and the relevant `PROVENANCE-*.md` (URL + UTC).

## Where things are
| Folder | What | Edit? |
|---|---|---|
| `00-handoff/` | HTML package (index/one-pager/findings/methodology/archive) + `assets/style.css` | regenerate when findings change |
| `01-sources-archive/` | immutable hashed source pulls + MANIFEST + provenance | append-only; never alter existing files |
| `02-data/` | structured spine: `checkbook.csv` (773 programs), `distributions.csv`, `entities.csv`, `entities_enriched.csv` | derived; regenerate from harness |
| `03-reference/` | join-side: Trust board, county officials, rejected appeals, overdose deaths, vendor principals, donor matches | research outputs |
| `04-analysis/` | computed: by-county, by-org, money-in-vs-out, bucketed, donor evidence, federal awards | regenerate from harness |
| `05-findings/` | `findings-plays-2-4.md` (master narrative) | the working document |
| `06-harness/` | re-runnable query scripts | the tooling |

## Environment (verified)
- Windows + PowerShell + git-bash.
- **Python 3.12.10 IS installed** (with pandas 3.0.3 + openpyxl) but **off-PATH and shadowed by the Microsoft Store stub** — invoke by full path: `C:\Users\brian\AppData\Local\Programs\Python\Python312\python.exe`. The bare `python`/`python3` on PATH is the non-functional Store stub; don't use it.
- **Node v24.16.0 + npm 11.13** at `C:\Program Files\nodejs\node.exe` (also off the default PATH).
- Note on CSVs: program descriptions contain newlines inside quotes, so line-based bash/awk mangles them. pandas (and PowerShell `Import-Csv`) parse correctly — 773 records where `wc -l` shows ~1,174 lines.
- API keys live in a `.env` file at `06-harness/pipeline/` (template: `.env.example`); `config.py` reads it. Missing key -> recorded `[UNVERIFIED]`, never guessed.

## The pipeline (canonical — `06-harness/pipeline/`)
A unified, idempotent Python pipeline replaced the original PowerShell/bash harness. Run everything with the orchestrator:
```
PY="C:\Users\brian\AppData\Local\Programs\Python\Python312\python.exe"
$PY 06-harness/pipeline/run_all.py --dry-run     # show plan + freshness
$PY 06-harness/pipeline/run_all.py               # run only stale stages
$PY 06-harness/pipeline/run_all.py --force       # rebuild everything
$PY 06-harness/pipeline/run_all.py --from match_donors   # run a stage onward
```
Stages (in order), each skipped when outputs are newer than inputs (mtime); `extract_checkbook` also re-triggers on a changed ArcGIS `lastEditDate`:
`extract_checkbook -> extract_distributions -> build_org_map -> resolve_entities -> enrich_entities -> match_donors -> crosscut -> make_findings -> make_sources`

Key pieces:
- `lib/normalize.py` + `reference/org_name_map.csv` (+ hand-verified `org_name_overrides.csv`) — canonical entity names. **This is the join backbone**; PrimeCare's 6 spellings collapse to one ($1.71M consolidated). To merge a new variant, add a row to `org_name_overrides.csv` and re-run from `build_org_map`.
- `enrich_entities.py` — Plays 3-5 across all entities: USASpending (federal, **PA-located + tight name match** to kill name collisions; skips institutions/counties), CourtListener, SAM (key), OpenFEC. Writes `entities_enriched.csv`.
- `match_donors.py` — the self-dealing engine: principals/company names -> PA bulk campaign-finance -> approving officials, flagged `approver_link` only where the recipient holds settlement money in that official's county. Reproduces PrimeCare->Chester ($15,500) from raw data.
- `lib/mhees.py` — 7-axis confidence coding, worst-axis-wins, EJ-1 tier; applied in `make_findings.py`.

## Open follow-ups
1. Confirm Chester commissioners Moskowitz/Maxwell sat through the settlement-approval votes (the one roster fact asserted, not vote-recorded). **IN PROGRESS:** Chester RTKL **RTK-345-2026** filed 2026-06-20 (via the spun-out sibling case `investigations/primecare-chester-donor-loop/`) requests the recorded votes + procurement file; response due ~2026-06-27.
2. Expand `reference/recipient_principals.csv` via Chrome MCP / PA DOS (Cloudflare-gated) — more principals = more donor-match coverage; re-run `--from match_donors`.
3. Add API keys to `.env`, then `run_all.py --from enrich_entities` to fill SAM/OpenFEC (currently `[UNVERIFIED]`).
4. Out-of-state vendors (Biobot MA, LUCEO CO) are excluded by the PA-location federal filter; screen them with a targeted no-location lookup (Biobot's $1.48M NIH grant already confirmed).
5. USASpending overlap test (scope + period) for Gaudenzia; county D&A budget pre/post-2022 supplantation via RTKL.
6. **Board recusal / vote records** — for trustees who fund their own orgs (Fisk/Allegheny DHS $625k, Madden/West Branch SCA $397k): did they vote on or recuse from their own funding? Needs Trust meeting minutes. DEFERRED to a Right-to-Know request via Open the Books. This is the gap between "governance capture" (documented) and provable self-dealing.
7. `alt_funding` supplantation test — 75 programs list other funding alongside settlement money; local data, ready to run.

## Writing
Prose follows the global style rules in `~/.claude/CLAUDE.md` (Pittsburgh Water mode for this material: forensic, facts as evidence, no em-dash clause-joins, no dead words).
