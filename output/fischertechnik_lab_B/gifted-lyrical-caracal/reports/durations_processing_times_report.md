# Durations & Processing Times Report — Fischertechnik Lab B

## 1. Overview

Service times were extracted from the cleaned event log (`eventlog_cleaned.parquet`) using the lifecycle layout:

- **Service time** = `operation_end_time` − `time:timestamp` (on the "start" row)
- **452 successful** activity instances included
- **9 failed** activity instances excluded (lifecycle:state = "failure")
- **20 distinct** activities extracted
- All durations in **seconds**

## 2. Service Time Summary Table

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | 30.82 | 2.65 | 0.086 | 26.91 | 32.81 | triang (fallback) | 0.000 |
| /dm/lower | 4 | 13.93 | 0.11 | 0.008 | 13.81 | 14.03 | triang (fallback) | 0.000 |
| /hbw/get_empty_bucket | 15 | 39.40 | 5.11 | 0.130 | 33.59 | 51.72 | empirical_quantiles | 0.000 |
| /hbw/store | 14 | 37.73 | 2.80 | 0.074 | 33.77 | 42.23 | empirical_quantiles | 0.000 |
| /hbw/store_empty_bucket | 35 | 36.82 | 5.86 | 0.159 | 9.30 | 44.34 | empirical_quantiles | 0.054 |
| /hbw/unload | 36 | 39.87 | 5.75 | 0.144 | 32.53 | 52.36 | triang (KS-passed) | 0.053 |
| /hw/human_review | 24 | 20.92 | 29.94 | 1.431 | 0.11 | 98.14 | empirical_quantiles | 0.000 |
| /mm/deburr | 25 | 14.39 | 0.61 | 0.042 | 13.84 | 16.45 | empirical_quantiles | 0.000 |
| /mm/drill | 7 | 11.13 | 5.46 | 0.491 | 5.28 | 15.66 | triang (fallback) | 0.000 |
| /mm/mill | 19 | 7.61 | 4.13 | 0.543 | 4.91 | 14.66 | empirical_quantiles | 0.000 |
| /mm/transport_from_to | 3 | 15.67 | 6.39 | 0.408 | 11.75 | 23.05 | triang (fallback) | 0.000 |
| /ov/burn | 33 | 34.15 | 33.83 | 0.991 | 9.25 | 218.69 | weibull_min (KS-passed) | 0.000 |
| /ov/temper | 14 | 52.69 | 1.28 | 0.024 | 50.92 | 54.36 | empirical_quantiles | 0.000 |
| /pm/punch_gill | 3 | 27.75 | 0.46 | 0.017 | 27.45 | 28.28 | triang (fallback) | 0.000 |
| /pm/punch_recesses | 5 | 23.35 | 0.18 | 0.008 | 23.16 | 23.61 | triang (fallback) | 0.000 |
| /pm/punch_ribbing | 5 | 24.75 | 3.70 | 0.150 | 22.83 | 31.36 | triang (fallback) | 0.000 |
| /sm/sort | 16 | 14.11 | 9.43 | 0.668 | 8.73 | 47.39 | empirical_quantiles | 0.000 |
| /sm/transport | 21 | 19.87 | 7.21 | 0.363 | 14.09 | 44.47 | empirical_quantiles | 0.000 |
| /vgr/pick_up_and_transport | 126 | 37.94 | 11.70 | 0.308 | 11.03 | 55.31 | empirical_quantiles | 0.008 |
| /wt/pick_up_and_transport | 37 | 27.45 | 1.69 | 0.061 | 25.92 | 29.85 | empirical_quantiles | 0.098 |

## 3. Distribution Fitting Details

### 3.1 Parametric Fits (Passed Gate)

Two activities received parametric fits that passed the moment/tail gate and bootstrap KS test:

- **/hbw/unload** (N=36): `triang(c=1e-06, loc=32.53, scale=22.09)` — effectively uniform-like. KS p-value=0.48 (B=99 bootstrap).
- **/ov/burn** (N=33): `weibull_min(c=0.55, loc=20.78, scale=9.53)` — heavy-tailed due to ov_2 outlier at 218.69s. KS p-value=0.48.

### 3.2 Empirical Quantile Tables (10 ≤ N < 30)

11 activities use empirical quantile tables (inverse-CDF sampling):

- /hbw/get_empty_bucket (N=15), /hbw/store (N=14), /hbw/store_empty_bucket (N=35)
- /hw/human_review (N=24), /mm/deburr (N=25), /mm/mill (N=19)
- /ov/temper (N=14), /sm/sort (N=16), /sm/transport (N=21)
- /vgr/pick_up_and_transport (N=126), /wt/pick_up_and_transport (N=37)

