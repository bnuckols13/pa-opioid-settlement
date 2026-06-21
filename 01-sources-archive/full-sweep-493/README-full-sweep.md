# Comprehensive 493/479-entity API sweep — provenance & method

This folder is the **breadth backstop** to the focused investigation. Where the
main package goes deep on ~16 story-worthy vendors (UEI-confirmed, with named
principals and donor matches), this sweep runs Plays 3–5 across **every** unique
recipient in the checkbook, so the focused findings can be shown to be the right
ones — not an artifact of where we happened to look.

## What was run
- **Source spine** (identical, SHA-256-matched, to `02-data/`): 773 programs,
  $83.66M spent, pulled from the Trust's ArcGIS feature services
  `June25_County_ProgramList` (738) + `June25_LE_ProgramList` (35).
- **Play 1 (990s):** ProPublica Nonprofit Explorer for all recipients → EIN +
  latest-filing revenue/expenses/officer-comp + comp-to-revenue ratio.
- **Play 3 (double-dipping):** USASpending.gov assistance + procurement awards,
  by recipient name, for every entity.
- **Play 4 (litigation):** CourtListener party-name opinion search for every entity.
- **Play 5 (self-dealing):** OpenFEC contributor search for the for-profit/vendor
  recipients.

Every API response is cached as JSON in `usaspending/`, `courtlistener/`, `fec/`,
`propublica/` and hashed in `MANIFEST-full-sweep.md`.

## Output
`02-data/entities_api_enriched_493sweep.csv` — 479 canonical entities with all
Play 1/3/4/5 columns. Headline counts: **84** non-gov recipients appear in federal
awards; **99** appear in litigation.

## Limitations — read before citing
- **Federal-award dollar totals are `[UNVERIFIED]` name-match screening, not
  confirmed double-dipping.** USASpending recipient search is a loose contains-
  match: generic names ("County", "STATE POLICE") and large multi-program
  institutions (Penn State, Penn, CHOP) inflate totals with unrelated awards.
  Use the column as an *upper-bound signal of federal presence*. UEI/location-
  confirmed matches for the focus vendors are in `04-analysis/federal_awards.tsv`.
- **CourtListener** counts are party-name hits, not adjudicated matches; verify
  the named party before citing.
- **SAM.gov exclusions** could not be screened — the api.data.gov key with SAM
  role was unavailable (DEMO_KEY has no access). All rows: `UNVERIFIED_needs_key`.
- **OpenFEC at the org level** returns nothing, which is expected: self-dealing
  surfaces under named *principals/officials*, which the focus track screened
  (see `01-sources-archive/api/fec_*.json`).
- 5 of 479 entities are missing a CourtListener cache (rate-limit tail); their
  litigation cell is blank, not zero.

## Re-run
`06-harness/python/` — `extract_checkbook.py`, `extract_distributions.py`,
`resolve_entities.py`, `enrich_entities.py` (live pull), `assemble_enriched.py`
(rebuild from cache, no network), `make_findings.py`, `make_sources.py`.
