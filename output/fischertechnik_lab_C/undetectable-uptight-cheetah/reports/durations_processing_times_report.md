# Durations & Processing Times Report — Fischertechnik Lab C

## 1. Overview

This report documents the extraction of service (processing) times for all 21 activities observed in the Fischertechnik Lab C manufacturing event log.

**Data source:** Cleaned event log (1,137 rows, 37 cases, 9 variants, ~5,462 s horizon)
**Duration formula:** `operation_end_time − time:timestamp` where `lifecycle:transition == 'start'`
**Unit:** Seconds

## 2. Exclusions Applied

| Exclusion | Cases | Reason |
|---|---|---|
| `/hbw/unload` 0.031 s (WF_101_28) | WF_101_28 | Data error — failed unload produced near-zero duration |
| `/hbw/unload` 0.047 s (WF_101_26) | WF_101_26 | Data error — failed unload produced near-zero duration |
| Downstream activities of WF_101_26, WF_101_28 | WF_101_26, WF_101_28 | Cases terminated at entry; no downstream activities exist |

Both failure cases (WF_101_26, WF_101_28) only contain `/hbw/unload` entries with `lifecycle:state == 'failure'`. No downstream activities were present to exclude.

## 3. Service Time Summary Table

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 42.95 | 5.48 | 0.128 | 39.08 | 46.83 | triang (fallback, N<30) | 0.000 |
| `/dm/drill` | 4 | 27.13 | 10.93 | 0.403 | 15.81 | 41.95 | triang (fallback, N<30) | 0.000 |
| `/dm/lower` | 4 | 13.84 | 0.01 | 0.001 | 13.83 | 13.84 | triang (fallback, N<30) | 0.000 |
| `/hbw/get_empty_bucket` | 14 | 38.38 | 4.23 | 0.110 | 32.95 | 48.11 | empirical_quantiles (N<30) | 0.000 |
| `/hbw/store` | 13 | 37.20 | 3.44 | 0.092 | 30.73 | 40.19 | empirical_quantiles (N<30) | 0.000 |
| `/hbw/store_empty_bucket` | 34 | 37.01 | 3.70 | 0.100 | 31.73 | 44.03 | uniform (KS p=0.26) | 0.000 |
| `/hbw/unload` | 35 | 38.25 | 5.22 | 0.137 | 31.59 | 51.20 | triang (KS p=0.27) | 0.054 |
| `/hw/human_review` | 15 | 46.81 | 54.25 | 1.159 | 0.33 | 185.06 | empirical_quantiles (N<30) | 0.000 |
| `/mm/deburr` | 19 | 17.05 | 12.00 | 0.704 | 13.84 | 66.56 | empirical_quantiles (N<30) | 0.000 |
| `/mm/drill` | 8 | 13.71 | 9.06 | 0.661 | 5.08 | 32.20 | triang (fallback, N<30) | 0.000 |
| `/mm/mill` | 11 | 8.71 | 4.45 | 0.511 | 5.08 | 14.45 | empirical_quantiles (N<30) | 0.000 |
| `/mm/transport_from_to` | 3 | 12.35 | 0.13 | 0.011 | 12.20 | 12.45 | triang (fallback, N<30) | 0.000 |
| `/ov/burn` | 32 | 30.45 | 6.05 | 0.199 | 21.42 | 41.53 | uniform (KS p=0.17) | 0.000 |
| `/ov/temper` | 8 | 51.72 | 0.52 | 0.010 | 51.44 | 53.00 | triang (fallback, N<30) | 0.000 |
| `/pm/punch_gill` | 4 | 26.56 | 1.81 | 0.068 | 23.86 | 27.69 | triang (fallback, N<30) | 0.000 |
| `/pm/punch_recesses` | 2 | 23.75 | 0.11 | 0.005 | 23.67 | 23.83 | triang (fallback, N<30) | 0.000 |
| `/pm/punch_ribbing` | 2 | 23.57 | 0.32 | 0.014 | 23.34 | 23.80 | triang (fallback, N<30) | 0.000 |
| `/sm/sort` | 13 | 11.78 | 3.35 | 0.284 | 8.58 | 21.27 | empirical_quantiles (N<30) | 0.000 |
| `/sm/transport` | 19 | 18.92 | 9.82 | 0.519 | 14.22 | 58.33 | empirical_quantiles (N<30) | 0.000 |
| `/vgr/pick_up_and_transport` | 101 | 36.27 | 11.97 | 0.330 | 10.84 | 52.20 | triang (KS p=0.09) | 0.029 |
| `/wt/pick_up_and_transport` | 29 | 27.72 | 1.69 | 0.061 | 25.81 | 29.53 | empirical_quantiles (N<30) | 0.000 |

## 4. Distribution Fitting Details

### 4.1 Parametric Fits (N ≥ 30, passed moment/tail gate + bootstrap KS)

| Activity | N | Distribution | Parameters | KS p-value | AIC |
|---|---|---|---|---|---|
| `/hbw/store_empty_bucket` | 34 | uniform | loc=31.734, scale=12.297 | 0.26 | 174.64 |
| `/hbw/unload` | 35 | triang | loc=31.593, c=1e-06, scale=21.134 | 0.27 | 204.62 |
| `/ov/burn` | 32 | uniform | loc=21.421, scale=20.111 | 0.17 | 196.08 |
| `/vgr/pick_up_and_transport` | 101 | triang | loc=4.833, c=0.977, scale=47.717 | 0.09 | 751.38 |

