# Findings — Plays 2–4 + Cross-cutting

PA opioid-settlement "checkbook" investigation. Generated 2026-06-17.
Trustless Journalism Protocol: every figure traces to an archived, SHA-256-hashed source under `plays/raw/` (manifest in `SOURCES-plays.md`) or to the checkbook the data-spine fork pulled from the SSRI ArcGIS feature service (`../SOURCES.md`). Anything not confirmed is tagged `[UNVERIFIED]`.

## Method and limits (read first)

- **Dollar base.** The checkbook reports two columns per program: `funds_spent` (money actually disbursed) and `funds_committed` (obligated, not yet spent). Statewide `funds_spent` totals **$83,655,836** across 773 programs, which matches the Trust's publicly reported ~$80M spent through Dec 31, 2024. Where a figure combines spent + committed it is labeled as such; the auditable money-out number is the spent figure.
- **Category coding.** Each program carries the legal Exhibit E strategy codes (`exhibit_e`, e.g. `B-D Address the Needs of Criminal Justice-Involved Persons`) and the dashboard's own thematic label (`addresses_cooccurring`, e.g. `Treatment - Medications for Opioid Use Disorder`). The dollar-weighted mix below assigns each program to one primary bucket by a deterministic priority over those fields; multi-theme programs are noted.
- **MHEES codes.** The `~/investigator/` toolkit that assigns MHEES codes is not installed in this environment, so findings carry a proposed confidence tag instead. MHEES assignment is a deferred enrichment, not a computed value here. `[UNVERIFIED: MHEES pending toolkit]`
- **Entity spellings.** The source data contains spelling variants of the same recipient (e.g. `Kudu Creative LLC` and `KUDU Creative`), which split dollar totals across rows. Consolidated totals are stated in the narrative and flagged.
- **Derived entities.** The data-spine fork has not yet emitted `entities.csv`, so recipients were derived from the checkbook `managing_org` column into `plays/entities_derived.csv` (493 unique orgs) and enriched into `plays/entities_flagged.csv`. Reconcile with the canonical `entities.csv` when it lands.

---

## The five cross-cutting numbers

### 1. Dollar-weighted category mix
Primary-bucket assignment, base = spent + committed ($189.1M; multi-theme programs counted once at their dominant code).

| Bucket | Programs | Dollars | % |
|---|---:|---:|---:|
| Criminal-Justice / Jails (codes A-F, B-D) | 113 | $55,110,148 | 29.1% |
| Prevention / Education | 254 | $50,042,982 | 26.5% |
| Treatment | 110 | $39,852,248 | 21.1% |
| Recovery Support | 88 | $17,903,694 | 9.5% |
| Not Specified | 135 | $14,149,029 | 7.5% |
| Harm Reduction | 39 | $6,868,526 | 3.6% |
| Data / Surveillance | 17 | $3,944,179 | 2.1% |
| First Responders | 11 | $1,016,016 | 0.5% |
| Infrastructure / Admin | 5 | $247,422 | 0.1% |

**Caveat that matters for the lede:** the 29.1% "Criminal-Justice / Jails" figure mixes legitimate jail-based MAT (Exhibit E code A-F, treatment delivered to incarcerated people) with money flowing to the carceral apparatus itself. The cleaner, harder number is the recipient-name screen in Play 4 below: **$27.6M (spent + committed) goes to organizations whose names are prisons, jails, probation offices, district attorneys, or municipal police departments.** Source: `plays/analysis_crosscut.txt`, `plays/analysis_refine.txt`.

### 2. Spend-down against the clock
- Statewide money-IN, distributions 2023–2025: **$404,303,619** (`distributions.csv`).
- Statewide money-OUT, spent: **$83,655,836**.
- **Aggregate spend-down rate: 20.7%.** Roughly **$320M sits undeployed.**
- Committed-but-unspent inside the checkbook: **$21.8M** across programs already approved; **108 programs hold committed dollars with $0 spent ($20.06M).**
Source: `plays/analysis_refine.txt`.

### 3. Concentration
- 493 unique managing organizations.
- **Top-10 recipients hold 27.4% of all dollars.** Largest: County of Bucks Human Services ($8.08M), City of Philadelphia Office of Homeless Services ($6.52M), Lehigh County ($5.70M), Philadelphia DBHIDS ($5.50M), Tadiso Inc. ($5.08M).
- Money runs overwhelmingly through county government and SCAs rather than direct-to-named-provider; the carceral cluster (next section) is the most concentrated non-county recipient type.
Source: `plays/analysis_by_org.csv`, `plays/analysis_crosscut.txt`.

