# Claude Code prompt — PA opioid settlement "checkbook" build

Copy everything below the line into Claude Code, run from your `~/investigations/` (or wherever you want the case to live). It assumes your `~/investigator/` toolkit is available.

---

You are building the data spine for an Open the Books investigation into Pennsylvania opioid-settlement spending. Goal: a single, auditable, recipient-level "checkbook" of every Trust-approved remediation program — with exact dollar amounts — then cross-reference every recipient. Work under the Trustless Journalism Protocol: archive + SHA-256 hash every source you pull, never fabricate a number, and mark anything uncertain `[UNVERIFIED]`. Save everything under `./opioid-checkbook/`.

## Task 1 — Extract the full program ledger from the ArcGIS dashboard

The recipient-level data renders through an ESRI ArcGIS dashboard embedded at `https://www.paopioidsettlementdata.org/` (and `/programs`). The dashboard is backed by a public ArcGIS feature service. Get every program row as structured data:

1. Find the dashboard item / feature service:
   - `curl -s https://www.paopioidsettlementdata.org/ | grep -Eoi 'https?://[^"'"'"' ]*arcgis[^"'"'"' ]*'` and the same on `/programs`. Look for an `arcgis.com/apps/dashboards/<itemId>`, a `pennstate.maps.arcgis.com` URL, or an iframe `src`.
   - If you find a dashboard `itemId`, read its config to get the data layers: `https://www.arcgis.com/sharing/rest/content/items/<itemId>/data?f=json` (also try `https://pennstate.maps.arcgis.com/sharing/rest/content/items/<itemId>/data?f=json`). That JSON lists datasource layer item IDs; for each, `…/sharing/rest/content/items/<layerItemId>?f=json` gives the `url` of the FeatureServer.
   - Alternatively, just load the dashboard in a headless fetch and capture any `…/FeatureServer/<n>/query` or `…/MapServer/<n>/query` calls.
2. Inspect the layer: `GET <serviceUrl>/<layerId>?f=json` → note `maxRecordCount` and the field names (program name, managing organization, county, funds spent, funds committed, program type, Exhibit E strategy, start date, duration, alternative funding, description).
3. Pull ALL rows with pagination:
   `GET <serviceUrl>/<layerId>/query?where=1%3D1&outFields=*&f=json&resultRecordCount=<maxRecordCount>&resultOffset=<n>`
   Loop, incrementing `resultOffset`, until `exceededTransferLimit` is false / no more features.
4. Write `opioid-checkbook/checkbook.csv` with one row per program:
   `county, program_name, managing_org, funds_spent, funds_committed, program_type, exhibit_e, start_date, duration, alt_funding, addresses_cooccurring, description, source_layer_url, retrieved_at`
   Also save the raw JSON responses to `opioid-checkbook/raw/` and a `SOURCES.md` with URL + SHA-256 + timestamp for each.

Sanity check: total `funds_spent` should be in the ballpark of the ~$80M reported spent as of Dec 31, 2024. If the service is unreachable, fall back to scraping the program text at `https://www.paopioidsettlementdata.org/programs` (note: that page has org names but NOT dollar amounts) and flag dollars as `[TODO from dashboard]`.

## Task 2 — Add the distribution layer

Download the Trust's annual distribution spreadsheets and parse them to a `distributions.csv` (county/subdivision → amount → year):
- `https://www.paopioidtrust.org/getmedia/d6e77bd2-4019-4619-ab01-b7167fcf33dd/Trust-Payment-3-Revised.xlsx` (2023)
- `https://www.paopioidtrust.org/getmedia/62a2fe40-fbf2-4d4e-b6ef-2c10a01b5275/Trust-Payment-4-Revised.xlsx` (2024)
- `https://www.paopioidtrust.org/getmedia/258ecc86-e412-4d9f-8be3-5570be4d5496/Trust-Payment-5.xlsx` (2025)
This gives the denominator (money in) against the checkbook (money out).

## Task 3 — Resolve every recipient to an entity and run the four plays

Build `opioid-checkbook/entities.csv` of unique `managing_org` values. For each:

1. **Nonprofit scrutiny (990s):** resolve to EIN via ProPublica
   `https://projects.propublica.org/nonprofits/api/v2/search.json?q=<org>` →
   `https://projects.propublica.org/nonprofits/api/v2/organizations/<EIN>.json`.
   Capture latest filing: `totrevenue, totfuncexpns, compnsatncurrofcr, othrsalwages, totnetassetend`. Compute officer-comp-to-revenue and program-expense ratios. Flag outliers.
2. **For-profit flags:** any LLC/Inc with no 990 (e.g. LUCEO IMAGES LLC, BIOBOT ANALYTICS INC, Walk It Out Recovery Services LLC, Reset BC LLC, Freedom Healthcare Services LLC, Special Equestrians, Sweatshirt of Hope, Danny's Ride) → look up PA Dept. of State business registration + officers, and queue for plays below.
3. **Double-dipping:** query USASpending for federal awards to each recipient (same name/UEI) — flag where settlement money funds work already federally grant-funded.
4. **Bad-actor screening:** SAM.gov exclusions + CourtListener for litigation/enforcement.
5. **Self-dealing:** for the for-profit/vendor recipients, check OpenFEC and PA cfreporting.pa.gov for donations from the recipient/its principals to the county commissioners or officials who approved the spending.

Prefer routing 1–5 through my existing toolkit: `cd ~/investigator && python3 -c "from investigate import run_search; …"` ingesting each entity into a case, so results land in the persistent case file with MHEES codes and auto-archived URLs. Use the public APIs directly only as fallback.

## Deliverables (save to `./opioid-checkbook/`)

- `checkbook.csv` — full program ledger with dollar amounts
- `distributions.csv` — money-in by county/year
- `entities.csv` — unique recipients + EIN + 990 metrics + for-profit flag
- `findings.md` — ranked outliers: (a) mission-drift / non-treatment vendors with amounts, (b) high officer-comp nonprofits, (c) double-dippers, (d) any bad-actor or self-dealing hits — each with the exact figure and a source URL
- `SOURCES.md` — URL + SHA-256 + timestamp for every pull

Report back with the top 10 most story-worthy line items (recipient, county, amount, why it's interesting) so I can pick the lede for the Open the Books piece.
