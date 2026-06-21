# Spending vs. Performance — PA opioid settlement
*OTB frame · Brian Nuckols · June 17, 2026*
*Performance data: PA DOH "Estimated Drug Overdose Deaths CY 2012–Current, County" (data.pa.gov, azzc-q64m). Spending: PA Opioid Trust + consortium checkbook.*

## Fact-check (performance data verified)

The performance numbers are cross-validated against two independent sources that agree within ~1–2% every year, both confirming **2021 as the peak** (the year before settlement money flowed):

| Year | PA DOH (azzc-q64m) | CDC VSRR (xkb8-kh2a) | Δ |
|---|---|---|---|
| 2019 | 4,483 | 4,444 | +39 |
| 2020 | 5,179 | 5,178 | +1 |
| 2021 | **5,356** | **5,444** | −88 |
| 2022 | 5,165 | 5,212 | −47 |
| 2023 | 4,719 | 4,746 | −27 |
| 2024 | 3,336 | 3,360 | −24 |

Caveats to carry into the copy: (1) **2024 is provisional** (death certificates lag 3–6 months) and will revise upward — state the decline cautiously; (2) PA DOH counts *accidental + undetermined* deaths while CDC counts *all-intent*, which explains the small gaps; (3) do not confuse death-certificate counts with PA's incident-based ODIN figure (~4,703 "overdoses" in 2022) — that's police-reported events, a different metric.

## The frame

Open the Books' "Spending vs. Performance" lens fits this story exactly. We have the spending (settlement dollars in and out) and now the performance (overdose deaths, the outcome the money exists to change). Put them side by side.

## The single sharpest finding (structural)

**Pennsylvania requires recipients to report what they *spent*, not whether it *worked*.** The Trust's reporting tool collects funds spent, funds committed, program type, target population, and a description — but **no outcome or performance metric**. There is no required measure of overdoses averted, people treated to stable recovery, or cost per result. The state tracks the dimes and not the results. That is the "spending vs. performance" story in one line: **PA built a system to account for the money but not to measure whether it saves lives.** (Reality-based, non-partisan, sourced to the Trust's own methodology.)

## Performance — statewide (PA "Any Drug Overdose Deaths")

| Year | Deaths | Note |
|---|---|---|
| 2017 | 5,429 | pre-settlement peak era |
| 2018 | 4,456 | |
| 2019 | 4,483 | |
| 2020 | 5,179 | COVID surge |
| 2021 | 5,356 | **all-time peak** |
| 2022 | 5,165 | settlement money begins flowing |
| 2023 | 4,719 | |
| 2024 | 3,336 | *provisional, as of Oct 2025; will revise up* |

Deaths fell 2022→2024 — but the decline is **national** (fentanyl-supply shifts, naloxone saturation). The honest read: **the settlement era coincides with a falling trend it almost certainly did not cause.** OTB tone = present both series, draw no causal line, and ask the real question: *is the money being spent where it can move the number, and can anyone even tell?*

## Performance — the checkbook counties (deaths, 2019 → 2024)

| County | 2019 | 2021 (peak) | 2023 | 2024* |
|---|---|---|---|---|
| Allegheny | 570 | 717 | 670 | 428 |
| Bucks | 185 | 168 | 132 | 113 |
| Berks | 117 | 132 | 114 | 92 |
| Beaver | 62 | 65 | 67 | 58 |
| Blair | 29 | 48 | 54 | 43 |
| Armstrong | 20 | 34 | 19 | 12 |
| Bedford | — | 20 | 11 | 8 |
| Bradford | 17 | 16 | 18 | 10 |
| Adams | 8 | 17 | 7 | — (suppressed) |

*2024 provisional. Wide county variance — Beaver and Blair are nearly flat while Bucks fell sharply — is itself a story: the same money, very different trajectories.

## The spending-vs-performance tests to run (with the dollar data)

1. **Dollars per overdose death, by county** — the headline metric. Are the hardest-hit counties spending the most, or the least? (Join checkbook $ ÷ deaths.)
2. **Spend trajectory vs. death trajectory** — overlay each county's spending against its death curve. Flag counties spending heavily with flat/rising deaths (e.g., test Beaver, Blair).
3. **Category $ vs. outcome** — do counties weighting treatment/MOUD show different curves than those weighting "infrastructure," admin, or law enforcement? (Descriptive, not causal.)
4. **The accountability gap** — quantify how many programs report *any* outcome measure (expect: ~none), making #1–#3 impossible for the public to do without this kind of outside join.

## Why this is the strongest OTB version

It's reality-based (state's own death data + the entity's own spending), non-partisan (no party owns this), affordability-adjacent (public dollars vs. public results), and it lands a fixable finding: **require outcome reporting and real-time line-item disclosure, so the next $200M+ (Purdue/Sackler) can be judged on performance, not just spent.**

---

## RESULT — spending-vs-performance merge (run 2026-06-17, using repo checkbook)
Merged county spend (04-analysis/analysis_money_in_out.csv) with the EB-shrunk SMR (51 counties, 2019→2023):
- Spearman rho(spend per capita, SMR_eb) = **0.03 (p 0.83)** — essentially NO relationship between how much a county spent per person and whether it beat or lagged the overdose trend. (Negative would have supported "more spending → better outcomes.")
- WLS slope ≈ +0.013 (weighted by expected deaths) — flat/slightly positive, not protective.
- Committed-money placebo rho = −0.175 (p 0.21) — not significant (good; no obvious confounding tell).
- Dollars-per-death ranges hugely (e.g., Delaware ~$42k/death vs Philadelphia ~$16k/death), with no payoff pattern in outcomes.

**Read (honest):** at the county level there is no detectable association between settlement spending intensity and better-than-expected overdose outcomes. This is DESCRIPTIVE and UNDERPOWERED (2-3 post years, need-based allocation, provisional 2024) — not proof the money fails. But combined with the structural finding that the state collects no outcome data, the defensible thesis holds: PA cannot show the money is working, and the one outside test available finds no signal. Files: 04-analysis/smr_spending_performance.csv, smr_spending_input.csv.