Note: /vgr/pick_up_and_transport (N=126) and /wt/pick_up_and_transport (N=37) and /hbw/store_empty_bucket (N=35) exceeded N=30 but no parametric fit passed the bootstrap KS test.

### 3.3 Triangular Fallbacks (N < 10)

7 activities use triangular(min, median, max) fallbacks due to very small samples:

| Activity | N | min | median | max |
|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | 26.91 | 31.77 | 32.81 |
| /dm/lower | 4 | 13.81 | 13.95 | 14.03 |
| /mm/drill | 7 | 5.28 | 15.43 | 15.66 |
| /mm/transport_from_to | 3 | 11.75 | 12.22 | 23.05 |
| /pm/punch_gill | 3 | 27.45 | 27.51 | 28.28 |
| /pm/punch_recesses | 5 | 23.16 | 23.38 | 23.61 |
| /pm/punch_ribbing | 5 | 22.83 | 23.19 | 31.36 |

## 4. Resource-Specific Differences

Activity × resource splits reveal notable differences for several activities. All activities are modeled with pooled distributions in the spec, but resource-specific means are documented below:

### 4.1 /ov/burn (ov_1 vs ov_2)

| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| ov_1 | 21 | 26.79 | 5.27 | 0.197 |
| ov_2 | 12 | 47.03 | 54.72 | 1.164 |

ov_2 has a much higher mean and extreme variability (max=218.69s). This drives the heavy tail in the pooled weibull_min fit.

### 4.2 /mm/mill (mm_1 vs mm_2)

| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| mm_1 | 15 | 5.80 | 2.30 | 0.396 |
| mm_2 | 4 | 14.40 | 0.21 | 0.014 |

mm_2 is ~2.5× slower than mm_1. Very low variability on mm_2 (N=4).

### 4.3 /mm/deburr (mm_1 vs mm_2)

| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| mm_1 | 21 | 14.41 | 0.67 | 0.046 |
| mm_2 | 4 | 14.32 | 0.12 | 0.009 |

Means are nearly identical; pooled distribution is appropriate.

### 4.4 /sm/sort (sm_1 vs sm_2)

| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| sm_1 | 10 | 16.92 | 11.15 | 0.659 |
| sm_2 | 6 | 9.43 | 0.78 | 0.083 |

sm_1 is ~1.8× slower with high variability (max=47.39s). sm_2 is fast and consistent.

### 4.5 /sm/transport (sm_1 vs sm_2)

| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| sm_1 | 13 | 23.20 | 7.43 | 0.320 |
| sm_2 | 8 | 14.46 | 0.25 | 0.018 |

sm_1 is ~1.6× slower with high variability. sm_2 is fast and consistent.

### 4.6 /wt/pick_up_and_transport (wt_1 vs wt_2)

| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| wt_1 | 23 | 26.20 | 0.59 | 0.023 |
| wt_2 | 14 | 29.50 | 0.13 | 0.004 |

wt_2 is ~1.1× slower. Both are very consistent (low CV).

### 4.7 /vgr/pick_up_and_transport (vgr_1 vs vgr_2)

| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| vgr_1 | 84 | 36.50 | 13.82 | 0.379 |
| vgr_2 | 42 | 40.83 | 4.23 | 0.104 |

vgr_2 is ~1.1× slower but much more consistent. vgr_1 has high variability (min=11.03s).

## 5. Failure Probabilities

Failure rates per activity (failed / total attempts):

| Activity | Failures | Total Attempts | Failure Probability |
|---|---|---|---|
| /hbw/unload | 2 | 38 | 0.0526 |
| /hbw/store_empty_bucket | 2 | 37 | 0.0541 |
| /vgr/pick_up_and_transport | 1 | 127 | 0.0079 |
| /wt/pick_up_and_transport | 4 | 41 | 0.0976 |

All other 16 activities had 0 failures.

## 6. Outliers (Flagged, Not Removed)

No outliers were removed. The following extreme values are kept as real process variability:

- **/ov/burn**: max=218.69s (ov_2, likely a long burn cycle)
- **/hw/human_review**: max=98.14s (highly variable, CV=1.43)
- **/sm/sort**: max=47.39s (sm_1, CV=0.67)
- **/sm/transport**: max=44.47s (sm_1, CV=0.36)
- **/hbw/store_empty_bucket**: min=9.30s (possible fast cycle on hbw_2)

## 7. Notes

- All 20 activities are written to the spec `activities` section with their recommended distributions, eligible resources, and failure probabilities.
- The spec uses pooled (per-activity) distributions. Resource-specific differences are documented in assumptions.
- Low-sample activities (N<10) use triangular fallbacks and should be revisited with more data.
- Service times are in **seconds** throughout.
