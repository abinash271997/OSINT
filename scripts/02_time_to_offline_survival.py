#!/usr/bin/env python3
"""Paper-0 RQ2–RQ3: time-to-offline Kaplan–Meier survival on URLhaus.

Event definition (documented in docs/PAPER0_THIN_DRAFT.md):
  - event=1 if url_status == offline and last_online_dt is usable
  - duration_hours = (last_online_dt - dateadded) for events
  - online rows: right-censored at snapshot_max - dateadded
  - offline without last_online: excluded (logged)

Writes:
  results/02_survival_summary.json
  results/02_survival_table.csv
  results/figures/km_overall.png
  results/figures/km_by_threat.png
"""

from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from lifelines import KaplanMeierFitter  # noqa: E402
from lifelines.statistics import logrank_test  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from osr.data_loaders import RESULTS_DIR, load_urlhaus  # noqa: E402

FIG_DIR = RESULTS_DIR / "figures"


def build_survival_frame(uh: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = uh.copy()
    df["status"] = df["url_status"].fillna("").str.lower()
    df["threat"] = df["threat"].fillna("unknown").astype(str).str.strip().replace("", "unknown")

    snapshot = df["dateadded"].max()
    if df["last_online_dt"].notna().any():
        snapshot = max(snapshot, df["last_online_dt"].max())

    missing_dateadded = int(df["dateadded"].isna().sum())
    offline = df["status"] == "offline"
    online = df["status"] == "online"
    offline_missing_lo = int((offline & df["last_online_dt"].isna()).sum())

    event_mask = offline & df["last_online_dt"].notna() & df["dateadded"].notna()
    censor_mask = online & df["dateadded"].notna()

    event_dur = (
        df.loc[event_mask, "last_online_dt"] - df.loc[event_mask, "dateadded"]
    ).dt.total_seconds() / 3600.0
    censor_dur = (
        snapshot - df.loc[censor_mask, "dateadded"]
    ).dt.total_seconds() / 3600.0

    events = df.loc[event_mask, ["id", "threat", "reporter", "domain"]].copy()
    events["duration_hours"] = event_dur.to_numpy()
    events["event"] = 1

    censored = df.loc[censor_mask, ["id", "threat", "reporter", "domain"]].copy()
    censored["duration_hours"] = censor_dur.to_numpy()
    censored["event"] = 0

    surv = pd.concat([events, censored], ignore_index=True)
    bad = surv["duration_hours"] < 0
    excluded_bad = int(bad.sum())
    surv = surv.loc[~bad].copy()

    other_status = int((~offline & ~online).sum())
    meta = {
        "snapshot_utc": str(snapshot),
        "n_input_rows": int(len(df)),
        "n_survival_rows": int(len(surv)),
        "n_events": int((surv["event"] == 1).sum()) if len(surv) else 0,
        "n_censored": int((surv["event"] == 0).sum()) if len(surv) else 0,
        "excluded": {
            "missing_dateadded": missing_dateadded,
            "offline_missing_last_online": offline_missing_lo,
            "bad_duration": excluded_bad,
            "other_status": other_status,
        },
    }
    return surv, meta


def km_summary(kmf: KaplanMeierFitter) -> dict:
    median = kmf.median_survival_time_
    # lifelines may return inf
    try:
        median_f = float(median) if np.isfinite(median) else None
    except TypeError:
        median_f = None
    return {
        "median_survival_hours": median_f,
        "n_observed": int(kmf.event_observed.sum()),
        "n_at_entry": int(len(kmf.durations)),
    }


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    uh = load_urlhaus()
    surv, meta = build_survival_frame(uh)
    if surv.empty:
        raise SystemExit("No survival rows built — check URLhaus dump.")

    # Overall KM
    kmf = KaplanMeierFitter(label="URLhaus recent")
    kmf.fit(surv["duration_hours"], event_observed=surv["event"])

    fig, ax = plt.subplots(figsize=(8, 5))
    kmf.plot_survival_function(ax=ax, ci_show=True)
    ax.set_xlabel("Hours since dateadded")
    ax.set_ylabel("P(still online)")
    ax.set_title("Kaplan–Meier: time-to-offline (URLhaus recent)")
    ax.set_ylim(0, 1.05)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig_path = FIG_DIR / "km_overall.png"
    fig.savefig(fig_path, dpi=150)
    plt.close(fig)

    # Persist KM table (step function)
    sf = kmf.survival_function_.copy()
    sf.index.name = "duration_hours"
    sf = sf.reset_index()
    # confidence intervals if available
    try:
        ci = kmf.confidence_interval_survival_function_.reset_index()
        ci.columns = ["duration_hours", "ci_lower", "ci_upper"]
        table = sf.merge(ci, on="duration_hours", how="left")
    except Exception:
        table = sf
    table_path = RESULTS_DIR / "02_survival_table.csv"
    table.to_csv(table_path, index=False)

    # Recent URLhaus dumps often have a single threat label (malware_download).
    # Stratify by primary tag (first comma-separated tag) for RQ3 heterogeneity.
    tag_map = uh.set_index("id")["tags"].fillna("").astype(str)

    def primary_tag(url_id: str) -> str:
        raw = tag_map.get(url_id, "")
        parts = [p.strip().lower() for p in str(raw).split(",") if p.strip()]
        return parts[0] if parts else "untagged"

    surv["primary_tag"] = surv["id"].map(primary_tag)
    tag_counts = surv.groupby("primary_tag")["event"].agg(["sum", "count"])
    eligible = tag_counts[
        (tag_counts["sum"] >= 50) & (tag_counts["count"] >= 100)
    ].sort_values("count", ascending=False)
    strata_stats = {}

    if len(eligible) >= 2:
        fig, ax = plt.subplots(figsize=(9, 5))
        for tag in eligible.index[:6]:
            sub = surv[surv["primary_tag"] == tag]
            k = KaplanMeierFitter(label=tag)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                k.fit(sub["duration_hours"], event_observed=sub["event"])
            k.plot_survival_function(ax=ax, ci_show=False)
            strata_stats[tag] = km_summary(k)

        ax.set_xlabel("Hours since dateadded")
        ax.set_ylabel("P(still online)")
        ax.set_title("KM by primary URLhaus tag (eligible strata)")
        ax.set_ylim(0, 1.05)
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=8)
        fig.tight_layout()
        by_tag_path = FIG_DIR / "km_by_primary_tag.png"
        fig.savefig(by_tag_path, dpi=150)
        plt.close(fig)

        top2 = list(eligible.index[:2])
        a = surv[surv["primary_tag"] == top2[0]]
        b = surv[surv["primary_tag"] == top2[1]]
        lr = logrank_test(
            a["duration_hours"],
            b["duration_hours"],
            event_observed_A=a["event"],
            event_observed_B=b["event"],
        )
        logrank = {
            "strata": top2,
            "test_statistic": float(lr.test_statistic),
            "p_value": float(lr.p_value),
        }
    else:
        by_tag_path = None
        logrank = None

    summary = {
        "experiment": "02_time_to_offline_survival",
        "meta": meta,
        "overall": km_summary(kmf),
        "duration_hours_describe_events": surv.loc[surv["event"] == 1, "duration_hours"]
        .describe()
        .to_dict(),
        "duration_hours_describe_censored": surv.loc[surv["event"] == 0, "duration_hours"]
        .describe()
        .to_dict(),
        "strata_by_primary_tag": strata_stats,
        "logrank_top2_primary_tag": logrank,
        "artifacts": {
            "km_overall_png": str(fig_path.relative_to(ROOT)),
            "km_by_primary_tag_png": str(by_tag_path.relative_to(ROOT))
            if by_tag_path
            else None,
            "survival_table_csv": str(table_path.relative_to(ROOT)),
        },
        "caveats": [
            "Recent dump is left-truncated (~30d window); long survivors are underrepresented.",
            "last_online for offline rows is a feed-reported proxy, not independent probe timestamps.",
            "Offline without last_online excluded from likelihood.",
            "URLhaus threat column may be constant; stratification uses primary tag instead.",
        ],
    }

    out_json = RESULTS_DIR / "02_survival_summary.json"
    # describe() may contain numpy types
    def _clean(o):
        if isinstance(o, dict):
            return {k: _clean(v) for k, v in o.items()}
        if isinstance(o, float) and (np.isnan(o) or np.isinf(o)):
            return None
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        return o

    out_json.write_text(json.dumps(_clean(summary), indent=2), encoding="utf-8")
    print(json.dumps(_clean(summary), indent=2))
    print(f"\nWrote {out_json}")
    print(f"Wrote {fig_path}")


if __name__ == "__main__":
    main()
