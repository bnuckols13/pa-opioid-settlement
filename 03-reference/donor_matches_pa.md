# PA Campaign-Finance Donor Matching — Opioid-Settlement Self-Dealing Check

**Investigation:** Did PA opioid-settlement recipients (or their principals) donate to the county officials / state legislators / Trust members who approve or oversee their funding?

**Data source:** Pennsylvania Department of State **Full Campaign Finance Export** bulk files (annual ZIPs), years **2022, 2023, 2024, 2025**. The methodology-blocked cfreporting.pa.gov portal was NOT used.

**Files actually covered:** `contrib_2022.txt`, `contrib_2023.txt`, `contrib_2024.txt`, `contrib_2025.txt` (each ~205–239 MB, comma-delimited, header row present). Recipient/committee names resolved by joining the `FilerID` field to the matching `filer_YYYY.txt`.

**Method:** Each contributor name / company was searched case-insensitively across all four contribution files. Substring noise (e.g. "Rhinesmith" matching "Nesmith") was filtered by inspecting the quoted CONTRIBUTOR and ENAME (employer) fields. Approver committees were located in the filer files first, then their `FilerID` was searched in the contribution files for opioid-recipient contributors.

**Date generated:** 2026-06-17 (UTC). **Trustless Protocol:** every source archived + hashed; no fabricated figures; ambiguous common-name matches tagged `[UNVERIFIED]`.

---

## 1. Contribution hits

### 1a. CONFIRMED recipient-principal → approver / overseer donations

PrimeCare Medical (Harrisburg) is a correctional-healthcare vendor whose **county-jail contracts are funded from opioid-settlement proceeds** in multiple PA counties, and which historically operated the **Bucks County** jail (see Sources). Its principals — **Brent Bavington** (President/CEO), **Todd W. Haskins** (COO), **Thomas Weber** (owner) — are recurring political donors. The following recipients are on the investigation's approver/oversight list (county commissioners who approve / oversee opioid-settlement spending, and one Trust legislator):

| Contributor | Employer | Amount | Date | Recipient committee (FilerID) | Approver link? Which official |
|---|---|---|---|---|---|
| Brent Bavington | Primecare | $1,000 | 2022-05-19 | Friends of Diane Marseglia (20170262) | **Y — Bucks Commissioner Diane Ellis-Marseglia** |
| Todd W. Haskins | Prime Care Medical | $5,000 | 2022-11-10 | Friends of Diane Marseglia (20170262) | **Y — Bucks Commissioner Diane Ellis-Marseglia** |
| Todd W. Haskins | Prime Care Medical | $2,500 | 2023-03-17 | Friends of Bob Harvie (20180370) | **Y — Bucks Commissioner Robert Harvie** |
| Brent Bavington | Prime Care | $1,000 | 2024-08-30 | Friends of Bob Harvie (20180370) | **Y — Bucks Commissioner Robert Harvie** |
| Brent Bavington | PrimeCare Medical | $1,000 | 2025-04-15 | Leinbach for Commissioner (20250319) | **Y — Berks Commissioner Christian Leinbach** |
| Todd Haskins | Prime Care Medical Inc. | $3,000 | 2025-08-21 | Leinbach for Commissioner (20250319) | **Y — Berks Commissioner Christian Leinbach** |
| Todd Haskins | PrimeCare Medical Inc | $1,000 | 2025-07-28 | Rivera for Comissioner (20250313) | **Y — Berks Commissioner Michael Rivera** |

### 1b. Indirect chain: opioid vendor PAC → trade PAC → Trust legislator

Pyramid Healthcare (Altoona) is a named PA opioid-settlement provider. Its principals and PAC give to **RCPA-PAC** (Rehabilitation & Community Providers Association PAC), which in turn donates to a named Trust legislator.

