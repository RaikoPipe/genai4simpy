# Durations & Processing Times Report

## 1. Overview

| Item | Value |
|---|---|
| Total activity instances | 461 (452 success, 9 failure) |
| Distinct activities | 20 |
| Service time definition | `operation_end_time − time:timestamp` (on 'start' row) |
| Unit | seconds |
| Failed instances excluded from fitting | 9 (lifecycle:state = 'failure') |
| Retries included | Yes (if completed successfully) |
| Grouping | Per activity name (pooled across identical resources) |

## 2. Service Time Statistics by Activity

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | 30.82 | 2.65 | 0.086 | 26.91 | 31.77 | 32.81 | triang (fallback, N<10) | 0.000 |
| /dm/lower | 4 | 13.93 | 0.11 | 0.008 | 13.81 | 13.95 | 14.03 | triang (fallback, N<10) | 0.000 |
| /hbw/get_empty_bucket | 15 | 39.40 | 5.11 | 0.130 | 33.59 | 37.25 | 51.72 | empirical_quantiles (N<30) | 0.000 |
| /hbw/store | 14 | 37.73 | 2.80 | 0.074 | 33.77 | 37.20 | 42.23 | empirical_quantiles (N<30) | 0.000 |
| /hbw/store_empty_bucket | 35 | 36.82 | 5.86 | 0.159 | 9.30 | 37.30 | 44.34 | empirical_quantiles | 0.054 |
| /hbw/unload | 36 | 39.87 | 5.75 | 0.144 | 32.53 | 38.38 | 52.36 | triang (KS passed) | 0.053 |
| /hw/human_review | 24 | 20.92 | 29.94 | 1.431 | 0.11 | 5.63 | 98.14 | empirical_quantiles (N<30) | 0.000 |
| /mm/deburr | 25 | 14.39 | 0.61 | 0.042 | 13.84 | 14.23 | 16.45 | empirical_quantiles (N<30) | 0.000 |
| /mm/drill | 7 | 11.13 | 5.46 | 0.491 | 5.28 | 15.43 | 15.66 | triang (fallback, N<10) | 0.000 |
| /mm/mill | 19 | 7.61 | 4.13 | 0.543 | 4.91 | 5.28 | 14.66 | empirical_quantiles (N<30) | 0.000 |
| /mm/transport_from_to | 3 | 15.67 | 6.39 | 0.408 | 11.75 | 12.22 | 23.05 | triang (fallback, N<10) | 0.000 |
| /ov/burn | 33 | 34.15 | 33.83 | 0.991 | 9.25 | 28.38 | 218.69 | weibull_min (KS passed) | 0.000 |
| /ov/temper | 14 | 52.69 | 1.28 | 0.024 | 50.92 | 52.41 | 54.36 | empirical_quantiles (N<30) | 0.000 |
| /pm/punch_gill | 3 | 27.75 | 0.46 | 0.017 | 27.45 | 27.51 | 28.28 | triang (fallback, N<10) | 0.000 |
| /pm/punch_recesses | 5 | 23.35 | 0.18 | 0.008 | 23.16 | 23.38 | 23.61 | triang (fallback, N<10) | 0.000 |
| /pm/punch_ribbing | 5 | 24.75 | 3.70 | 0.150 | 22.83 | 23.19 | 31.36 | triang (fallback, N<10) | 0.000 |
| /sm/sort | 16 | 14.11 | 9.43 | 0.668 | 8.73 | 10.80 | 47.39 | empirical_quantiles (N<30) | 0.000 |
| /sm/transport | 21 | 19.87 | 7.21 | 0.363 | 14.09 | 18.91 | 44.47 | empirical_quantiles (N<30) | 0.000 |
| /vgr/pick_up_and_transport | 126 | 37.94 | 11.70 | 0.308 | 11.03 | 42.98 | 55.31 | empirical_quantiles | 0.008 |
| /wt/pick_up_and_transport | 37 | 27.45 | 1.69 | 0.061 | 25.92 | 26.14 | 29.85 | empirical_quantiles | 0.098 |

## 3. Failure Probabilities

| Activity | Attempts | Failures | Failure Probability |
|---|---|---|---|
| /hbw/store_empty_bucket | 37 | 2 | 0.0541 |
| /hbw/unload | 38 | 2 | 0.0526 |
| /wt/pick_up_and_transport | 41 | 4 | 0.0976 |
| /vgr/pick_up_and_transport | 127 | 1 | 0.0079 |
| All other activities | — | 0 | 0.0000 |
| **Total** | **461** | **9** | **0.0195** |

## 4. Distribution Fitting Summary

### Parametric Fits (passed moment/tail gate + bootstrap KS)

| Activity | Distribution | Key Parameters | KS p-value |
|---|---|---|---|
| /hbw/unload | triang | loc=32.53, scale=22.09, c≈0 | 0.48 |
| /ov/burn | weibull_min | c=0.555, loc=20.78, scale=9.53 | 0.48 |

