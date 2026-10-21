# Durations & Processing Times Report — Fischertechnik Lab B

## 1. Overview

| Metric | Value |
|---|---|
| Total activity instances | 461 |
| Successful instances (used for fitting) | 446 |
| Failed instances (excluded from durations) | 9 |
| Distinct activities | 20 |
| Duration unit | seconds |
| Duration formula | `operation_end_time` − `time:timestamp` (on `start` lifecycle row) |

## 2. Service Time Statistics by Activity

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 4 | 30.82 | 2.65 | 0.086 | 26.91 | 31.77 | 32.81 | triang (fallback) | 0.000 |
| `/dm/lower` | 4 | 13.93 | 0.11 | 0.008 | 13.81 | 13.95 | 14.03 | triang (fallback) | 0.000 |
| `/hbw/get_empty_bucket` | 15 | 39.40 | 5.11 | 0.130 | 33.59 | 37.25 | 51.72 | empirical_quantiles | 0.000 |
| `/hbw/store` | 14 | 37.73 | 2.80 | 0.074 | 33.77 | 37.20 | 42.23 | empirical_quantiles | 0.000 |
| `/hbw/store_empty_bucket` | 35 | 36.82 | 5.86 | 0.159 | 9.30 | 37.30 | 44.34 | empirical_quantiles | 0.054 |
| `/hbw/unload` | 36 | 39.87 | 5.75 | 0.144 | 32.53 | 38.38 | 52.36 | triang (KS passed) | 0.053 |
| `/hw/human_review` | 24 | 20.92 | 29.94 | 1.431 | 0.11 | 5.63 | 98.14 | empirical_quantiles | 0.000 |
| `/mm/deburr` | 25 | 14.39 | 0.61 | 0.042 | 13.84 | 14.23 | 16.45 | empirical_quantiles | 0.000 |
| `/mm/drill` | 7 | 11.13 | 5.46 | 0.491 | 5.28 | 15.43 | 15.66 | triang (fallback) | 0.000 |
| `/mm/mill` | 19 | 7.61 | 4.13 | 0.543 | 4.91 | 5.28 | 14.66 | empirical_quantiles | 0.000 |
| `/mm/transport_from_to` | 3 | 15.67 | 6.39 | 0.408 | 11.75 | 12.22 | 23.05 | triang (fallback) | 0.000 |
| `/ov/burn` | 33 | 34.15 | 33.83 | 0.991 | 9.25 | 28.38 | 218.69 | weibull_min (KS passed) | 0.000 |
| `/ov/temper` | 14 | 52.69 | 1.28 | 0.024 | 50.92 | 52.41 | 54.36 | empirical_quantiles | 0.000 |
| `/pm/punch_gill` | 3 | 27.75 | 0.46 | 0.017 | 27.45 | 27.51 | 28.28 | triang (fallback) | 0.000 |
| `/pm/punch_recesses` | 5 | 23.35 | 0.18 | 0.008 | 23.16 | 23.38 | 23.61 | triang (fallback) | 0.000 |
| `/pm/punch_ribbing` | 5 | 24.75 | 3.70 | 0.150 | 22.83 | 23.19 | 31.36 | triang (fallback) | 0.000 |
| `/sm/sort` | 16 | 14.11 | 9.43 | 0.668 | 8.73 | 10.80 | 47.39 | empirical_quantiles | 0.000 |
| `/sm/transport` | 21 | 19.87 | 7.21 | 0.363 | 14.09 | 18.91 | 44.47 | empirical_quantiles | 0.000 |
| `/vgr/pick_up_and_transport` | 126 | 37.94 | 11.70 | 0.308 | 11.03 | 42.98 | 55.31 | empirical_quantiles | 0.008 |
| `/wt/pick_up_and_transport` | 37 | 27.45 | 1.69 | 0.061 | 25.92 | 26.14 | 29.85 | empirical_quantiles | 0.098 |

## 3. Distribution Fitting Summary

### 3.1 Parametric Fits (Passed Gate)

Two activities received parametric distributions that passed the moment/tail gate and bootstrap KS test:

| Activity | Distribution | Parameters | KS p-value |
|---|---|---|---|
| `/hbw/unload` | triang | loc=32.53, scale=22.09, c≈0 | 0.48 |
| `/ov/burn` | weibull_min | c=0.555, loc=20.78, scale=9.53 | 0.48 |

### 3.2 Empirical Quantile Fallbacks

11 activities used empirical quantile tables (inverse-CDF sampling). These either had N < 30 or no parametric fit passed the bootstrap KS test:

- `/hbw/get_empty_bucket` (N=15), `/hbw/store` (N=14), `/hbw/store_empty_bucket` (N=35)
- `/hw/human_review` (N=24), `/mm/deburr` (N=25), `/mm/mill` (N=19)
- `/ov/temper` (N=14), `/sm/sort` (N=16), `/sm/transport` (N=21)
- `/vgr/pick_up_and_transport` (N=126), `/wt/pick_up_and_transport` (N=37)

