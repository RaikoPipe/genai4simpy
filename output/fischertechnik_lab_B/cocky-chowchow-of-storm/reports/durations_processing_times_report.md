# Durations & Processing Times Report — Fischertechnik Manufacturing Simulation

## 1. Overview

This report documents the extraction of actual and planned processing times from the Fischertechnik manufacturing event log. Durations are computed from **start-transition rows only** using `actual_duration = operation_end_time − time:timestamp` (in seconds).

| Metric | Value |
|---|---|
| Total activity instances (start rows) | 461 |
| Activity-Resource combos | 29 |
| Unique activities | 20 |
| Failed instances | 9 (1.95%) |
| Zero-duration instances | 6 (all /hw/human_review) |
| Negative durations | 0 |
| Cases excluded | 0 |

## 2. Extraction Methodology

- **Source**: Start-transition rows (`lifecycle:transition == 'start'`) from cleaned event log
- **Actual duration**: `operation_end_time − time:timestamp` (seconds)
- **Planned duration**: Parsed from `planned_operation_time` column (format: `"0 days HH:MM:SS"`)
- **Grouping**: Primary grouping at Activity × Resource level
- **Pooling rule**: Combos with <5 observations pooled within activity (across resources)
- **Failure instances**: Included in duration extraction (9 failures have valid timestamps)
- **Distribution fitting**: `fit_activity_durations` with `min_parametric_n=10`; parametric fits require passing moment/tail gate and bootstrap KS test (B=99); smaller samples use triangular or constant fallbacks

## 3. Actual Durations by Activity-Resource Combo

### 3.1 Full Statistics Table

| Activity | Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | dm_2 | 4 | 30.82 | 2.65 | 0.086 | 26.91 | 31.77 | 32.81 | triang (fallback) | 0.000 |
| /dm/lower | dm_2 | 4 | 13.93 | 0.11 | 0.008 | 13.81 | 13.95 | 14.03 | triang (fallback) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | 15 | 39.40 | 5.11 | 0.130 | 33.59 | 37.25 | 51.72 | gamma | 0.000 |
| /hbw/store | hbw_1 | 14 | 37.73 | 2.80 | 0.074 | 33.77 | 37.20 | 42.23 | uniform | 0.000 |
| /hbw/store_empty_bucket | hbw_1 | 1 | 37.30 | 0.00 | — | 37.30 | 37.30 | 37.30 | constant (fallback) | 0.000 |
| /hbw/store_empty_bucket | hbw_2 | 36 | 36.94 | 5.85 | 0.158 | 9.30 | 37.34 | 44.34 | empirical_quantiles | 0.056 |
| /hbw/unload | hbw_2 | 38 | 37.78 | 10.61 | 0.281 | 0.02 | 38.30 | 52.36 | empirical_quantiles | 0.053 |
| /hw/human_review | hw_1 | 30 | 16.73 | 29.94 | 1.431 | 0.11 | 5.63 | 98.14 | empirical_quantiles | 0.000 |
| /mm/deburr | mm_1 | 21 | 14.41 | 0.67 | 0.046 | 13.84 | 14.22 | 16.45 | weibull_min | 0.000 |
| /mm/deburr | mm_2 | 4 | 14.32 | 0.12 | 0.009 | 14.23 | 14.27 | 14.50 | triang (fallback) | 0.000 |
| /mm/drill | mm_2 | 7 | 11.13 | 5.46 | 0.491 | 5.28 | 15.43 | 15.66 | triang (fallback) | 0.000 |
| /mm/mill | mm_1 | 15 | 5.80 | 2.30 | 0.396 | 4.91 | 5.13 | 14.05 | gamma | 0.000 |
| /mm/mill | mm_2 | 4 | 14.40 | 0.21 | 0.014 | 14.22 | 14.37 | 14.66 | triang (fallback) | 0.000 |
| /mm/transport_from_to | mm_1 | 1 | 23.05 | 0.00 | — | 23.05 | 23.05 | 23.05 | constant (fallback) | 0.000 |
| /mm/transport_from_to | mm_2 | 2 | 11.98 | 0.33 | 0.028 | 11.75 | 11.98 | 12.22 | triang (fallback) | 0.000 |
| /ov/burn | ov_1 | 21 | 26.79 | 5.27 | 0.197 | 20.78 | 26.10 | 37.50 | gamma | 0.000 |
| /ov/burn | ov_2 | 12 | 47.03 | 54.72 | 1.164 | 9.25 | 34.41 | 218.69 | empirical_quantiles | 0.000 |
| /ov/temper | ov_1 | 14 | 52.69 | 1.28 | 0.024 | 50.92 | 52.41 | 54.36 | uniform | 0.000 |
| /pm/punch_gill | pm_1 | 3 | 27.75 | 0.46 | 0.017 | 27.45 | 27.51 | 28.28 | triang (fallback) | 0.000 |
| /pm/punch_recesses | pm_1 | 5 | 23.35 | 0.18 | 0.008 | 23.16 | 23.38 | 23.61 | triang (fallback) | 0.000 |
| /pm/punch_ribbing | pm_1 | 5 | 24.75 | 3.70 | 0.150 | 22.83 | 23.19 | 31.36 | triang (fallback) | 0.000 |
| /sm/sort | sm_1 | 10 | 16.92 | 11.15 | 0.659 | 10.78 | 12.40 | 47.39 | empirical_quantiles | 0.000 |
| /sm/sort | sm_2 | 6 | 9.43 | 0.78 | 0.083 | 8.73 | 9.35 | 10.38 | triang (fallback) | 0.000 |
| /sm/transport | sm_1 | 13 | 23.20 | 7.43 | 0.320 | 18.08 | 20.66 | 44.47 | gamma | 0.000 |
| /sm/transport | sm_2 | 8 | 14.46 | 0.25 | 0.018 | 14.09 | 14.45 | 14.83 | triang (fallback) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1 | 85 | 36.62 | 13.78 | 0.376 | 11.03 | 41.59 | 55.31 | empirical_quantiles | 0.012 |
| /vgr/pick_up_and_transport | vgr_2 | 42 | 40.83 | 4.23 | 0.104 | 31.33 | 43.31 | 46.19 | empirical_quantiles | 0.000 |
| /wt/pick_up_and_transport | wt_1 | 27 | 26.19 | 0.55 | 0.021 | 25.92 | 26.03 | 28.89 | empirical_quantiles | 0.148 |
| /wt/pick_up_and_transport | wt_2 | 14 | 29.50 | 0.13 | 0.004 | 29.33 | 29.49 | 29.85 | lognorm | 0.000 |

