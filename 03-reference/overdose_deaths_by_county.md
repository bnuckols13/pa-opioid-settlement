# PA Drug Overdose Deaths by County — Denominator Dataset

**Purpose:** Denominator for cross-cutting analysis #4 ("geographic equity"): settlement dollars per overdose death by county.

## Dataset

- **Source:** PA Open Data Portal (Socrata), dataset *"Estimated Drug Overdose Deaths CY 2012-Current County Health"*, resource id `azzc-q64m`, published by the PA Department of Health.
- **Measure:** "Any Drug Overdose Deaths" — estimated accidental and undetermined drug overdose deaths, by county of residence, derived from death certificates (Bureau of Health Statistics and Registries) plus coroner/medical examiner records.
- **Year used:** **2023** (most recent full / finalized year). The dataset also contains 2024, but 2024 is provisional and incomplete ("2024 data as of October 2025; finalized death certificates often delayed 3-6 months"; statewide 2024 = 3,336 and still rising), so 2023 is the correct denominator year.
- **Coverage:** 67 PA counties + 1 statewide "Pennsylvania" row, for each year 2012-2024.
- **Rate per 100,000:** NOT present in this source dataset. Not computed here because the Census population API now requires an API key and no population figure should be fabricated under Trustless Protocol. A published age-adjusted county rate exists separately (PA Healthy People SU-03 / IVP-20) but is a **3-year pooled (2021-2023), age-adjusted** figure, not single-year 2023, so it is not directly joinable to these counts. See Sources for that reference. **[UNVERIFIED] rate_per_100k left blank in the normalized CSV.**

## Key figures (2023)

- **Statewide total PA overdose deaths, 2023: 4,719** (matches the PA DOH public figure of 4,719 reported for 2023).
- Prior year for comparison: 2022 statewide = **5,165** (also in dataset).
- Sum of the 67 individual county counts = 4,703; the 16-death gap vs. the 4,719 statewide figure is attributable to the 7 suppressed counties (each 1-5 deaths, masked) plus residence/rounding reconciliation.
- **Suppressed counties (count 1-5, not displayed):** Cameron, Juniata, McKean, Perry, Potter, Union, Wyoming. These appear with blank `deaths` in the CSV. [UNVERIFIED exact values — suppressed at source.]

## Top 10 counties by overdose death count, 2023

| Rank | County | Deaths (2023) |
|-----:|--------|--------------:|
| 1 | Philadelphia | 1,315 |
| 2 | Allegheny | 670 |
| 3 | Montgomery | 178 |
| 4 | Delaware | 170 |
| 5 | Lehigh | 146 |
| 6 | Luzerne | 140 |
| 7 | York | 134 |
| 8 | Bucks | 132 |
| 9 | Erie | 116 |
| 10 | Dauphin | 116 |

(Erie and Dauphin tie at 116.)

## Method / notes

- CSV pulled directly via Socrata SODA endpoint: `https://data.pa.gov/resource/azzc-q64m.csv?$limit=50000` (885 rows = 13 years x 68 entities + header).
- Field `count` (column 2) is the death count; field `year` (column 3); field `county` (column 1). Parsing verified against the published statewide 2023 = 4,719.
- Normalized output written to `ref/overdose_deaths_by_county.csv` with columns: `county,year,deaths,rate_per_100k,source_url` (2023 only, sorted by deaths descending, statewide "Pennsylvania" row retained at top).

## Sources

| URL | sha256 | retrieved_utc |
|-----|--------|---------------|
| https://data.pa.gov/resource/azzc-q64m.csv?$limit=50000 | b51ce97334ae8f1c5c6b502d3c2e81a9ef39cfea113521c485b1eabe2030c319 | 2026-06-17T22:27:03Z |
| https://api.us.socrata.com/api/catalog/v1?domains=data.pa.gov&q=overdose%20death&limit=40 | 62453204551d388231735e31b2ec6dd72c381bab53c4fd3c8e85451f78424045 | 2026-06-17T22:24:50Z |

Dataset landing page: https://dev.socrata.com/foundry/data.pa.gov/azzc-q64m
PA DOH drug overdose deaths topic page: https://www.pa.gov/agencies/health/health-statistics/health-statistics-a-to-z/drug-overdose-deaths---health-statistics-a-to-z
Published age-adjusted county rate (3-yr pooled, NOT used as denominator): PA Healthy People SU-03 / IVP-20 — https://www.pa.gov/content/dam/copapwp-pagov/en/health/documents/topics/healthstatistics/healthypeople/documents/current/county/su-03-drug-overdose-death-rate-lhi.html
