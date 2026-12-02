# Durations & Processing Times Report

## 1. Overview

| Metric | Value |
|---|---|
| Total activity instances | 379 |
| Successful instances | 374 |
| Failed instances | 5 (1.3%) |
| Distinct activities | 21 |
| Service time definition | `operation_end_time` − `time:timestamp` (on 'start' row) |
| Unit | seconds |

**Service time** is computed as the elapsed time between the `start` lifecycle transition and `operation_end_time`. This excludes queueing/waiting time (which would be captured by `complete_service_time` spanning scheduled → complete).

## 2. Failure Summary

| Activity | Failures | Total Attempts | Failure Rate |
|---|---|---|---|
| /hbw/unload | 2 | 37 | 5.41% |
| /vgr/pick_up_and_transport | 3 | 68 | 4.41% |
| All other activities | 0 | 274 | 0.0% |
| **Total** | **5** | **379** | **1.32%** |

**Decision:** Due to the very small number of failures (5 total), a **uniform failure probability of 0.0132** is applied to all activities rather than per-activity rates. Failures are HTTP errors: status 418 (precondition not met) and 401 (unauthorized). Failed instances are excluded from service time estimation.

## 3. Service Time Statistics (Per Activity)

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution |
|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 42.95 | 5.48 | 0.13 | 39.08 | 46.83 | triang (fallback, N<5) |
| /dm/drill | 4 | 27.13 | 10.93 | 0.40 | 15.81 | 41.95 | triang (fallback, N<5) |
| /dm/lower | 4 | 13.84 | 0.01 | 0.00 | 13.83 | 13.84 | triang (fallback, N<5) |
| /hbw/get_empty_bucket | 14 | 38.38 | 4.23 | 0.11 | 32.95 | 48.11 | empirical_quantiles |
| /hbw/store | 13 | 37.20 | 3.44 | 0.09 | 30.73 | 40.19 | empirical_quantiles |
| /hbw/store_empty_bucket | 34 | 37.01 | 3.70 | 0.10 | 31.73 | 44.03 | uniform (parametric) |
| /hbw/unload | 35 | 38.25 | 5.22 | 0.14 | 31.59 | 51.20 | triang (parametric) |
| /hw/human_review | 15 | 46.81 | 54.25 | 1.16 | 0.33 | 185.06 | empirical_quantiles |
| /mm/deburr | 19 | 17.05 | 13.97 | 0.82 | 13.84 | 66.56 | empirical_quantiles |
| /mm/drill | 8 | 13.71 | 9.06 | 0.66 | 5.08 | 32.20 | triang (fallback, N<10) |
| /mm/mill | 11 | 8.71 | 3.87 | 0.44 | 5.08 | 14.45 | empirical_quantiles |
| /mm/transport_from_to | 3 | 12.35 | 0.15 | 0.01 | 12.20 | 12.45 | triang (fallback, N<5) |
| /ov/burn | 32 | 30.45 | 5.83 | 0.19 | 21.42 | 41.53 | uniform (parametric) |
| /ov/temper | 8 | 51.72 | 0.52 | 0.01 | 51.44 | 53.00 | triang (fallback, N<10) |
| /pm/punch_gill | 4 | 26.56 | 1.81 | 0.07 | 23.86 | 27.69 | triang (fallback, N<5) |
| /pm/punch_recesses | 2 | 23.75 | 0.11 | 0.00 | 23.67 | 23.83 | triang (fallback, N<5) |
| /pm/punch_ribbing | 2 | 23.57 | 0.32 | 0.01 | 23.34 | 23.80 | triang (fallback, N<5) |
| /sm/sort | 13 | 11.78 | 3.10 | 0.26 | 8.58 | 21.27 | empirical_quantiles |
| /sm/transport | 19 | 18.92 | 8.53 | 0.45 | 14.22 | 58.33 | empirical_quantiles |
| /vgr/pick_up_and_transport | 101 | 36.27 | 11.37 | 0.31 | 10.84 | 52.20 | triang (parametric) |
| /wt/pick_up_and_transport | 29 | 27.72 | 1.78 | 0.06 | 25.81 | 29.53 | empirical_quantiles |

## 4. Resource-Specific Service Times (Key Differences)

### 4.1 /vgr/pick_up_and_transport (vgr_1 vs vgr_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| vgr_1 (return path) | 65 | 34.23 | 14.23 | 0.42 | 10.84 | 52.20 |
| vgr_2 (forward path) | 36 | 39.96 | 4.18 | 0.10 | 30.48 | 46.38 |

**Observation:** vgr_1 (return/exit transport) is faster on average but much more variable (CV=0.42 vs 0.10). vgr_2 (forward/entry transport) is slower but very consistent. The pooled per-activity fit is used in the spec for simplicity, but resource-specific distributions are available for simulation tuning.

### 4.2 /mm/mill (mm_1 vs mm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| mm_1 | 7 | 5.52 | 0.48 | 0.09 | 5.08 | 6.31 |
| mm_2 | 4 | 14.30 | 0.21 | 0.01 | 14.02 | 14.45 |

**Observation:** mm_1 is ~2.6× faster than mm_2. This is a significant difference likely due to different machine configurations or tooling. The pooled fit masks this bimodal behavior.

