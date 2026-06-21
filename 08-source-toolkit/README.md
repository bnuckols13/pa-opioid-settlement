# 08 · Source Toolkit — operationalized on this case

Non-destructive add-on wiring `05-source-toolkit/` and the **Falsifiable-Pull Protocol** into the PA opioid-settlement investigation. Nothing here overwrites existing case files; it extends `06-harness/`.

## What's here
- `PULL-SPECS.md` — every planned pull as a falsifiable, case-strengthening hypothesis with a **pre-committed falsifier** (SPEC-01..08).
- `pull_batch.sh` — turnkey USASpending pull, **contracts (A-D) + assistance (02-05)**, all 16 entities → `pulls/` (no key).
- `osha_pull.sh` — OSHA PA enforcement for the custodial/clinical operators → `pulls/`.
- `CLAUDE-CODE-RUNBOOK.md` — copy-paste steps to run the pulls on your machine; output lands where Cowork can read it.
- `case-join-matrix.xlsx` — the 16 entities × toolkit sources, populated from existing data, gaps flagged.
- `adversarial/` — live Skeptic + Scout memos (the methodology, demonstrated).
- `entities.txt`, `osha-targets.txt`, `pulls/`.

## The headline gap this surfaced
The existing `06-harness/usaspending.sh` pulled **assistance only** (grant types 02-05). Federal **contracts** (A-D) were never pulled — so the "13 entities at $0 federal" may be a query artifact, and jail-medical *contractors* (PrimeCare, Wellpath) would show contracts a grants-only query misses. `pull_batch.sh` runs the contracts test. That is SPEC-01..04.

## What the adversarial pass found (2026-06-21)
Run live as a demonstration of the protocol (full memos in `adversarial/`):

**Scout (unknown-unknowns):**
- Pyramid Healthcare is **PE-owned** (Nautic Partners, ~100 sites), Wellpath (H.I.G. Capital), Biobot (Valor) — the "local PA provider" label is false for several recipients; settlement money lands in investor portfolios.
- **KILL-RISK:** PrimeCare is a single-stockholder PA corp (founder Carl A. Hoffman Jr., D.O.), **NOT** PE-owned — do not call it a "PE-owned jail vendor."
- Reframe risk: Philadelphia banned settlement dollars for harm-reduction supplies; money is also flowing to lobbyists (McNees) and ad agencies (Kudu/Luceo) — the "idle money" frame may invert.

**Skeptic (known-unknowns):**
- Internal **figure drift** to reconcile before fact-check: PrimeCare $2.26M (procurement) vs $1.71M (settlement); Gaudenzia $22.2M (HHS-only) vs $30.1M (incl. HUD); deployment 46.8% (additive inference) vs 36.6% (if committed = total obligation, which would put PA *below* the national pace).
- The federal "double-dip" framing **does not survive** as written: Gaudenzia's awards are routine pre-settlement SAMHSA/HUD grants.

These became SPEC-06..08 + data-integrity follow-ups (appended to `PULL-SPECS.md`).

## Run it
See `CLAUDE-CODE-RUNBOOK.md`. Short version: `bash pull_batch.sh && bash osha_pull.sh`, then ask Cowork to read `pulls/` and fill the verdicts.