### 4.2 Empirical Quantile Fallbacks (10 ≤ N < 30)

Activities with 10–29 observations use empirical quantile tables (21 quantile points from 0% to 100%) because parametric fits could not be trusted at these sample sizes:

| Activity | N | Mean (s) | Std (s) |
|---|---|---|---|
| `/hbw/get_empty_bucket` | 14 | 38.38 | 4.23 |
| `/hbw/store` | 13 | 37.20 | 3.44 |
| `/hw/human_review` | 15 | 46.81 | 54.25 |
| `/mm/deburr` | 19 | 17.05 | 12.00 |
| `/mm/mill` | 11 | 8.71 | 4.45 |
| `/sm/sort` | 13 | 11.78 | 3.35 |
| `/sm/transport` | 19 | 18.92 | 9.82 |
| `/wt/pick_up_and_transport` | 29 | 27.72 | 1.69 |

### 4.3 Triangular Fallbacks (N < 10)

Activities with fewer than 10 observations use triangular distributions bounded by (min, median, max):

| Activity | N | Mean (s) | Min (s) | Median (s) | Max (s) |
|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 42.95 | 39.08 | 42.95 | 46.83 |
| `/dm/drill` | 4 | 27.13 | 15.81 | 25.38 | 41.95 |
| `/dm/lower` | 4 | 13.84 | 13.83 | 13.84 | 13.84 |
| `/mm/drill` | 8 | 13.71 | 5.08 | 14.75 | 32.20 |
| `/mm/transport_from_to` | 3 | 12.35 | 12.20 | 12.39 | 12.45 |
| `/ov/temper` | 8 | 51.72 | 51.44 | 51.55 | 53.00 |
| `/pm/punch_gill` | 4 | 26.56 | 23.86 | 27.34 | 27.69 |
| `/pm/punch_recesses` | 2 | 23.75 | 23.67 | 23.75 | 23.83 |
| `/pm/punch_ribbing` | 2 | 23.57 | 23.34 | 23.57 | 23.80 |

## 5. Failure Probabilities

| Activity | Attempts | Failures | Failure Probability |
|---|---|---|---|
| `/hbw/unload` | 37 | 2 | 0.0541 (5.4%) |
| `/vgr/pick_up_and_transport` | 104 | 3 | 0.0288 (2.9%) |

- `/hbw/unload` failures: WF_101_26 and WF_101_28 failed at entry (lifecycle:state = 'failure'). These cases had no downstream activities.
- `/vgr/pick_up_and_transport` failures: 3 out of 104 attempts resulted in failure states.

## 6. Flagged Outliers (Retained)

The following outliers were detected by the fitting tools (Tukey far fences, k=3) but **retained** as they represent genuine process variability:

| Activity | Flagged Value(s) | Reason for Retention |
|---|---|---|
| `/hw/human_review` | 185.06 s (max) | High CV (1.16) reflects human-dependent timing; not a data defect |
| `/mm/deburr` | 66.56 s (max) | High CV (0.70) reflects genuine variability in deburring |
| `/sm/transport` | 58.33 s (max) | High CV (0.52) reflects genuine variability |

## 7. Data-Defect Removals

| Activity | Removed Value | Reason |
|---|---|---|
| `/hbw/unload` | 0.031 s (WF_101_28) | Failed unload — near-zero duration is a data artifact |
| `/hbw/unload` | 0.047 s (WF_101_26) | Failed unload — near-zero duration is a data artifact |

## 8. Special Notes

### `/ov/burn` — Observed vs. Planned Duration
The planned operation time for `/ov/burn` is 222 seconds, but the observed mean is **30.45 seconds** (N=32). The digital twin uses the observed mean because it reflects actual system throughput. The planned time is a configuration target, not observed behavior.

### `/hbw/unload` — Failure at Entry
2 out of 37 cases (5.4%) failed at `/hbw/unload`. The failure probability is recorded in the spec. These failed cases are excluded from duration estimation but included in the failure probability calculation.

### Low-Sample Activities
9 activities have fewer than 10 observations. Their triangular distributions are bounded by observed (min, median, max) and should be treated as low-confidence estimates. Additional data collection would improve these estimates.

### `/hw/human_review` — High Variability
This activity has the highest coefficient of variation (CV = 1.16), reflecting the unpredictable nature of human review times. The empirical quantile table preserves the full range of observed behavior (0.33 s to 185.06 s).

## 9. Assumptions

1. Service times are grouped by activity name, not by resource. Two-track resources (e.g., ov_1/ov_2, mm_1/mm_2) perform identical processes.
2. `/ov/burn` observed mean (~30.5 s) reflects actual behavior, not the planned 222 s.
3. `/hbw/unload` 0.03 s and 0.047 s observations are data errors from failed unloads.
4. Outliers flagged by Tukey fences are genuine variability and are retained.
5. Early exits are legitimate process terminations, not data errors.
6. Duration is computed from `start` transitions only: `operation_end_time − time:timestamp`.
