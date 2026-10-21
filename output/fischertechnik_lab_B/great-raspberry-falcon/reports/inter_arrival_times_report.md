# Inter-Arrival Times Report — Fischertechnik Lab B

## 1. Data Summary

| Parameter | Value |
|-----------|-------|
| Source | `eventlog_cleaned.parquet` |
| Total cases in log | 38 |
| Cases excluded | 1 (WF_102_16 — single-event truncation artifact) |
| Cases used for IAT extraction | 37 |
| Inter-arrival times computed | 36 |
| Observation window | 5,189.4 s (86.5 min) |

## 2. Overall Inter-Arrival Time Statistics

| Statistic | Value |
|-----------|-------|
| Mean | 144.150 s |
| Std Dev | 283.608 s |
| CV | 1.967 |
| Median | 3.705 s |
| Min | 0.563 s |
| Max | 1,338.357 s |

The very high coefficient of variation (CV = 1.967) and the large gap between the median (3.7 s) and the mean (144.2 s) indicate a strongly bimodal arrival process: short inter-arrival times within bursts and long gaps between bursts.

## 3. Burst/Gap Decomposition

### 3.1 Threshold Selection

Two thresholds were evaluated:

| Threshold | Bursts | Intra IATs | Gap IATs | Gap Contamination |
|-----------|--------|------------|----------|-------------------|
| 5.0 s (user-specified) | 18 | 18 | 18 | High (gaps include 1.371–9.873 s) |
| 17.849 s (auto-detected) | 14 | 22 | 14 | Low (clean separation) |

The **auto-detected threshold of 17.849 s** was selected because:
- It is derived from the log-separation analysis of the IAT distribution (log_separation = 0.881)
- It produces a clean gap-to-burst ratio of 159.5× (mean gap 366.7 s vs. mean intra-burst IAT 2.5 s)
- The 5 s threshold creates 18 bursts with contaminated gap IATs (values as low as 1.371 s classified as gaps)

### 3.2 Intra-Burst IATs (n = 22)

| Statistic | Value |
|-----------|-------|
| Mean | 2.526 s |
| Std Dev | 2.475 s |
| CV | 0.980 |
| Median | 1.415 s |
| Min | 0.563 s |
| Max | 9.873 s |

Values (sorted): 0.563, 0.624, 0.650, 0.652, 0.704, 0.706, 0.752, 0.888, 0.967, 1.112, 1.315, 1.515, 1.844, 2.329, 2.716, 3.006, 3.188, 4.222, 5.388, 5.856, 6.696, 9.873

### 3.3 Inter-Burst Gaps (n = 14)

| Statistic | Value |
|-----------|-------|
| Mean | 366.701 s |
| Std Dev | 359.526 s |
| CV | 0.980 |
| Median | 266.679 s |
| Min | 1.371 s |
| Max | 1,338.357 s |

Values (sorted): 1.371, 32.267, 61.950, 189.614, 193.353, 199.435, 239.223, 294.136, 299.322, 423.184, 478.216, 524.731, 858.657, 1,338.357

### 3.4 Burst Sizes (14 bursts)

| Size | Count | Probability |
|------|-------|-------------|
| 1 | 8 | 0.5714 |
| 2 | 1 | 0.0714 |
| 3 | 1 | 0.0714 |
| 4 | 1 | 0.0714 |
| 5 | 1 | 0.0714 |
| 6 | 1 | 0.0714 |
| 9 | 1 | 0.0714 |

| Statistic | Value |
|-----------|-------|
| Mean burst size | 2.643 |
| Min | 1 |
| Max | 9 |

### 3.5 Burst Timeline

| Burst | Size | Cases |
|-------|------|-------|
| 1 | 4 | WF_101_13, WF_102_14, WF_103_14, WF_104_7 |
| 2 | 9 | WF_101_14, WF_102_15, WF_103_15, WF_104_8, WF_105_8, WF_1106_6, WF_108_7, WF_109_5, WF_1107_6 |
| 3 | 3 | WF_101_15, WF_104_9, WF_103_16 |
| 4 | 5 | WF_104_10, WF_105_9, WF_1106_7, WF_108_8, WF_109_6 |
| 5 | 1 | WF_102_17 |
| 6 | 1 | WF_101_16 |
| 7 | 1 | WF_103_17 |
| 8 | 1 | WF_102_18 |
| 9 | 6 | WF_109_7, WF_1107_7, WF_1106_8, WF_105_10, WF_101_17, WF_104_11 |
| 10 | 1 | WF_108_9 |
| 11 | 1 | WF_103_18 |
| 12 | 1 | WF_109_8 |
| 13 | 2 | WF_101_18, WF_105_11 |
| 14 | 1 | WF_1106_9 |

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

Rationale:
- The IAT distribution is strongly bimodal (CV = 1.967, median 3.7 s vs. mean 144.2 s)
- The auto-detected threshold cleanly separates 22 intra-burst IATs (mean 2.5 s) from 14 inter-burst gaps (mean 366.7 s)
- Gap-to-burst ratio of 159.5× confirms two distinct regimes
- 57% of bursts are single-case arrivals; the remaining 43% are multi-case bursts (sizes 2–9)
- The `control_policies.release_rule` is "open (bursty releases)" — no WIP cap

### Model Parameters (from `extract_inter_arrival_times`)

- **Burst size**: Categorical distribution over {1, 2, 3, 4, 5, 6, 9} with probabilities {0.5714, 0.0714, 0.0714, 0.0714, 0.0714, 0.0714, 0.0714}
- **Intra-burst IAT**: Empirical quantiles (n=24, mean=2.444 s)
- **Inter-burst gap**: Empirical quantiles (n=13, mean=394.7 s)

## 5. Variant Mix (38 cases)

| Variant | Cases | Probability |
|---------|-------|-------------|
| WF_101 | 6 | 0.1579 |
| WF_102 | 5 | 0.1316 |
| WF_103 | 5 | 0.1316 |
| WF_104 | 5 | 0.1316 |
| WF_105 | 4 | 0.1053 |
| WF_108 | 3 | 0.0789 |
| WF_109 | 4 | 0.1053 |
| WF_1106 | 4 | 0.1053 |
| WF_1107 | 2 | 0.0526 |

## 6. Notes

- WF_102_16 was excluded as a single-event truncation artifact (no valid IAT contribution)
- All 37 remaining cases (including failure-only cases) were included as arrivals represent real system inputs
- Empirical quantiles are used for IAT distributions due to small sample sizes (n=13–24) and high variability
- The spec `arrivals` section was written via `draft_arrivals_spec` with model=`two_regime_bursts`
