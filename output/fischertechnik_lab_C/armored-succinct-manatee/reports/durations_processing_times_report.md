# Durations & Processing Times Report

## Overview

- **Source**: `eventlog_cleaned.parquet` (1,137 rows, 12 columns)
- **Service time definition**: `operation_end_time` − `time:timestamp` on the `start` row for each activity instance
- **Filtering**: Only successful instances (`lifecycle:state` = `success`). Failed instances excluded.
- **Grouping**: By activity type (`concept:name`) only — not by resource.
- **Total successful instances**: **374** across **21** activity types.
- **Failed instances excluded**: 5 (from `/hbw/unload`: 2 failures; from `/vgr/pick_up_and_transport`: 3 failures).
- **Unit**: Seconds.

## Per-Activity Statistics

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 42.95 | 5.48 | 0.128 | 39.08 | 46.83 | triang (fallback, N<10) | 0.000 |
| `/dm/drill` | 4 | 27.13 | 10.93 | 0.403 | 15.81 | 41.95 | triang (fallback, N<10) | 0.000 |
| `/dm/lower` | 4 | 13.84 | 0.01 | 0.001 | 13.83 | 13.84 | triang (fallback, N<10) | 0.000 |
| `/hbw/get_empty_bucket` | 14 | 38.38 | 4.23 | 0.110 | 32.95 | 48.11 | empirical_quantiles (N<30) | 0.000 |
| `/hbw/store` | 13 | 37.20 | 3.44 | 0.092 | 30.73 | 40.19 | empirical_quantiles (N<30) | 0.000 |
| `/hbw/store_empty_bucket` | 34 | 37.01 | 3.70 | 0.100 | 31.73 | 44.03 | uniform (parametric, KS p=0.26) | 0.000 |
| `/hbw/unload` | 35 | 38.25 | 5.22 | 0.137 | 31.59 | 51.20 | triang (parametric, KS p=0.27) | 0.054 |
| `/hw/human_review` | 15 | 46.81 | 54.25 | 1.159 | 0.33 | 185.06 | empirical_quantiles (N<30) | 0.000 |
| `/mm/deburr` | 19 | 17.05 | 12.00 | 0.704 | 13.84 | 66.56 | empirical_quantiles (N<30) | 0.000 |
| `/mm/drill` | 8 | 13.71 | 9.06 | 0.661 | 5.08 | 32.20 | triang (fallback, N<10) | 0.000 |
| `/mm/mill` | 11 | 8.71 | 4.45 | 0.511 | 5.08 | 14.45 | empirical_quantiles (N<30) | 0.000 |
| `/mm/transport_from_to` | 3 | 12.35 | 0.13 | 0.011 | 12.20 | 12.45 | triang (fallback, N<10) | 0.000 |
| `/ov/burn` | 32 | 30.45 | 6.05 | 0.199 | 21.42 | 41.53 | uniform (parametric, KS p=0.17) | 0.000 |
| `/ov/temper` | 8 | 51.72 | 0.52 | 0.010 | 51.44 | 53.00 | triang (fallback, N<10) | 0.000 |
| `/pm/punch_gill` | 4 | 26.56 | 1.81 | 0.068 | 23.86 | 27.69 | triang (fallback, N<10) | 0.000 |
| `/pm/punch_recesses` | 2 | 23.75 | 0.11 | 0.005 | 23.67 | 23.83 | triang (fallback, N<10) | 0.000 |
| `/pm/punch_ribbing` | 2 | 23.57 | 0.32 | 0.014 | 23.34 | 23.80 | triang (fallback, N<10) | 0.000 |
| `/sm/sort` | 13 | 11.78 | 3.35 | 0.284 | 8.58 | 21.27 | empirical_quantiles (N<30) | 0.000 |
| `/sm/transport` | 19 | 18.92 | 9.82 | 0.519 | 14.22 | 58.33 | empirical_quantiles (N<30) | 0.000 |
| `/vgr/pick_up_and_transport` | 101 | 36.27 | 11.97 | 0.330 | 10.84 | 52.20 | triang (parametric, KS p=0.09) | 0.029 |
| `/wt/pick_up_and_transport` | 29 | 27.72 | 1.69 | 0.061 | 25.81 | 29.53 | empirical_quantiles (N<30) | 0.000 |

## Distribution Fitting Summary

### Parametric Fits (N ≥ 30, passed moment/tail gate + bootstrap KS)

| Activity | Distribution | Parameters | KS p-value |
|---|---|---|---|
| `/hbw/store_empty_bucket` | uniform | loc=31.734, scale=12.297 | 0.26 |
| `/hbw/unload` | triang | loc=31.593, scale=21.134, c=1e-06 | 0.27 |
| `/ov/burn` | uniform | loc=21.421, scale=20.111 | 0.17 |
| `/vgr/pick_up_and_transport` | triang | loc=4.833, scale=47.717, c=0.977 | 0.09 |

### Empirical Quantile Fallbacks (10 ≤ N < 30)

Activities with 10–29 observations use empirical quantile tables (inverse-CDF sampling):
- `/hbw/get_empty_bucket` (N=14), `/hbw/store` (N=13), `/hw/human_review` (N=15), `/mm/deburr` (N=19), `/mm/mill` (N=11), `/sm/sort` (N=13), `/sm/transport` (N=19), `/wt/pick_up_and_transport` (N=29)

### Triangular Fallbacks (N < 10)

Activities with fewer than 10 observations use triangular(min, median, max):
- `/dm/cylindrical_drill` (N=2), `/dm/drill` (N=4), `/dm/lower` (N=4), `/mm/drill` (N=8), `/mm/transport_from_to` (N=3), `/ov/temper` (N=8), `/pm/punch_gill` (N=4), `/pm/punch_recesses` (N=2), `/pm/punch_ribbing` (N=2)

## Flagged Outliers (Retained)

The following observations are flagged as statistical outliers (Tukey far fences, k=3) but **retained** as they represent real process variability:

| Activity | Flagged Value(s) | Reason for Retention |
|---|---|---|
| `/hw/human_review` | 185.06 s (max) | High variability in human review times; no data defect identified |
| `/mm/deburr` | 66.56 s (max) | Outlier vs. median of 14.24 s; real process variability |
| `/sm/transport` | 58.33 s (max) | Outlier vs. median of 14.97 s; real process variability |

## Failure Rates

| Activity | Attempts | Failures | Failure Probability |
|---|---|---|---|
| `/hbw/unload` | 37 | 2 | 5.41% |
| `/vgr/pick_up_and_transport` | 104 | 3 | 2.88% |
| All other activities | — | 0 | 0.00% |

## Low-Sample Warnings

The following activities have very few observations (N ≤ 4) and rely on triangular fallbacks. Their distribution parameters should be treated as approximate:

- `/dm/cylindrical_drill` (N=2)
- `/pm/punch_recesses` (N=2)
- `/pm/punch_ribbing` (N=2)
- `/mm/transport_from_to` (N=3)
- `/dm/drill` (N=4)
- `/dm/lower` (N=4)
- `/pm/punch_gill` (N=4)

## Notes

1. **Service time computation**: `operation_end_time` − `time:timestamp` on `start` rows only. Queueing time is excluded.
2. **Retries included**: Retried activity instances (new `identifier:id` for the same case) are counted as valid service attempts.
3. **Early exit cases**: Included for the steps they completed.
4. **No data-defect removals**: All flagged outliers are retained as genuine variability.
5. **Resource pooling**: Service times are pooled across resources per activity type, as resources are deterministically assigned per variant and no material differences are expected.