### Empirical Quantile Tables (N≥10, no parametric fit passed)

Activities using empirical quantile tables: /hbw/get_empty_bucket (N=15), /hbw/store (N=14), /hbw/store_empty_bucket (N=35), /hw/human_review (N=24), /mm/deburr (N=25), /mm/mill (N=19), /ov/temper (N=14), /sm/sort (N=16), /sm/transport (N=21), /vgr/pick_up_and_transport (N=126), /wt/pick_up_and_transport (N=37).

### Triangular Fallbacks (N<10)

Activities using triangular(min, median, max) fallback: /dm/cylindrical_drill (N=4), /dm/lower (N=4), /mm/drill (N=7), /mm/transport_from_to (N=3), /pm/punch_gill (N=3), /pm/punch_recesses (N=5), /pm/punch_ribbing (N=5).

## 5. Flagged Outliers (Retained)

The following observations are flagged as statistical outliers but are **retained** as real process variability:

| Activity | Observation (s) | Reason |
|---|---|---|
| /ov/burn | 218.69 | Extreme upper value (ov_2); retained as real variability |
| /hw/human_review | 98.14 | Long human review time; retained as real variability |
| /sm/sort | 47.39 | Long sort time; retained as real variability |
| /sm/transport | 44.47 | Long transport time; retained as real variability |
| /hbw/store_empty_bucket | 9.30 | Short duration (possible fast path); retained as real variability |
| /vgr/pick_up_and_transport | 11.03 | Short transport; retained as real variability |
| /mm/mill | 14.66 | Long mill time (mm_2); retained as real variability |

No data-defect removals were performed. All observations are treated as genuine process variability.

## 6. Resource-Specific Duration Differences

Several activities show notable mean differences across resources. These are attributed to variant-dependent routing rather than machine performance differences:

| Activity | Resource | N | Mean (s) | Std (s) |
|---|---|---|---|---|
| /ov/burn | ov_1 | 21 | 26.79 | 5.27 |
| /ov/burn | ov_2 | 12 | 47.03 | 54.72 |
| /mm/mill | mm_1 | 15 | 5.80 | 2.30 |
| /mm/mill | mm_2 | 4 | 14.40 | 0.21 |
| /sm/sort | sm_1 | 10 | 16.92 | 11.15 |
| /sm/sort | sm_2 | 6 | 9.43 | 0.78 |
| /sm/transport | sm_1 | 13 | 23.20 | 7.43 |
| /sm/transport | sm_2 | 8 | 14.46 | 0.25 |
| /wt/pick_up_and_transport | wt_1 | 23 | 26.20 | 0.59 |
| /wt/pick_up_and_transport | wt_2 | 14 | 29.50 | 0.13 |
| /vgr/pick_up_and_transport | vgr_1 | 84 | 36.50 | 13.82 |
| /vgr/pick_up_and_transport | vgr_2 | 42 | 40.83 | 4.23 |

**Note:** These differences are absorbed into the pooled activity distributions. The spec uses a single distribution per activity name.

## 7. Low-Sample Activities Warning

Five activities have ≤5 observations, leading to high uncertainty in their distributions:

| Activity | N | Mean (s) | Distribution |
|---|---|---|---|
| /mm/transport_from_to | 3 | 15.67 | triang (min=11.75, median=12.22, max=23.05) |
| /dm/cylindrical_drill | 4 | 30.82 | triang (min=26.91, median=31.77, max=32.81) |
| /dm/lower | 4 | 13.93 | triang (min=13.81, median=13.95, max=14.03) |
| /pm/punch_gill | 3 | 27.75 | triang (min=27.45, median=27.51, max=28.28) |
| /pm/punch_recesses | 5 | 23.35 | triang (min=23.16, median=23.38, max=23.61) |
| /pm/punch_ribbing | 5 | 24.75 | triang (min=22.83, median=23.19, max=31.36) |

These use triangular fallbacks bounded by observed min/median/max. Simulation results for these activities should be interpreted with caution.

## 8. Methodology Notes

1. **Service time computation:** `operation_end_time − time:timestamp` on the 'start' lifecycle row. This excludes queueing delay (scheduled→start gap).
2. **Fitting gate:** Parametric distributions (gamma, weibull_min, lognorm, expon, norm, triang, uniform) are tested against moment/tail gates and a bootstrap KS test (B=99). Only distributions passing all gates are accepted.
3. **Fallback hierarchy:** N≥30 with valid parametric fit → parametric; N≥10 without valid fit → empirical quantile table; N<10 → triangular(min, median, max).
4. **Failure handling:** Failed instances excluded from duration fitting. Failure probability = count(failure) / count(started) per activity.
5. **Pooling:** Activities on multiple identical resources are pooled per activity name.