| Contributor | Employer | Amount | Date | Recipient committee (FilerID) | Approver link? |
|---|---|---|---|---|---|
| Pyramid Healthcare PAC | (PAC) | $250 | 2023-12-22 | RCPA-PAC (20130206) | RCPA-PAC is an intermediary, not an approver |
| Pyramid Healthcare PAC | (PAC) | $250 | 2024-10-08 | RCPA-PAC (20130206) | " |
| Pyramid Healthcare PAC | Pyramid Healthcare | $1,000 | 2025-09-05 | RCPA-PAC (20130206) | " |
| RCPA PAC | — | $500 | 2024-05-02 | Tartaglione, Christine Friends To Elect (9200098) | **Y (one step removed) — Trust legislator Sen. Christine Tartaglione** |
| RCPA PAC | — | $500 | 2025-05-08 | Tartaglione, Christine Friends To Elect (9200098) | **Y (one step removed) — Sen. Christine Tartaglione** |

Pyramid Healthcare money reaches Sen. Tartaglione only through RCPA-PAC; there is **no direct** Pyramid-to-Tartaglione contribution in the data. Treat as an indirect / laundered-through-PAC link, not a direct recipient→approver gift.

### 1c. Other opioid-recipient (PrimeCare / Gaudenzia / Pyramid) contributions — recipients NOT on the approver list

These are real contributions from in-scope companies/principals, but the recipient committees are not on the approver/oversight list. Recorded for completeness.

| Contributor | Employer | Amount | Date | Recipient committee (FilerID) |
|---|---|---|---|---|
| Todd Haskins / Bavington / Weber | PrimeCare Medical | $750–$12,000 (multiple) | 2022–2025 | Pennsylvanians for Good Government (20150139); Friends of Randy Phiel for Comm (20150232); Wheeler for PA (20170371); Friends of Fran Chardo (20180079); Marian for Chester County (20190320); Josh Maxwell for Chester County (20200119); Friends of Ray D'Agostino (20200409); Friends of Pries & Saylor (20220312); Civil Solutions PAC (20220598); Citizens for Joshua Kail (20170123); Success with Scott (20240497); Dauphin County Republican Committee (7900238); Chester County Democratic Committee (8900001); Banks Channel PAC (20160311); Friends of Scott Martin (2011150); Friends of Vincent A. Vicites (2002203); Hartwick (2010384); Warner (20140201); Friends of Nicole Forzato for Judge (20220615); Sierra Schaller-Mahl ("Prime Care Providers") → Friends of Doug Mastriano (20190138) |
| Dale Klatzker (CEO) | Gaudenzia | $500–$1,000 | 2022 | Citizens for Hughes (9200339); Shapiro for Pennsylvania (20160016) |
| Cheryl Dondero / Pat McKernan | Gaudenzia | $500 each | 2024 | Shapiro for Pennsylvania (20160016) |
| David Slinger | Gaudenzia Inc. | $100 (x3) | 2025 | Democratic Governors Association - PA (2002268) |
| Jonathan Wolf / Adrienne Wolf (CEO) | Pyramid Healthcare | $500–$1,000 | 2022, 2025 | Shapiro for Pennsylvania (20160016); Friends of Jim Gregory (20180045) |
| Collan Rosier (VP Gov. Rel.) | Pyramid HealthCare Inc. | $250 | 2022 | RCPA-PAC (20130206) |
| Timothy Miller | Pyramid Health Care | $25 (x3) | 2022 | Friends of Doug Mastriano (20190138) |
| Jonathan E Wolf (CEO) | Pyramid Healthcare | $500 | 2023 | Consiglio for Judge Committee (20220594) |
| Jason Hendricks (CEO) | Pyramid Healthcare | $1,000 | 2025 | RCPA-PAC (20130206) |
| Sarah R. Deutchman | Pyramid Healthcare | $3,500 | 2025 | Friends of Paul Litwin (20250051) |

---

## 2. No-match (zero confirmed hits)

Searched across all four years; either zero rows or only unrelated common-name/substring coincidences:

