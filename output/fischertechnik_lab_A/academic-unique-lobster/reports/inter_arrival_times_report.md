# Inter-Arrival Times Report

## 1. Overview

- **Cases observed:** 18 releases across 9 variants (2 releases per variant)
- **Observation window:** 2021-07-06 15:08:27 – 15:46:30 UTC (span ≈ 2282 s ≈ 38 min)
- **No cases excluded** — all 18 releases are included (right-censored cases have valid release timestamps)

## 2. Overall IAT Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| N (IATs) | 17 |
| Mean | 134.25 s |
| Std Dev | 242.76 s |
| CV | 1.81 |
| Median | 2.00 s |
| Min | 0.51 s |
| Max | 799.96 s |

The high coefficient of variation (CV = 1.81) and the large gap between median (2.0 s) and mean (134.25 s) indicate a **bimodal arrival process**: short inter-arrival times within bursts and long gaps between bursts. A single renewal process would be a poor fit.

## 3. Burst Decomposition (Two-Regime Model)

The `extract_inter_arrival_times` tool identified a **two-regime** structure using an automated threshold of 22.73 s (log-separation = 0.932, gap-to-burst ratio = 237.5).

### 3.1 Within-Burst IATs (intra-burst)

| Statistic | Value |
|-----------|-------|
| N | 11 |
| Mean | 1.59 s |
| Std Dev | 1.44 s |
| CV | 0.91 |
| Median | 0.91 s |
| Min | 0.51 s |
| Max | 5.53 s |

### 3.2 Between-Burst Gaps (inter-burst)

| Statistic | Value |
|-----------|-------|
| N | 6 |
| Mean | 377.46 s |
| Std Dev | 280.87 s |
| CV | 0.74 |
| Median | 299.39 s |
| Min | 93.41 s |
| Max | 799.96 s |

### 3.3 Burst Sizes

| Statistic | Value |
|-----------|-------|
| N (bursts) | 7 |
| Mean | 2.57 |
| Values | [8, 1, 1, 2, 2, 3, 1] |
| Distribution | categorical: {1: 0.4286, 2: 0.2857, 3: 0.1429, 8: 0.1429} |

### 3.4 Burst Timeline

| Burst | Cases | Size | First Release |
|-------|-------|------|---------------|
| 1 | WF_101_30, WF_102_31, WF_103_29, WF_105_21, WF_1106_21, WF_1107_16, WF_108_17, WF_109_15 | 8 | 15:08:27 |
| 2 | WF_104_20 | 1 | 15:19:08 |
| 3 | WF_1106_22 | 1 | 15:32:28 |
| 4 | WF_103_30, WF_105_22 | 2 | 15:37:46 |
| 5 | WF_101_31, WF_102_32 | 2 | 15:40:07 |
| 6 | WF_1107_17, WF_104_21, WF_108_18 | 3 | 15:41:41 |
| 7 | WF_109_16 | 1 | 15:46:30 |

## 4. Variant Mix

Each of the 9 variants appears exactly twice among the 18 releases:

| Variant | Releases |
|---------|----------|
| WF_101 | 2 |
| WF_102 | 2 |
| WF_103 | 2 |
| WF_104 | 2 |
| WF_105 | 2 |
| WF_108 | 2 |
| WF_109 | 2 |
| WF_1106 | 2 |
| WF_1107 | 2 |

**Note:** With only 18 releases across 9 variants, the observed uniform mix (2 per variant) may not reflect steady-state proportions. This is a small-sample observation and should be treated with caution.

## 5. Chosen Arrival Model

**Model: `two_regime_bursts`**

**Justification:** The `extract_inter_arrival_times` tool identified a clear two-regime structure (CV = 1.81, gap-to-burst ratio = 237.5, log-separation = 0.932). The `control_policies.release_rule` is "open (bursty releases)" — not WIP-capped — confirming that arrivals are externally driven in bursts rather than controlled by a WIP limit.

### Spec Parameters (written to `arrivals` section)

| Parameter | Family | Key Values | N |
|-----------|--------|------------|---|
| `burst_size` | categorical | values=[1,2,3,8], probs=[0.4286, 0.2857, 0.1429, 0.1429] | 7 |
| `intra_burst_iat` | empirical_quantiles | mean=1.59 s, quantiles stored | 11 |
| `inter_burst_gap` | triang | loc=93.41, scale=706.55, c=0.292, mean=377.46 s | 6 |

### Caveats

1. **Small sample:** Only 7 bursts and 6 inter-burst gaps were observed. Parameter estimates have high variance.
2. **First burst size = 8:** This single large burst dominates the burst size distribution. In simulation, this may produce occasional large batches that are not representative of the true process.
3. **WF_1106_22 re-release:** Case WF_1106_22 enters via `/hbw/get_empty_bucket` (not `/hbw/unload`), suggesting it may be a re-entry rather than a fresh case. It is included in the arrival extraction as its release timestamp is valid.
4. **Do NOT use the mixed mean IAT of 134.25 s** — this conflates within-burst and between-burst dynamics and would produce incorrect arrival patterns in simulation.
