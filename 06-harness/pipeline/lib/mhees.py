#!/usr/bin/env python3
"""MHEES confidence coding (P-R-C-I-D-F-X), worst-axis-wins, + EJ-1 tier.

Aligned with the /investigate and /witness skills. Seven axes:
  P  Provenance      1 mandatory public filing .. 3 informal/derived
  R  Reliability     A official/primary .. C unverified secondary   (dagger axis)
  C  Corroboration   1 sole source .. 3 multi-source cross-verified
  I  Inference       1 direct .. 3 multi-step                       (dagger axis)
  D  Defeasibility   1 hard to overturn .. 3 easily overturned
  F  Friction        1 none .. 3 active contradiction/false-lead risk
  X  Subject status  1 named public figure .. 3 named private individual

EJ-1 tier is the WORST tier across the five load-bearing axes (P,R,C,I,D):
  smoking-gun  innocent explanation implausible
  strong       warrants active investigation
  indicator    context only
F and X do not lower the tier; they raise obligations (F>=3 caveat, X>=3 right-of-reply).
"""

_RANK = {"smoking-gun": 3, "strong": 2, "indicator": 1}
# For P, I, D and R, a LOWER number/earlier letter is STRONGER.
_P = {1: "smoking-gun", 2: "strong", 3: "indicator"}
_R = {"A": "smoking-gun", "B": "strong", "C": "indicator"}
_N = {1: "smoking-gun", 2: "strong", 3: "indicator"}  # I and D share this shape
# Corroboration is REVERSED: C1 = sole source (weakest), C3 = multi-source (strongest).
_C = {1: "indicator", 2: "strong", 3: "smoking-gun"}


def code(provenance=1, reliability="A", corroboration=1, inference=1,
         defeasibility=1, friction=1, subject=1):
    """Return {'code','tier','obligations'} for the given axis values."""
    tiers = [_P[provenance], _R[reliability], _C[corroboration], _N[inference], _N[defeasibility]]
    tier = min(tiers, key=lambda t: _RANK[t])  # worst-axis-wins
    obligations = []
    if friction >= 3:
        obligations.append("active-contradiction-caveat")
    if subject >= 3:
        obligations.append("right-of-reply-required")
    s = f"P{provenance}-R{reliability}-C{corroboration}-I{inference}-D{defeasibility}-F{friction}-X{subject}"
    return {"code": s, "tier": tier, "obligations": obligations}


def classify(source_type, n_sources=1, inference_steps=1, subject_kind="public",
             contested=False):
    """Convenience: derive axes from finding metadata.

    source_type: 'public_filing' | 'official_record' | 'api' | 'news' | 'secondary'
    subject_kind: 'institution' | 'public' | 'private'
    """
    prov = {"public_filing": 1, "official_record": 1, "api": 1,
            "news": 2, "secondary": 3}.get(source_type, 2)
    rel = {"public_filing": "A", "official_record": "A", "api": "A",
           "news": "B", "secondary": "C"}.get(source_type, "B")
    corr = 1 if n_sources <= 1 else (3 if n_sources >= 3 else 2)
    inf = 1 if inference_steps <= 1 else (3 if inference_steps >= 3 else 2)
    defe = 2 if contested else 1
    subj = {"institution": 1, "public": 1, "private": 3}.get(subject_kind, 1)
    fric = 3 if contested else 1
    return code(prov, rel, corr, inf, defe, fric, subj)


if __name__ == "__main__":
    # PrimeCare->Chester: public campaign-finance + checkbook, two corroborating
    # filings, direct inference, named public officials.
    print(classify("public_filing", n_sources=2, inference_steps=1, subject_kind="public"))
