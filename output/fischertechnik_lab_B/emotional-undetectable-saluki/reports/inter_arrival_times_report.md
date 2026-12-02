# Inter-Arrival Times Report

## 1. Overview

- **Cases analysed**: 38 (all cases, including 3 failure-only cases)
- **Observation window**: 5189.38 s (~86.5 min)
- **First activity**: `/hbw/unload`
- **Censored cases excluded**: none (initial WIP = 0)

## 2. Global Inter-Arrival Times (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| N IATs | 37 |
| Mean | 140.25 s |
| Std | 280.42 s |
| CV | 1.999 |
| Median | 3.19 s |
| Min | 0.56 s |
| Max | 1336.65 s |

The very high coefficient of variation (CV ≈ 2.0) and the large gap between median (3.19 s) and mean (140.25 s) indicate a **bimodal arrival process**: short inter-arrival times within bursts and long gaps between bursts.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool identified a **two-regime** structure:

| Metric | Value |
|--------|-------|
| Regime | two_regime |
| Separation threshold | 17.85 s |
| Log separation | 0.882 |
| Gap-to-burst ratio | 161.5× |

### 3.1 Intra-Burst IATs (within bursts)

| Statistic | Value |
|-----------|-------|
| N | 24 |
| Mean | 2.44 s |
| Std | 2.38 s |
| CV | 0.975 |
| Median | 1.44 s |
| Min | 0.56 s |
| Max | 9.87 s |

### 3.2 Inter-Burst Gaps (between bursts)

| Statistic | Value |
|-----------|-------|
| N | 13 |
| Mean | 394.67 s |
| Std | 357.47 s |
| CV | 0.906 |
| Median | 294.14 s |
| Min | 32.27 s |
| Max | 1336.65 s |

### 3.3 Burst Sizes

| Statistic | Value |
|-----------|-------|
| N bursts | 14 |
| Mean burst size | 2.71 |
| Burst sizes | [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1] |
| Distribution | categorical: {1: 0.571, 2: 0.071, 4: 0.143, 5: 0.071, 6: 0.071, 9: 0.071} |

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. The decomposition tool identified a clear **two_regime** structure with a gap-to-burst ratio of 161.5×.
2. The CV of the global IAT (1.999) is far too high for a simple renewal process.
3. The extraction plan explicitly calls for a bursty arrival model.
4. The `control_policies.release_rule` is "open (bursty releases)" — not WIP-capped.

### Parameters (written to spec)

All distributions use **empirical quantiles** (non-parametric) to preserve the observed variability without assuming a parametric family:

- **Burst size**: categorical distribution over {1, 2, 4, 5, 6, 9} with probabilities {0.571, 0.071, 0.143, 0.071, 0.071, 0.071} (n=14)
- **Intra-burst IAT**: empirical quantiles, mean 2.44 s (n=24)
- **Inter-burst gap**: empirical quantiles, mean 394.67 s (n=13)

### Simulation Logic

1. Draw a burst size K from the categorical distribution.
2. Generate K arrivals spaced by intra-burst IAT samples (empirical).
3. After the burst, wait for an inter-burst gap sample (empirical) before the next burst.

## 5. Notes

- No left-censored cases were excluded (initial WIP = 0 per spec).
- All 38 cases are included as arrivals, per the extraction plan.
- The long gaps between bursts are part of the arrival process and are NOT removed as outliers.
