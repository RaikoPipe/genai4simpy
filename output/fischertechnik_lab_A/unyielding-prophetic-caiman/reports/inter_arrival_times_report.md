# Inter-Arrival Times Report — Fischertechnik Manufacturing Simulation

## 1. Data Overview

| Property | Value |
|---|---|
| Cases used (after excluding censored) | 15 |
| Excluded (right-censored) | WF_104_21, WF_108_18, WF_109_16 |
| Observation window | 1993.8 s (~33.2 min) |
| Arrival column | `time:timestamp` (earliest event per case) |

## 2. Overall Inter-Arrival Time Statistics

| Statistic | Value |
|---|---|
| Mean IAT | 142.41 s |
| Std Dev | 261.13 s |
| Coefficient of Variation | 1.83 |
| Min | 0.51 s |
| Median | 1.57 s |
| Max | 799.96 s |

The high CV (1.83) and the large gap between the median (1.57 s) and the mean (142.41 s) indicate a **bimodal arrival process**: short within-burst intervals mixed with long inter-burst gaps.

## 3. Regime Decomposition

The algorithm identified a **two-regime** structure using a threshold of **14.84 s** (log-separation = 0.95, gap-to-burst ratio = 358.8).

### 3.1 Within-Burst IATs (9 observations)

| Statistic | Value |
|---|---|
| Count | 9 |
| Mean | 1.11 s |
| Std Dev | 0.61 s |
| CV | 0.55 |
| Min | 0.51 s |
| Median | 0.90 s |
| Max | 2.36 s |

### 3.2 Inter-Burst Gaps (5 observations)

| Statistic | Value |
|---|---|
| Count | 5 |
| Mean | 396.77 s (~6.6 min) |
| Std Dev | 309.53 s |
| CV | 0.78 |
| Min | 93.41 s |
| Median | 317.87 s |
| Max | 799.96 s (~13.3 min) |

### 3.3 Burst Sizes (6 bursts)

| Burst | Size | Cases |
|---|---|---|
| 1 | 8 | WF_101_30, WF_102_31, WF_103_29, WF_105_21, WF_1106_21, WF_1107_16, WF_108_17, WF_109_15 |
| 2 | 1 | WF_104_20 |
| 3 | 1 | WF_1106_22 |
| 4 | 2 | WF_103_30, WF_105_22 |
| 5 | 2 | WF_101_31, WF_102_32 |
| 6 | 1 | WF_1107_17 |

**Burst size distribution**: {1: 50%, 2: 33.3%, 8: 16.7%}, mean = 2.5

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

The arrival process is modeled as bursts of near-simultaneous case releases separated by longer gaps. This is consistent with:

1. The extraction plan specifying bursty open releases.
2. The control policy `release_rule: "open (bursty releases)"`.
3. The clear two-regime decomposition (CV = 1.83, gap-to-burst ratio = 358.8).

### 4.1 Distribution Fits

| Component | Family | Parameters | Mean | n |
|---|---|---|---|---|
| **Burst size** | categorical | values=[1, 2, 8], probs=[0.5, 0.3333, 0.1667] | 2.5 | 6 |
| **Intra-burst IAT** | triang | loc=0.51, scale=1.85, c=0.21 | 1.11 s | 9 |
| **Inter-burst gap** | triang | loc=93.41, scale=706.55, c=0.32 | 396.77 s | 5 |

### 4.2 Simulation Interpretation

1. Sample a burst size K from the categorical distribution.
2. Generate K arrivals spaced by intra-burst IAT samples (triangular).
3. Wait an inter-burst gap (triangular) before the next burst.
4. Repeat.

**Note on sample sizes**: The inter-burst gap distribution is based on only 5 observations, and burst sizes on 6 bursts. These should be treated as preliminary estimates and refined with additional data if available.

## 5. All Inter-Arrival Times (No Gaps Removed)

```
IAT 1:  0.91 s  (intra-burst)
IAT 2:  1.66 s  (intra-burst)
IAT 3:  1.48 s  (intra-burst)
IAT 4:  0.64 s  (intra-burst)
IAT 5:  0.81 s  (intra-burst)
IAT 6:  0.51 s  (intra-burst)
IAT 7:  0.90 s  (intra-burst)
IAT 8: 633.50 s  (inter-burst gap)
IAT 9: 799.96 s  (inter-burst gap)
IAT 10: 317.87 s  (inter-burst gap)
IAT 11:  2.36 s  (intra-burst)
IAT 12: 139.11 s  (inter-burst gap)
IAT 13:  0.69 s  (intra-burst)
IAT 14:  93.41 s  (inter-burst gap)
```
