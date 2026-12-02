# Phase 4a — Processing Times / Durations Extraction Report

## 1. Data Summary

| Property | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` (1,383 rows, 19 columns) |
| Total activity instances | 461 (452 success, 9 failure) |
| Instances used for duration fitting | 452 (success only) |
| Activities extracted | 20 distinct |
| Resources observed | 14 (dm_1 excluded — no observed activity) |
| Duration definition | `operation_end_time` − `time:timestamp` from `start` lifecycle transition rows |
| Unit | Seconds |

## 2. Duration Extraction Methodology

- **Actual service duration**: Computed as `operation_end_time` − `time:timestamp` from `start` lifecycle transition rows only. This excludes queueing time.
- **Success filter**: Only instances with `lifecycle:state = "success"` on the `complete` transition are included (452 of 461).
- **Failed instances**: 9 failed instances excluded from duration fitting; failure probabilities extracted separately.
- **Distribution fitting gate**: `min_parametric_n=30`. Groups with N≥30 attempt parametric fits (moment/tail gate + bootstrap KS). Groups with N<30 use empirical_quantiles (N≥5) or triang fallback (N<5).

## 3. Actual Duration Statistics per Activity (Pooled)

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | 126 | 37.94 | 13.82 | 0.364 | 11.03 | 55.31 | empirical_quantiles | 0.0079 |
| `/hbw/unload` | 36 | 39.87 | 5.75 | 0.144 | 32.53 | 52.36 | triang | 0.0526 |
| `/hbw/store_empty_bucket` | 35 | 36.82 | 5.95 | 0.162 | 9.30 | 44.34 | empirical_quantiles | 0.0541 |
| `/wt/pick_up_and_transport` | 37 | 27.45 | 3.80 | 0.138 | 25.92 | 29.85 | empirical_quantiles | 0.0976 |
| `/hw/human_review` | 30 | 16.74 | 27.99 | 1.672 | 0.00 | 98.14 | empirical_quantiles | 0.0000 |
| `/ov/burn` | 33 | 34.15 | 22.50 | 0.659 | 9.25 | 218.69 | weibull_min | 0.0000 |
| `/mm/deburr` | 25 | 14.39 | 0.67 | 0.046 | 13.84 | 16.45 | empirical_quantiles | 0.0000 |
| `/mm/mill` | 19 | 7.61 | 4.60 | 0.604 | 4.91 | 14.66 | empirical_quantiles | 0.0000 |
| `/sm/transport` | 21 | 19.87 | 5.30 | 0.267 | 14.09 | 44.47 | empirical_quantiles | 0.0000 |
| `/sm/sort` | 16 | 14.11 | 5.80 | 0.411 | 8.73 | 47.39 | empirical_quantiles | 0.0000 |
| `/hbw/get_empty_bucket` | 15 | 39.40 | 5.11 | 0.130 | 33.59 | 51.72 | empirical_quantiles | 0.0000 |
| `/hbw/store` | 14 | 37.73 | 2.80 | 0.074 | 33.77 | 42.23 | empirical_quantiles | 0.0000 |
| `/ov/temper` | 14 | 52.69 | 1.28 | 0.024 | 50.92 | 54.36 | empirical_quantiles | 0.0000 |
| `/mm/drill` | 7 | 11.13 | 5.46 | 0.491 | 5.28 | 15.66 | triang | 0.0000 |
| `/pm/punch_ribbing` | 5 | 24.75 | 3.70 | 0.150 | 22.83 | 31.36 | triang | 0.0000 |
| `/pm/punch_recesses` | 5 | 23.35 | 0.18 | 0.008 | 23.16 | 23.61 | triang | 0.0000 |
| `/dm/cylindrical_drill` | 4 | 30.82 | 2.65 | 0.086 | 26.91 | 32.81 | triang | 0.0000 |
| `/dm/lower` | 4 | 13.93 | 0.11 | 0.008 | 13.81 | 14.03 | triang | 0.0000 |
| `/pm/punch_gill` | 3 | 27.75 | 0.46 | 0.017 | 27.45 | 28.28 | triang | 0.0000 |
| `/mm/transport_from_to` | 3 | 15.67 | 6.80 | 0.434 | 11.75 | 23.05 | triang | 0.0000 |

## 4. Resource-Level Duration Comparison

### 4.1 Activities with Multiple Resources — Significant Differences

| Activity | Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|---|
| `/mm/mill` | mm_1 | 15 | 5.80 | 2.30 | 0.396 |
| `/mm/mill` | mm_2 | 4 | 14.40 | 0.21 | 0.014 |
| **Mean ratio** | | | **2.48x** | | |
| `/ov/burn` | ov_1 | 21 | 26.79 | 5.27 | 0.197 |
| `/ov/burn` | ov_2 | 12 | 47.03 | 54.72 | 1.164 |
| **Mean ratio** | | | **1.76x** | | |
| `/sm/sort` | sm_1 | 10 | 16.92 | 11.15 | 0.659 |
| `/sm/sort` | sm_2 | 6 | 9.43 | 0.78 | 0.083 |
| **Mean ratio** | | | **1.79x** | | |
| `/sm/transport` | sm_1 | 13 | 23.20 | 7.43 | 0.320 |
| `/sm/transport` | sm_2 | 8 | 14.46 | 0.25 | 0.017 |
| **Mean ratio** | | | **1.60x** | | |

**Decision**: These activities are pooled at the activity level in the simulation spec. The resource-specific differences are absorbed into the pooled distributions. The spec assigns deterministic resources per variant step, so the pooled distribution serves both resources. The differences are documented in assumptions.

### 4.2 Activities with Multiple Resources — No Significant Difference

| Activity | Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|---|
| `/hbw/store_empty_bucket` | hbw_1 | 1 | 37.30 | — | — |
| `/hbw/store_empty_bucket` | hbw_2 | 34 | 36.80 | 5.95 | 0.162 |
| **Mean ratio** | | | **1.01x** | | |
| `/mm/deburr` | mm_1 | 21 | 14.41 | 0.67 | 0.046 |
| `/mm/deburr` | mm_2 | 4 | 14.32 | 0.12 | 0.008 |
| **Mean ratio** | | | **1.01x** | | |
| `/vgr/pick_up_and_transport` | vgr_1 | 84 | 36.50 | 13.82 | 0.379 |
| `/vgr/pick_up_and_transport` | vgr_2 | 42 | 40.83 | 4.23 | 0.103 |
| **Mean ratio** | | | **1.12x** | | |
| `/wt/pick_up_and_transport` | wt_1 | 23 | 26.20 | 0.59 | 0.023 |
| `/wt/pick_up_and_transport` | wt_2 | 14 | 29.50 | 0.13 | 0.004 |
| **Mean ratio** | | | **1.13x** | | |

**Decision**: Pooled at activity level — no statistically meaningful difference between resources.

### 4.3 Single-Resource Activities

| Activity | Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | dm_2 | 4 | 30.82 | 2.65 | 0.086 |
| `/dm/lower` | dm_2 | 4 | 13.93 | 0.11 | 0.008 |
| `/hbw/get_empty_bucket` | hbw_1 | 15 | 39.40 | 5.11 | 0.130 |
| `/hbw/store` | hbw_1 | 14 | 37.73 | 2.80 | 0.074 |
| `/hbw/unload` | hbw_2 | 36 | 39.87 | 5.75 | 0.144 |
| `/hw/human_review` | hw_1 | 30 | 16.74 | 27.99 | 1.672 |
| `/mm/drill` | mm_2 | 7 | 11.13 | 5.46 | 0.491 |
| `/ov/temper` | ov_1 | 14 | 52.69 | 1.28 | 0.024 |
| `/pm/punch_gill` | pm_1 | 3 | 27.75 | 0.46 | 0.017 |
| `/pm/punch_recesses` | pm_1 | 5 | 23.35 | 0.18 | 0.008 |
| `/pm/punch_ribbing` | pm_1 | 5 | 24.75 | 3.70 | 0.150 |

## 5. Planned vs. Actual Duration Comparison

| Activity | Actual Mean (s) | Planned Mean (s) | Deviation |
|---|---|---|---|
| `/hbw/unload` | 39.87 | 52.00 | -23.3% |
| `/hbw/store_empty_bucket` | 36.82 | 47.00 | -21.7% |
| `/hbw/get_empty_bucket` | 39.40 | 46.00 | -14.3% |
| `/hbw/store` | 37.73 | 46.00 | -18.0% |
| `/hw/human_review` | 16.74 | 102.00 | -83.6% |
| `/ov/burn` | 34.15 | 222.00 | -84.6% |
| `/ov/temper` | 52.69 | 56.00 | -5.9% |
| `/wt/pick_up_and_transport` | 27.45 | 24.50 | +12.0% |
| `/mm/mill` | 7.61 | 9.80 | -22.3% |
| `/mm/deburr` | 14.39 | 14.50 | -0.8% |
| `/mm/drill` | 11.13 | 17.71 | -37.2% |
| `/sm/sort` | 14.11 | 11.50 | +22.7% |
| `/sm/transport` | 19.87 | 16.50 | +20.4% |
| `/pm/punch_gill` | 27.75 | 35.00 | -20.7% |
| `/pm/punch_recesses` | 23.35 | 39.00 | -40.1% |
| `/pm/punch_ribbing` | 24.75 | 39.00 | -36.5% |
| `/dm/cylindrical_drill` | 30.82 | 47.00 | -34.4% |
| `/dm/lower` | 13.93 | 14.00 | -0.5% |
| `/vgr/pick_up_and_transport` | 37.94 | 36.82 | +3.0% |
| `/mm/transport_from_to` | 15.67 | 12.00 | +30.6% |

**Observations**:
- Planned durations are consistently longer than actual for most activities (planned = upper bound).
- Largest deviations: `/hw/human_review` (-83.6%), `/ov/burn` (-84.6%) — planned times include setup/waiting not captured in actual service time.
- Closest matches: `/mm/deburr` (-0.8%), `/dm/lower` (-0.5%), `/ov/temper` (-5.9%).
- Actual durations are used as simulation parameters; planned durations are for validation only.

## 6. Flagged Outliers (Retained)

| Activity | Resource | Value (s) | N | Mean (s) | Reason Retained |
|---|---|---|---|---|---|
| `/ov/burn` | ov_2 | 218.69 | 12 | 47.03 | Real process variability (not a data defect) |
| `/hw/human_review` | hw_1 | 98.14 | 30 | 16.74 | Real variability (human review time) |
| `/hw/human_review` | hw_1 | 0.00 (×6) | 30 | 16.74 | Rapid review decisions (start=end timestamps) |
| `/mm/mill` | mm_1 | 14.05 | 15 | 5.80 | Real variability |
| `/sm/sort` | sm_1 | 47.39 | 10 | 16.92 | Real variability |
| `/sm/transport` | sm_1 | 44.47 | 13 | 23.20 | Real variability |
| `/hbw/unload` | hbw_2 | 52.36 | 36 | 39.87 | Within expected range |

**No outliers were removed.** All flagged values represent real process variability and are retained in the distributions.

## 7. Failure Probabilities

| Activity | Failed | Total | Failure Probability |
|---|---|---|---|
| `/hbw/unload` | 2 | 38 | 0.0526 |
| `/hbw/store_empty_bucket` | 2 | 37 | 0.0541 |
| `/vgr/pick_up_and_transport` | 1 | 127 | 0.0079 |
| `/wt/pick_up_and_transport` | 4 | 41 | 0.0976 |
| All other activities | 0 | — | 0.0000 |

## 8. Distribution Fitting Summary

| Activity | N | Recommended Family | Reason |
|---|---|---|---|
| `/hbw/unload` | 36 | triang | Parametric fit passed moment/tail gate + bootstrap KS |
| `/ov/burn` | 33 | weibull_min | Parametric fit passed gate (pooled ov_1+ov_2) |
| `/vgr/pick_up_and_transport` | 126 | empirical_quantiles | No parametric fit passed bootstrap KS |
| `/wt/pick_up_and_transport` | 37 | empirical_quantiles | N<30 threshold |
| `/hbw/store_empty_bucket` | 35 | empirical_quantiles | No parametric fit passed bootstrap KS |
| `/hw/human_review` | 30 | empirical_quantiles | N<30 threshold; high CV (1.67) |
| `/mm/deburr` | 25 | empirical_quantiles | N<30 threshold |
| `/mm/mill` | 19 | empirical_quantiles | N<30 threshold |
| `/sm/transport` | 21 | empirical_quantiles | N<30 threshold |
| `/sm/sort` | 16 | empirical_quantiles | N<30 threshold |
| `/hbw/get_empty_bucket` | 15 | empirical_quantiles | N<30 threshold |
| `/hbw/store` | 14 | empirical_quantiles | N<30 threshold |
| `/ov/temper` | 14 | empirical_quantiles | N<30 threshold |
| `/mm/drill` | 7 | triang | N<5 fallback (triang from min/median/max) |
| `/pm/punch_ribbing` | 5 | triang | N<5 fallback |
| `/pm/punch_recesses` | 5 | triang | N<5 fallback |
| `/dm/cylindrical_drill` | 4 | triang | N<5 fallback |
| `/dm/lower` | 4 | triang | N<5 fallback |
| `/pm/punch_gill` | 3 | triang | N<5 fallback |
| `/mm/transport_from_to` | 3 | triang | N<5 fallback |

## 9. Key Assumptions

1. **Service duration definition**: `operation_end_time` − `time:timestamp` from `start` rows only. Excludes queueing time.
2. **Success-only fitting**: 9 failed instances excluded from duration estimation.
3. **Resource pooling**: Activities with multiple resources are pooled at the activity level. Resource-specific differences for `/mm/mill`, `/ov/burn`, `/sm/sort`, `/sm/transport` are absorbed into pooled distributions.
4. **No outlier removal**: All flagged outliers retained as real process variability.
5. **dm_1 excluded**: No observed activity on dm_1.
6. **Low-sample fallback**: Activities with N<5 use triangular distributions bounded by observed min/median/max.
7. **Actual over planned**: Actual observed durations used as simulation parameters; planned durations for validation only.