Note: `/vgr/pick_up_and_transport` (N=126) and `/wt/pick_up_and_transport` (N=37) had sufficient samples but no parametric fit passed the bootstrap KS test, indicating complex empirical shapes (e.g., bimodal or heavy-tailed).

### 3.3 Triangular Fallbacks (Very Low N)

7 activities with N ≤ 7 used triangular distributions bounded by (min, median, max):

| Activity | N | Triangular (a, m, b) |
|---|---|---|
| `/mm/transport_from_to` | 3 | (11.75, 12.22, 23.05) |
| `/pm/punch_gill` | 3 | (27.45, 27.51, 28.28) |
| `/dm/cylindrical_drill` | 4 | (26.91, 31.77, 32.81) |
| `/dm/lower` | 4 | (13.81, 13.95, 14.03) |
| `/pm/punch_recesses` | 5 | (23.16, 23.38, 23.61) |
| `/pm/punch_ribbing` | 5 | (22.83, 23.19, 31.36) |
| `/mm/drill` | 7 | (5.28, 15.43, 15.66) |

## 4. Low-Sample Activities (N < 20)

Twelve activities have fewer than 20 observations. These are flagged for monitoring but are retained in the model:

| Activity | N | Risk Level | Handling |
|---|---|---|---|
| `/mm/transport_from_to` | 3 | High | Triangular fallback |
| `/pm/punch_gill` | 3 | High | Triangular fallback |
| `/dm/cylindrical_drill` | 4 | High | Triangular fallback |
| `/dm/lower` | 4 | High | Triangular fallback |
| `/pm/punch_recesses` | 5 | High | Triangular fallback |
| `/pm/punch_ribbing` | 5 | High | Triangular fallback |
| `/mm/drill` | 7 | Medium | Triangular fallback |
| `/ov/temper` | 14 | Medium | Empirical quantiles |
| `/hbw/store` | 14 | Medium | Empirical quantiles |
| `/hbw/get_empty_bucket` | 15 | Medium | Empirical quantiles |
| `/sm/sort` | 16 | Medium | Empirical quantiles |
| `/mm/mill` | 19 | Low | Empirical quantiles |

## 5. Failure Probabilities

9 failures were observed across 461 total instances (1.95% overall). Per-activity failure rates:

| Activity | Failures | Total Attempts | Failure Probability |
|---|---|---|---|
| `/wt/pick_up_and_transport` | 4 | 41 | 0.0976 |
| `/hbw/store_empty_bucket` | 2 | 37 | 0.0541 |
| `/hbw/unload` | 2 | 38 | 0.0526 |
| `/vgr/pick_up_and_transport` | 1 | 127 | 0.0079 |
| All other activities | 0 | — | 0.0000 |

Failed instances were excluded from service time estimation. All activities use `on_failure = "retry"`.

## 6. Notable Observations

1. **High variability in `/hw/human_review`**: CV = 1.43, with durations ranging from 0.11s to 98.14s. The median (5.63s) is much lower than the mean (20.92s), indicating a heavy right tail. This reflects the real-world variability of human inspection times.

2. **High variability in `/ov/burn`**: CV = 0.99, with a maximum of 218.69s. The weibull_min fit (loc=20.78) captures the shifted nature of this distribution.

3. **Bimodal `/wt/pick_up_and_transport`**: The empirical quantiles show two clusters (~26s and ~29s), likely reflecting different workpiece types or transport distances. No parametric fit passed the KS test.

4. **Low variability in `/dm/lower` and `/pm/punch_recesses`**: CV < 0.01, indicating near-deterministic machine operations.

5. **`/hbw/store_empty_bucket` outlier**: The minimum value (9.30s) is far below the median (37.30s), suggesting a possible data anomaly or a different operational mode. This value is retained as it may represent legitimate process variability.

6. **`/mm/mill` bimodal pattern**: Most observations cluster near 5.1–5.3s, with a secondary cluster near 14s. This bimodality prevented parametric fitting.

## 7. Data Quality Notes

- **No outliers removed**: All observed durations are retained. Long service times represent real process variability.
- **No data-defect removals**: No durations were flagged as sensor errors or logging artifacts.
- **Failed instances excluded**: 9 failed activity instances were excluded from service time estimation but included in failure probability calculations.
- **No censored cases**: All 461 activity instances have complete lifecycle transitions (scheduled → start → complete).

## 8. Methodology

- **Duration computation**: `operation_end_time` − `time:timestamp` on the `start` lifecycle row (in seconds).
- **Grouping**: Per activity name (not per activity × resource), as activities are functionally identical across resource instances.
- **Distribution fitting gate**: Parametric fits required passing (1) moment/tail gate (mean and std within tolerance), and (2) bootstrap KS test (B=99, α=0.05).
- **Fallback hierarchy**: Parametric → empirical quantiles (N ≥ 10) → triangular (N < 10).
- **Source tool**: `fit_activity_durations` with `group_by="activity"`, `include_failures=False`.
