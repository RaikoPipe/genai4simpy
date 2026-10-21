# Durations & Processing Times Report

## 1. Overview

Service durations (processing times) were extracted from the cleaned event log using `operation_end_time − time:timestamp` on rows where `lifecycle:transition = 'start'`. This captures actual service time, excluding queueing delay.

| Attribute | Value |
|---|---|
| Total activity instances | 192 (184 success, 8 failure) |
| Distinct activities | 20 |
| Cases excluded from estimation | WF_104_21, WF_108_18, WF_109_16, WF_1107_17 |
| Duration unit | seconds |
| Failed attempts included in durations | Yes (each event_id = one attempt) |
| Failure codes | 401, 418 (unified retry mechanism) |

## 2. Service Duration Summary by Activity

All durations are in **seconds**. Machine pairs performing the same activity are pooled (mm_1/mm_2, ov_1/ov_2, sm_1/sm_2, hbw_1/hbw_2, wt_1/wt_2).

| Activity | N | Mean | Std | CV | Min | Max | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 23.99 | 2.86 | 0.12 | 21.97 | 26.02 | triang (fallback, N<10) | 0.000 |
| /dm/lower | 2 | 14.01 | 0.19 | 0.01 | 13.88 | 14.14 | triang (fallback, N<10) | 0.000 |
| /hbw/get_empty_bucket | 11 | 37.06 | 5.04 | 0.14 | 30.80 | 48.59 | empirical_quantiles | 0.000 |
| /hbw/store | 3 | 37.98 | 3.95 | 0.10 | 34.64 | 42.34 | triang (fallback, N<10) | 0.000 |
| /hbw/store_empty_bucket | 13 | 40.68 | 8.06 | 0.20 | 32.64 | 65.14 | empirical_quantiles | **0.154** |
| /hbw/unload | 13 | 38.95 | 6.29 | 0.16 | 32.74 | 52.25 | empirical_quantiles | 0.000 |
| /hw/human_review | 14 | 14.00 | 19.21 | 1.37 | 0.44 | 62.25 | empirical_quantiles | 0.000 |
| /mm/deburr | 9 | 14.46 | 0.36 | 0.03 | 14.05 | 15.05 | triang (fallback, N<10) | 0.000 |
| /mm/drill | 4 | 14.44 | 6.57 | 0.45 | 5.28 | 20.91 | triang (fallback, N<10) | 0.000 |
| /mm/mill | 6 | 6.67 | 3.80 | 0.57 | 5.05 | 14.44 | triang (fallback, N<10) | 0.000 |
| /mm/transport_from_to | 2 | 12.87 | 0.39 | 0.03 | 12.59 | 13.14 | triang (fallback, N<10) | 0.000 |
| /ov/burn | 12 | 29.58 | 6.63 | 0.22 | 21.42 | 41.78 | empirical_quantiles | 0.000 |
| /ov/temper | 5 | 51.54 | 0.06 | 0.00 | 51.45 | 51.61 | triang (fallback, N<10) | 0.000 |
| /pm/punch_gill | 1 | 27.48 | 0.00 | — | 27.48 | 27.48 | constant (single obs) | 0.000 |
| /pm/punch_recesses | 2 | 23.64 | 0.27 | 0.01 | 23.45 | 23.83 | triang (fallback, N<10) | 0.000 |
| /pm/punch_ribbing | 2 | 27.39 | 5.41 | 0.20 | 23.56 | 31.22 | triang (fallback, N<10) | 0.000 |
| /sm/sort | 6 | 50.15 | 95.83 | 1.91 | 8.36 | 245.70 | triang (fallback, N<10) | 0.000 |
| /sm/transport | 9 | 17.52 | 3.01 | 0.17 | 14.39 | 21.58 | triang (fallback, N<10) | 0.000 |
| /vgr/pick_up_and_transport | 53 | 40.40 | 13.64 | 0.34 | 13.11 | 88.38 | empirical_quantiles | **0.094** |
| /wt/pick_up_and_transport | 14 | 27.38 | 1.55 | 0.06 | 25.91 | 29.24 | empirical_quantiles | 0.000 |

## 3. Failure Analysis

8 failures observed across 192 instances (4.2% overall). Failures are concentrated in two activities:

