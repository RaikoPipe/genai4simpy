# Inter-Arrival Times Report

## Overview

- **Cases analysed:** 33 (non-censored)
- **Excluded (left-censored / initial WIP):** WF_101_13, WF_102_14, WF_103_14, WF_104_7, WF_108_9
- **Observation window:** 4326.93 s (~72.1 min)
- **Timestamp column:** `time:timestamp` (earliest per case = release time)

## Global Inter-Arrival Statistics (no gaps removed)

| Statistic | Value |
|-----------|-------|
| N IATs | 32 |
| Mean | 135.22 s |
| Std Dev | 269.72 s |
| CV | 1.99 |
| Min | 0.56 s |
| Median | 3.71 s |
| Max | 1336.65 s |
| Zero IATs | 0 |

The high coefficient of variation (CV ≈ 2.0) and the large spread between median (3.71 s) and mean (135.22 s) indicate a strongly non-exponential arrival process with two distinct regimes.

## Regime Decomposition

The arrival process exhibits a clear **two-regime burst pattern**:

| Metric | Intra-Burst IAT | Inter-Burst Gap |
|--------|-----------------|-----------------|
| N observations | 21 | 11 |
| Mean | 2.61 s | 388.37 s |
| Std Dev | 2.51 s | 343.64 s |
| CV | 0.96 | 0.89 |
| Median | 1.71 s | 299.32 s |
| Min | 0.56 s | 61.95 s |
| Max | 9.87 s | 1336.65 s |

- **Separation threshold:** 24.73 s
- **Gap-to-burst ratio:** 148.7 (gaps are ~149× longer than intra-burst intervals)
- **Log separation:** 0.893

### Burst-Size Distribution

| Burst Size | Count | Probability |
|------------|-------|-------------|
| 1 | 7 | 0.583 |
| 2 | 1 | 0.083 |
| 4 | 1 | 0.083 |
| 5 | 1 | 0.083 |
| 6 | 1 | 0.083 |
| 9 | 1 | 0.083 |

- **Mean burst size:** 2.75 cases
- **Number of bursts:** 12
- **Burst sizes observed:** [9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 2, 1]

## Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:** The inter-arrival time distribution shows a clear bimodal structure with:
1. Short intra-burst intervals (mean 2.61 s, CV 0.96) — cases arriving in rapid succession
2. Long inter-burst gaps (mean 388.37 s, CV 0.89) — quiet periods between bursts
3. A gap-to-burst ratio of 148.7, confirming well-separated regimes
4. The release policy is "open (bursty releases)" with no WIP cap

### Simulation Parameters

The arrival process is modelled as:

1. **Burst size** (categorical distribution over {1, 2, 4, 5, 6, 9} with probabilities [0.583, 0.083, 0.083, 0.083, 0.083, 0.083])
2. **Intra-burst IAT** (empirical quantile distribution, mean 2.61 s, n=21)
3. **Inter-burst gap** (empirical quantile distribution, mean 388.37 s, n=11)

All distributions use empirical quantiles to preserve the observed variability without parametric assumptions. No trace replay of observed case IDs or timestamps is used.
