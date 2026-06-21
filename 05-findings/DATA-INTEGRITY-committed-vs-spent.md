# Data-Integrity Correction — Committed vs. Spent

**Date:** 2026-06-20 · Resolves red-team item #1 (the foundation crack). This memo corrects Finding 1 and must propagate to `README.md`, `MASTER-FINDINGS-with-receipts.md`, and the `00-handoff/` HTML before publication.

## The problem
The headline "**$83.7M spent (20.7%), ~$320M idle**" counts only `funds_spent` and ignores the checkbook's `funds_committed` column ($105.5M). Money under contract but not yet disbursed is deployed, not idle.

## The test
Per-program comparison of the two columns (773 programs):
- `funds_spent` total: **$83,655,836**
- `funds_committed` total: **$105,478,409**
- In **119 of 389** programs where both are present, committed is *less* than spent.

Because committed is frequently smaller than spent on the same program, the two are **separate, additive buckets** (spent = disbursed; committed = obligated-not-yet-paid), not a superset. A superset field would never fall below the spent figure.

## The corrected number
| Measure | $ | % of $404.3M in |
|---|---|---|
| Spent only (old headline) | $83.7M | 20.7% |
| Conservative (max of the two per program) | $147.8M | 36.6% |
| **Spent + committed (deployed)** | **$189.1M** | **46.8%** |
| Genuinely idle (additive) | ~$215M | ~53% |

## The base-rate that kills the scandal framing
Johns Hopkins 2024 National Settlement Fund Tracking: jurisdictions nationally had **spent or committed ~$2.7B of $6.5B received (~41%)**, with ~20% of spending untrackable. (Caveat: national figure is cumulative through 2024; PA's $404.3M covers 2023–2025 first-deal distributions. Windows roughly comparable; note the caveat in print.)

**Pennsylvania, measured the same way (spent + committed ÷ received), is at 46.8% — above the ~41% national pace.**

## Implication (acts on Finding 1)
The "PA spent only a fifth and is hoarding $320M" story **does not survive**. PA is deploying settlement money at or above the national rate. Demote the spend-down from lede to context, and state the benchmark in the text. Absolute movement is slow everywhere; that is a national-policy story, not a PA-malfeasance story.

What remains genuinely reportable on pace: specific counties far below the PA mean *after* normalizing for when their money actually arrived (tranche timing), and the gap between dollars deployed and people served. Both need the obligation/tranche data, not the cash-basis snapshot.

## The real spine going forward
The investigation's edge is the **cross-reference layer Spotlight PA's database does not have**: the campaign-finance join (PrimeCare → Chester), the carceral *hardware* subtotal (disaggregated from jail MAT), the supplantation baselines (prior-year budget drops), and the federal Single-Audit overlap. Lead with the joins.

## Still open in the data-integrity pass
- Cross-check our 773-program checkbook against the Spotlight PA spending Google Sheet and paopioidsettlementdata.org for coverage gaps and figure drift.
- Pull per-county tranche/receipt dates to normalize spend-down by months-of-money-in-hand.
- Confirm whether `funds_committed` in the ArcGIS source is defined as remaining obligation or total obligation (one source note would settle the additive-vs-superset question definitively; treat as additive but flag until confirmed).