- **Kari Nesmith (Reset BC LLC)** — zero hits. ("Nesmith" only matched unrelated "Rhinesmith" etc.)
- **Reset BC** — zero.
- **Kudu / Kudu Creative** — zero. (No "kudu" string anywhere in CONTRIBUTOR or ENAME.)
- **Sarah Clark (Kudu Creative)** — name appears (small donors in Cornwall/Camp Hill PA), but **no Kudu employer and no opioid linkage**. `[UNVERIFIED]` — common name, not tied to the recipient.
- **Hunter Farmer (Freedom Healthcare / Clear Choices)** — zero exact hits. No "Freedom Healthcare" donor; "Clear Choice Enterprises" exists but is unrelated to the named entity and not tied to Hunter Farmer.
- **Brian Corson (MVP Recovery)** — zero exact "Brian Corson" hits. Other Corsons exist (unrelated) `[UNVERIFIED]`.
- **Robert Diaz / Katherine Lloyd Diaz (Walk It Out Recovery)** — name coincidences only: a "Robert Diaz" lawyer at National CORE in Upland CA; "Katherine Diaz" teacher in Lancaster CA; "Katherine E Collado-Diaz" realtor in Reading PA. **None linked to Walk It Out Recovery.** `[UNVERIFIED]` — common names, no entity match. No "Walk It Out" string anywhere.
- **LUCEO** — zero.
- **Tadiso** — zero.
- **Wellpath** — zero (no "wellpath" string in any contribution file 2022–2025).
- **MVP Recovery** — zero. ("MVP PA PAC" exists but is a Northampton, **Massachusetts** PAC — unrelated to MVP Recovery; `[UNVERIFIED]`/false match. "MVP Interiors" also unrelated.)

---

## 3. Approver / overseer committees located (for the record)

Found as filers; cross-referenced for opioid-recipient contributions (results in §1):

| Official | Committee (FilerID) |
|---|---|
| Sen. Christine Tartaglione (Trust legislator) | Tartaglione, Christine Friends To Elect (9200098); candidate rec 2022C0940 — **RCPA PAC link confirmed** |
| Rep. Danielle Friel Otten (Trust legislator) | Friel Otten committee (20180061); 2022C0557; 2024C0188 — no opioid-recipient hit |
| Sen. Dawn Keefer (Trust legislator) | Keefer Wetzel (20160003); 2022C0969; 2024C0239 — no opioid-recipient hit |
| Rep. Jamie Flick (Trust legislator) | Friends of Jamie Flick (20220134); 2022C1025; 2024C0229 — no opioid-recipient hit |
| Sara Innamorato (Allegheny) | Friends of Sara Innamorato (20170242); 2022C1462 — no opioid-recipient hit |
| Tony Amadio (Beaver) | Amadio for Commissioner (20220638) — no opioid-recipient hit |
| Diane Ellis-Marseglia (Bucks) | Friends of Diane Marseglia (20170262) — **PrimeCare link confirmed** |
| Robert Harvie (Bucks) | Friends of Bob Harvie (20180370) — **PrimeCare link confirmed** |
| Gene DiGirolamo (Bucks) | Only "Committee to Elect Joseph DiGirolamo" (20110255, Bensalem) found — **different person (Joseph, not Gene)**; `[UNVERIFIED]`, no Gene DiGirolamo committee located; no opioid-recipient hit |
| Christian Leinbach (Berks) | Leinbach for Commissioner (20250319) — **PrimeCare link confirmed** |
| Michael Rivera (Berks) | Rivera for Comissioner (20250313, Reading) — **PrimeCare link confirmed** (committee city Reading = Berks; Berks commissioners confirmed as Leinbach, Rivera, Santoni) |
| Dante Santoni (Berks) | Santoni for Commissioner (20240385) — 1 contribution row only, no opioid-recipient hit |

**Not located as filers** (no campaign committee found in 2022–2025 export): Beaver commissioners **Daniel Camp** and **Jack Manning** (no clear committee; "Camp"/"Manning" returned only unrelated PACs).