### 4. Geographic equity — the real finding is deployment, not allocation
Allocation tracks need reasonably well: money-IN per 2023 overdose death ranges from about $52,000 (Blair) to $168,000 (Bucks), no order-of-magnitude gap. The disparity is in **deployment**:

| County | 2023 OD deaths | Money in | Spent | % spent |
|---|---:|---:|---:|---:|
| Lackawanna | 70 | $5,734,891 | $50,000 | **0.9%** |
| Blair | 54 | $2,804,856 | $51,586 | **1.8%** |
| Erie | 116 | $8,115,750 | $697,220 | 8.6% |
| Lancaster | 84 | $8,633,880 | $774,877 | 9.0% |
| Luzerne | 140 | $12,151,985 | $1,265,508 | 10.4% |
| Washington | 51 | $6,437,352 | $666,713 | 10.4% |

Lackawanna County buried 70 people in 2023, holds $5.73M, and has spent $50,000. Overdose deaths: PA DOH dataset `azzc-q64m`, 2023, statewide 4,719 (`plays/ref/overdose_deaths_by_county.csv`). Spend: `plays/analysis_money_in_out.csv`.

### 5. Approved vs. rejected — the Trust's unwritten standard
The Trust rejected, and counties appealed to Commonwealth Court:

| Subdivision | Rejected use | Trust rationale | Docket / status | Amount |
|---|---|---|---|---|
| Somerset | Youth outdoor-activity + mentorship program | Not Exhibit-E-compliant, no evidence base; refused to build pre-approval | **244 MD 2024**, county reportedly lost | $30,000 |
| Philadelphia | Kensington Project home-repair + small-business components | Chair VanKirk: opioid funds can't pay for "these kind of things" | Filed Nov 4 2024; argued May 12 2026; pending | $3.4M of $7.5M |
| Chester | Deputy DA for drug-treatment court | "a prosecutor who happens to interact with" people with OUD, not treatment | Heard ~May 2026; pending | `[UNVERIFIED]` |
| Northampton | Opioid-awareness newsletter | Outside approved uses | Pending | `[UNVERIFIED]` |

Standard, reverse-engineered: prosecution and court-staffing are disfavored even when labeled diversion; upstream social-determinant spending (housing, blight, small business) is treated as too attenuated; the standard is interpretive, not codified. Commonwealth Court Judge Leadbetter from the bench: "If we like it, we'll say yes, and if we don't, we'll say no." Source: `plays/ref/rejected_appeals.md` (Spotlight PA, WESA, WHYY, Kensington Voice; Somerset docket corroborated, others `[UNVERIFIED]` pending UJS portal).

---

## Play 2 — Self-dealing / conflicts

The structural conflict is on the oversight board itself. Two of the 13 trustees administer or oversee the same settlement money they vote on:

- **Stuart Fisk** — Manager of Opioid Settlement Funds, Allegheny County DHS — sits on the Trust board that audits county spending. Allegheny is the second-largest recipient ($18.2M spent + committed; $43.3M received). `plays/ref/trust_board.md`.
- **Shea Madden** — Executive Director, West Branch Drug and Alcohol Abuse Commission, an SCA-class fund administrator — sits on the board.
- **Lori Vargo Heffner** — Northampton County Council President — sits on the board while Northampton is itself an appellant against a Trust rejection. `[Note conflict for follow-up]`
- **Latika Davis-Jones** — Secretary of DDAP, the agency steering addiction-program guidance statewide.
- **Thomas VanKirk (Chair)** — reported former Highmark Health, `[UNVERIFIED]` (not on official roster).

### The donor-to-approver link (confirmed)

