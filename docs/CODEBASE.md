# Codebase maintenance

Keep this file updated when you add or rename scripts.

## Conventions

1. **Shared parsing only in `osr/`** — never re-implement URLhaus/ThreatFox loaders in a script.
2. **Script IDs are sticky** — `01_` stays feed reliability even if rewritten; do not renumber published result filenames casually.
3. **Results are artifacts** — JSON summaries should include `experiment`, snapshot window, and caveats.
4. **Figures** go under `results/figures/` with stable names referenced from the JSON `artifacts` block.
5. **Thin draft first** — if the research question changes, update `docs/PAPER0_THIN_DRAFT.md` before expanding analysis code.

## Script catalog

| Script | RQ / role | Primary outputs |
|--------|-----------|-----------------|
| `00_fetch_public_feeds.py` | Data refresh | `data/urlhaus_recent.csv`, `data/threatfox_recent.json`, … |
| `01_feed_reliability.py` | RQ1 descriptives | `results/01_feed_reliability.json`, `domain_overlap_sample.csv` |
| `02_time_to_offline_survival.py` | RQ2–RQ3 survival | `results/02_survival_summary.json`, `02_survival_table.csv`, `figures/km_overall.png`, `figures/km_by_primary_tag.png` |

## Package modules

| Module | Responsibility |
|--------|----------------|
| `osr/data_loaders.py` | Fetch-path constants, `load_urlhaus`, `load_threatfox`, `extract_domain` |
| `osr/metrics.py` | Reusable stats (e.g. Gini) |

## Notebooks

| Notebook | Role |
|----------|------|
| `notebooks/00_colab_bootstrap.ipynb` | Colab-only: clone repo, install, fetch, run CLI scripts |
| `notebooks/01_feed_reliability.ipynb` | Interactive RQ1 (local kernel or Colab) |
| `notebooks/02_time_to_offline_survival.ipynb` | Interactive RQ2–RQ3 KM plots |

Prefer CLI scripts for reproducible artifacts; notebooks for exploration.

## Changelog (manual)

- **2026-07-23** — Local `.venv` verified; Jupyter notebooks + Colab bootstrap added.
- **2026-07-23** — Initial OSR layout: thin Paper 0 draft, shared `osr` package, scripts 00–02, survival KM plots; RQ3 stratifies by primary tag (`threat` is constant in recent dumps).
- **2026-07-18** — First one-file prototype (`prototype_osr_fat.py`) on Abuse.ch recent dumps.
