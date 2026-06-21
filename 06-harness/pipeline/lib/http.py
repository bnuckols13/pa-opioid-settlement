#!/usr/bin/env python3
"""HTTP + on-disk JSON cache. Lifted from the proven helpers in enrich_entities.py.

Every response is cached to disk so re-runs are free and the Trustless audit trail
survives. Rate-limited endpoints get polite backoff on HTTP 429.
"""
import json, time, urllib.request, urllib.error


def http(url, data=None, headers=None, timeout=45, retries=3):
    hdr = {"User-Agent": "checkbook/1.0"}
    hdr.update(headers or {})
    body = json.dumps(data).encode() if data is not None else None
    if body is not None:
        hdr["Content-Type"] = "application/json"
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, data=body, headers=hdr)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(8 * (attempt + 1))
                continue
            return {"_error": f"HTTP {e.code}"}
        except Exception as e:
            if attempt == retries - 1:
                return {"_error": str(e)}
            time.sleep(2)
    return {"_error": "retries exhausted"}


def cached(path, fn):
    """Return cached JSON at path, else call fn(), persist, and return it."""
    import os
    if os.path.exists(path):
        try:
            return json.load(open(path, encoding="utf-8"))
        except Exception:
            pass
    data = fn()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return data
