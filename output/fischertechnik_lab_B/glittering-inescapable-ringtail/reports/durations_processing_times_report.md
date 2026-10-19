# Phase 4a — Processing Time (Duration) Extraction Report

## 1. Overview

- **Source**: `eventlog_cleaned.parquet` (1,383 event rows, 461 activity instances)
- **Duration formula**: `operation_end_time − time:timestamp` (start lifecycle transition)
- **Unit**: seconds
- **Exclusions**: 9 failed instances excluded from duration estimation (failure probabilities extracted separately)
- **Total successful instances**: 452

## 2. Duration Summary Table

| Activity | Resource(s) | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | dm_2 | 4 | 30.82 | 2.65 | 0.09 | 26.91 | 32.81 | triang (fallback, n<5) | 0.000 |
| /dm/lower | dm_2 | 4 | 13.93 | 0.11 | 0.01 | 13.81 | 14.03 | triang (fallback, n<5) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | 15 | 39.40 | 5.11 | 0.13 | 33.59 | 51.72 | empirical_quantiles | 0.000 |
| /hbw/store | hbw_1 | 14 | 37.73 | 2.80 | 0.07 | 33.77 | 42.23 | empirical_quantiles | 0.000 |
| /hbw/store_empty_bucket | hbw_1, hbw_2 | 35 | 36.82 | 5.95 | 0.16 | 9.30 | 44.34 | empirical_quantiles | 0.054 |
| /hbw/unload | hbw_2 | 36 | 39.87 | 5.75 | 0.14 | 32.53 | 52.36 | triang (parametric) | 0.053 |
| /hw/human_review | hw_1 | 24 | 20.92 | 29.94 | 1.43 | 0.11 | 98.14 | empirical_quantiles | 0.000 |
| /mm/deburr | mm_1, mm_2 | 25 | 14.39 | 0.67 | 0.05 | 13.84 | 16.45 | empirical_quantiles | 0.000 |
| /mm/drill | mm_2 | 7 | 11.13 | 5.46 | 0.49 | 5.28 | 15.66 | triang (fallback, n<10) | 0.000 |
| /mm/mill | mm_1, mm_2 | 19 | 7.61 | 5.58 | 0.73 | 4.91 | 14.66 | empirical_quantiles | 0.000 |
| /mm/transport_from_to | mm_1, mm_2 | 3 | 15.67 | 6.36 | 0.41 | 11.75 | 23.05 | triang (fallback, n<3) | 0.000 |
| /ov/burn | ov_1, ov_2 | 33 | 34.15 | 39.87 | 1.17 | 9.25 | 218.69 | weibull_min (parametric) | 0.000 |
| /ov/temper | ov_1 | 14 | 52.69 | 1.28 | 0.02 | 50.92 | 54.36 | empirical_quantiles | 0.000 |
| /pm/punch_gill | pm_1 | 3 | 27.75 | 0.46 | 0.02 | 27.45 | 28.28 | triang (fallback, n<3) | 0.000 |
| /pm/punch_recesses | pm_1 | 5 | 23.35 | 0.18 | 0.01 | 23.16 | 23.61 | triang (fallback, n<5) | 0.000 |
| /pm/punch_ribbing | pm_1 | 5 | 24.75 | 3.70 | 0.15 | 22.83 | 31.36 | triang (fallback, n<5) | 0.000 |
| /sm/sort | sm_1, sm_2 | 16 | 14.11 | 5.87 | 0.42 | 8.73 | 47.39 | empirical_quantiles | 0.000 |
| /sm/transport | sm_1, sm_2 | 21 | 19.87 | 4.86 | 0.24 | 14.09 | 44.47 | empirical_quantiles | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | 126 | 37.94 | 10.68 | 0.28 | 11.03 | 55.31 | empirical_quantiles | 0.008 |
| /wt/pick_up_and_transport | wt_1, wt_2 | 37 | 27.45 | 2.10 | 0.08 | 25.92 | 29.85 | empirical_quantiles | 0.098 |

## 3. Planned vs Actual Duration Comparison