| Activity | Total Attempts | Failures | Failure Rate | Status Codes |
|---|---|---|---|---|
| /vgr/pick_up_and_transport | 53 | 5 | 9.4% | 401, 418 |
| /hbw/store_empty_bucket | 13 | 2 | 15.4% | 401, 418 |
| All other activities | 126 | 0 | 0.0% | — |

Both status codes (401, 418) are treated as a unified retry mechanism. Failed attempts are included in duration estimation.

## 4. Resource-Specific Observations

### 4.1 VGR Transport (vgr_1 vs vgr_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| vgr_1 | 37 | 40.20 | 16.21 | 0.40 | 13.11 | 88.38 |
| vgr_2 | 16 | 40.85 | 3.76 | 0.09 | 35.73 | 45.30 |

**Observation:** vgr_1 serves diverse routes with high variability (CV=0.40), while vgr_2 serves a single route with very low variability (CV=0.09). Means are similar (~40s). The pooled empirical_quantiles distribution is used in the spec; resource-specific distributions are available for model refinement.

### 4.2 Sort Activity (sm_1 vs sm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| sm_1 | 4 | 11.70 | 2.28 | 0.20 | 8.58 | 13.95 |
| sm_2 | 2 | 127.03 | 167.82 | 1.32 | 8.36 | 245.70 |

**Observation:** Extreme difference between resources. sm_2 has one very long observation (245.7s) that dominates the mean. This is retained as real variability — insufficient evidence of a data defect. The pooled distribution is highly skewed.

### 4.3 Mill Activity (mm_1 vs mm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| mm_1 | 5 | 5.12 | 0.10 | 0.02 | 5.05 | 5.28 |
| mm_2 | 1 | 14.44 | 0.00 | — | 14.44 | 14.44 |

**Observation:** mm_1 is very consistent (~5.1s). The single mm_2 observation (14.4s) is much longer. With only 1 sample from mm_2, the pooled estimate may be skewed.

### 4.4 Other Resource-Specific Notes

- **/ov/burn:** ov_1 (n=8, mean=27.2s) vs ov_2 (n=4, mean=34.3s). Moderate difference, pooled.
- **/sm/transport:** sm_1 (n=5, mean=19.9s) vs sm_2 (n=4, mean=14.5s). Different means, pooled.
- **/wt/pick_up_and_transport:** wt_1 (n=8, mean=26.1s) vs wt_2 (n=6, mean=29.1s). Different means, pooled.
- **/mm/deburr:** mm_1 (n=8, mean=14.5s) vs mm_2 (n=1, mean=14.2s). Consistent, pooled.

## 5. Distribution Fitting Notes

- **N ≥ 30 threshold:** Only `/vgr/pick_up_and_transport` (n=53) and `/vgr/pick_up_and_transport|vgr_1` (n=37) approach the parametric fitting threshold. The vgr_1 subgroup passed the bootstrap KS test with a triang fit (p=0.22).
- **empirical_quantiles:** Used for activities with 10 ≤ N < 30 where no parametric fit passed the moment/tail gate and bootstrap KS test.
- **triang fallback:** Used for activities with N < 10. Parameters derived from (min, median, max).
- **constant:** Used for `/pm/punch_gill` (N=1, single observation).
- **Near-deterministic:** `/ov/temper` (CV=0.001, std=0.056s) and `/mm/deburr` (CV=0.025) show near-zero variability.

## 6. Flagged Outliers (Retained)

The following observations are flagged as statistical outliers but **retained** as real process variability:

| Activity | Resource | Duration (s) | Reason |
|---|---|---|---|
| /sm/sort | sm_2 | 245.70 | Extreme value (sm_1 mean=11.7s vs this observation). Retained — may reflect different sort complexity. |
| /hw/human_review | hw_1 | 62.25 | High CV (1.37) driven by long-tail reviews. Retained — human process variability. |
| /vgr/pick_up_and_transport | vgr_1 | 88.38 | Long transport route. Retained — route-dependent variability. |
| /mm/mill | mm_2 | 14.44 | Single mm_2 observation much longer than mm_1 mean (5.1s). Retained — insufficient evidence of defect. |

## 7. Data Quality Notes

- No data-defect removals were performed. All observations are retained.
- The `/hbw/unload` activity had one near-zero duration (0.016s) in the full dataset, but this was from an excluded censored case (WF_104_21). After exclusion, the minimum is 32.74s.
- `/hw/human_review` shows extreme right-skew (median=3.75s, mean=14.0s, max=62.25s). This reflects real human process variability (quick reviews vs. extended inspection).
