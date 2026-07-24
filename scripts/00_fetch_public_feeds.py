#!/usr/bin/env python3
"""Download public Abuse.ch recent dumps into data/.

Safe to re-run; overwrites previous snapshots.
"""

from __future__ import annotations

import sys
from pathlib import Path
from urllib.request import urlretrieve

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from osr.data_loaders import DATA_DIR  # noqa: E402

FEEDS = {
    "urlhaus_recent.csv": "https://urlhaus.abuse.ch/downloads/csv_recent/",
    "threatfox_recent.json": "https://threatfox.abuse.ch/export/json/recent/",
    "threatfox_recent.csv": "https://threatfox.abuse.ch/export/csv/recent/",
    "malwarebazaar_recent.csv": "https://bazaar.abuse.ch/export/csv/recent/",
}


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for name, url in FEEDS.items():
        dest = DATA_DIR / name
        print(f"Fetching {name} …")
        urlretrieve(url, dest)
        print(f"  -> {dest} ({dest.stat().st_size} bytes)")
    print("Done. Prefer ThreatFox JSON in analysis scripts.")


if __name__ == "__main__":
    main()