| Activity | Planned (s) | Actual (s) | Ratio | Assessment |
|---|---|---|---|---|
| /dm/cylindrical_drill | 47.0 | 30.8 | 0.66 | Actual shorter |
| /dm/lower | 14.0 | 13.9 | 1.00 | Match |
| /hbw/get_empty_bucket | 46.0 | 39.4 | 0.86 | Actual shorter |
| /hbw/store | 46.0 | 37.7 | 0.82 | Actual shorter |
| /hbw/store_empty_bucket | 47.0 | 36.8 | 0.78 | Actual shorter |
| /hbw/unload | 52.0 | 39.9 | 0.77 | Actual shorter |
| /hw/human_review | 102.0 | 16.7 | 0.16 | Actual much shorter (variable review) |
| /mm/deburr | 14.2 | 14.4 | 1.02 | Match |
| /mm/drill | 17.7 | 11.1 | 0.63 | Actual shorter |
| /mm/mill | 7.4 | 7.6 | 1.03 | Match |
| /mm/transport_from_to | 12.0 | 15.7 | 1.31 | Actual longer |
| /ov/burn | 222.0 | 34.2 | 0.15 | Actual much shorter (concurrent execution) |
| /ov/temper | 56.0 | 52.7 | 0.94 | Match |
| /pm/punch_gill | 35.0 | 27.8 | 0.79 | Actual shorter |
| /pm/punch_recesses | 39.0 | 23.3 | 0.60 | Actual shorter |
| /pm/punch_ribbing | 39.0 | 24.7 | 0.63 | Actual shorter |
| /sm/sort | 11.6 | 14.1 | 1.21 | Actual longer |
| /sm/transport | 16.9 | 19.9 | 1.18 | Actual longer |
| /vgr/pick_up_and_transport | 36.4 | 37.9 | 1.04 | Match |
| /wt/pick_up_and_transport | 23.9 | 27.5 | 1.15 | Actual longer |

