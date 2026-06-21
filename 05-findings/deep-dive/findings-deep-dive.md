# Deep dive — what the unexamined data held

Generated from local data only (no new pulls). These are the seams the first passes left unopened.

## 1. The Trust's own "unusual spending" flags — 18 programs, ~$5.0M spent
The dashboard carries an `unusual_spending_flag` the Trust set itself. Nobody had opened it. The 18 flagged programs, largest first:

| Spent | County | Recipient | Program |
|---:|---|---|---|
| $3,495,105 | Allegheny | Tadiso Inc. | **Jail MAT** |
| $287,925 | Crawford | PrimeCare Medical, Inc. | Medical Asst Treatment at Corrections |
| $262,157 | Cambria | Cambria County Prison | County Prison MAT |
| $200,000 | Indiana | The Brigid House | Recovery Housing |
| $135,342 | Bedford | Bedford County Jail | MAT for Incarcerated |
| $113,942 | Fayette | FC DAC | Warm Hand Off |
| $95,011 | Pike | Pike County Correctional Facility | MAT Program |
| ... | | (11 more, mostly corrections + recovery housing) | |

**The lead:** one program is 70% of the flagged dollars — **Tadiso Inc., $3.5M for "Jail MAT" in Allegheny County**, flagged unusual by the Trust itself. The flags cluster hard on jail/corrections and recovery housing, which reinforces the carceral-spending story from the Trust's own internal judgment.

## 2. Governance capture — the board IS the recipient class
Cross-checking all 13 trustees against the checkbook, the trustees with an operating organization or county all sit on the receiving end:

| Trustee | Affiliation | Settlement money to that org/county |
|---|---|---:|
| Lori Vargo Heffner | Northampton County Council | $2,018,221 (county) |
| Kevin Boozel | Butler County Commissioner | $1,106,595 (county) |
| **Stuart Fisk** | **Allegheny County DHS (opioid-fund manager)** | **$625,007 (his org, 8 programs)** |
| Patrick Fabian | Armstrong County Commissioner | $565,601 (county) |
| **Shea Madden** | **West Branch Drug & Alcohol Commission (ED)** | **$396,653 (her org)** |
| Robert Postal | Mifflin County Commissioner | $175,701 (county) |
| Latika Davis-Jones | DDAP (state agency) | $98,123 |

This is not one bad actor. The body that oversees the money is composed of the people who receive it. Fisk and Madden are the sharpest: they run organizations that directly draw settlement dollars. The remaining caveat is the recusal/vote record (did they vote on their own funding?), which lives in meeting minutes not yet obtained.

## 3. Officer compensation (Play 1 data, finally analyzed)
Comp-to-revenue ratios from the 990s. Calibration matters: a high ratio on a tiny settlement grant is a nonprofit-governance flag, not a settlement scandal. The one where both align:
- **York Opioid Collaborative — 20% officer-comp ratio AND $414,273 in settlement money.** The only high-comp org that is also a high-dollar recipient.
- Photography Without Borders (57%, but only $10k settlement), EquiTeam/equine therapy (32%, $66,792), Noah's House (33%, $50k) — flags, but small settlement exposure.

## 4. The law-enforcement layer — 35 programs, ~$1.5M
Never analyzed as its own category. Mostly DA-run "treatment initiatives," but the pointed items:
- **DARE** — Bensalem Department of Public Safety, $46,221 of opioid-settlement money for the drug-education program decades of research found ineffective.
- Norristown PD "Prevention Program," Middletown Township "opioid awareness" — police-department spending.
- Largest: Lehigh County DA, "Recidivism Reduction (MAT Therapy)," $387,316.

## 5. Supplantation — settlement money stacked on existing budgets (74 programs)
74 programs put settlement dollars on top of other funding: **$7.66M spent (+ $12.05M committed) alongside $38.5M of non-settlement money.** The national settlement requires these dollars to *supplement, not supplant* existing spending.

**Operational red flags (settlement money into salaries/positions that already draw other funding) — 22 programs, $3.0M:**
- **George W. Hill Correctional Facility** (Delaware County's private prison) — $647k settlement for MAT, $852k other.
- **Allentown "Opioid Prevention Manager salary"** — $63k + $67k other; an explicit salary line.
- **Westmoreland "Department of Community Relations"** — $523k into a county department.
- Bucks "Public Defender Social Service" ($97k); Beaver County SCA case management ($316k).

**Settlement as a thin top-up on a large pre-existing budget:**
- **Bucks "24/7 Crisis Stabilization Unit"** — $2.67M settlement inside a $17.5M program.
- Montgomery Mobile Crisis Response ($390k of $7.9M); Bucks Emergency Shelter ($109k of $2.1M).

Calibration: co-funding a genuinely *new* program is permitted. Supplantation is settlement money *replacing* what a county already spent, freeing general funds for other uses. This flags the candidates from the Trust's own data; proving it needs the county-budget pre/post-2022 comparison (RTK territory). Evidence: `deep-dive/05_supplantation_alt_funding.csv`.

## Reframe
The donor trail (PrimeCare → Chester) is real but narrow — vendors donate to county officials as routine business. The harder, cleaner stories the data now supports:
1. **Governance capture** — overseers funding their own organizations (Fisk $625k, Madden $397k).
2. **The Trust's own $5M of self-flagged spending**, led by a single $3.5M Tadiso jail-MAT contract.
3. **DARE and police-department money** inside a $1.5M law-enforcement layer.
4. The macro spine that needs no intent: **$320M undeployed while Lackawanna spends 0.9% against 70 deaths.**
