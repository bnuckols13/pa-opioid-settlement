# Claude Code runbook — operationalize the source toolkit on this case

Run these on your machine (open network). Everything lands in `08-source-toolkit/pulls/`,
which Cowork can read afterward to update the matrix and fill the PULL-SPECS verdicts.

## 0. Where you are
```
cd investigations/PA-Opioid-Settlement-Investigation/08-source-toolkit
```
Read first: `PULL-SPECS.md` (what each pull is testing) and
`../../../05-source-toolkit/02-method-workflow/Falsifiable-Pull-Protocol.md` (the method).

## 1. Federal money — fills the contracts gap (no API key)
The existing `06-harness/usaspending.sh` pulled ASSISTANCE only (types 02-05). This adds
CONTRACTS (A-D) — SPEC-01..04.
```
bash pull_batch.sh
```
→ writes `pulls/usaspending_contracts_<entity>_<date>.json` and `…_assistance_…` for all 16 entities.

## 2. OSHA — custodial/clinical operators (SPEC-05, no key)
```
bash osha_pull.sh
```
→ writes `pulls/osha_<operator>_<date>.html` for PrimeCare, Wellpath, Gaudenzia, Pyramid.

Cleaner JSON option (free DOL key): register at https://dataportal.dol.gov/registration then
query the OSHA inspection dataset filtered to establishment name + PA; save JSON into `pulls/`.

## 3. Hand back to Cowork
In Cowork (this app), say:
> read `08-source-toolkit/pulls/` and update `case-join-matrix.xlsx` + fill the verdicts in `PULL-SPECS.md`.

Cowork will parse the raw pulls, mark each SPEC CONFIRMED / FALSIFIED / INCONCLUSIVE against its
pre-committed falsifier, and update the matrix.

## 4. Adversarial pass (the new methodology)
Dispatch the two agents (Task tool / sub-agents) using the prompts in
`Falsifiable-Pull-Protocol.md` §5, scoped to this case. Save outputs to:
```
08-source-toolkit/adversarial/SKEPTIC-memo.md
08-source-toolkit/adversarial/SCOUT-memo.md
```
- **Skeptic** red-teams every CONFIRMED finding (innocent explanation, obvious missing source, base rate, narrative drift).
- **Scout** runs open-world sweeps on `entities.txt` (new litigation, exclusions, recurrence, reframe risk).

A finding ships only when its pulls confirm against their falsifiers, the Skeptic verdict is `survives`,
and the Scout finds no fatal reframe.

## Integrity note
These pulls extend, not replace, `06-harness/`. Raw JSON/HTML is the citable artifact; cite the Award ID
or OSHA inspection number + the retrieval date in the filename. Nothing here overwrites existing case files.
