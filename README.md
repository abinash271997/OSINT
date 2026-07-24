# OSINT Signal Reliability (OSR) — research workspace

Public-data-only experiments for **Paper 0** (cross-feed corroboration + time-to-offline survival).  
No employer / proprietary telemetry.

**Program:** OSR-FAT — OSINT Signal Reliability for Fraud & Account Takeover  
**Author:** Abinash Panda ([@abinash271997](https://github.com/abinash271997))

## Quick start

```bash
git clone git@github.com:abinash271997/osint-research.git
cd osint-research

# deps (use public PyPI if a corporate index blocks packages)
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt --index-url https://pypi.org/simple/

# refresh Abuse.ch dumps into data/
python3 scripts/00_fetch_public_feeds.py

# RQ1 descriptives
python3 scripts/01_feed_reliability.py

# RQ2–RQ3 Kaplan–Meier + plots
python3 scripts/02_time_to_offline_survival.py
```

## Layout

| Path | Purpose |
|------|---------|
| `docs/PAPER0_THIN_DRAFT.md` | Locked thin abstract + methods |
| `docs/CODEBASE.md` | How to add scripts, naming, result conventions |
| `osr/` | Shared Python package (loaders, metrics) |
| `scripts/` | Numbered experiments (`00_`, `01_`, …) |
| `data/` | Raw public dumps (git-ignored; re-fetchable) |
| `results/` | JSON/CSV summaries + `figures/` |
| `notebooks/` | Exploratory notebooks (optional) |
| `prototype_osr_fat.py` | Legacy one-shot; prefer `scripts/01_*` |
| `CITATION.cff` | Citation metadata for the repo |

## Paper mapping

See `docs/PAPER0_THIN_DRAFT.md` for RQs. Short map:

- **RQ1** → `scripts/01_feed_reliability.py`
- **RQ2–RQ3** → `scripts/02_time_to_offline_survival.py`

## Data sources (cite ToS)

- URLhaus: https://urlhaus.abuse.ch/api/
- ThreatFox: https://threatfox.abuse.ch/faq/#tos
- MalwareBazaar: https://bazaar.abuse.ch/ (optional for later)

## Documentation rule

Every new script must:

1. Live under `scripts/` with a numeric prefix.
2. Import loaders from `osr/`, not copy-paste CSV parsing.
3. Write machine-readable output under `results/`.
4. Get a one-paragraph entry in `docs/CODEBASE.md`.

## License

MIT — see `LICENSE`.
