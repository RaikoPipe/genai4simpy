# Durations & Processing Times Report

## Overview

| Metric | Value |
|---|---|
| Total activity instances | 461 |
| Successful instances (used for fitting) | 452 |
| Failed instances (excluded) | 9 |
| Distinct activities | 20 |
| Duration unit | **seconds** |
| Service time formula | `operation_end_time` − `time:timestamp` (on `start` row) |

## Per-Activity Statistics

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | 30.82 | 2.65 | 0.086 | 26.91 | 31.77 | 32.81 | triang (fallback, N<10) | 0.000 |
| /dm/lower | 4 | 13.93 | 0.11 | 0.008 | 13.81 | 13.95 | 14.03 | triang (fallback, N<10) | 0.000 |
| /hbw/get_empty_bucket | 15 | 39.40 | 5.11 | 0.130 | 33.59 | 37.25 | 51.72 | empirical_quantiles | 0.000 |
| /hbw/store | 14 | 37.73 | 2.80 | 0.074 | 33.77 | 37.20 | 42.23 | empirical_quantiles | 0.000 |
| /hbw/store_empty_bucket | 35 | 36.82 | 5.86 | 0.159 | 9.30 | 37.30 | 44.34 | empirical_quantiles | 0.054 |
| /hbw/unload | 36 | 39.87 | 5.75 | 0.144 | 32.53 | 38.38 | 52.36 | **triang** (parametric) | 0.053 |
| /hw/human_review | 24 | 20.92 | 29.94 | 1.431 | 0.11 | 5.63 | 98.14 | empirical_quantiles | 0.000 |
| /mm/deburr | 25 | 14.39 | 0.61 | 0.042 | 13.84 | 14.23 | 16.45 | empirical_quantiles | 0.000 |
| /mm/drill | 7 | 11.13 | 5.46 | 0.491 | 5.28 | 15.43 | 15.66 | triang (fallback, N<10) | 0.000 |
| /mm/mill | 19 | 7.61 | 4.13 | 0.543 | 4.91 | 5.28 | 14.66 | empirical_quantiles | 0.000 |
| /mm/transport_from_to | 3 | 15.67 | 6.39 | 0.408 | 11.75 | 12.22 | 23.05 | triang (fallback, N<10) | 0.000 |
| /ov/burn | 33 | 34.15 | 33.83 | 0.991 | 9.25 | 28.38 | 218.69 | **weibull_min** (parametric) | 0.000 |
| /ov/temper | 14 | 52.69 | 1.28 | 0.024 | 50.92 | 52.41 | 54.36 | empirical_quantiles | 0.000 |
| /pm/punch_gill | 3 | 27.75 | 0.46 | 0.017 | 27.45 | 27.51 | 28.28 | triang (fallback, N<10) | 0.000 |
| /pm/punch_recesses | 5 | 23.35 | 0.18 | 0.008 | 23.16 | 23.38 | 23.61 | triang (fallback, N<10) | 0.000 |
| /pm/punch_ribbing | 5 | 24.75 | 3.70 | 0.150 | 22.83 | 23.19 | 31.36 | triang (fallback, N<10) | 0.000 |
| /sm/sort | 16 | 14.11 | 9.43 | 0.668 | 8.73 | 10.80 | 47.39 | empirical_quantiles | 0.000 |
| /sm/transport | 21 | 19.87 | 7.21 | 0.363 | 14.09 | 18.91 | 44.47 | empirical_quantiles | 0.000 |
| /vgr/pick_up_and_transport | 126 | 37.94 | 11.70 | 0.308 | 11.03 | 42.98 | 55.31 | empirical_quantiles | 0.008 |
| /wt/pick_up_and_transport | 37 | 27.45 | 1.69 | 0.061 | 25.92 | 26.14 | 29.85 | empirical_quantiles | 0.098 |

## Distribution Fitting Summary

### Parametric Fits (passed moment/tail gate + bootstrap KS)

| Activity | Distribution | Parameters | KS p-value |
|---|---|---|---|
| /hbw/unload | triang | c=1e-06, loc=32.53, scale=22.09 | 0.48 |
| /ov/burn | weibull_min | c=0.555, loc=20.78, scale=9.53 | 0.48 |

### Empirical Quantile Fallbacks (N ≥ 10, no parametric fit passed)

14 activities used empirical quantile tables because no parametric distribution simultaneously passed the moment/tail gate and the bootstrap KS test (B=99). These include the largest sample: `/vgr/pick_up_and_transport` (N=126).

### Triangular Fallbacks (N < 10)

6 activities with very few observations (N ≤ 7) received triangular distributions bounded by (min, median, max):

| Activity | N | Min | Median | Max |
|---|---|---|---|---|
| /mm/transport_from_to | 3 | 11.75 | 12.22 | 23.05 |
| /pm/punch_gill | 3 | 27.45 | 27.51 | 28.28 |
| /dm/cylindrical_drill | 4 | 26.91 | 31.77 | 32.81 |
| /dm/lower | 4 | 13.81 | 13.95 | 14.03 |
| /pm/punch_recesses | 5 | 23.16 | 23.38 | 23.61 |
| /pm/punch_ribbing | 5 | 22.83 | 23.19 | 31.36 |
| /mm/drill | 7 | 5.28 | 15.43 | 15.66 |

## Failure Instances

9 failed activity instances were excluded from duration estimation. Failures are modelled as early exits in the process topology.

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| /hbw/store_empty_bucket | 37 | 2 | 5.41% |
| /hbw/unload | 38 | 2 | 5.26% |
| /vgr/pick_up_and_transport | 127 | 1 | 0.79% |
| /wt/pick_up_and_transport | 41 | 4 | 9.76% |
| **Total** | **243** | **9** | **3.70%** |

## Notable Observations

### High Variability Activities
- **/hw/human_review** (CV=1.43): Extremely high variability — median 5.6s but max 98.1s. Likely reflects variable human attention/availability.
- **/ov/burn** (CV=0.99): High variability with a long tail (max 218.7s vs mean 34.2s). Fitted with weibull_min.
- **/sm/sort** (CV=0.67): Right-skewed with a long tail (max 47.4s vs median 10.8s).

### Low Variability Activities (near-deterministic)
- **/dm/lower** (CV=0.008): Nearly constant at ~13.9s.
- **/pm/punch_recesses** (CV=0.008): Nearly constant at ~23.3s.
- **/ov/temper** (CV=0.024): Very tight range 50.9–54.4s.
- **/mm/deburr** (CV=0.042): Tight range 13.8–16.5s.

### Small Sample Warnings
Activities with N ≤ 5 have unreliable distribution estimates. The triangular fallbacks for these activities are conservative bounds based on observed (min, median, max). Additional data collection would improve these estimates significantly.

### Outliers (Retained)
No outliers were removed. Long service times (e.g., /ov/burn max=218.7s, /hw/human_review max=98.1s) represent real process variability and are retained in the empirical distributions.

## Data Quality Notes

- **Service time computation**: `operation_end_time` − `time:timestamp` on the `start` lifecycle row.
- **Failed instances excluded**: 9 instances with `lifecycle:state = 'failure'` were excluded from duration fitting but counted in failure probability estimates.
- **Early-exit cases included**: All completed activity instances from early-exit cases (24 cases) were included in duration estimation.
- **No censored cases**: All cases have complete lifecycle data for their executed steps.
- **Resource grouping**: Service times are grouped by activity name only (not activity × resource), as resource assignment is deterministic per variant step with no evidence of resource-specific performance differences.
