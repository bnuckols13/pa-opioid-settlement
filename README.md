# Pennsylvania Opioid-Settlement Spending — Investigation

An Open the Books accountability investigation built under the Trustless Journalism Protocol. The repository holds a recipient-level "checkbook" of every Trust-approved opioid-remediation program in Pennsylvania, with exact dollar amounts, cross-referenced against money-in distributions, IRS 990s, federal grants, litigation, and the PA campaign-finance record. Every figure traces to a hashed source file; every uncertain claim is tagged `[UNVERIFIED]`.

## Headline finding

County settlement spending shows **no relationship to overdose outcomes**. Ranking the counties by settlement dollars spent per resident against their standardized mortality ratio (overdose deaths shrinkage-adjusted against the statewide-minus-county trend) returns a **Spearman rho of 0.03 (p ≈ 0.83)** — statistically indistinguishable from zero. A negative rho would have supported "more spending, lower mortality"; the data supports nothing of the kind. A committed-money placebo returns rho = −0.175 (p ≈ 0.21), not significant, so no obvious confounding tell. The result is descriptive and underpowered (two to three post-settlement years), so it carries no causal claim.

Supporting context from the spine:
- **$404.3M** distributed to counties (2023–2025); deployed (spent plus committed) = **$189.1M, 46.8%**, above the roughly 41% national pace. The earlier "20.7% spent / $320M idle" framing counted only cash disbursed and does not survive; see [`05-findings/DATA-INTEGRITY-committed-vs-spent.md`](05-findings/DATA-INTEGRITY-committed-vs-spent.md).
- **$27.6M** to prisons, probation, district attorneys, and township police.
- **PrimeCare Medical's** president and COO gave **$15,500** to the two Chester County commissioners who approve the county's settlement spending, while PrimeCare held a **$2.26M** Chester jail-MAT contract.

## Methodology

The standardized-mortality analysis, its assumptions, and its limits are specified in [`05-findings/statistical-analysis-plan.md`](05-findings/statistical-analysis-plan.md). The spending-versus-performance write-up with the full rank table is in [`05-findings/spending-vs-performance.md`](05-findings/spending-vs-performance.md). The master narrative with sourcing for every figure is [`05-findings/MASTER-FINDINGS-with-receipts.md`](05-findings/MASTER-FINDINGS-with-receipts.md).

The SMR engine normalizes each county's overdose deaths against the statewide-excluding-county trend (an expected-counterfactual), applies Poisson funnel control limits and empirical-Bayes shrinkage, then merges spending to compute the Spearman rank correlation and a weighted least-squares slope.

## Data sources

| Source | Identifier | Used for |
|---|---|---|
| PA Opioid Misuse and Addiction Abatement Trust — public checkbook (ArcGIS) | program-level approved spending | the recipient checkbook (`02-data/checkbook.csv`) |
| PA Department of Health — overdose deaths | Open Data PA dataset `azzc-q64m` | county/year death counts (`06-harness/smr/deaths.csv`) |
| CDC — VSRR provisional drug overdose death counts | Socrata `xkb8-kh2a` | provisional/cross-check overdose mortality |
| PA Department of State — Full Campaign Finance Export | annual bulk ZIP, 2022–2025 | donor-to-approver matching (raw files gitignored, see below) |

Federal cross-references (USASpending, SAM.gov, OpenFEC, CourtListener) feed `02-data/entities_enriched.csv` via the pipeline. Chain of custody for all pulls is recorded in [`01-sources-archive/MANIFEST.md`](01-sources-archive/MANIFEST.md) (SHA-256 hashes) and the `PROVENANCE-*.md` files.

## Reproduce

Re-run the SMR spending-versus-performance analysis. The script reads its inputs by relative path, so run it from its own directory:

```bash
# Windows; Python 3.12 lives off-PATH (the bare `python` is the MS Store stub)
PY="C:\Users\brian\AppData\Local\Programs\Python\Python312\python.exe"
cd 06-harness/smr
"$PY" analyze.py
```

This reads `deaths.csv`, `population.csv`, and `spending.csv`, prints the Spearman rho and WLS slope to the console, and writes `results_performance.csv` and `spending_performance.csv`. The full pipeline that rebuilds the data spine (checkbook extraction through donor matching) is documented in [`06-harness/pipeline/README.md`](06-harness/pipeline/README.md); copy `06-harness/pipeline/.env.example` to `.env` and add free API keys before running the enrichment stages.

## Raw bulk files (gitignored)

To keep the repository lean and reproducible rather than a data dump, the large raw source archives are excluded by `.gitignore`. The hashed `MANIFEST.md` and `PROVENANCE-*.md` files are kept, so the chain of custody stays documented. To reconstruct the raw layer:

- **PA campaign-finance bulk exports** (`01-sources-archive/campaign-finance/pacf_20*.zip`): download the annual Full Campaign Finance Export ZIPs for 2022–2025 from the PA Department of State. Schema is in `01-sources-archive/campaign-finance/pacf_readme.txt`.

## Folder map

```
00-handoff/         HTML package + charts + stylesheet
01-sources-archive/ hashed source pulls + MANIFEST + provenance (raw bulk gitignored)
02-data/            checkbook, distributions, entities (+ enriched)
03-reference/       board, officials, appeals, overdose deaths, principals, donor matches
04-analysis/        by-county, by-org, money-in-vs-out, bucketed, donor evidence, SMR
05-findings/        statistical-analysis-plan, spending-vs-performance, master findings
06-harness/         re-runnable pipeline + SMR analysis engine
```

## Integrity

Every external source is archived and SHA-256-hashed before a figure is drawn from it. Verify any source with `sha256sum <file>` against `01-sources-archive/MANIFEST.md`. Agent orientation is in `CLAUDE.md`.

*Generated 2026-06-17 · README updated 2026-06-21 · v1.0.*
