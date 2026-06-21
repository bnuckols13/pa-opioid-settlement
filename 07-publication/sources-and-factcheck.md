# Sources & fact-check ledger
*PA opioid settlement investigation · status as of June 17, 2026*
Status key: ✅ verified (2+ or primary source) · ◷ single-source, re-confirm · ⬜ TK (awaiting data)

## Structure & oversight
| Claim | Source | Status |
|---|---|---|
| PA expects ~$2B (some refs $1.5–2.2B) over 18 yrs from 2022 | PA Opioid Trust; paopioidsettlementdata.org; Spotlight PA | ✅ |
| Split: 15% Commonwealth / 70% counties / 15% litigating subdivisions (~85% local) | PA Opioid Trust "Payment, Spending and Reporting" | ✅ |
| Funds must be spent within 18 months unless multi-year capital project | PA Opioid Trust (Exhibit E) | ✅ |
| 13-member Trust board; can withhold/claw back funds | Spotlight PA; Trust site | ✅ |
| Trust ruled outside Right-to-Know Law (OOR 2023; later court order via AG) | Spotlight PA (Jul 2025) | ◷ confirm OOR docket + order |
| Trust met privately / limited public comment | Spotlight PA | ◷ |
| **Reporting tool collects funds spent/committed, program type, target pop — NO outcome metric** | paopioidsettlementdata.org/methods (field list) | ✅ (primary; central finding) |

## Spending / recipients
| Claim | Source | Status |
|---|---|---|
| >$80M reported spent on approved programs through Dec 31 2024 | paopioidsettlementdata.org | ✅ |
| 126 approved programs / ~70 orgs in A–B counties | paopioidsettlementdata.org/programs (parsed) | ✅ (this dataset; statewide TK) |
| Mission-drift recipients: LUCEO IMAGES LLC (Allegheny PE campaign), BIOBOT (Allegheny wastewater), Reset BC LLC / Freedom Healthcare-Clear Choices / ABC Associates (Beaver) | programs page (org+county) | ◷ re-verify each vs county invoices (RTKL) |
| Bucks "mini-grant" recipients (Special Equestrians, Sweatshirt of Hope, etc.) are sub-grants | programs page descriptions | ✅ (frame as structure, not waste) |
| Per-program dollar amounts | ArcGIS dashboard | ⬜ Claude Code |
| Gaudenzia FY23 rev $109.7M, officer comp $1.89M | ProPublica 990 API, EIN 23-1706895 | ✅ |
| Council on Chemical Abuse FY23 rev $10.6M, comp $207,985 | ProPublica, EIN 23-1858138 | ✅ |
| Gateway Rehab officer comp $1.29M→$1.20M→$0.37M (2021-23); +64% rev into 2023 | ProPublica, EIN 25-1204418 | ✅ figures; interpretation TK (Schedule J) |
| Tadiso / Prevention Point financials | ProPublica, EINs 23-7254904 / 25-1852314 | ✅ |

## Performance (overdose deaths)
| Claim | Source | Status |
|---|---|---|
| PA deaths peaked 2021 (PA DOH 5,356 / CDC 5,444), fell 2022-24 | PA DOH azzc-q64m + CDC VSRR xkb8-kh2a | ✅ two independent sources, ~1-2% agreement |
| 2024 figure provisional (3,336 / 3,360), will revise up | PA DOH note; CDC VSRR | ✅ — state cautiously |
| County SMR results (Bucks 0.74 beat; Blair 1.27, Allegheny 1.12, Philadelphia 1.11 lagged — EB-shrunk, 2019→2023) | analyze.py on deaths.csv + population.csv | ✅ reproducible; **descriptive, not causal** |
| Base-year choice flips county rankings (2019 vs 2021 base) | analyze.py (both specs) | ✅ — why we don't overclaim |
| Population denominator fixed at vintage-2021 (no 2022-24 on PA portal) | data.pa.gov hv5f-e4e3 | ✅ caveat noted |
| "4,703 overdoses in 2022" (police-reported ODIN) ≠ death-certificate count | PA DDAP ODIN | ✅ — do NOT conflate |

## Litigation / next wave
| Claim | Source | Status |
|---|---|---|
| Commonwealth Court appeals: Somerset (youth program), Northampton (newsletter), Philadelphia (home-repair, small-biz), Chester (deputy DA) | Spotlight PA (Nov 2024) | ◷ pull current docket status + quotes |
| Purdue/Sackler $7.4B in effect; PA >$200M over 15 yrs; funds ~late 2026 | PA OAG; Spotlight PA | ◷ confirm PA share figure |

## Spending-vs-performance test
| Claim | Source | Status |
|---|---|---|
| Whether $/capita predicts lower SMR | analyze.py spending merge | ⬜ pending spending.csv; **expect underpowered null** |
| Dollars-per-death by county | analyze.py | ⬜ pending dollars |

## Standing rules
- Every cited URL archived (Wayback/SHA-256) per Trustless Protocol before publish.
- One descriptive map (SMR) + spending beside it — no causal language.
- Non-polemic, no partisan attribution (OTB house style).
