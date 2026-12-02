# Inter-Arrival Times Report

## Overview

| Metric | Value |
|--------|-------|
| Total releases (cases) | 38 |
| Observation window | 5,189.4 s (~86.5 min) |
| Total inter-arrival intervals | 37 |
| Left-censored cases | 0 |
| Right-censored cases | 0 |
| Arrival model | **two_regime_bursts** |

## Global Inter-Arrival Times (No Gaps Removed)

The overall inter-arrival time distribution mixes both intra-burst and inter-burst regimes. These raw statistics are provided for reference but should **not** be used directly for modeling — the two-regime decomposition below is the correct representation.

| Statistic | Value (seconds) |
|-----------|----------------|
| Count | 37 |
| Mean | 140.25 |
| Std | 280.42 |
| CV | 1.999 |
| Min | 0.56 |
| Median | 3.19 |
| Max | 1,336.65 |

The high coefficient of variation (CV ≈ 2.0) and the large gap between median (3.19 s) and mean (140.25 s) indicate a strongly bimodal distribution — arrivals cluster in bursts separated by long idle periods.

## Regime Decomposition

### Detection Method

Bursts were identified using the **gap-to-burst ratio** of **161.5×** (from the topology report). A threshold of **17.85 s** separates intra-burst intervals from inter-burst gaps. The log-separation score is **0.882**, confirming two well-separated regimes.

### Within-Burst Inter-Arrival Times (Intra-Burst IAT)

These are the short intervals between consecutive cases **within** the same burst.

| Statistic | Value (seconds) |
|-----------|----------------|
| Count | 24 |
| Mean | 2.44 |
| Std | 2.38 |
| CV | 0.975 |
| Min | 0.56 |
| Median | 1.44 |
| Max | 9.87 |

**Percentiles:**

| Percentile | Value (s) |
|------------|-----------|
| P05 | 0.63 |
| P10 | 0.65 |
| P25 | 0.74 |
| P50 | 1.44 |
| P75 | 3.05 |
| P90 | 5.72 |
| P95 | 6.57 |

### Between-Burst Inter-Arrival Times (Inter-Burst Gap)

These are the long gaps **between** bursts.

| Statistic | Value (seconds) |
|-----------|----------------|
| Count | 13 |
| Mean | 394.67 |
| Std | 357.47 |
| CV | 0.906 |
| Min | 32.27 |
| Median | 294.14 |
| Max | 1,336.65 |

**Percentiles:**

| Percentile | Value (s) |
|------------|-----------|
| P05 | 50.08 |
| P10 | 87.48 |
| P25 | 193.35 |
| P50 | 294.14 |
| P75 | 478.22 |
| P90 | 1,049.85 |
| P95 | 1,336.65 |

### Burst Size Distribution

| Statistic | Value |
|-----------|-------|
| Number of bursts | 14 |
| Mean burst size | 2.71 |
| Min burst size | 1 |
| Max burst size | 9 |

**Distribution (categorical):**

| Burst Size | Probability | Frequency |
|------------|-------------|-----------|
| 1 | 0.5714 | 8 |
| 2 | 0.0714 | 1 |
| 4 | 0.1429 | 2 |
| 5 | 0.0714 | 1 |
| 6 | 0.0714 | 1 |
| 9 | 0.0714 | 1 |

**Burst sizes in chronological order:** [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1]

Over half (57%) of bursts are single-case releases. The largest burst contains 9 cases.

## Chosen Model: `two_regime_bursts`

### Rationale

1. **Two-regime detection**: The gap-to-burst ratio of 161.5× and log-separation of 0.882 clearly separate intra-burst IATs (mean 2.4 s) from inter-burst gaps (mean 394.7 s).
2. **Open release policy**: The control policy specifies `"release_rule": "open (bursty releases)"` — no WIP cap governs arrivals.
3. **High CV**: The overall CV of 2.0 is inconsistent with a simple renewal process (exponential would have CV = 1.0).
4. **No censoring**: All 38 cases are fully observed; no left- or right-censored cases to exclude.

### Simulation Implementation

The arrival process is modeled as:

1. **Gap process**: Sample the time until the next burst from the `inter_burst_gap` empirical distribution (13 observations).
2. **Burst size**: Sample the number of cases in the burst from the `burst_size` categorical distribution.
3. **Within-burst spacing**: For each case within a burst (after the first), sample the inter-arrival time from the `intra_burst_iat` empirical distribution (24 observations).

All three distributions use empirical quantiles (or categorical for burst size) to preserve the observed variability without parametric assumptions.

### Spec Section Written

The `arrivals` section of `simulation_spec.json` has been written with:
- `model`: `"two_regime_bursts"`
- `burst_size`: categorical distribution over {1, 2, 4, 5, 6, 9}
- `intra_burst_iat`: empirical quantiles (n=24, mean=2.44 s)
- `inter_burst_gap`: empirical quantiles (n=13, mean=394.67 s)