### 3.2 Distribution Fit Summary

| Fit Type | Count | Activities |
|---|---|---|
| Parametric (passed KS) | 8 | /hbw/get_empty_bucket (gamma), /hbw/store (uniform), /mm/deburr (weibull_min), /mm/mill (gamma), /ov/burn on ov_1 (gamma), /ov/temper (uniform), /sm/transport on sm_1 (gamma), /wt/pick_up_and_transport on wt_2 (lognorm) |
| Empirical quantiles | 7 | /hbw/store_empty_bucket on hbw_2, /hbw/unload, /hw/human_review, /ov/burn on ov_2, /sm/sort on sm_1, /vgr/pick_up_and_transport on vgr_1 & vgr_2, /wt/pick_up_and_transport on wt_1 |
| Triangular (N<10) | 11 | /dm/cylindrical_drill, /dm/lower, /mm/deburr on mm_2, /mm/drill, /mm/mill on mm_2, /mm/transport_from_to on mm_2, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing, /sm/sort on sm_2, /sm/transport on sm_2 |
| Constant (N=1) | 2 | /hbw/store_empty_bucket on hbw_1, /mm/transport_from_to on mm_1 |

## 4. Planned vs. Actual Duration Comparison

### 4.1 Deviation Summary

| Activity | Resource | N | Mean Actual (s) | Mean Planned (s) | Deviation | Flagged |
|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | dm_2 | 4 | 30.8 | 47.0 | **-34.4%** | ⚠️ |
| /dm/lower | dm_2 | 4 | 13.9 | 14.0 | -0.5% | |
| /hbw/get_empty_bucket | hbw_1 | 15 | 39.4 | 46.0 | -14.3% | |
| /hbw/store | hbw_1 | 14 | 37.7 | 46.0 | -18.0% | |
| /hbw/store_empty_bucket | hbw_1 | 1 | 37.3 | 46.0 | -18.9% | |
| /hbw/store_empty_bucket | hbw_2 | 36 | 36.9 | 47.0 | **-21.4%** | ⚠️ |
| /hbw/unload | hbw_2 | 38 | 37.8 | 52.0 | **-27.4%** | ⚠️ |
| /hw/human_review | hw_1 | 30 | 16.7 | 102.0 | **-83.6%** | ⚠️ |
| /mm/deburr | mm_1 | 21 | 14.4 | 14.0 | +2.9% | |
| /mm/deburr | mm_2 | 4 | 14.3 | 15.0 | -4.5% | |
| /mm/drill | mm_2 | 7 | 11.1 | 17.7 | **-37.2%** | ⚠️ |
| /mm/mill | mm_1 | 15 | 5.8 | 5.6 | +3.6% | |
| /mm/mill | mm_2 | 4 | 14.4 | 14.0 | +2.9% | |
| /mm/transport_from_to | mm_1 | 1 | 23.0 | 12.0 | **+92.0%** | ⚠️ |
| /mm/transport_from_to | mm_2 | 2 | 12.0 | 12.0 | -0.1% | |
| /ov/burn | ov_1 | 21 | 26.8 | 222.0 | **-87.9%** | ⚠️ |
| /ov/burn | ov_2 | 12 | 47.0 | 222.0 | **-78.8%** | ⚠️ |
| /ov/temper | ov_1 | 14 | 52.7 | 56.0 | -5.9% | |
| /pm/punch_gill | pm_1 | 3 | 27.8 | 35.0 | **-20.7%** | ⚠️ |
| /pm/punch_recesses | pm_1 | 5 | 23.3 | 39.0 | **-40.1%** | ⚠️ |
| /pm/punch_ribbing | pm_1 | 5 | 24.7 | 39.0 | **-36.5%** | ⚠️ |
| /sm/sort | sm_1 | 10 | 16.9 | 12.0 | **+41.0%** | ⚠️ |
| /sm/sort | sm_2 | 6 | 9.4 | 11.0 | -14.2% | |
| /sm/transport | sm_1 | 13 | 23.2 | 18.0 | **+28.9%** | ⚠️ |
| /sm/transport | sm_2 | 8 | 14.5 | 15.0 | -3.6% | |
| /vgr/pick_up_and_transport | vgr_1 | 85 | 36.6 | 35.7 | +2.5% | |
| /vgr/pick_up_and_transport | vgr_2 | 42 | 40.8 | 38.0 | +7.4% | |
| /wt/pick_up_and_transport | wt_1 | 27 | 26.2 | 22.0 | +19.0% | |
| /wt/pick_up_and_transport | wt_2 | 14 | 29.5 | 27.0 | +9.3% | |

