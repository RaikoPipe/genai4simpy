# Durations & Processing Times Report

## 1. Overview

This report documents service time extraction for all 21 activity types from the cleaned event log. Service times are computed as `operation_end_time − time:timestamp` on the `start` row of each activity instance.

- **Total activity instances:** 379 (374 successful, 5 failed)
- **Service time basis:** 374 successful completions only
- **Grouping:** By activity (not activity × resource) — shop floors are independent
- **Unit:** Seconds

## 2. Service Time Statistics by Activity

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure P |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 42.95 | 5.48 | 0.13 | 39.08 | 46.83 | triang (N<10) | 0.0000 |
| `/dm/drill` | 4 | 27.13 | 10.93 | 0.40 | 15.81 | 41.95 | triang (N<10) | 0.0000 |
| `/dm/lower` | 4 | 13.84 | 0.01 | 0.00 | 13.83 | 13.84 | triang (N<10) | 0.0000 |
| `/hbw/get_empty_bucket` | 14 | 38.38 | 4.23 | 0.11 | 32.95 | 48.11 | empirical_quantiles | 0.0000 |
| `/hbw/store` | 13 | 37.20 | 3.44 | 0.09 | 30.73 | 40.19 | empirical_quantiles | 0.0000 |
| `/hbw/store_empty_bucket` | 34 | 37.01 | 3.70 | 0.10 | 31.73 | 44.03 | uniform | 0.0000 |
| `/hbw/unload` | 35 | 38.25 | 5.22 | 0.14 | 31.59 | 51.20 | triang | **0.0541** |
| `/hw/human_review` | 17 | 41.30 | 53.08 | 1.29 | 0.00 | 185.06 | empirical_quantiles | 0.0000 |
| `/mm/deburr` | 19 | 17.05 | 12.00 | 0.70 | 13.84 | 66.56 | empirical_quantiles | 0.0000 |
| `/mm/drill` | 8 | 13.71 | 9.06 | 0.66 | 5.08 | 32.20 | triang (N<10) | 0.0000 |
| `/mm/mill` | 11 | 8.71 | 4.45 | 0.51 | 5.08 | 14.45 | empirical_quantiles | 0.0000 |
| `/mm/transport_from_to` | 3 | 12.35 | 0.13 | 0.01 | 12.20 | 12.45 | triang (N<10) | 0.0000 |
| `/ov/burn` | 32 | 30.45 | 6.05 | 0.20 | 21.42 | 41.53 | uniform | 0.0000 |
| `/ov/temper` | 8 | 51.72 | 0.52 | 0.01 | 51.44 | 53.00 | triang (N<10) | 0.0000 |
| `/pm/punch_gill` | 4 | 26.56 | 1.81 | 0.07 | 23.86 | 27.69 | triang (N<10) | 0.0000 |
| `/pm/punch_recesses` | 2 | 23.75 | 0.11 | 0.00 | 23.67 | 23.83 | triang (N<10) | 0.0000 |
| `/pm/punch_ribbing` | 2 | 23.57 | 0.32 | 0.01 | 23.34 | 23.80 | triang (N<10) | 0.0000 |
| `/sm/sort` | 13 | 11.78 | 3.35 | 0.28 | 8.58 | 21.27 | empirical_quantiles | 0.0000 |
| `/sm/transport` | 19 | 18.92 | 9.82 | 0.52 | 14.22 | 58.33 | empirical_quantiles | 0.0000 |
| `/vgr/pick_up_and_transport` | 101 | 36.27 | 11.97 | 0.33 | 10.84 | 52.20 | triang | **0.0288** |
| `/wt/pick_up_and_transport` | 29 | 27.71 | 1.69 | 0.06 | 25.81 | 29.53 | empirical_quantiles | 0.0000 |

## 3. Distribution Fitting Summary

Distribution fitting followed a gate: parametric fits (gamma, lognormal, weibull, uniform, exponential) were tested against moment/tail consistency and bootstrap KS tests. Activities that passed received parametric distributions; those that did not received empirical quantile tables. Activities with N < 10 received triangular distributions by default.

### Parametric Fits (passed gate)

| Activity | Distribution | Parameters | N |
|---|---|---|---|
| `/hbw/store_empty_bucket` | uniform | loc=31.73, scale=12.30 | 34 |
| `/ov/burn` | uniform | loc=21.42, scale=20.11 | 32 |

### Triangular Fits (N < 10)

| Activity | Parameters (loc, c, scale) | Mean | N |
|---|---|---|---|
| `/dm/cylindrical_drill` | loc=39.08, c=0.50, scale=7.75 | 42.95 | 2 |
| `/dm/drill` | loc=15.81, c=0.37, scale=26.14 | 27.13 | 4 |
| `/dm/lower` | loc=13.83, c=0.97, scale=0.02 | 13.84 | 4 |
| `/mm/drill` | loc=5.08, c=0.36, scale=27.13 | 13.71 | 8 |
| `/mm/transport_from_to` | loc=12.20, c=0.75, scale=0.25 | 12.35 | 3 |
| `/ov/temper` | loc=51.44, c=0.07, scale=1.56 | 51.72 | 8 |
| `/pm/punch_gill` | loc=23.86, c=0.91, scale=3.83 | 26.56 | 4 |
| `/pm/punch_recesses` | loc=23.67, c=0.50, scale=0.16 | 23.75 | 2 |
| `/pm/punch_ribbing` | loc=23.34, c=0.50, scale=0.45 | 23.57 | 2 |

