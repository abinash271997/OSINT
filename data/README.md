# Data (not committed)

Raw Abuse.ch dumps live here and are **git-ignored** (large, refreshable).

```bash
python3 scripts/00_fetch_public_feeds.py
```

Expected files after fetch:

| File | Source |
|------|--------|
| `urlhaus_recent.csv` | URLhaus recent CSV |
| `threatfox_recent.json` | ThreatFox recent JSON (preferred) |
| `threatfox_recent.csv` | ThreatFox recent CSV |
| `malwarebazaar_recent.csv` | MalwareBazaar recent CSV |

Respect each project's terms of use when publishing or redistributing derived datasets.