**Key observations:**
- **Close match (90-110%)**: /dm/lower, /mm/deburr, /mm/mill, /ov/temper, /vgr/pick_up_and_transport
- **Actual shorter**: /hbw/* activities (77-86%), /ov/burn (15% — concurrent execution), /hw/human_review (16% — variable review), /pm/* activities (60-79%)
- **Actual longer**: /mm/transport_from_to (131%), /sm/sort (121%), /sm/transport (118%), /wt/pick_up_and_transport (115%)

## 4. Resource-Level Duration Differences

Activities with measurable resource-level differences (kept pooled in spec, documented here):

### /ov/burn
| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| ov_1 | 21 | 26.79 | 5.27 | 0.20 |
| ov_2 | 12 | 47.03 | 54.72 | 1.16 |

**Note**: ov_2 has a large outlier (218.69s) inflating the mean and std. Without this outlier, ov_2 mean would be ~34s.

### /mm/mill
| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| mm_1 | 15 | 5.80 | 2.30 | 0.40 |
| mm_2 | 4 | 14.40 | 0.21 | 0.01 |

**Note**: mm_1 and mm_2 have very different milling durations. mm_2 has low variability (CV=0.01) but small sample.

### /vgr/pick_up_and_transport
| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| vgr_1 | 84 | 36.50 | 13.82 | 0.38 |
| vgr_2 | 42 | 40.83 | 4.23 | 0.10 |

**Note**: vgr_1 has higher variability (CV=0.38) due to diverse transport distances. vgr_2 is more consistent.

### /wt/pick_up_and_transport
| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| wt_1 | 23 | 26.20 | 0.59 | 0.02 |
| wt_2 | 14 | 29.50 | 0.13 | 0.00 |

**Note**: Both resources have very low variability. wt_2 is ~3s longer on average.

### /sm/sort
| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| sm_1 | 10 | 16.92 | 11.15 | 0.66 |
| sm_2 | 6 | 9.43 | 0.78 | 0.08 |

**Note**: sm_1 has high variability (CV=0.66) with an outlier at 47.39s. sm_2 is very consistent.

### /sm/transport
| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| sm_1 | 13 | 23.20 | 7.43 | 0.32 |
| sm_2 | 8 | 14.46 | 0.25 | 0.02 |

**Note**: sm_1 has higher variability and longer durations. sm_2 is very consistent.

### /mm/deburr
| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| mm_1 | 21 | 14.41 | 0.67 | 0.05 |
| mm_2 | 4 | 14.32 | 0.12 | 0.01 |

**Note**: Very similar means across resources. mm_2 has lower variability but small sample.

## 5. Failed Instances (Excluded from Duration Estimation)

9 failed instances were excluded from duration fitting. Failure probabilities per activity:

| Activity | Failures | Total Attempts | Failure Probability |
|---|---|---|---|
| /hbw/unload | 2 | 38 | 0.053 |
| /hbw/store_empty_bucket | 2 | 36 | 0.056 |
| /wt/pick_up_and_transport | 4 | 27 | 0.148 |
| /vgr/pick_up_and_transport | 1 | 85 | 0.012 |

**Note**: /wt/pick_up_and_transport has the highest failure rate (14.8%), concentrated on wt_1 (4/27). wt_2 had 0 failures in 14 attempts.

## 6. Distribution Fitting Summary

| Category | Count | Activities |
|---|---|---|
| Parametric (passed gate) | 2 | /hbw/unload (triang), /ov/burn (weibull_min) |
| Empirical quantiles (n≥10) | 11 | /hbw/get_empty_bucket, /hbw/store, /hbw/store_empty_bucket, /hw/human_review, /mm/deburr, /mm/mill, /ov/temper, /sm/sort, /sm/transport, /vgr/pick_up_and_transport, /wt/pick_up_and_transport |
| Triangular fallback (n<10) | 7 | /dm/cylindrical_drill, /dm/lower, /mm/drill, /mm/transport_from_to, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing |

## 7. Low-Sample Activities

Activities with n < 5 use triangular fallback distributions (bounded by min, median, max):

| Activity | N | Mean (s) | Min (s) | Max (s) | Fallback |
|---|---|---|---|---|---|
| /mm/transport_from_to | 3 | 15.67 | 11.75 | 23.05 | triang |
| /pm/punch_gill | 3 | 27.75 | 27.45 | 28.28 | triang |
| /dm/cylindrical_drill | 4 | 30.82 | 26.91 | 32.81 | triang |
| /dm/lower | 4 | 13.93 | 13.81 | 14.03 | triang |

## 8. Outliers Flagged (Kept)

The following outliers were detected but retained as genuine process variability:

| Activity | Resource | Value (s) | Note |
|---|---|---|---|
| /ov/burn | ov_2 | 218.69 | Extreme outlier; inflates ov_2 mean from ~34s to 47s |
| /hw/human_review | hw_1 | 98.14 | High variability activity (CV=1.43); long review times |
| /sm/sort | sm_1 | 47.39 | Outlier in otherwise consistent sm_1 sort times |
| /sm/transport | sm_1 | 44.47 | Outlier in sm_1 transport times |
| /mm/mill | mm_1 | 14.05 | Outlier in otherwise tight mm_1 mill times (mean=5.8s) |
| /hbw/store_empty_bucket | hbw_2 | 9.30 | Short outlier in hbw_2 store_empty_bucket times |

## 9. Data Quality Notes

- **No data-defect removals**: All flagged outliers are retained as genuine process variability.
- **Timestamp parsing**: All timestamps parsed successfully using ISO8601 mixed format.
- **Planned duration parsing**: "0 days HH:MM:SS" format parsed correctly for all 461 instances.
- **No negative or zero durations** detected in successful instances.
- **Concurrent activities**: Extracted independently; no duration overlap issues.

## 10. Spec Section Written

The `activities` section of the simulation spec has been written with:
- 20 activities with eligible resources, duration distributions, and failure probabilities
- Distribution parameters copied verbatim from `fit_activity_durations` tool results
- `source: "fit_activity_durations"` recorded on every distribution
- Failure probabilities computed as failed_attempts / total_attempts per activity
