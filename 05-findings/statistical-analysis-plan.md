# Statistical Analysis Plan — does PA opioid-settlement spending move overdose mortality?
*Pre-registered design · Brian Nuckols · June 17, 2026 · treat as living doc, lock before estimation*

## 0. Bottom line up front (the pushback)

**We almost certainly cannot prove "more spending → fewer deaths" with this data, and we should not try to.** Five reasons, each fatal on its own:

1. **Spending is not random — it's allocated by need.** PA's 70%-to-counties split is formula-driven (population + burden), so high-death counties get more money. The naive cross-section will show *more spending where more deaths* — a positive correlation that a careless read calls "spending causes deaths." Reverse causation is baked in.
2. **Regression to the mean.** Counties that spiked in 2021 (the peak) mechanically revert. If those same counties got more money (they did — burden-based), RTM will masquerade as a spending effect. Base-year choice alone can flip the sign (demonstrated in §9).
3. **A national shock dwarfs local variation.** The 2022–24 decline is fentanyl-supply and naloxone-driven nationwide. County settlement dollars are a rounding error against that. Signal-to-noise is brutal.
4. **No power.** ~67 counties, only **2–3 post years** (2022–24), 2024 provisional, many counties with counts <5 (suppressed). Even a real effect of plausible size would be undetectable. A null here means "we couldn't see it," not "it isn't there."
5. **The state collects no outcome data**, so every metric below is an outside reconstruction — which is itself the story.

**So the design goal is not a causal headline. It is:** (a) a defensible *descriptive* "performance vs. expectation" measure, (b) honest outlier identification, (c) a *pre-registered, likely-null* causal test with every falsification check attached, and (d) the accountability finding that the state makes evaluation impossible. Lead with (d); present (a)–(c) as "here's the most rigorous look possible, and here's why even this can't settle it."

## 1. Estimand & pre-registered hypotheses