### 4.2 Key Observations

1. **Systematic under-running**: Most activities complete faster than planned (actual < planned), suggesting planned times include buffer or setup time not captured in the start-to-end measurement.
2. **Largest deviations**:
   - `/ov/burn`: Planned 222s but actual 26.8s (ov_1) / 47.0s (ov_2). The planned time likely includes a cooling/wait period not measured in the active processing window.
   - `/hw/human_review`: Planned 102s but actual 16.7s (with 6 zero-duration instances). Review appears to be near-instantaneous in many cases.
   - `/pm/*` activities: All punch activities run 20-40% faster than planned.
3. **Over-running activities**: `/sm/sort` on sm_1 (+41%), `/sm/transport` on sm_1 (+29%), `/mm/transport_from_to` on mm_1 (+92%, but n=1).
4. **Simulation uses actual durations** — planned durations serve as validation benchmarks only.

## 5. Failure Analysis

### 5.1 Failure Instances (9 total)

| Case | Activity | Resource | Instance |
|---|---|---|---|
| WF_102_15 | /hbw/store_empty_bucket | hbw_2 | a_13354 |
| WF_104_8 | /hbw/store_empty_bucket | hbw_2 | a_13611 |
| WF_104_8 | /wt/pick_up_and_transport | wt_1 | a_14015 |
| WF_104_8 | /wt/pick_up_and_transport | wt_1 | a_14055 |
| WF_104_9 | /hbw/unload | hbw_2 | a_15150 |
| WF_102_16 | /vgr/pick_up_and_transport | vgr_1 | a_15339 |
| WF_102_17 | /hbw/unload | hbw_2 | a_16268 |
| WF_109_6 | /wt/pick_up_and_transport | wt_1 | a_16539 |
| WF_1107_7 | /wt/pick_up_and_transport | wt_1 | a_17498 |

### 5.2 Failure Probabilities by Activity-Resource

| Activity | Resource | Attempts | Failures | Failure Probability |
|---|---|---|---|---|
| /hbw/unload | hbw_2 | 38 | 2 | 5.26% |
| /hbw/store_empty_bucket | hbw_2 | 36 | 2 | 5.56% |
| /wt/pick_up_and_transport | wt_1 | 27 | 4 | 14.81% |
| /vgr/pick_up_and_transport | vgr_1 | 85 | 1 | 1.18% |
| All others | — | 275 | 0 | 0.00% |

