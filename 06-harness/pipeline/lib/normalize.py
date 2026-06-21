#!/usr/bin/env python3
"""Canonical entity-name resolution. THE join backbone.

Conservative: merges only names that share an exact NORMALIZED KEY (case,
punctuation, legal suffixes, DBA tails, and parentheticals removed). Names whose
keys merely overlap (e.g. "primecare" vs "primecare medical") are NOT auto-merged
-- they are returned as review candidates for a hand-verified override, so we
never repeat the loose-substring false merges (Nesmith vs Rhinesmith).
"""
import re

LEGAL = r"(?:llc|l\.l\.c|inc|incorporated|corp|corporation|co|company|lp|llp|pllc|p\.c|pc|ltd|the)"
_LEGAL_RE = re.compile(r"\b" + LEGAL + r"\b", re.I)
_DBA_RE = re.compile(r"\b(d/?b/?a|dba)\b.*$", re.I)
_PAREN_RE = re.compile(r"\([^)]*\)")


def normkey(name):
    """Normalized matching key. Empty string for blank input."""
    s = (name or "").lower().strip()
    s = s.replace("&", " and ")
    s = _DBA_RE.sub("", s)          # drop "DBA Clear Choices" tails
    s = _PAREN_RE.sub(" ", s)       # drop "(CLPRM)" etc.
    s = re.sub(r"[^a-z0-9/ ]", " ", s)  # keep slash so "prison/prime care" is visible
    s = _LEGAL_RE.sub(" ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _tokens(key):
    return set(t for t in re.split(r"[ /]+", key) if t)


def cluster(names):
    """names -> {normkey: [original names]} (exact-key clustering)."""
    out = {}
    for n in names:
        out.setdefault(normkey(n), []).append(n)
    return out


def choose_canonical(variants, counts=None):
    """Pick a display name for a cluster: most frequent, tie-break by longest."""
    counts = counts or {}
    return sorted(variants, key=lambda v: (counts.get(v, 0), len(v)), reverse=True)[0]


_GENERIC = {"county", "the", "of", "and", "services", "inc", "program", "department"}


def review_candidates(clusters, min_tokens=2):
    """Pairs of distinct keys where one token-set is a subset of the other.

    These are *likely* the same entity (PrimeCare vs PrimeCare Medical) but are
    left for manual confirmation rather than auto-merged. Subset keys with fewer
    than min_tokens, or made only of generic words ("county"), are dropped as
    noise. Returns list of (subset_key, superset_key) tuples.
    """
    keys = [k for k in clusters if k]
    toks = {k: _tokens(k) for k in keys}
    out = []
    for a in keys:
        if len(toks[a]) < min_tokens or toks[a] <= _GENERIC:
            continue
        for b in keys:
            if a != b and toks[a] and toks[a] < toks[b]:
                out.append((a, b))
    return out


def load_overrides(path):
    """reference/org_name_overrides.csv: columns raw_name,canonical_name."""
    import csv, os
    m = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row.get("raw_name") and row.get("canonical_name"):
                    m[row["raw_name"].strip()] = row["canonical_name"].strip()
    return m
