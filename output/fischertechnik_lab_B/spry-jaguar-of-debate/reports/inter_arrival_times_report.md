# Inter-Arrival Times Report

## 1. Overview

This report characterises the arrival (release) process for the Fischertechnik Lab B manufacturing event log. Case arrivals are identified by the earliest timestamp (`time:timestamp` of the `start` lifecycle event) for the `/hbw/unload` activity — the first activity of every case.

**Observation window:** ~99 minutes (5,189 s)
**Total cases:** 38
**Total inter-arrival intervals:** 37

## 2. Overall Inter-Arrival Time Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| Mean IAT | 140.25 s |
| Std Dev | 280.42 s |
| CV | 1.999 |
| Median | 3.19 s |
| Min | 0.56 s |
| Max | 1,336.65 s |

The very high coefficient of variation (CV ≈ 2.0) and the large gap between the median (3.19 s) and the mean (140.25 s) indicate a **highly bursty arrival process**. A single renewal distribution would be a poor fit.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool performed a two-regime decomposition using a threshold of **17.85 s** (log-separation = 0.882, gap-to-burst ratio = 161.5×).

### 3.1 Intra-Burst IATs (Within-Burst Intervals)

| Statistic | Value |
|-----------|-------|
| Count (n) | 24 |
| Mean | 2.44 s |
| Std Dev | 2.38 s |
| CV | 0.975 |
| Median | 1.44 s |
| Min | 0.56 s |
| Max | 9.87 s |

Within bursts, cases arrive rapidly — typically within 1–3 seconds of each other.

### 3.2 Inter-Burst Gaps (Between-Burst Intervals)

| Statistic | Value |
|-----------|-------|
| Count (n) | 13 |
| Mean | 394.67 s (≈ 6.6 min) |
| Std Dev | 357.47 s |
| CV | 0.906 |
| Median | 294.14 s (≈ 4.9 min) |
| Min | 32.27 s |
| Max | 1,336.65 s (≈ 22.3 min) |

Between bursts, the system is idle for several minutes on average.

### 3.3 Burst Size Distribution

| Statistic | Value |
|-----------|-------|
| Number of bursts | 14 |
| Mean burst size | 2.71 cases |
| Min burst size | 1 |
| Max burst size | 9 |

**Burst sizes observed:** [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1]

The burst size distribution is categorical:

| Burst Size | Probability |
|------------|-------------|
| 1 | 0.5714 |
| 2 | 0.0714 |
| 4 | 0.1429 |
| 5 | 0.0714 |
| 6 | 0.0714 |
| 9 | 0.0714 |

Single-case bursts are the most common (8 of 14 bursts), but larger bursts (4–9 cases) account for a substantial share of arrivals.

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

**Rationale:**
- The CV of overall IATs is ~2.0, far exceeding the CV ≈ 1 expected for a renewal (exponential) process.
- The two-regime decomposition cleanly separates 24 short intra-burst intervals (mean 2.44 s) from 13 long inter-burst gaps (mean 394.67 s), with a gap-to-burst ratio of 161.5×.
- The `control_policies.release_rule` is "open (bursty releases)" — there is no WIP cap controlling arrivals.
- Fitting a single distribution to the mixed IATs would produce a poor model that cannot reproduce the observed burst structure.

**Spec parameters written to `arrivals` section:**
- `burst_size`: categorical distribution over {1, 2, 4, 5, 6, 9} with empirical probabilities (n=14)
- `intra_burst_iat`: empirical quantiles (n=24, mean=2.44 s)
- `inter_burst_gap`: empirical quantiles (n=13, mean=394.67 s)

Due to the small sample sizes (24 intra-burst IATs, 13 inter-burst gaps, 14 bursts), parametric distribution fitting is deferred to the distribution-fitting agent. The empirical quantile representation preserves the full observed variability without distributional assumptions.

## 5. Censoring

No cases were excluded. The `initial_state` reports `wip_at_start: 0` and `cases_in_progress: []`, meaning no left-censored cases were present at the observation window start.