- **Unit:** county × year. **Outcome:** overdose deaths per 100,000 (crude; age-adjusted as robustness). **Exposure:** cumulative settlement $ per capita received/spent through year *t−1* (lagged — money can't affect prior deaths).
- **H1 (primary, directional):** higher lagged per-capita spending → larger reduction in overdose rate *net of the national/secular trend*. Pre-specified one-sided test, α = 0.05, with multiple-testing control.
- **H0:** no association after netting the common time trend and county fixed effects.
- **Pre-register before looking:** the model, the covariates, the lag structure, the outlier rule, and the robustness set. No post-hoc spec selection.

## 2. "Normalize the delta" — the descriptive layer (what you asked for)

Goal: isolate each county's drop *over and above the national norm*, accounting for size.

1. **Rates, not counts.** Deaths ÷ population × 100k (Census county pop by year). Counts alone confound with population.
2. **Expected-counterfactual (shift-share / indirect standardization).** Apply the *statewide-ex-county* percent change to each county's own baseline:
   `expected_rate_{c,2024} = rate_{c,base} × (PA_rate_2024 / PA_rate_base)`.
   Use PA-**excluding-county-c** so a big county doesn't set its own benchmark.
3. **Excess / SMR.** `excess = observed − expected`; or the ratio **SMR = observed / expected** (standardized mortality ratio — the public-health tool literally built for "is this unit doing better/worse than expected for its size"). SMR < 1 = beat the trend; > 1 = lagged it.
4. **Stabilize small counties (critical).** Raw small-county rates are wildly noisy. Apply **empirical-Bayes / hierarchical shrinkage** (Poisson-gamma or a Bayesian hierarchical model) so a county with 8 deaths isn't treated as equal-precision to one with 700. This is the difference between a real outlier and noise.
5. **Base-year sensitivity.** Report excess using base = 2021 (peak), 2019 (pre-COVID), and 2018–19 average. If conclusions flip across bases, say so loudly (they will move — see §9).

## 3. Identify outliers honestly — funnel plots / control charts

Plot **SMR (or excess) vs. county population** with 95% and 99.8% control limits (the standard institutional-performance funnel plot). Counties *outside* the funnel are candidates for "performing beyond what size/noise explains." This correctly widens the bar for small counties and prevents the "tiny county looks amazing/terrible" trap. Only funnel-outliers get named as performance stories — and even then as *associations to investigate*, not verdicts.

## 4. The causal test (run it, expect a null, report it straight)

- **Two-way fixed-effects negative-binomial panel** (counts are overdispersed; NB not OLS), population as `offset(log pop)`:
  `deaths_{c,t} ~ NB(county FE + year FE + β·spend_pc_{c,t−1} + controls)`.
  **County FE** absorb fixed local differences; **year FE absorb the national environment** (this is the "net of the norm" the hypothesis needs). β is the dose-response.
- **Event-study / dynamic spec** to test **pre-trends** — the make-or-break placebo. If high- and low-spend counties were *already* on different trajectories before 2022, the design is dead. Plot lead/lag coefficients.
- **Modern estimators for continuous/staggered timing.** Classic TWFE is biased with heterogeneous, continuously-dosed, differently-timed treatment (Goodman-Bacon; de Chaisemartin–D'Haultfœuille `did_multiplegt`; Callaway–Sant'Anna). Run at least one as robustness.
- **Instrument the endogenous "money spent" with the exogenous "formula allocation."** Distributions are formula-driven (≈ population/burden), program *execution* is a local choice. Allocation → spending → deaths (2SLS). Watch weak-instrument diagnostics; allocation correlates with baseline burden, so this is imperfect.
- **Use the more-identifying variation:** among counties with *similar allocation/burden*, exploit differences in **how fast they spent (spend-down rate)** and **what they spent on (category mix)** — that execution variation is less mechanically tied to need than raw dollars.
- **Inference:** cluster-robust SEs by county; with few clusters/years use **wild-cluster bootstrap**. Consider spatial dependence (neighboring counties share drug supply) — cluster by region or add spatial error.

## 5. Falsification & robustness (this is where credibility is won)

- **Committed-but-unspent placebo:** money *committed* but not yet spent should NOT predict current deaths. If it does, you've found confounding, not effect.
- **Negative-control outcome:** non-overdose mortality (e.g., heart disease) should be unrelated to opioid spending. If it "responds," confounding.
- **Leave-one-out:** drop Allegheny/Philadelphia — do results hinge on one big county?
- **Suppression handling:** treat <5 cells as interval-censored or aggregate to 2-yr windows / regions; don't impute zeros.
- **Provisional-data check:** re-run excluding 2024; the provisional undercount biases every county toward "improved."
- **Multiple testing:** Benjamini-Hochberg across counties/specs; pre-registration over p-hacking.

## 6. Threats-to-validity table

| Threat | Direction of bias | Mitigation |
|---|---|---|
| Need-based allocation (reverse causality) | spuriously *harmful* | year+county FE; IV via formula; execution-variation |
| Regression to the mean | spurious *benefit* for high-base counties | base-year sensitivity; baseline covariate; pre-trend test |
| National secular decline | swamps signal | year FE / net-of-PA-trend; expected-counterfactual |
| Small counts / suppression | noise, false outliers | NB + EB shrinkage; funnel limits; aggregation |
| Provisional 2024 | uniform false "improvement" | drop-2024 robustness; finalize later |
| Ecological inference | over-generalization | frame as county-level association only |
| Low power | false null | report power; don't sell null as "no effect" |

## 7. Power reality check (do first)

Before any estimation, run a **simulation-based power analysis**: given 67 counties, 3 post-years, observed overdispersion, and realistic spending variation, what effect size could we detect at 80% power? Strong prior: only implausibly large effects are detectable. If so, the causal test is reported as *exploratory and underpowered* by design — and the honest deliverable shifts to descriptive + accountability.

## 8. Data still needed

- County population by year (Census PEP/ACS API) — for rates/offset.
- **Allocation** $ by county-year (Trust Payment 3/4/5 xlsx) and **spending/category** (the ArcGIS checkbook) — exposure + instrument.
- Deaths: PA DOH azzc-q64m + CDC VSRR (have); pull age-adjusted if available.
- Optional negative-control mortality (CDC WONDER).

## 9. Illustrative "normalized delta" with data in hand (counts only — NOT a finding)

Quick shift-share on death **counts** (no population yet), base = 2021 peak, statewide ratio 2021→2024 = 3,336/5,356 = **0.623**. Expected_2024 = county_2021 × 0.623; excess = observed − expected (negative = beat the trend):

| County | 2021 | expected 2024 | observed 2024* | excess |
|---|---|---|---|---|
| Allegheny | 717 | 446 | 428 | **−18** (beat) |
| Armstrong | 34 | 21 | 12 | **−9** (beat) |
| Bucks | 168 | 105 | 113 | +8 (lagged) |
| Berks | 132 | 82 | 92 | +10 (lagged) |
| Blair | 48 | 30 | 43 | +13 (lagged) |
| Beaver | 65 | 40 | 58 | **+18** (lagged) |

**Why this is illustrative only:** (1) 2024 is provisional and will rise — every "excess" shifts up; (2) base = 2021 peak maximizes regression-to-the-mean; using 2019 as base changes the ranking; (3) counts not rates (no population); (4) no shrinkage, so small counties (Armstrong) are noise; (5) **no spending merged yet** — this is the *outcome* axis only. It shows the *method* and shows the naive signal is mixed/fragile — exactly why we need §2–§5 before claiming anything.

## 10. Recommended framing for the piece

Lead with the **accountability finding** (state mandates no outcome measurement → this analysis had to be rebuilt from outside data). Present the **SMR/funnel "performance vs. expectation" map** as descriptive — "these counties beat or lagged the statewide trend; here's the spending beside it." Report the causal test **as a pre-registered, underpowered null** with all falsification checks — and say plainly that the data the state chose to collect cannot answer whether the money worked. That sentence is the OTB story, and it survives any adversarial review precisely because it doesn't overclaim.
