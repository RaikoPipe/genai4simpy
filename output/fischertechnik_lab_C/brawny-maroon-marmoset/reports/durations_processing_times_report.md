# Durations & Processing Times Report

## 1. Overview

| Metric | Value |
|---|---|
| Total activity instances | 379 |
| Completed instances (used for fitting) | 374 |
| Failed instances (excluded from fitting) | 5 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Cases | 37 |
| Service time definition | `operation_end_time` − `time:timestamp` (on `start` lifecycle row) |
| Unit | seconds |

## 2. Failure Summary

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| /hbw/unload | 37 | 2 | 0.0541 |
| /vgr/pick_up_and_transport (vgr_1) | 68 | 3 | 0.0441 |
| /vgr/pick_up_and_transport (vgr_2) | 36 | 0 | 0.0 |
| All other activities | — | 0 | 0.0 |

**Total failures: 5 out of 379 instances (1.3%).** All 5 failures occurred in `/hbw/unload` (2 failures, codes 418/401) and `/vgr/pick_up_and_transport` on vgr_1 (3 failures). Failed instances are excluded from service time estimation but their failure probabilities are recorded per activity.

## 3. Service Time Distributions by Activity

### 3.1 High-Confidence Activities (n ≥ 10)

| Activity | Resource(s) | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | vgr_1 | 65 | 34.23 | 14.23 | 0.42 | 10.84 | 52.20 | empirical_quantiles | 0.0441 |
| /vgr/pick_up_and_transport | vgr_2 | 36 | 39.96 | 4.18 | 0.10 | 30.48 | 46.38 | empirical_quantiles | 0.0 |
| /hbw/unload | hbw_2 | 35 | 38.25 | 5.22 | 0.14 | 31.59 | 51.20 | triang(c=1e-06, loc=31.59, scale=21.13) | 0.0541 |
| /hbw/store_empty_bucket | hbw_2 | 34 | 37.01 | 3.70 | 0.10 | 31.73 | 44.03 | uniform(loc=31.73, scale=12.30) | 0.0 |
| /ov/burn | ov_1, ov_2 | 32 | 30.45 | 5.36 | 0.18 | 21.42 | 41.53 | uniform(loc=21.42, scale=20.11) | 0.0 |
| /wt/pick_up_and_transport | wt_1, wt_2 | 29 | 27.72 | 1.71 | 0.06 | 25.81 | 29.53 | empirical_quantiles | 0.0 |
| /mm/deburr | mm_1, mm_2 | 19 | 17.05 | 8.81 | 0.52 | 13.84 | 66.56 | empirical_quantiles | 0.0 |
| /sm/transport | sm_1, sm_2 | 19 | 18.92 | 6.82 | 0.36 | 14.22 | 58.33 | empirical_quantiles | 0.0 |
| /hw/human_review | hw_1 | 15 | 46.81 | 54.25 | 1.16 | 0.33 | 185.06 | empirical_quantiles | 0.0 |
| /hbw/get_empty_bucket | hbw_1 | 14 | 38.38 | 4.23 | 0.11 | 32.95 | 48.11 | empirical_quantiles | 0.0 |
| /hbw/store | hbw_1 | 13 | 37.20 | 3.44 | 0.09 | 30.73 | 40.19 | empirical_quantiles | 0.0 |
| /sm/sort | sm_1, sm_2 | 13 | 11.78 | 2.53 | 0.21 | 8.58 | 21.27 | empirical_quantiles | 0.0 |
| /mm/mill | mm_1, mm_2 | 11 | 8.71 | 3.51 | 0.40 | 5.08 | 14.45 | empirical_quantiles | 0.0 |

### 3.2 Low-Count Activities (n < 10)

| Activity | Resource(s) | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| /mm/drill | mm_2 | 8 | 13.71 | 9.06 | 0.66 | 5.08 | 32.20 | triang(c=0.36, loc=5.08, scale=27.13) | 0.0 |
| /ov/temper | ov_1 | 8 | 51.72 | 0.52 | 0.01 | 51.44 | 53.00 | triang(c=0.07, loc=51.44, scale=1.56) | 0.0 |
| /dm/drill | dm_2 | 4 | 27.13 | 10.93 | 0.40 | 15.81 | 41.95 | triang(c=0.37, loc=15.81, scale=26.14) | 0.0 |
| /dm/lower | dm_2 | 4 | 13.84 | 0.01 | 0.00 | 13.83 | 13.84 | triang(c=0.97, loc=13.83, scale=0.02) | 0.0 |
| /pm/punch_gill | pm_1 | 4 | 26.56 | 1.81 | 0.07 | 23.86 | 27.69 | triang(c=0.91, loc=23.86, scale=3.83) | 0.0 |
| /mm/transport_from_to | mm_1, mm_2 | 3 | 12.35 | 0.10 | 0.01 | 12.20 | 12.45 | triang(c=0.75, loc=12.20, scale=0.25) | 0.0 |
| /dm/cylindrical_drill | dm_2 | 2 | 42.95 | 5.48 | 0.13 | 39.08 | 46.83 | triang(c=0.50, loc=39.08, scale=7.75) | 0.0 |
| /pm/punch_recesses | pm_1 | 2 | 23.75 | 0.11 | 0.00 | 23.67 | 23.83 | triang(c=0.50, loc=23.67, scale=0.16) | 0.0 |
| /pm/punch_ribbing | pm_1 | 2 | 23.57 | 0.32 | 0.01 | 23.34 | 23.80 | triang(c=0.50, loc=23.34, scale=0.45) | 0.0 |

