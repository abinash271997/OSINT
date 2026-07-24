"""Shared loaders for public Abuse.ch dumps.

All Paper-0 scripts should import from here so parsing rules stay in one place.
"""

from __future__ import annotations

import json
import re
from io import StringIO
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd

DOMAIN_RE = re.compile(
    r"^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,}$", re.I
)


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


DATA_DIR = project_root() / "data"
RESULTS_DIR = project_root() / "results"


def strip_comment_header(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    return [ln for ln in lines if ln.strip() and not ln.lstrip().startswith("#")]


def extract_domain(value: str) -> str | None:
    """Approximate eTLD+1 via last two labels (upgrade to PSL later)."""
    value = (value or "").strip().strip('"').lower()
    if not value:
        return None
    if "://" not in value:
        host = value.split("/")[0].split(":")[0]
    else:
        host = urlparse(value).hostname or ""
    host = host.strip(".").lower()
    if not host or DOMAIN_RE.match(host) is None:
        return None
    parts = host.split(".")
    if len(parts) >= 2:
        return ".".join(parts[-2:])
    return host


def load_urlhaus(path: Path | None = None) -> pd.DataFrame:
    """Load URLhaus recent CSV (comment header stripped)."""
    path = path or (DATA_DIR / "urlhaus_recent.csv")
    rows = strip_comment_header(path)
    df = pd.read_csv(StringIO("\n".join(rows)), header=None, dtype=str)
    df.columns = [
        "id",
        "dateadded",
        "url",
        "url_status",
        "last_online",
        "threat",
        "tags",
        "urlhaus_link",
        "reporter",
    ]
    df["dateadded"] = pd.to_datetime(df["dateadded"], utc=True, errors="coerce")
    df["last_online_dt"] = pd.to_datetime(df["last_online"], utc=True, errors="coerce")
    df["domain"] = df["url"].map(extract_domain)
    df["source"] = "urlhaus"
    return df


def load_threatfox(path: Path | None = None) -> pd.DataFrame:
    """Load ThreatFox recent JSON (CSV field counts are unstable)."""
    path = path or (DATA_DIR / "threatfox_recent.json")
    if path.suffix.lower() == ".csv":
        path = path.with_suffix(".json")
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path}. Download: "
            "https://threatfox.abuse.ch/export/json/recent/"
        )
    raw = json.loads(path.read_text(encoding="utf-8"))
    records = []
    for ioc_id, entries in raw.items():
        for e in entries:
            records.append(
                {
                    "ioc_id": ioc_id,
                    "ioc_value": e.get("ioc_value"),
                    "ioc_type": e.get("ioc_type"),
                    "threat_type": e.get("threat_type"),
                    "malware": e.get("malware_printable") or e.get("malware"),
                    "confidence_level": e.get("confidence_level"),
                    "first_seen_utc": e.get("first_seen_utc"),
                    "tags": e.get("tags"),
                    "reporter": e.get("reporter"),
                }
            )
    df = pd.DataFrame.from_records(records)
    df["first_seen_utc"] = pd.to_datetime(
        df["first_seen_utc"], utc=True, errors="coerce"
    )
    df["confidence_level"] = pd.to_numeric(df["confidence_level"], errors="coerce")
    df["domain"] = df["ioc_value"].map(extract_domain)
    df["source"] = "threatfox"
    return df
