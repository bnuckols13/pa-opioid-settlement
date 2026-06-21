# Open the Books — PA Opioid Settlement Checkbook
### Smart-investigations approach + first data pull
*Working memo · Brian Nuckols · June 17, 2026*

---

## 1. The method (reproducible, all public data)

**Step 1 — Build the checkbook.** Recipient-level spending comes from the Penn State / Temple / Pitt consortium site `paopioidsettlementdata.org/programs`, which lists every Trust-*approved* remediation program tagged to a **managing organization**, county, Exhibit E category, and target population. The Trust's own site (`paopioidtrust.org/payment-spending-and-reporting`) publishes annual distribution spreadsheets (Trust Payment 3/4/5, 2023–2025). Exact funds-spent / funds-committed per program live in the consortium's **ArcGIS dashboard** (ESRI), backed by a queryable REST feature service.

**Step 2 — Resolve every recipient to an entity ID.** Each managing organization resolves to an IRS EIN via the ProPublica Nonprofit Explorer API (`/api/v2/search.json` → `/organizations/{EIN}.json`), which returns full 990 history.

**Step 3 — Run four cross-reference plays on the entity list:**

1. **Nonprofit scrutiny** — 990 exec comp, revenue, overhead, program ratios, related-party deals (ProPublica API). *Demonstrated below.*
2. **Self-dealing / conflicts** — match recipients & vendors against PA campaign-finance donations to the county officials who approved them (cfreporting.pa.gov + county election bureaus).
3. **Double-dipping** — recipients also pulling federal opioid grants for the same work (USASpending API).
4. **Bad-actor screening** — recipients on SAM.gov exclusions/debarment or with regulatory/legal trouble (SAM, CourtListener).

> Note: Plays 2–4 use APIs that are POST- or key-gated and map cleanly onto Brian's own `~/investigator/` toolkit (OpenFEC, USASpending, SAM, CourtListener already wired). The entity list below is formatted to drop straight into that pipeline.

---

## 2. The emerging hook

The story is **not** the big treatment nonprofits — it's **mission drift in the recipient ledger**: settlement dollars flowing to for-profit LLCs and non-treatment vendors. From just the A–B counties (Adams → Bucks, 126 approved programs, ~70 organizations), the flags include:

- **LUCEO IMAGES LLC** — photography / media shop
- **BIOBOT ANALYTICS INC** — wastewater testing vendor
- **Special Equestrians** — horse / equine therapy
- **Sweatshirt of Hope** — apparel
- **Danny's Ride** — rideshare payments (Lyft/Uber)
- **Walk It Out Recovery Services, LLC**, **Reset BC, LLC**, **Freedom Healthcare Services, LLC (DBA Clear Choices)**, **Ingeniis Coaching**, **ABC Associates**

This is the same energy as the already-reported newsletter and jail-body-scanner examples — but sourced from the recipient ledger itself, which is exactly the OTB "every dime" frame. For-profit LLCs won't appear in 990 data, so they get the campaign-finance / state-registration / SAM treatment (plays 2 & 4).

---

## 3. First data pull — 990 scrutiny (play #1, live)

| Recipient | EIN | Latest FY | Total revenue | Officer comp | Notes |
|---|---|---|---|---|---|
| Gaudenzia Inc (Norristown) | 23-1706895 | FY2023 | $109.7M | **$1.89M** | Largest PA SUD operator; program rev $84.7M; statewide footprint |
| Council on Chemical Abuse (Berks SCA) | 23-1858138 | FY2023 | $10.6M | $207,985 | Berks Single County Authority — pass-through for county D&A money |
| Battelle Memorial Institute | 31-4379427 | — | (research org) | — | Resolves; flagged for context |

*Each row is pulled directly from the org's IRS 990 series via ProPublica; figures are auditable to the filing PDF.*

---

## 4. Recipient checkbook — A–B counties (seed entity list)

Counties covered in this pull: **Adams, Allegheny, Armstrong, Beaver, Bedford, Berks, Blair, Bradford, Bucks** (the programs page paginates; C–Y counties still to pull).

**Government / SCA recipients:** Allegheny County DHS; County of Bucks Human Services; Council on Chemical Abuse (Berks SCA); Armstrong-Indiana-Clarion D&A Commission; Beaver County SCA; Bradford/Sullivan SCA; Blair County D&A Program; Allegheny County Health Department; Berks/Bedford County Jails; Adams County Adult Correctional Complex; Bucks County Coroner's Office.

**Treatment / nonprofit recipients:** Gaudenzia Inc; Caron Treatment Centers; Gateway Rehabilitation Center; Tadiso Inc.; ARC Manor; Drug & Alcohol Services of Beaver Valley; St. Luke's Penn Foundation; White Deer Run of Allenwood; JADE Wellness Center; Berks Counseling Center; Prevention Point Pittsburgh; Treatment Access and Services Center (TASC); Allegheny Singer Research Institute (AHN); University of Pittsburgh Physicians; Community Care Behavioral Health; Reading Hospital Tower Health; Doylestown Health.

**For-profit LLCs / non-treatment vendors (priority flags):** LUCEO IMAGES LLC; BIOBOT ANALYTICS INC; Walk It Out Recovery Services LLC; Reset BC LLC; Freedom Healthcare Services LLC (DBA Clear Choices); Ingeniis Coaching; ABC Associates; Special Equestrians; Sweatshirt of Hope; Danny's Ride; Amos Lemon Burkhart Foundation; Sync Recovery Community; Goodknights Recovery House; David's New Day.

---

## 5. Blocker + next steps

- **Dollar figures need the browser.** Per-program funds-spent/committed live in the ArcGIS dashboard (PSU ArcGIS Online org: `pennstate.maps.arcgis.com`). To capture exact "every dime" numbers I need the **Claude in Chrome extension connected** so I can read the dashboard's network traffic, grab the feature-service query endpoint, and pull all program rows as JSON. No browser is currently connected.
- **Then:** finish C–Y counties → resolve all EINs → run plays 2–4 → rank outliers → draft in OTB house style (real-world hook → "Open the Books compiled… line by line" → named recipients with dollar amounts → conclusion + transparency fix).

---

*Sources: paopioidsettlementdata.org (programs, methods); paopioidtrust.org (distributions); ProPublica Nonprofit Explorer API; PA Open Data Portal; Temple PHLR.*