### Triangular Fits (N ≥ 10, parametric gate passed)

| Activity | Parameters (loc, c, scale) | Mean | N |
|---|---|---|---|
| `/hbw/unload` | loc=31.59, c≈0, scale=21.13 | 38.25 | 35 |
| `/vgr/pick_up_and_transport` | loc=4.83, c=0.98, scale=47.72 | 36.27 | 101 |

### Empirical Quantile Tables (parametric gate not passed)

| Activity | Mean | N |
|---|---|---|
| `/hbw/get_empty_bucket` | 38.38 | 14 |
| `/hbw/store` | 37.20 | 13 |
| `/hw/human_review` | 41.30 | 17 |
| `/mm/deburr` | 17.05 | 19 |
| `/mm/mill` | 8.71 | 11 |
| `/sm/sort` | 11.78 | 13 |
| `/sm/transport` | 18.92 | 19 |
| `/wt/pick_up_and_transport` | 27.71 | 29 |

## 4. Failure Probabilities

5 out of 379 total activity instances failed (1.32% overall). Failures are concentrated in two activities:

| Activity | Failures | Total Starts | Failure Probability |
|---|---|---|---|
| `/hbw/unload` | 2 | 37 | 0.0541 |
| `/vgr/pick_up_and_transport` | 3 | 104 | 0.0288 |
| **All others** | 0 | 238 | 0.0000 |

### Failure Details

| Case | Activity | Resource | Service Time (s) |
|---|---|---|---|
| WF_101_26 | `/hbw/unload` | hbw_2 | 0.001 |
| WF_101_28 | `/hbw/unload` | hbw_2 | 0.001 |
| WF_104_17 | `/vgr/pick_up_and_transport` | vgr_1 | 0.88 |
| WF_1107_13 | `/vgr/pick_up_and_transport` | vgr_1 | 1.38 |
| WF_103_27 | `/vgr/pick_up_and_transport` | vgr_1 | 1.35 |

**Notes:**
- `/hbw/unload` failures have near-zero service times (~0.001s), indicating precondition failures at activity start (HTTP 418/401).
- `/vgr/pick_up_and_transport` failures have longer service times (0.88–1.38s), suggesting partial execution before failure.
- All failures are modeled with `on_failure: "retry"` in the simulation spec.

## 5. Flagged Outliers (Retained)

Three values were flagged as outliers using Tukey fences (k=3) but **retained** as they represent genuine process variability:

| Activity | Case | Value (s) | Upper Fence (s) | Notes |
|---|---|---|---|---|
| `/mm/deburr` | WF_109_13 | 66.56 | 16.09 | ~4× typical duration; possible rework or jam |
| `/ov/temper` | WF_103_26 | 53.00 | 51.67 | Slightly above fence; within normal variability |
| `/sm/transport` | WF_1107_14 | 58.33 | 31.84 | ~3× typical duration; possible rework |

These outliers are **not removed** from the dataset. They represent real process variability that the simulation must reproduce.

## 6. Notable Observations

### High Variability Activities

- **`/hw/human_review`** (CV=1.29): Extremely high variability (0–185s). Human review times depend on review outcome and complexity. Modeled with empirical quantiles.
- **`/mm/deburr`** (CV=0.70): Mostly tight cluster around 14s with one outlier at 66.56s.
- **`/sm/transport`** (CV=0.52): Bimodal pattern — most values cluster around 14–15s and 19s, with one outlier at 58.33s.

### Low Variability Activities

- **`/dm/lower`** (CV=0.00): Nearly constant at 13.84s across all 4 instances.
- **`/ov/temper`** (CV=0.01): Very tight range (51.44–53.00s), likely a fixed heating cycle.
- **`/wt/pick_up_and_transport`** (CV=0.06): Very consistent transport times (25.81–29.53s).
- **`/hbw/store`** (CV=0.09): Consistent storage times (30.73–40.19s).

### Small Sample Sizes

Activities with N ≤ 4 received triangular distributions by default due to insufficient data for parametric fitting:
- `/dm/cylindrical_drill` (N=2), `/pm/punch_recesses` (N=2), `/pm/punch_ribbing` (N=2)
- `/dm/drill` (N=4), `/dm/lower` (N=4), `/mm/transport_from_to` (N=3), `/pm/punch_gill` (N=4)

These are rare activities associated with specific workflow variants (WF_104, WF_109, WF_1106).

## 7. Methodology

1. **Service time computation:** `operation_end_time − time:timestamp` on the `start` lifecycle row for each activity instance.
2. **Success filtering:** Only instances with `lifecycle:state = 'success'` on the `complete` row are included in service time statistics.
3. **Failure estimation:** Failure probability = (failed starts) / (total starts) per activity.
4. **Distribution fitting:** Parametric candidates tested against moment/tail consistency and bootstrap KS. Falls back to empirical quantiles or triangular (N < 10).
5. **Outlier detection:** Tukey fences (k=3) applied per activity. Flagged values are reported but retained.
6. **Grouping:** By activity only (not activity × resource), per extraction plan rationale.

## 8. Source

All distributions and statistics were generated by `fit_activity_durations` (group_by="activity") and written to the simulation spec `activities` section via `draft_activities_spec`.
