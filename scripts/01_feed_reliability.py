#!/usr/bin/env python3
"""Paper-0 RQ1: cross-feed reliability / corroboration descriptives.

Writes: results/01_feed_reliability.json, results/domain_overlap_sample.csv
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from osr.data_loaders import RESULTS_DIR, load_threatfox, load_urlhaus  # noqa: E402
from osr.metrics import gini  # noqa: E402


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    uh = load_urlhaus()
    tf = load_threatfox()

    uh_dom = set(uh["domain"].dropna())
    tf_dom = set(tf["domain"].dropna())
    overlap = uh_dom & tf_dom

    status_counts = uh["url_status"].fillna("unknown").value_counts().to_dict()
    offline_rate = float(
        (uh["url_status"].fillna("").str.lower() == "offline").mean()
    )

    reporter_counts = uh["reporter"].fillna("unknown").value_counts()
    malware_counts = tf["malware"].fillna("unknown").value_counts()

    tags: list[str] = []
    for t in uh["tags"].fillna(""):
        for part in str(t).split(","):
            part = part.strip().lower()
            if part:
                tags.append(part)
    tag_counts = Counter(tags)
    tag_probs = np.array(list(tag_counts.values()), dtype=float)
    if tag_probs.sum():
        tag_probs = tag_probs / tag_probs.sum()
        tag_entropy = float(-(tag_probs * np.log2(tag_probs + 1e-15)).sum())
    else:
        tag_entropy = 0.0

    conf = tf["confidence_level"].dropna()
    snapshot = {
        "urlhaus_dateadded_min": str(uh["dateadded"].min()),
        "urlhaus_dateadded_max": str(uh["dateadded"].max()),
        "threatfox_first_seen_min": str(tf["first_seen_utc"].min()),
        "threatfox_first_seen_max": str(tf["first_seen_utc"].max()),
    }

    summary = {
        "experiment": "01_feed_reliability",
        "snapshot_window": snapshot,
        "feeds": {
            "urlhaus_rows": int(len(uh)),
            "threatfox_rows": int(len(tf)),
            "urlhaus_domains": int(len(uh_dom)),
            "threatfox_domains": int(len(tf_dom)),
            "domain_overlap": int(len(overlap)),
            "overlap_vs_urlhaus": float(len(overlap) / len(uh_dom)) if uh_dom else None,
            "overlap_vs_threatfox": float(len(overlap) / len(tf_dom)) if tf_dom else None,
        },
        "urlhaus_status": status_counts,
        "urlhaus_offline_rate": offline_rate,
        "urlhaus_reporter_gini": gini(reporter_counts.to_numpy()),
        "urlhaus_top_reporters": reporter_counts.head(10).to_dict(),
        "urlhaus_tag_entropy_bits": tag_entropy,
        "urlhaus_unique_tags": int(len(tag_counts)),
        "threatfox_ioc_types": tf["ioc_type"].fillna("unknown").value_counts().to_dict(),
        "threatfox_confidence": {
            "n": int(conf.shape[0]),
            "mean": float(conf.mean()) if len(conf) else None,
            "p50": float(conf.median()) if len(conf) else None,
            "p10": float(conf.quantile(0.1)) if len(conf) else None,
            "p90": float(conf.quantile(0.9)) if len(conf) else None,
        },
        "threatfox_malware_gini": gini(malware_counts.to_numpy()),
        "threatfox_top_malware": malware_counts.head(10).to_dict(),
    }

    out_json = RESULTS_DIR / "01_feed_reliability.json"
    out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    pd.DataFrame({"domain": sorted(overlap)}).to_csv(
        RESULTS_DIR / "domain_overlap_sample.csv", index=False
    )
    print(json.dumps(summary, indent=2))
    print(f"\nWrote {out_json}")


if __name__ == "__main__":
    main()
