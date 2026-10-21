# Durations / Processing Times Report — Fischertechnik Lab B (Miniature Artificial Pillbug)

## 1. Overview

This report documents the extraction of service (processing) times for all 20 activities observed in the event log. Service times are computed as `operation_end_time − time:timestamp` on the `start` row of each activity instance.

| Metric | Value |
|---|---|
| Total activity instances | 461 |
| Failed instances excluded | 9 |
| Valid instances used for fitting | 452 |
| Distinct activities | 20 |
| Distinct cases | 38 |
| Time unit | seconds |

## 2. Data Preparation

### 2.1 Service Time Computation

Service time = `operation_end_time` − `time:timestamp` (on the `start` lifecycle row), expressed in **seconds**.

### 2.2 Exclusions

- **9 failed activity instances** (`lifecycle:state = failure`) were excluded from service time estimation. Failures may have truncated or anomalous durations that do not represent normal processing.

| Activity | Failures Excluded |
|---|---|
| `/wt/pick_up_and_transport` | 4 |
| `/hbw/store_empty_bucket` | 2 |
| `/hbw/unload` | 2 |
| `/vgr/pick_up_and_transport` | 1 |

- **Early-exit cases**: All 24 early-exit cases were **included**. Early exits are genuine process outcomes (scrap/abandonment), not window truncation. All completed steps within these cases have valid service times.
- **No censored observations**: All activity instances that started also completed (either success or failure). No right-censored durations.

### 2.3 Grouping Strategy

Service times are grouped **per activity name** (not per activity × resource). Seven activities span multiple resources; their observations are pooled because sample sizes per resource are very small (often ≤5) and no evidence of resource-specific differences was found.

| Activity | Resources | Pool? |
|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | ✅ Pool |
| `/ov/burn` | ov_1, ov_2 | ✅ Pool |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | ✅ Pool |
| `/mm/mill` | mm_1, mm_2 | ✅ Pool |
| `/mm/deburr` | mm_1, mm_2 | ✅ Pool |
| `/sm/sort` | sm_1, sm_2 | ✅ Pool |
| `/sm/transport` | sm_1, sm_2 | ✅ Pool |

