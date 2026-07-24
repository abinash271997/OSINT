# Paper 0 — Thin draft (abstract + methods)

**Working title:** Measuring Reliability and Decay of Open Malicious-URL Intelligence: Cross-Feed Corroboration and Time-to-Offline Survival

**Status:** Thin draft — locks the claim and design before full writing.  
**Data policy:** Public OSINT feeds only (Abuse.ch). No employer / proprietary telemetry.

---

## Abstract (draft)

Open-source threat intelligence (OSINT) feeds publish malicious URLs and indicators at high volume, yet practitioners lack a shared measurement of *how reliable* those signals are, *how redundant* feeds are with each other, and *how quickly* listed infrastructure goes offline. We propose the **OSINT Signal Reliability (OSR)** protocol: normalize indicators, quantify cross-feed corroboration, calibrate source/reporter confidence, and estimate **time-to-offline** as a public outcome proxy for signal decay. Using recent dumps from abuse.ch URLhaus and ThreatFox, we show that domain-level overlap between feeds is low (feeds are complementary, not mirrors), that contributor volume is highly concentrated, and that online→offline transitions admit standard survival analysis. OSR is intended as a reusable evaluation spine for later work on phishing early-warning, exploit-intel fusion, and decision-theoretic IOC triage—without requiring private platform labels.

**Keywords:** OSINT, threat intelligence, survival analysis, indicator decay, feed fusion, reliability

---

## Research questions

1. **RQ1 (redundancy):** What fraction of URLhaus domains also appear in ThreatFox (and vice versa) over a matched recent window?
2. **RQ2 (decay):** Conditional on listing, what is the distribution of time from `dateadded` to observed offline (or censoring if still online)?
3. **RQ3 (heterogeneity):** Does time-to-offline differ by **primary URLhaus tag** (first campaign/malware tag)? Note: recent dumps often set `threat=malware_download` for all rows, so `threat` alone is not a usable stratum.
4. **RQ4 (reliability spine):** Which OSR summary statistics (overlap, Gini of reporters, offline rate, KM curves) should be reported whenever a new open feed is evaluated?

---

## Methods (locked for v0)

### Data

| Feed | Artifact | Role |
|------|----------|------|
| URLhaus | `csv_recent` | Primary URL listings; `dateadded`, `url_status`, `last_online`, tags, reporter |
| ThreatFox | `json/recent` | Cross-feed corroboration; confidence_level; malware family |

Refresh policy for experiments: snapshot date recorded in `results/*_summary.json`. Cite abuse.ch Terms of Use.

### Unit of analysis

- **URL row** for survival (URLhaus).
- **Approximate registrable domain** (last two DNS labels) for cross-feed overlap (prototype heuristic; upgrade to Public Suffix List in a later revision).

### Outcomes

- **Event:** URL status becomes `offline` (as reported by URLhaus at snapshot time).
- **Time origin:** `dateadded` (UTC).
- **Event time:** prefer `last_online` when parseable and ≥ `dateadded`; otherwise treat as interval-censored / use snapshot time heuristics documented in code.
- **Censoring:** status still `online` at snapshot → right-censored at snapshot timestamp.

### Statistics

- Descriptive: overlap rates, reporter/malware Gini, tag entropy, ThreatFox confidence quantiles.
- Survival: Kaplan–Meier overall; stratified KM by **primary tag** where n is adequate; median survival + CI.
- Log-rank between top-2 primary-tag strata; Cox PH only if proportional-hazards diagnostics pass (later).

### Limitations (state upfront in any submission)

- Recent dumps are **left-truncated** and biased toward currently tracked campaigns.
- Offline is a **weak outcome** (takedown, sinkhole, ephemeral hosting, or feed hygiene—not ground-truth “harm stopped”).
- Domain extraction without PSL mis-aggregates some ccTLD structures.
- Cross-sectional snapshot ≠ longitudinal panel; full paper should add repeated snapshots.

---

## Claim this draft commits us to

> Open malicious-URL feeds are poorly redundant with each other, and listed URLs exhibit measurable time-to-offline structure that can be reported with standard survival tools—forming a public, reproducible reliability layer (OSR) for subsequent OSINT research.

---

## Mapping to code

| RQ | Script |
|----|--------|
| RQ1, descriptive reliability | `scripts/01_feed_reliability.py` |
| RQ2–RQ3 survival + plots | `scripts/02_time_to_offline_survival.py` → `km_overall.png`, `km_by_primary_tag.png` |
| Shared loaders | `osr/data_loaders.py` |