### 5.3 Failure Behavior

- Failed cases exit the system without retry (early exit to scrap)
- Failure instances are included in duration extraction (they have valid start timestamps)
- `/wt/pick_up_and_transport` on `wt_1` has the highest failure rate (14.8%)

## 6. Data Quality Notes

### 6.1 Zero-Duration Instances

Six `/hw/human_review` instances have zero actual duration (start and end timestamps are identical):
- WF_101_13 (a_13168), WF_104_10 (a_16521), WF_108_8 (a_17192)
- WF_101_17 (a_18021), WF_109_8 (a_19054), WF_101_18 (a_19256)

These are **kept** in the dataset as they represent valid near-instantaneous reviews. The planned duration for this activity is 102s, but actual durations range from 0.11s to 98.14s (median 5.63s), indicating high variability in review times.

### 6.2 Outliers (Flagged, Not Removed)

| Activity | Resource | Notable Values | Reason |
|---|---|---|---|
| /ov/burn | ov_2 | Max 218.69s (mean 47.0s) | High variability; one extreme outlier. Kept as real process variability. |
| /hw/human_review | hw_1 | Range 0.11s–98.14s (CV=1.43) | Extreme variability including 6 zero-duration cases. Kept. |
| /sm/sort | sm_1 | Max 47.39s (mean 16.9s) | One outlier at 47.4s. Kept as real variability. |
| /hbw/unload | hbw_2 | Min 0.02s (mean 37.8s) | One near-zero value. Kept as real variability. |

### 6.3 Small Sample Warnings

Activities with <5 observations per resource use triangular or constant fallback distributions:
- `/dm/cylindrical_drill` (dm_2, n=4), `/dm/lower` (dm_2, n=4)
- `/hbw/store_empty_bucket` (hbw_1, n=1)
- `/mm/deburr` (mm_2, n=4), `/mm/mill` (mm_2, n=4)
- `/mm/transport_from_to` (mm_1, n=1; mm_2, n=2)
- `/pm/punch_gill` (pm_1, n=3), `/pm/punch_recesses` (pm_1, n=5), `/pm/punch_ribbing` (pm_1, n=5)

These are pooled within activity in the simulation spec for more robust estimates.

## 7. Simulation Spec Activities

The `activities` section of the simulation spec has been written with 20 activity entries. Each entry includes:
- **eligible_resources**: Resources that can perform the activity
- **duration**: Recommended distribution family, parameters, mean, sample size, and source
- **failure_probability**: Estimated from observed failures per activity
- **on_failure**: Set to "retry" (modeling convention; actual behavior is early exit)

### 7.1 Resource-Specific Duration Differences

The following activities show significant resource-specific differences (documented in assumptions):

| Activity | Resource 1 | Mean (s) | Resource 2 | Mean (s) | Ratio |
|---|---|---|---|---|---|
| /ov/burn | ov_1 | 26.8 | ov_2 | 47.0 | 1.75× |
| /mm/mill | mm_1 | 5.8 | mm_2 | 14.4 | 2.48× |
| /sm/sort | sm_1 | 16.9 | sm_2 | 9.4 | 1.80× |
| /sm/transport | sm_1 | 23.2 | sm_2 | 14.5 | 1.60× |
| /wt/pick_up_and_transport | wt_1 | 26.2 | wt_2 | 29.5 | 1.13× |
| /vgr/pick_up_and_transport | vgr_1 | 36.6 | vgr_2 | 40.8 | 1.12× |

Due to the spec format (one distribution per activity name), pooled distributions are used. The resource-specific differences are documented in assumptions for potential future refinement.

## 8. Summary

- **461 activity instances** processed across **29 activity-resource combinations** and **20 unique activities**
- **9 failures** (1.95%) concentrated in `/hbw/unload` (5.3%), `/hbw/store_empty_bucket` (5.6%), `/wt/pick_up_and_transport` (14.8% on wt_1), and `/vgr/pick_up_and_transport` (1.2% on vgr_1)
- **Actual durations** are systematically shorter than planned for most activities (buffer/setup time in planned estimates)
- **8 parametric distributions** passed the fitting gate; **7 empirical quantile tables** and **13 fallback distributions** (triangular/constant) used for smaller or more variable samples
- All data quality issues documented; no outliers removed (real variability preserved)