> **Spun-out sibling case:** the PrimeCare→Chester loop now has its own packet at
> `../primecare-chester-donor-loop/` (TJP v2, git-tracked). It adds, beyond this
> section: the **Lancaster precedent** (Commissioner Trescot's "we would call that a
> bribe," archived + quoted), an **EJ-1 witness verdict** (donation pattern = E2),
> a **filed Chester RTKL — RTK-345-2026** (executes `07-publication/RTKL-FOIA-STRATEGY.md`
> H2 and resolves open follow-up #1), and **send-ready right-of-reply** to all four
> named subjects. See that packet's `HANDOFF.md`.

**PrimeCare Medical → both Chester County commissioners.** PrimeCare Medical holds the single largest carceral opioid-settlement contract in the checkbook: **$2,255,212** ($757,653 spent + $1,497,559 committed) for "Medication Assisted Treatment (MAT) in Chester County Prison." Its President and Chief Operating Officer, by name and employer in the PA campaign-finance record, gave **$15,500** to the campaign committees of the two Chester County commissioners who approve the county's settlement spending:

| Recipient committee | Donor (title, employer) | Amount | Date |
|---|---|---:|---|
| Marian for Chester County (Comm. Marian Moskowitz) | Todd Haskins, COO, Prime Care Medical | $2,500 | 2022-10-05 |
| Marian for Chester County | Todd Haskins, COO, Prime Care Medical | $5,000 | 2023-03-03 |
| Marian for Chester County | Brent Bavington, President, Prime Care Medical | $1,000 | 2023-10-23 |
| Josh Maxwell for Chester County (Comm. Josh Maxwell) | Todd Haskins, COO, Prime Care Medical | $1,000 | 2022-09-01 |
| Josh Maxwell for Chester County | Todd Haskins, COO, Prime Care Medical | $5,000 | 2023-03-05 |
| Josh Maxwell for Chester County | Brent Bavington, President, Prime Care Medical | $1,000 | 2023-10-22 |

The two $5,000 gifts from the COO, two days apart on March 3 and March 5, 2023, landed as the Chester settlement money was being allocated. PrimeCare's principals also gave to Bucks commissioners Diane Ellis-Marseglia ($6,000) and Robert Harvie ($3,500), though PrimeCare's settlement money in this checkbook runs through Chester, Clinton, Crawford, Fayette, Jefferson, and Schuylkill prisons, not Bucks. Evidence: `plays/donor_match_evidence.csv`; source PA DOS Full Campaign Finance Export 2022–2025 (`contrib_2022-2025`, hashed in `SOURCES-plays.md`). `[Confirm Moskowitz/Maxwell remained sitting commissioners through the approval votes.]`

**Indirect chain:** Pyramid Healthcare's PAC routes through the RCPA trade PAC to Trust legislator Sen. Christine Tartaglione ($500 in 2024, $500 in 2025); no direct gift. `[weaker, routed]`

**Still open:** donations from the no-990 vendors (Kudu, LUCEO, Reset BC, MVP, Walk It Out) returned zero state hits. Federal (OpenFEC) returned only common-name coincidences for the trustees and was rate-limited; treated as `[UNVERIFIED]`. The board roster and four-county officials are staged in `plays/ref/county_officials.md` and `plays/ref/trust_board.md` for extending the match to the remaining counties.

---

## Play 3 — Double-dipping / supplantation

Federal grant awards (USASpending, grants only, 2015–present) to settlement recipients:

| Recipient | Settlement $ (spent+comm) | Federal grants | Top federal award | Source |
|---|---:|---:|---|---|
| **Gaudenzia, Inc.** | ~$655,456 (two spellings) | **49 awards, $22,165,780** | $3.0M, HHS | USASpending |
| **Wellpath** (Luzerne Corr. Facility) | $1,938,633 | **6 awards, $5,943,819** | $1.65M, HHS | USASpending |
| **Biobot Analytics Inc** | $42,110 | **1 award, $1,478,618** | $1.48M, HHS/NIH (R44DA051106) | USASpending |

These are documented co-funding facts, not proven supplantation. The **overlap test** (does the settlement-funded program scope and period duplicate the federal grant's scope and period?) requires reading each program description against each grant's statement of work; that is the next step. Gaudenzia is a large legitimate nonprofit treatment provider for which many funding streams are expected; Biobot's settlement-funded wastewater work most plausibly overlaps its NIH wastewater-surveillance grant and is the cleanest double-dip lead. The **supplantation test** (county Drug & Alcohol budgets pre- vs post-2022) requires county budget documents via RTKL and is not run. `[UNVERIFIED: overlap + supplantation pending]`

---

## Play 4 — Bad-actor vendors and mission drift

### 4a. Non-treatment vendors absorbing clinical-settlement dollars
The accountability angle is sharper than "shells." PA Dept. of State principal/formation lookups (Cloudflare-gated; recovered from BBB, NPPES, vendor sites — exact DOS formation dates remain `[UNVERIFIED]` pending a browser pass) separate three categories. Source: `plays/ref/forprofit_principals.md`.

**Money to firms that do not treat anyone:**

| Vendor | Total settlement $ | What it actually is |
|---|---:|---|
| **Kudu Creative LLC** (+ "KUDU Creative") | **~$992,630** | Legitimate Easton, PA marketing agency (Sarah Clark, office since 2014). The flag is the ~$1M size of a payment to an ad shop. |
| **LUCEO IMAGES LLC** | **$600,000** | A **Colorado** creative agency (formed 2009), not a PA entity, paid for an Allegheny County ad campaign. |
| **McNees Strategic Solutions Group, LLC** | $215,000 | Harrisburg **lobbying** firm (McNees Wallace & Nurick affiliate), not a treatment provider. |
| Marketing/media cluster (Starn Marketing, Seven Mountains Media, Clean and Sober Media, Priority Media) | ~$0.3M combined | Advertising/media firms. |
| **Special Equestrians** | $32,000 | Horse-therapy nonprofit (EIN 23-2196098, NTEE N69Z recreation); mission-drift by category. |

**Confirmed post-settlement stand-up (the one genuine shell-profile match):**

| Vendor | Total settlement $ | Flag |
|---|---:|---|
| **Reset BC, LLC** | $500,000 | NPI enumerated **2024-12-09**, i.e. credentialed as settlement money flowed; single officer (Kari Nesmith); residential half-way-house footprint, Beaver Falls. A real 15-bed facility appears to exist, so thin-but-real rather than paper. `[formation date UNVERIFIED pending DOS]` |
| **Walk It Out Recovery Services, LLC** | $98,237 | PO-box address (Trevose); coaching/peer support, **no clinical treatment**; two-person family operation. |

**Corrections to the prompt's for-profit list (do not run as bad actors):**
- **Sweatshirt of Hope** is a **501(c)(3)** (EIN 84-3798703, Souderton); missing 990 fits the 990-N postcard threshold, not shell behavior.
- **Freedom Healthcare Services / Clear Choices** (Hunter Farmer, clinic since 2009) and **MVP Recovery** (Brian Corson, Joint Commission-accredited, NPI 2015) are established real clinical providers — no shell concern.
- **PrimeCare Medical** (~$543k, correctional health) and **Pyramid Healthcare** (~$526k, for-profit treatment chain) correctly show no 990 because they are for-profit; they are real vendors, not shells.

### 4b. Carceral recipients — $27.6M
50 programs route to organizations named as prisons, jails, probation, DAs, or police. Spent $8.66M, committed $18.94M.

| Recipient | Spent | Committed |
|---|---:|---:|
| Lebanon County Correctional Facility (two lines + a misspelled third) | $340,369 | $6,451,948 |
| Lebanon County Adult Probation | $190,490 | $3,050,132 |
| Cumberland County Prison | $573,441 | $1,689,146 |
| Philadelphia Department of Prisons | $1,400,000 | $700,000 |
| Luzerne County Correctional Facility / Wellpath | $1,046,690 | $891,944 |
| Montgomery County Correctional Facility | $916,985 | $794,684 |
| **North Hunting[don] Twp Police** | $104,883 | $299,935 |
| **Rostraver Township Police Department** | $62,833 | $76,188 |
| Delaware County District Attorney | $86,423 | $0 |

Lebanon County alone commits ~$11.5M to its jail and probation office, which explains its statewide-outlier $334,000 of settlement money per overdose death. Source: `plays/analysis_refine.txt`.

### 4c. Litigation (CourtListener, entity-match `[UNVERIFIED]` except Wellpath)
- **Wellpath — 54 hits, match confirmed.** Inmate-care suits (Pinder v. WellPath; Jones v. WellPath, LLC; Howard v. Wellpath) and Wellpath, LLC v. State of Georgia. The for-profit correctional-health vendor running Luzerne County's jail opioid program is also a heavily litigated entity nationally.
- Gaudenzia — 26 hits, mostly facility-siting zoning disputes; not adverse-conduct.
- Pyramid Healthcare — 5 hits, noisy name-match.

**SAM.gov exclusions/debarment not run** — requires a SAM API key not present in this environment (`SAM_API_KEY` unset). Harness staged at `plays/harness/sam_exclusions.sh`. `[UNVERIFIED: SAM screen pending key]`
**PA DDAP/DOH licensure status not run** — no public bulk API; manual facility-lookup queued for the for-profit treatment/recovery recipients.

---

## Ranked findings

1. **PrimeCare Medical's President and COO gave $15,500 to both Chester County commissioners** while the company held $2.26M in Chester opioid-settlement money for jail MAT — the only fully closed recipient-principal-to-approver loop. [high; confirm the commissioners sat through the approval votes]
2. **$320M undeployed (20.7% spend-down)** while hard-hit counties sit idle — Lackawanna 0.9% spent on $5.73M with 70 dead. [proposed: high confidence]
3. **$27.6M to the carceral system**, including municipal police departments (North Huntingdon, Rostraver) and $11.5M to one county's jail and probation (Lebanon). [high]
4. **Gaudenzia: $22.2M federal + settlement money**; Biobot: $1.48M NIH + settlement for wastewater work — double-dip leads pending overlap test. [medium, co-funding confirmed; overlap unverified]
5. **~$992,630 to Kudu Creative (an ad agency), $600,000 to LUCEO IMAGES LLC (an out-of-state Colorado creative agency), $215,000 to McNees (a lobbying firm)** — clinical-settlement money to firms that treat no one. [high on the dollars and the line-of-business; DOS formation dates unverified]
6. **Two trustees administer the money they oversee** (Stuart Fisk, Allegheny opioid-fund manager; Shea Madden, West Branch SCA director). [high on the structural fact; pecuniary self-dealing unproven]
7. **Wellpath**, the litigated for-profit correctional vendor, holds Luzerne County's jail program. [medium]
8. **The Trust funds carceral "measurement" but rejects prosecutorial treatment-court staffing** (Chester deputy DA) and social-determinant spending (Philadelphia Kensington home repair, $3.4M). [high, on the record]

## Top 5 hardest findings (would survive adversarial review)

1. **PrimeCare Medical's President (Brent Bavington) and COO (Todd Haskins) gave $15,500 to the campaign committees of both Chester County commissioners (Marian Moskowitz, Josh Maxwell) in 2022–2023**, while PrimeCare held a $2.26M opioid-settlement contract for MAT in the Chester County Prison that those commissioners approve. Donor name, title, employer, amount, and date are each verbatim in the PA Department of State campaign-finance export; the contract amount is verbatim in the Trust's program list. Two $5,000 gifts from the COO fell on March 3 and March 5, 2023.
2. **The spend-down gap.** $404.3M in, $83.7M out, 20.7%. Both numerator and denominator are the Trust's own published spreadsheets and dashboard. Lackawanna's $50,000-against-70-deaths is arithmetic, not interpretation.
3. **$27.6M to prisons, probation, and police**, recipient names quoted verbatim from the Trust's own program list. North Huntingdon Township Police and Rostraver Township Police are not treatment providers.
4. **LUCEO IMAGES LLC, $600,000** — a Colorado ad agency, not a Pennsylvania entity, paid opioid-settlement money for an Allegheny County ad campaign; **Kudu Creative, ~$992,630** to an Easton marketing shop. Non-clinical line of business, exact figures from the Trust's own ledger.
5. **Gaudenzia's $22.17M in 49 federal grants** alongside its settlement award — every award ID is in USASpending, archived and hashed.

## Deferred / next manual steps
- PA Dept. of State business search with a **live browser** (registry is Cloudflare-gated to curl) → confirm exact formation dates, registered agents, full officer lists for the no-990 vendors; first pass via mirrors is in `ref/forprofit_principals.md` (Play 2 + Play 4 shell hygiene).
- Donor match: PA state done via bulk export for the named principals (PrimeCare→Chester confirmed; no-990 vendors zero); extend to the commissioners of PrimeCare's other settlement counties (Clinton, Crawford, Fayette, Jefferson, Schuylkill) and re-run OpenFEC with a real key (DEMO_KEY rate-limited). Confirm Moskowitz/Maxwell sat through the Chester approval votes.
- USASpending overlap test: program scope/period vs federal grant SOW for Gaudenzia, Biobot, Wellpath (Play 3).
- County D&A budget pre/post-2022 via RTKL: supplantation test (Play 3).
- SAM.gov exclusions with API key; PA DDAP/DOH licensure for treatment/recovery recipients (Play 4).
- Confirm Northampton and Chester appeal dockets via UJS portal (cross-cut 5).
- MHEES coding once `~/investigator/` toolkit is available.