### 4.3 /ov/burn (ov_1 vs ov_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| ov_1 | 14 | 27.29 | 5.54 | 0.20 | 21.42 | 36.78 |
| ov_2 | 18 | 32.92 | 5.36 | 0.16 | 26.44 | 41.53 |

**Observation:** ov_2 is ~20% slower than ov_1. Moderate difference; pooled fit used in spec.

### 4.4 /sm/transport (sm_1 vs sm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| sm_1 | 9 | 23.62 | 13.02 | 0.55 | 18.92 | 58.33 |
| sm_2 | 10 | 14.69 | 0.27 | 0.02 | 14.22 | 14.97 |

**Observation:** sm_1 is ~61% slower and much more variable than sm_2. Significant difference.

### 4.5 /mm/deburr (mm_1 vs mm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| mm_1 | 14 | 18.08 | 13.97 | 0.77 | 13.84 | 66.56 |
| mm_2 | 5 | 14.19 | 0.09 | 0.01 | 14.09 | 14.27 |

**Observation:** mm_1 has high variability (one outlier at 66.56s), while mm_2 is extremely tight. The outlier on mm_1 is retained as real variability.

### 4.6 /wt/pick_up_and_transport (wt_1 vs wt_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| wt_1 | 14 | 26.00 | 0.08 | 0.00 | 25.81 | 26.14 |
| wt_2 | 15 | 29.32 | 0.13 | 0.00 | 29.09 | 29.53 |

**Observation:** wt_2 is ~13% slower than wt_1. Both are extremely consistent (CV < 0.01). The difference is likely due to different travel distances.

## 5. Flagged Outliers (Retained)

The following observations are flagged as statistical outliers but are **retained** as they represent real process variability:

| Activity | Resource | Value (s) | Group Mean (s) | Reason |
|---|---|---|---|---|
| /hw/human_review | hw_1 | 185.06 | 46.81 | High variability in human review times |
| /mm/deburr | mm_1 | 66.56 | 18.08 | Possible extended deburring cycle |
| /sm/transport | sm_1 | 58.33 | 23.62 | Extended transport time |
| /mm/drill | mm_2 | 5.08 | 13.71 | Short drill cycle (lower tail) |
| /mm/drill | mm_2 | 32.20 | 13.71 | Extended drill cycle |

**No data-defect removals were performed.** All flagged values are retained as legitimate process variability.

## 6. Small Sample Activities (N < 5)

| Activity | N | Mean (s) | Fallback Method |
|---|---|---|---|
| /dm/cylindrical_drill | 2 | 42.95 | Triangular(min, median, max) |
| /dm/drill | 4 | 27.13 | Triangular(min, median, max) |
| /dm/lower | 4 | 13.84 | Triangular(min, median, max) |
| /mm/transport_from_to | 3 | 12.35 | Triangular(min, median, max) |
| /pm/punch_gill | 4 | 26.56 | Triangular(min, median, max) |
| /pm/punch_recesses | 2 | 23.75 | Triangular(min, median, max) |
| /pm/punch_ribbing | 2 | 23.57 | Triangular(min, median, max) |

For these activities, parametric distribution fitting is unreliable due to very small samples. Triangular distributions bounded by (min, median, max) are used as conservative fallbacks.

## 7. Distribution Fitting Summary

| Activity | N | Recommended Family | Fit Quality |
|---|---|---|---|
| /hbw/store_empty_bucket | 34 | uniform | Parametric (KS p=0.26) |
| /hbw/unload | 35 | triang | Parametric (KS p=0.27) |
| /ov/burn | 32 | uniform | Parametric (pooled) |
| /vgr/pick_up_and_transport | 101 | triang | Parametric (pooled) |
| /hbw/get_empty_bucket | 14 | empirical_quantiles | N<30, no parametric passed |
| /hbw/store | 13 | empirical_quantiles | N<30, no parametric passed |
| /hw/human_review | 15 | empirical_quantiles | N<30, high CV (1.16) |
| /mm/deburr | 19 | empirical_quantiles | N<30, high CV (0.82) |
| /mm/mill | 11 | empirical_quantiles | N<30 |
| /sm/sort | 13 | empirical_quantiles | N<30 |
| /sm/transport | 19 | empirical_quantiles | N<30 |
| /wt/pick_up_and_transport | 29 | empirical_quantiles | N<30 |
| /mm/drill | 8 | triang | N<10 fallback |
| /ov/temper | 8 | triang | N<10 fallback |
| Remaining (N<5) | 2-4 | triang | N<5 fallback |

## 8. Assumptions

1. **Service time definition:** `operation_end_time` − `time:timestamp` on the 'start' lifecycle row. Excludes queueing delay.
2. **Failed instances excluded:** 5 failures (1.3%) excluded from service time estimation.
3. **Uniform failure probability:** 0.0132 applied to all activities (insufficient per-activity failure data).
4. **No right-censored cases:** All started activities have complete start→complete pairs.
5. **Early exit cases:** Service times for completed activities within early-exit cases are included.
6. **Outliers retained:** All flagged outliers kept as real process variability.
7. **Resource-specific differences:** Documented for VGR, mm/mill, ov/burn, sm/transport, mm/deburr, wt. Pooled per-activity fits used in spec for simplicity.
8. **Small sample fallback:** Activities with N<5 use triangular(min, median, max); N<30 use empirical quantiles when no parametric fit passes bootstrap KS test.
