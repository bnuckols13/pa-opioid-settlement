# Claude Code — systematic analysis spec: plays 2–4 + cross-cutting

Run after `checkbook.csv` and `entities.csv` exist (see prior prompt). Work under the Trustless Protocol: archive + SHA-256 every source, `[UNVERIFIED]` anything unconfirmed, no fabricated figures. Route through `~/investigator/` where possible. Output `findings-plays-2-4.md` + updated `entities.csv` with new flag columns.

## Play 2 — Self-dealing / conflicts (highest impact)

The join is **recipient principals → political donations → the officials who approved their funding.**

1. For every for-profit recipient (LLC/Inc with no 990) pull principals/officers from **PA Dept. of State** business search (and registered agent + formation date + address).
2. Pull the **county commissioners** and **drug-and-alcohol advisory board** rosters for Allegheny, Beaver, Bucks, Berks (then all counties).
3. Pull the **13 Trust board members**.
4. Match all those names against contributions in **cfreporting.pa.gov** (state) and **OpenFEC** (federal). Use the manual cfreporting path documented in the Grinnell finance memo (portal is methodology-blocked).
5. Flag: any recipient/principal who donated to an approving official; any Trust board member with a financial tie to a recipient; any official who voted on a recipient they're connected to.
   - Add columns: `principals`, `formation_date`, `donor_match` (Y/N + detail), `approver_link`.

## Play 3 — Double-dipping / supplantation

1. For each recipient query **USASpending** (`/api/v2/search/spending_by_award/`, POST) by recipient name + UEI for federal awards 2020–present (SAMHSA, HRSA, DOJ/COPS, SOR grants).
2. Flag where a settlement-funded program scope/period overlaps a federal grant for the same work.
3. **Supplantation test:** compare county Drug & Alcohol budgets pre- vs post-2022 — is settlement money *adding to* or *replacing* existing appropriations? (County budget docs via RTKL / county sites.)
4. Flag recipients drawing from both the county 70% pool and the litigating-subdivision 15% pool for overlapping programs.
   - Add columns: `federal_awards_total`, `overlap_flag`, `supplantation_note`.

## Play 4 — Bad-actor vendors

1. **SAM.gov** exclusions/debarment screen on every recipient + principals (`/data-services/v1/exclusions`, needs SAM API key).
2. **CourtListener / PACER** for litigation — prioritize for-profit recovery-housing LLCs; search False Claims Act, fraud, Medicaid fraud, patient-brokering (national sober-living pattern — ties to the sober-living-Medicaid investigation).
3. **PA DDAP & DOH** facility licensure status, sanctions, lapses for treatment/recovery-house recipients.
4. **Shell-company hygiene** for the for-profits: recent formation, residential/registered-agent address, single officer, no web/clinical footprint (LUCEO IMAGES LLC, Reset BC LLC, ABC Associates).
   - Add columns: `sam_excluded`, `litigation`, `license_status`, `shell_flags`.

## Cross-cutting analyses (turn the checkbook into a thesis)

Compute from `checkbook.csv` (needs the dollar column from the ArcGIS pull):

1. **Category-mix by dollars** (not counts): % of $ to treatment / harm-reduction / recovery vs. law-enforcement / jails / "infrastructure" / administration / data-surveillance. (Count-level mix is already on-mission; the dollar-weighted mix is the real test.)
2. **Spend-down vs. the 18-month clock:** committed-but-unspent and funds at forfeiture risk, by county.
3. **Concentration:** top-10 recipients' share of all dollars; share flowing through SCAs vs. direct-to-provider.
4. **Geographic equity:** dollars per overdose death by county (join to PA DOH / CDC overdose data) — are the hardest-hit counties spending least?
5. **Approved vs. rejected:** catalog what the Trust rejected (the Commonwealth Court appeals — Somerset, Northampton, Philadelphia, Chester) vs. approved, to reverse-engineer its unwritten standard.

## Deliverable

`findings-plays-2-4.md` with a ranked list: every confirmed self-dealing link, double-dip, bad-actor hit, and the five cross-cutting numbers — each with exact figure + source URL + MHEES code. Then list the **top 5 hardest findings** that would survive adversarial review, for the lede.
