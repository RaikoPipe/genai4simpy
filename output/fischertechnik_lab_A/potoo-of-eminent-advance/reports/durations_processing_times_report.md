# Durations & Processing Times Report — Fischertechnik Lab A

## 1. Overview

This report documents the extraction of service (processing) durations from the cleaned event log for the Fischertechnik Lab A manufacturing simulation. Durations are computed as `operation_end_time − time:timestamp` on **start-transition rows only** (lifecycle:transition = "start"). Each event_id represents one attempt; retries appear as new event_ids.

**Data source:** `eventlog_cleaned.parquet` (576 rows, 20 columns, 192 activity instances, 18 cases, 20 activities, 15 resources, 9 variants).

**Time window:** 2021-07-06 15:08–16:01 UTC (~53 minutes).

**Censoring policy:** Censored cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are **excluded from duration estimation** per `initial_state.excluded_from_estimation`. Failure rates are computed excluding these cases from the denominator.

## 2. Service Duration Summary Table

All durations in **seconds**. Distribution families: `empirical_quantiles` (10 ≤ n < 30), `triang` (n < 10, triangular fallback using min/median/max), `constant` (n = 1).

| Activity | N | Mean | Std | CV | Min | Max | Recommended Distribution | Failure Rate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 25.39 | 2.37 | 0.09 | 23.71 | 27.07 | triang(min=23.71, mode=25.39, max=27.07) | 0.000 |
| /dm/lower | 2 | 15.24 | 0.11 | 0.01 | 15.16 | 15.32 | triang(min=15.16, mode=15.24, max=15.32) | 0.000 |
| /hbw/get_empty_bucket | 11 | 38.84 | 5.40 | 0.14 | 32.04 | 50.01 | empirical_quantiles | 0.000 |
| /hbw/store | 3 | 38.69 | 3.47 | 0.09 | 35.44 | 42.34 | triang(min=35.44, mode=38.27, max=42.34) | 0.000 |
| /hbw/store_empty_bucket | 11 | 39.97 | 3.52 | 0.09 | 34.18 | 45.90 | empirical_quantiles | **0.154** |
| /hbw/unload | 13 | 40.99 | 5.87 | 0.14 | 33.80 | 53.55 | empirical_quantiles | 0.000 |
| /hw/human_review | 14 | 15.46 | 19.43 | 1.26 | 1.29 | 63.08 | empirical_quantiles | 0.000 |
| /mm/deburr | 9 | 16.25 | 1.84 | 0.11 | 14.90 | 20.90 | triang(min=14.90, mode=15.62, max=20.90) | 0.000 |
| /mm/drill | 4 | 15.78 | 6.78 | 0.43 | 6.15 | 22.06 | triang(min=6.15, mode=17.47, max=22.06) | 0.000 |
| /mm/mill | 6 | 9.25 | 4.01 | 0.43 | 6.24 | 15.60 | triang(min=6.24, mode=7.24, max=15.60) | 0.000 |
| /mm/transport_from_to | 2 | 13.69 | 0.30 | 0.02 | 13.48 | 13.90 | triang(min=13.48, mode=13.69, max=13.90) | 0.000 |
| /ov/burn | 12 | 30.82 | 6.94 | 0.23 | 21.44 | 43.07 | empirical_quantiles | 0.000 |
| /ov/temper | 5 | 53.47 | 1.13 | 0.02 | 52.57 | 55.19 | triang(min=52.57, mode=52.88, max=55.19) | 0.000 |
| /pm/punch_gill | 1 | 28.27 | 0.00 | — | 28.27 | 28.27 | constant(28.27) | 0.000 |
| /pm/punch_recesses | 2 | 33.65 | 13.30 | 0.40 | 24.24 | 43.05 | triang(min=24.24, mode=33.65, max=43.05) | 0.000 |
| /pm/punch_ribbing | 2 | 36.82 | 5.79 | 0.16 | 32.73 | 40.91 | triang(min=32.73, mode=36.82, max=40.91) | 0.000 |
| /sm/sort | 6 | 52.00 | 95.55 | 1.84 | 9.68 | 246.97 | triang(min=9.68, mode=14.91, max=246.97) | 0.000 |
| /sm/transport | 9 | 20.40 | 3.18 | 0.16 | 15.69 | 25.23 | triang(min=15.69, mode=21.00, max=25.23) | 0.000 |
| /vgr/pick_up_and_transport | 48 | 43.98 | 12.38 | 0.28 | 16.33 | 92.49 | empirical_quantiles | **0.094** |
| /wt/pick_up_and_transport | 14 | 31.09 | 2.45 | 0.08 | 26.00 | 35.60 | empirical_quantiles | 0.000 |