## 4. Resource-Specific Analysis

### 4.1 /vgr/pick_up_and_transport (Split by Resource)

This activity is modeled with separate distributions for vgr_1 and vgr_2 due to physically different robots operating in different process phases:

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| vgr_1 | 65 | 34.23 | 14.23 | 0.42 | 10.84 | 52.20 |
| vgr_2 | 36 | 39.96 | 4.18 | 0.10 | 30.48 | 46.38 |

**Key differences:** vgr_1 has higher variability (CV=0.42 vs 0.10) and a lower mean (34.2s vs 40.0s). vgr_1 handles finishing transport (Floor 1) with more variable distances, while vgr_2 handles initial transport (Floor 2) with more consistent cycle times.

### 4.2 Other Activities with Multiple Resources

Several activities run on multiple resources but are pooled due to low per-resource sample sizes:

| Activity | Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|---|
| /ov/burn | ov_1 | 14 | 27.29 | 5.54 | 0.20 |
| /ov/burn | ov_2 | 18 | 32.92 | 5.36 | 0.16 |
| /mm/deburr | mm_1 | 14 | 18.08 | 13.97 | 0.77 |
| /mm/deburr | mm_2 | 5 | 14.19 | 0.09 | 0.01 |
| /mm/mill | mm_1 | 7 | 5.52 | 0.48 | 0.09 |
| /mm/mill | mm_2 | 4 | 14.30 | 0.21 | 0.01 |
| /sm/sort | sm_1 | 6 | 12.52 | 0.98 | 0.08 |
| /sm/sort | sm_2 | 7 | 11.14 | 4.54 | 0.41 |
| /sm/transport | sm_1 | 9 | 23.62 | 13.02 | 0.55 |
| /sm/transport | sm_2 | 10 | 14.69 | 0.27 | 0.02 |
| /wt/pick_up_and_transport | wt_1 | 14 | 26.00 | 0.08 | 0.00 |
| /wt/pick_up_and_transport | wt_2 | 15 | 29.32 | 0.13 | 0.00 |

**Note:** Some pooled activities show notable resource differences (e.g., /mm/mill: mm_1 mean=5.5s vs mm_2 mean=14.3s; /sm/transport: sm_1 mean=23.6s vs sm_2 mean=14.7s). These differences are likely due to variant-specific sub-processes rather than resource capability differences. The pooled distributions are used due to insufficient per-resource sample sizes for reliable fitting.

## 5. Flagged Outliers (Retained)

The following observations are flagged as statistical outliers (Tukey far fences, k=3) but are **retained** as they represent real process variability:

| Activity | Resource | Value (s) | Mean (s) | Std (s) | Reason |
|---|---|---|---|---|---|
| /hw/human_review | hw_1 | 185.06 | 46.81 | 54.25 | High variability in human review times |
| /hw/human_review | hw_1 | 136.52 | 46.81 | 54.25 | High variability in human review times |
| /hw/human_review | hw_1 | 114.98 | 46.81 | 54.25 | High variability in human review times |
| /hw/human_review | hw_1 | 108.80 | 46.81 | 54.25 | High variability in human review times |
| /mm/deburr | mm_1 | 66.56 | 18.08 | 13.97 | Possible rework or extended cycle |
| /sm/transport | sm_1 | 58.33 | 23.62 | 13.02 | Extended transport time |

No data-defect outlier removals were performed. All flagged values are retained as legitimate process variability.

## 6. Distribution Fitting Notes

### 6.1 Fitting Methodology

- **Parametric gate:** Distributions must pass moment/tail checks AND bootstrap KS test (B=99, α=0.05) to be recommended.
- **Empirical fallback:** For n < 30 or when no parametric fit passes, empirical quantile tables are used (inverse-CDF sampling).
- **Triangular fallback:** For n < 10, triangular(min, median, max) is used as a bounded empirical approximation.

### 6.2 Distribution Family Summary

| Family | Count | Activities |
|---|---|---|
| empirical_quantiles | 10 | /vgr/pick_up_and_transport (vgr_1), /vgr/pick_up_and_transport (vgr_2), /wt/pick_up_and_transport, /mm/deburr, /mm/mill, /sm/transport, /sm/sort, /hw/human_review, /hbw/get_empty_bucket, /hbw/store |
| triang | 9 | /hbw/unload, /ov/temper, /mm/drill, /mm/transport_from_to, /dm/drill, /dm/lower, /dm/cylindrical_drill, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing |
| uniform | 2 | /hbw/store_empty_bucket, /ov/burn |

### 6.3 Sample Size Concerns

Activities with very low sample sizes (n ≤ 4) have high uncertainty in their fitted parameters:

- **n=2:** /dm/cylindrical_drill, /pm/punch_recesses, /pm/punch_ribbing — triangular fallback with min/median/max bounds only
- **n=3:** /mm/transport_from_to — triangular fallback
- **n=4:** /dm/drill, /dm/lower, /pm/punch_gill — triangular fallback

These distributions should be validated with additional data or treated as approximate in simulation results.

## 7. Data Quality Notes

1. **Failed instances excluded:** 5 failed instances (lifecycle:state="failure") were excluded from service time estimation. Their `operation_end_time` values may not reflect true processing duration.
2. **Early-exit cases included:** All completed activities from 24 early-exit cases were included in estimation. These represent valid service times for activities that ran to completion.
3. **Retries included:** Retried activities (new identifier:id) are included as separate instances in service time estimation.
4. **No right-censoring:** No cases were cut by the observation window end.
5. **No left-censoring:** No cases started before the observation window.