---

## 4. Sources (archived + hashed)

All files stored under `~/opioid-checkbook/plays/raw/`. SHA-256 + retrieval UTC:

| File / URL | sha256 | retrieved (UTC) |
|---|---|---|
| https://www.pa.gov/agencies/dos/resources/voting-and-elections-resources/campaign-finance-data.html (export landing page → `pacf_export_page.html`) | f9022d7d1f44dbe9bd205b6dbc3e91a829b2d2d9faa5e52582454a5319fb3d88 | 2026-06-17T23:01:30Z |
| https://www.pa.gov/content/dam/copapwp-pagov/en/dos/resources/voting-and-elections/campaign-finance/campaign-finance-data/readme-cf-data.txt (`pacf_readme.txt`) | 10c5a611c2bfa343092a36097d36d52368d7c62197e24cf1275ac01ffb8501c2 | 2026-06-17T22:54:39Z |
| https://www.pa.gov/content/dam/copapwp-pagov/en/dos/resources/voting-and-elections/campaign-finance/campaign-finance-data/2022.zip (`pacf_2022.zip`) | 00f3b7545a29c249cc6bf84896145fdabc9aab221ab572e062847a9a5d389ed2 | 2026-06-17T22:54:49Z |
| https://www.pa.gov/content/dam/copapwp-pagov/en/dos/resources/voting-and-elections/campaign-finance/campaign-finance-data/2023.zip (`pacf_2023.zip`) | 182a89e8926b2af65cc5def0032ff486906f088ffb412f7b74e479cd37aad7e4 | 2026-06-17T22:54:51Z |
| https://www.pa.gov/content/dam/copapwp-pagov/en/dos/resources/voting-and-elections/campaign-finance/campaign-finance-data/2024.zip (`pacf_2024.zip`) | 772452c8b85fb19369e0059911e7ec5e2db0608253cc4a76ba3f51d41f4273c9 | 2026-06-17T22:54:52Z |
| https://www.pa.gov/content/dam/copapwp-pagov/en/dos/resources/voting-and-elections/campaign-finance/campaign-finance-data/2025.zip (`pacf_2025.zip`) | 35544460636725822d9d85d6ea1816f37a9d8a7a9df0060ed7d503ec819ce256 | 2026-06-17T22:54:53Z |

**Corroborating context (not primary campaign-finance data; web search, not archived as files):**
- Prison Legal News, "Pennsylvania County Renews $8 Million Contract with PrimeCare Despite Settlements" (Feb 2026) — PrimeCare jail contracts.
- CitizenPortal.ai — Lebanon County commissioners authorized PrimeCare MAT induction funded from county opioid-settlement proceeds ($150k/yr x 13 yrs).
- WFMZ / berkspa.gov — Berks County commissioners confirmed as Christian Leinbach, Michael Rivera, Dante Santoni Jr.; oversee opioid-settlement spending via Council on Chemical Abuse (COCA).

---

## 5. Caveats

- PrimeCare's opioid-settlement-recipient status is established by reporting that PA counties fund PrimeCare jail-MAT contracts with settlement money; the campaign-finance export itself only proves the **donations**, not the contract approvals. The contract-side link should be confirmed against each county's settlement-spend ledger before publication.
- The Rivera→Berks identification rests on committee city (Reading) and the confirmed Berks commissioner roster; the filer record does not spell out "Michael." Treat first-name as `[UNVERIFIED]` pending the committee's candidate-affiliation record.
- Bucks Commissioner **Gene** DiGirolamo: no campaign committee found in the export under that name; the only DiGirolamo committee is "Joseph DiGirolamo." Do not conflate.
- Dollar amounts are CONTAMT1 from the contribution rows as filed; some rows carry malformed/duplicated name fields (e.g. "TODD W. HASKINS THOMAS WEBER BRENT W BAVINGTON") reflecting joint filer entries.
