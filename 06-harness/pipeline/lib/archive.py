#!/usr/bin/env python3
"""Trustless archiver: save bytes to raw/, SHA-256 it, log URL+hash+UTC to a manifest.

Ports the logic of plays/harness/archive.sh into the Python pipeline so every
external pull is fixed with a hash the moment it lands.
"""
import hashlib, datetime, urllib.request
from pathlib import Path

import config


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def record(url, dest_relpath, manifest="SOURCES.md"):
    """Append a manifest row for an already-saved file under ROOT."""
    dest = config.ROOT / dest_relpath
    digest = sha256_file(dest)
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    line = f"| {url} | `{dest_relpath}` | `{digest}` | {ts} |\n"
    with open(config.ROOT / manifest, "a", encoding="utf-8") as f:
        f.write(line)
    return digest


def fetch(url, dest_relpath, manifest="SOURCES.md", timeout=120):
    """Download url -> ROOT/dest_relpath, hash it, log to manifest. Returns sha256."""
    dest = config.ROOT / dest_relpath
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "checkbook/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        dest.write_bytes(r.read())
    return record(url, dest_relpath, manifest)