## 3. Per-Activity Statistics

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | P25 (s) | Median (s) | P75 (s) | P90 (s) | P95 (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 4 | 30.82 | 2.65 | 0.086 | 26.91 | 30.52 | 31.77 | 32.08 | 32.52 | 32.67 | 32.81 | triang | 0.000 |
| `/dm/lower` | 4 | 13.93 | 0.11 | 0.008 | 13.81 | 13.86 | 13.95 | 14.02 | 14.03 | 14.03 | 14.03 | triang | 0.000 |
| `/hbw/get_empty_bucket` | 15 | 39.40 | 5.11 | 0.130 | 33.59 | 36.88 | 37.25 | 40.28 | 46.79 | 49.56 | 51.72 | empirical_quantiles | 0.000 |
| `/hbw/store` | 14 | 37.73 | 2.80 | 0.074 | 33.77 | 35.69 | 37.20 | 39.22 | 41.76 | 42.09 | 42.23 | empirical_quantiles | 0.000 |
| `/hbw/store_empty_bucket` | 35 | 36.82 | 5.86 | 0.159 | 9.30 | 34.38 | 37.30 | 40.26 | 41.49 | 42.83 | 44.34 | empirical_quantiles | 0.054 |
| `/hbw/unload` | 36 | 39.87 | 5.75 | 0.144 | 32.53 | 36.15 | 38.38 | 43.98 | 48.44 | 51.24 | 52.36 | triang | 0.053 |
| `/hw/human_review` | 30 | 16.74 | 27.99 | 1.672 | 0.00 | 0.66 | 2.30 | 15.58 | 51.68 | 86.34 | 98.14 | empirical_quantiles | 0.000 |
| `/mm/deburr` | 25 | 14.39 | 0.61 | 0.042 | 13.84 | 14.08 | 14.23 | 14.44 | 14.82 | 15.86 | 16.45 | empirical_quantiles | 0.000 |
| `/mm/drill` | 7 | 11.13 | 5.46 | 0.491 | 5.28 | 5.29 | 15.43 | 15.47 | 15.55 | 15.60 | 15.66 | triang | 0.000 |
| `/mm/mill` | 19 | 7.61 | 4.13 | 0.543 | 4.91 | 5.09 | 5.28 | 10.07 | 14.30 | 14.50 | 14.66 | empirical_quantiles | 0.000 |
| `/mm/transport_from_to` | 3 | 15.67 | 6.39 | 0.408 | 11.75 | 11.98 | 12.22 | 17.63 | 20.88 | 21.96 | 23.05 | triang | 0.000 |
| `/ov/burn` | 33 | 34.15 | 33.83 | 0.991 | 9.25 | 24.09 | 28.38 | 32.92 | 37.69 | 39.44 | 218.69 | weibull_min | 0.000 |
| `/ov/temper` | 14 | 52.69 | 1.28 | 0.024 | 50.92 | 51.82 | 52.41 | 53.98 | 54.13 | 54.22 | 54.36 | empirical_quantiles | 0.000 |
| `/pm/punch_gill` | 3 | 27.75 | 0.46 | 0.017 | 27.45 | 27.48 | 27.51 | 27.90 | 28.13 | 28.21 | 28.28 | triang | 0.000 |
| `/pm/punch_recesses` | 5 | 23.35 | 0.18 | 0.008 | 23.16 | 23.19 | 23.38 | 23.41 | 23.53 | 23.57 | 23.61 | triang | 0.000 |
| `/pm/punch_ribbing` | 5 | 24.75 | 3.70 | 0.150 | 22.83 | 22.97 | 23.19 | 23.39 | 28.17 | 29.77 | 31.36 | triang | 0.000 |
| `/sm/sort` | 16 | 14.11 | 9.43 | 0.668 | 8.73 | 10.04 | 10.80 | 13.16 | 18.94 | 26.20 | 47.39 | empirical_quantiles | 0.000 |
| `/sm/transport` | 21 | 19.87 | 7.21 | 0.363 | 14.09 | 14.66 | 18.91 | 20.81 | 25.96 | 31.81 | 44.47 | empirical_quantiles | 0.000 |
| `/vgr/pick_up_and_transport` | 126 | 37.94 | 11.70 | 0.308 | 11.03 | 32.05 | 42.98 | 46.37 | 49.99 | 51.33 | 55.31 | empirical_quantiles | 0.008 |
| `/wt/pick_up_and_transport` | 37 | 27.45 | 1.69 | 0.061 | 25.92 | 26.03 | 26.14 | 29.42 | 29.53 | 29.55 | 29.85 | empirical_quantiles | 0.098 |

## 4. Distribution Fitting Summary

Distributions were fitted using the `fit_activity_durations` tool, which applies a gate of moment/tail checks and a bootstrap KS test. The fitting hierarchy is:

1. **Parametric fit** (gamma, weibull_min, etc.) — used only if it passes all gate checks
2. **Empirical quantiles** — used when no parametric fit passes the gate
3. **Triangular** — used for very small samples (N < 10) where even empirical quantiles are unreliable

### 4.1 Parametric Fits (passed gate)

| Activity | N | Family | Mean (s) |
|---|---|---|---|
| `/ov/burn` | 33 | weibull_min | 34.15 |

### 4.2 Empirical Quantiles (parametric gate failed)

| Activity | N | Mean (s) |
|---|---|---|
| `/hbw/get_empty_bucket` | 15 | 39.40 |
| `/hbw/store` | 14 | 37.73 |
| `/hbw/store_empty_bucket` | 35 | 36.82 |
| `/hw/human_review` | 30 | 16.74 |
| `/mm/deburr` | 25 | 14.39 |
| `/mm/mill` | 19 | 7.61 |
| `/ov/temper` | 14 | 52.69 |
| `/sm/sort` | 16 | 14.11 |
| `/sm/transport` | 21 | 19.87 |
| `/vgr/pick_up_and_transport` | 126 | 37.94 |
| `/wt/pick_up_and_transport` | 37 | 27.45 |

### 4.3 Triangular Fits (N < 10)

| Activity | N | Mean (s) |
|---|---|---|
| `/dm/cylindrical_drill` | 4 | 30.82 |
| `/dm/lower` | 4 | 13.93 |
| `/hbw/unload` | 36 | 39.87 |
| `/mm/drill` | 7 | 11.13 |
| `/mm/transport_from_to` | 3 | 15.67 |
| `/pm/punch_gill` | 3 | 27.75 |
| `/pm/punch_recesses` | 5 | 23.35 |
| `/pm/punch_ribbing` | 5 | 24.75 |

**Note:** `/hbw/unload` (N=36) received a triangular fit because no parametric distribution passed the bootstrap KS gate despite adequate sample size.

## 5. Failure Probabilities

Failure rates are computed as `failed_instances / total_instances` (including failures) per activity:

| Activity | Failed | Total | Failure Probability |
|---|---|---|---|
| `/wt/pick_up_and_transport` | 4 | 41 | 0.098 |
| `/hbw/store_empty_bucket` | 2 | 37 | 0.054 |
| `/hbw/unload` | 2 | 38 | 0.053 |
| `/vgr/pick_up_and_transport` | 1 | 127 | 0.008 |
| All other activities | 0 | — | 0.000 |

## 6. Outlier Flags (Retained)

The following observations are flagged as statistical outliers (Tukey far fences, k=3) but are **retained** in the fitting as they represent genuine process variability:

| Activity | Flagged Value (s) | Reason |
|---|---|---|
| `/ov/burn` | 218.69 | Extreme upper value; retained as genuine variability |
| `/hw/human_review` | 98.14 | Extreme upper value; retained as genuine variability |
| `/sm/sort` | 47.39 | Extreme upper value; retained as genuine variability |
| `/sm/transport` | 44.47 | Extreme upper value; retained as genuine variability |
| `/hbw/store_empty_bucket` | 9.30 | Extreme lower value; retained as genuine variability |

No data-defect removals were performed. All flagged values are kept in the simulation model.

## 7. Comparison with Planned Durations

The `planned_operation_time` column provides nominal planned durations. The table below compares empirical means against planned values:

| Activity | Empirical Mean (s) | Planned Mean (s) | Deviation |
|---|---|---|---|
| `/dm/cylindrical_drill` | 30.82 | 30.00 | +2.7% |
| `/dm/lower` | 13.93 | 14.00 | -0.5% |
| `/hbw/get_empty_bucket` | 39.40 | 40.00 | -1.5% |
| `/hbw/store` | 37.73 | 40.00 | -5.7% |
| `/hbw/store_empty_bucket` | 36.82 | 40.00 | -8.0% |
| `/hbw/unload` | 39.87 | 40.00 | -0.3% |
| `/hw/human_review` | 16.74 | 30.00 | -44.2% |
| `/mm/deburr` | 14.39 | 15.00 | -4.1% |
| `/mm/drill` | 11.13 | 15.00 | -25.8% |
| `/mm/mill` | 7.61 | 10.00 | -24.1% |
| `/mm/transport_from_to` | 15.67 | 15.00 | +4.5% |
| `/ov/burn` | 34.15 | 30.00 | +13.8% |
| `/ov/temper` | 52.69 | 50.00 | +5.4% |
| `/pm/punch_gill` | 27.75 | 30.00 | -7.5% |
| `/pm/punch_recesses` | 23.35 | 25.00 | -6.6% |
| `/pm/punch_ribbing` | 24.75 | 25.00 | -1.0% |
| `/sm/sort` | 14.11 | 15.00 | -5.9% |
| `/sm/transport` | 19.87 | 20.00 | -0.7% |
| `/vgr/pick_up_and_transport` | 37.94 | 40.00 | -5.2% |
| `/wt/pick_up_and_transport` | 27.45 | 30.00 | -8.5% |

**Notable deviations:**
- `/hw/human_review`: Empirical mean (16.74s) is 44% below planned (30s). This is driven by a highly right-skewed distribution (CV=1.67) with many very short reviews and a few long ones. The median (2.30s) is much lower than the mean.
- `/mm/drill` and `/mm/mill`: Both show bimodal patterns with clusters around planned and shorter durations, suggesting possible setup vs. run-time differences.

## 8. Notes on Small Samples

Five activities have fewer than 10 observations, limiting distribution fitting reliability:

| Activity | N | Fallback |
|---|---|---|
| `/mm/transport_from_to` | 3 | Triangular (WF_1107 only) |
| `/pm/punch_gill` | 3 | Triangular (WF_104 only) |
| `/dm/cylindrical_drill` | 4 | Triangular (WF_1106 only) |
| `/dm/lower` | 4 | Triangular (WF_102 only) |
| `/pm/punch_recesses` | 5 | Triangular (WF_103 only) |
| `/pm/punch_ribbing` | 5 | Triangular (WF_109, WF_1107) |
| `/mm/drill` | 7 | Triangular (WF_102, WF_108) |

These activities are variant-specific and appear infrequently. Triangular distributions are used as conservative approximations.

## 9. Spec Section Written

The `activities` section of the simulation spec has been written with:
- One entry per activity (20 total)
- Eligible resources per activity
- Recommended service-time distribution (parametric, empirical quantiles, or triangular)
- Failure probability per activity
- `on_failure: retry` for all activities

Source: `fit_activity_durations` tool (via `draft_activities_spec`).
