# PA Opioid Settlement Investigation — Publication Package
*For Open the Books · Brian Nuckols · assembled June 17, 2026*

## The story in one paragraph
Pennsylvania is distributing ~$2 billion in opioid settlement money, ~85% of it through 67 counties, under a state Trust that is exempt from the open-records law and that **requires recipients to report what they spent but not whether it worked.** Open the Books rebuilt the missing accountability layer from outside data: a line-by-line "checkbook" of recipients (including for-profit LLCs and non-treatment vendors), a 990 scrutiny pass, and a spending-vs-performance analysis against overdose deaths. The defensible finding is not "the money failed" — it's that **the state built a system to track the dimes but not the results, so no one can tell.**

## The narrative spine (lead → kicker)
1. **Lede** — a concrete mission-drift line item (e.g., settlement $ to a media/photography LLC or a for-profit half-way house).
2. **The checkbook** — "Open the Books compiled PA's opioid spending line by line," named recipients + dollars.
3. **The structure & oversight gap** — 15/70/15 split, 18-month clock, Trust exempt from Right-to-Know.
4. **Spending vs. performance** — deaths peaked 2021 (pre-settlement); the decline is national; county outcomes diverge wildly; **the state mandates no outcome measurement.**
5. **The fights** — Commonwealth Court appeals reveal the Trust's unwritten standard.
6. **Conclusion + fix** — require outcome reporting + real-time line-item disclosure before the next $200M+ (Purdue/Sackler) arrives.

## Asset map
**Story drafts (docx, ../)**
- `1_Pitch_and_Outline_PA_Opioid_Settlement.docx` — ready-to-send pitch + outline
- `3_First_Draft_PA_Opioid_Settlement.docx` — v1 narrative draft
- `4_OTB_Opioid_Checkbook_DRAFT_Scaffold.docx` — house-style scaffold, [TK] dollar slots ← **primary draft**
- `4_Open_the_Books_Style_Guide.docx` — house-style cheat sheet
- `2_Reporting_Plan_PA_Opioid_Settlement.docx` — reporting plan

**Analysis & data (data/)**
- `analyze.py` — performance engine: rates, expected-counterfactual, SMR, EB shrinkage, Poisson funnel, + spending merge (auto-runs when spending.csv present)
- `deaths.csv` (PA DOH, 2012-24) · `population.csv` (vintage 2021) · `results_performance.csv` (52-county SMR table) · `spending_template.csv` (to fill from checkbook)

**Charts (charts/)**
- `opioid_charts.html` — 4 visuals: statewide deaths (2 sources), county trajectories indexed to 2021, SMR funnel, county SMR map

**Methods & process (../)**
- `Opioid_Statistical_Analysis_Plan.md` — pre-registered SAP + pushback
- `Opioid_Spending_vs_Performance.md` — frame + fact-check table + the no-outcome finding
- `Opioid_990_and_Category_Analysis.md` — 990 scrutiny + category mix
- `CLAUDE_CODE_PROMPT_opioid_checkbook.md` + `CLAUDE_CODE_plays_2-4_methodology.md` — data-pull + cross-reference specs
- `5_OTB_Opioid_RTKL_Requests.docx` — county records requests
- `Sources_and_FactCheck.md` — claim-by-claim ledger

## Status
| Layer | State |
|---|---|
| Performance (deaths, rates, SMR, funnel, map) | ✅ built + fact-checked vs CDC |
| 990 scrutiny (nonprofit recipients) | ✅ live for major recipients |
| Recipient checkbook (orgs, A–B counties) | ⬜ partial — needs ArcGIS dollars (Claude Code) |
| Spending dollars (per county/program) | ⬜ **blocking** — Claude Code prompt ready |
| Plays 2–4 (self-dealing/double-dip/bad-actor) | ⬜ spec'd for Claude Code |
| Charts | ✅ death + funnel + map; dollars-per-death pending $ |

## Blocking item
Everything dollar-denominated waits on the **ArcGIS checkbook pull** (run `CLAUDE_CODE_PROMPT_opioid_checkbook.md`). When `spending.csv` lands: drop it in `data/`, re-run `analyze.py` → produces `spending_performance.csv` (dollars-per-death + spending-vs-SMR test), then fill the [TK] dollar slots in the scaffold.

## Pre-publication checklist
- [ ] Confirm OTB rate/terms in writing (Chris Neefus)
- [ ] Merge spending → dollars-per-death + spending-vs-SMR (expect underpowered null — report straight)
- [ ] Re-verify each flagged for-profit/line-item against primary records (don't rely on dashboard alone)
- [ ] Current Commonwealth Court docket status (Somerset/Northampton/Philadelphia/Chester)
- [ ] Right-of-reply: Trust, named counties, flagged recipients
- [ ] RTKL filings out (route via PNA's Melissa Melewsky)
- [ ] Final read against `Sources_and_FactCheck.md`; archive every URL (Trustless Protocol)
- [ ] Caveats locked: 2024 provisional; SMR descriptive not causal; fixed-2021 population denominator
