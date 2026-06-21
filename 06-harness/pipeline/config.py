#!/usr/bin/env python3
"""Central config for the PA opioid-settlement pipeline.

Paths are parameterized via the OPIOID_ROOT env var so the same code runs from
the working tree (~/opioid-checkbook) or the packaged Desktop tree. API keys are
read from the environment or an optional .env file at the root; a missing key is
recorded honestly downstream as [UNVERIFIED], never guessed.

Interpreter note: the real Python 3.12 lives off-PATH at
  C:\\Users\\brian\\AppData\\Local\\Programs\\Python\\Python312\\python.exe
The bare `python` on PATH is the non-functional Microsoft Store stub. Invoke
every script with the full interpreter path.
"""
import os, datetime, pathlib

ROOT = pathlib.Path(os.environ.get(
    "OPIOID_ROOT",
    os.path.join(os.path.dirname(__file__), ".."),
)).resolve()

REFERENCE = ROOT / "reference"
RAW = ROOT / "raw"
SNAPSHOT_DATE = os.environ.get("OPIOID_SNAPSHOT", datetime.date.today().isoformat())
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _load_dotenv():
    """Minimal .env reader (KEY=VALUE lines); no third-party dependency."""
    env = {}
    p = ROOT / ".env"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env

_DOTENV = _load_dotenv()


def key(name, default=""):
    """API key from real env first, then .env file. Empty string if absent."""
    return os.environ.get(name) or _DOTENV.get(name) or default


SAM_API_KEY = key("SAM_API_KEY")
COURTLISTENER_TOKEN = key("COURTLISTENER_TOKEN")
FEC_API_KEY = key("FEC_API_KEY") or key("OPENFEC_API_KEY") or "DEMO_KEY"


def cdir(*parts):
    d = RAW.joinpath(*parts)
    d.mkdir(parents=True, exist_ok=True)
    return d


def ref(*parts):
    REFERENCE.mkdir(parents=True, exist_ok=True)
    return REFERENCE.joinpath(*parts)


if __name__ == "__main__":
    print(f"ROOT       = {ROOT}")
    print(f"REFERENCE  = {REFERENCE}")
    print(f"SNAPSHOT   = {SNAPSHOT_DATE}")
    for k in ("SAM_API_KEY", "COURTLISTENER_TOKEN", "FEC_API_KEY"):
        v = globals()[k]
        shown = "DEMO_KEY" if v == "DEMO_KEY" else ("SET" if v else "(missing -> UNVERIFIED)")
        print(f"{k:20} = {shown}")