## 3. Failure Rate Analysis

**8 total failure events observed** (7 HTTP 418, 1 HTTP 401), treated as a unified retry mechanism.

| Activity | Total Attempts (incl. excluded) | Failures | Failure Rate (excl. censored) | Failure Rate (all) |
|---|---|---|---|---|
| /hbw/store_empty_bucket | 15 | 2 | **0.154** (2/13) | 0.133 (2/15) |
| /vgr/pick_up_and_transport | 55 | 5 | **0.094** (5/53) | 0.091 (5/55) |
| /hbw/unload | 17 | 1 | **0.000** (0/16) | 0.059 (1/17) |
| All other activities | — | 0 | 0.000 | 0.000 |

**Notes:**
- The /hbw/unload failure (event_id=2645, WF_108_18, duration=0.02s) is from an excluded censored case and does not affect the published failure rate.
- Failure rates in the spec use denominators that exclude censored cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17).
- All failures are retryable; on_failure = "retry" for all activities.

## 4. Resource-Specific Duration Analysis

### 4.1 VGR Transport Times (vgr_1 vs vgr_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| vgr_1 | 32 | 44.97 | 15.30 | 0.34 | 16.33 | 92.49 |
| vgr_2 | 18 | 41.87 | 3.97 | 0.09 | 36.05 | 46.37 |

**Finding:** vgr_1 shows much higher variance (CV=0.34 vs 0.09) and a longer tail (max=92.49s vs 46.37s). vgr_2 transports are from hbw_2 (shorter, more consistent). vgr_1 handles all subsequent transports with variable routing. The pooled distribution (n=48, mean=43.98s) is used in the spec as a conservative single distribution. **Consider separating at modeling stage** if transport routing is resource-specific.

### 4.2 Sorting Machine (sm_1 vs sm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| sm_1 | 4 | 13.84 | 2.55 | 0.18 | 10.07 | 15.46 |
| sm_2 | 2 | 128.32 | 167.79 | 1.31 | 9.68 | 246.97 |

**Finding:** sm_2 has one extreme outlier (246.97s, event_id=2542, case=WF_108_17). This is **retained as real variability** — no other sm_2 activity occurred during this ~4-minute sort interval; the resource was idle and processing a single workpiece. Not a data defect. The pooled distribution (n=6) uses triangular fallback with the full range.

### 4.3 Oven Burn (ov_1 vs ov_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| ov_1 | 8 | 28.60 | 6.63 | 0.23 | 21.44 | 40.52 |
| ov_2 | 4 | 35.76 | 5.85 | 0.16 | 27.67 | 43.07 |

**Finding:** ov_2 mean is ~25% higher than ov_1, but with only 8 and 4 observations respectively, the difference is not statistically significant. Pooled distribution (n=12) is used.

### 4.4 Milling Machine Activities (mm_1 vs mm_2)

| Activity | Resource | N | Mean (s) | Std (s) |
|---|---|---|---|---|
| /mm/deburr | mm_1 | 8 | 16.39 | 1.92 |
| /mm/deburr | mm_2 | 1 | 15.15 | 0.00 |
| /mm/drill | mm_1 | 1 | 22.06 | 0.00 |
| /mm/drill | mm_2 | 3 | 13.69 | 6.54 |
| /mm/mill | mm_1 | 5 | 7.99 | 2.84 |
| /mm/mill | mm_2 | 1 | 15.60 | 0.00 |

**Finding:** Sparse per-resource data. mm_2 has only 1 observation for deburr and mill. Pooled distributions are used.

### 4.5 Other Resource Pairs

| Activity | Resource | N | Mean (s) | Std (s) |
|---|---|---|---|---|
| /sm/transport | sm_1 | 5 | 22.76 | 1.53 |
| /sm/transport | sm_2 | 4 | 17.44 | 1.71 |
| /wt/pick_up_and_transport | wt_1 | 8 | 30.18 | 2.63 |
| /wt/pick_up_and_transport | wt_2 | 6 | 32.30 | 1.69 |

**Finding:** sm_1 transport times are ~30% longer than sm_2, but with small samples, pooled distribution is used. wt_1 and wt_2 are similar (30.2s vs 32.3s).

## 5. Distribution Fitting Methodology

### 5.1 Fitting Gate

The fitting pipeline applies three gates to parametric candidates:
1. **Moment gate:** theoretical mean and std must be within tolerance of empirical values
2. **Tail gate:** theoretical tail ratio must match empirical tail ratio
3. **Bootstrap KS test:** p-value ≥ 0.05 with B=99 bootstrap samples

### 5.2 Fallback Hierarchy

| Sample Size | Distribution Strategy |
|---|---|
| n ≥ 30, passes all gates | Parametric fit (best by AIC) |
| 10 ≤ n < 30 | Empirical quantile table (21 quantiles) |
| n < 10 | Triangular(min, median, max) |
| n = 1 | Constant |

### 5.3 Results by Category

- **Parametric fits (n ≥ 30, passed gates):** None at activity level. vgr_1 alone (n=32) passed with norm(loc=44.97, scale=15.06, p=0.22).
- **Empirical quantiles (10 ≤ n < 30):** /hbw/get_empty_bucket (11), /hbw/store_empty_bucket (11), /hbw/unload (13), /hw/human_review (14), /ov/burn (12), /vgr/pick_up_and_transport (48), /wt/pick_up_and_transport (14).
- **Triangular fallback (n < 10):** /dm/cylindrical_drill (2), /dm/lower (2), /hbw/store (3), /mm/deburr (9), /mm/drill (4), /mm/mill (6), /mm/transport_from_to (2), /ov/temper (5), /pm/punch_recesses (2), /pm/punch_ribbing (2), /sm/sort (6), /sm/transport (9).
- **Constant (n = 1):** /pm/punch_gill (1).

## 6. Flagged Outliers (Retained)

| Activity | Resource | Duration (s) | Case | Event ID | Reason |
|---|---|---|---|---|---|
| /sm/sort | sm_2 | 246.97 | WF_108_17 | 2542 | Retained: real variability. No other sm_2 activity during this interval. |
| /hw/human_review | hw_1 | 63.08 | — | — | Retained: high CV (1.26) reflects genuine review time variability. |
| /vgr/pick_up_and_transport | vgr_1 | 92.49 | — | — | Retained: long tail in vgr_1 transport times (CV=0.34). |

**No outliers were removed.** All flagged values represent real process variability that the simulation must reproduce.

## 7. Low Sample Size Warnings

The following activities have very few observations (n ≤ 3) and their distributions should be treated with caution:

| Activity | N | Concern |
|---|---|---|
| /pm/punch_gill | 1 | Single observation; constant distribution used. |
| /dm/cylindrical_drill | 2 | Triangular from 2 points. |
| /dm/lower | 2 | Triangular from 2 points. |
| /hbw/store | 3 | Triangular from 3 points. |
| /mm/drill | 4 | Triangular from 4 points. |
| /mm/mill | 6 | Triangular from 6 points. |
| /ov/temper | 5 | Triangular from 5 points. |
| /pm/punch_recesses | 2 | Triangular from 2 points. |
| /pm/punch_ribbing | 2 | Triangular from 2 points. |
| /sm/sort | 6 | Triangular from 6 points (dominated by 1 outlier). |

## 8. Spec Activities Section

The spec `activities` section has been written with 20 activities, each containing:
- `name`: Activity identifier
- `eligible_resources`: List of resources that can perform this activity
- `duration`: Recommended distribution family, parameters, mean, sample size, and source
- `failure_probability`: Per-activity failure rate (excluding censored cases)
- `on_failure`: "retry" for all activities

## 9. Assumptions

1. Service durations extracted from start-transition rows only: `actual_duration = operation_end_time − time:timestamp`.
2. One event_id = one attempt; the complete row is terminal. Retries appear as new event_ids.
3. 8 failure events (7 HTTP 418, 1 HTTP 401) treated as unified retry mechanism.
4. Failure rates computed excluding censored cases from the denominator.
5. VGR transport times pooled across vgr_1 and vgr_2 into a single distribution (n=48). Consider separating at modeling stage.
6. /sm/sort outlier (246.97s) retained as real variability.
7. Machine pairs performing the same activity are pooled (e.g., ov_1+ov_2 for /ov/burn). Never pooled across different activities.
8. Censored cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) excluded from duration estimation per `initial_state.excluded_from_estimation`.
9. Many activities have fewer than 10 observations; parametric fits use triangular fallback for n<10.
