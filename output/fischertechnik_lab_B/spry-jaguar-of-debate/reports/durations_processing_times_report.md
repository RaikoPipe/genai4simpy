# Durations & Processing Times Report

## 1. Overview

| Metric | Value |
|--------|-------|
| Total activity instances | 461 (across 38 cases) |
| Distinct activities | 20 |
| Failed instances | 9 (1.95% overall) |
| Cases excluded | 0 |
| Service time definition | `operation_end_time − time:timestamp` on the `start` row |
| Unit | seconds |

**Fitting policy:** Parametric distributions are only accepted when N ≥ 30 **and** the fit passes the moment/tail gate and bootstrap KS test (B=99). Otherwise empirical quantile tables are used (N ≥ 10) or triangular fallbacks (N < 10). Failed attempts are excluded from duration fitting but counted for failure probability estimation.

## 2. Per-Activity Service Time Summary

| Activity | N (success) | N (all) | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure Prob. |
|----------|-------------|---------|----------|---------|------|---------|---------|--------------------------|---------------|
| `/dm/cylindrical_drill` | 4 | 4 | 30.82 | 2.65 | 0.086 | 26.91 | 32.81 | triang (fallback, N<10) | 0.000 |
| `/dm/lower` | 4 | 4 | 13.93 | 0.11 | 0.008 | 13.81 | 14.03 | triang (fallback, N<10) | 0.000 |
| `/hbw/get_empty_bucket` | 15 | 15 | 39.40 | 5.11 | 0.130 | 33.59 | 51.72 | empirical_quantiles | 0.000 |
| `/hbw/store` | 14 | 14 | 37.73 | 2.80 | 0.074 | 33.77 | 42.23 | empirical_quantiles | 0.000 |
| `/hbw/store_empty_bucket` | 35 | 37 | 36.82 | 5.77 | 0.156 | 9.30 | 44.34 | empirical_quantiles | 0.054 |
| `/hbw/unload` | 38 | 38 | 37.78 | 10.61 | 0.281 | 0.02 | 52.36 | empirical_quantiles | 0.053 |
| `/hw/human_review` | 24 | 30 | 20.92 | 29.94 | 1.431 | 0.11 | 98.14 | empirical_quantiles | 0.000 |
| `/mm/deburr` | 25 | 25 | 14.39 | 0.61 | 0.042 | 13.84 | 16.45 | empirical_quantiles | 0.000 |
| `/mm/drill` | 7 | 7 | 11.13 | 5.46 | 0.491 | 5.28 | 15.66 | triang (fallback, N<10) | 0.000 |
| `/mm/mill` | 19 | 19 | 7.61 | 4.13 | 0.543 | 4.91 | 14.66 | empirical_quantiles | 0.000 |
| `/mm/transport_from_to` | 3 | 3 | 15.67 | 6.39 | 0.408 | 11.75 | 23.05 | triang (fallback, N<10) | 0.000 |
| `/ov/burn` | 33 | 33 | 34.15 | 33.83 | 0.991 | 9.25 | 218.69 | **weibull_min** (parametric) | 0.000 |
| `/ov/temper` | 14 | 14 | 52.69 | 1.28 | 0.024 | 50.92 | 54.36 | empirical_quantiles | 0.000 |
| `/pm/punch_gill` | 3 | 3 | 27.75 | 0.46 | 0.017 | 27.45 | 28.28 | triang (fallback, N<10) | 0.000 |
| `/pm/punch_recesses` | 5 | 5 | 23.35 | 0.18 | 0.008 | 23.16 | 23.61 | triang (fallback, N<10) | 0.000 |
| `/pm/punch_ribbing` | 5 | 5 | 24.75 | 3.70 | 0.150 | 22.83 | 31.36 | triang (fallback, N<10) | 0.000 |
| `/sm/sort` | 16 | 16 | 14.11 | 9.43 | 0.668 | 8.73 | 47.39 | empirical_quantiles | 0.000 |
| `/sm/transport` | 21 | 21 | 19.87 | 7.21 | 0.363 | 14.09 | 44.47 | empirical_quantiles | 0.000 |
| `/vgr/pick_up_and_transport` | 126 | 127 | 37.94 | 11.68 | 0.307 | 11.03 | 55.31 | empirical_quantiles | 0.008 |
| `/wt/pick_up_and_transport` | 37 | 41 | 27.45 | 1.65 | 0.060 | 25.92 | 29.85 | empirical_quantiles | 0.098 |

**N (success)** = instances used for duration fitting (failures excluded). **N (all)** = total attempts including failures.

## 3. Distribution Fitting Results

### 3.1 Parametric Fits Accepted (1 activity)

| Activity | Distribution | Parameters | KS p-value | Reason |
|----------|-------------|------------|------------|--------|
| `/ov/burn` | weibull_min | c=0.555, loc=20.78, scale=9.53 | 0.48 | Passed moment/tail gate + bootstrap KS |

### 3.2 Empirical Quantile Tables (12 activities)

Activities with 10 ≤ N < 30 or N ≥ 30 where no parametric fit passed:

- `/hbw/get_empty_bucket` (N=15)
- `/hbw/store` (N=14)
- `/hbw/store_empty_bucket` (N=35)
- `/hw/human_review` (N=24)
- `/mm/deburr` (N=25)
- `/mm/mill` (N=19)
- `/ov/temper` (N=14)
- `/sm/sort` (N=16)
- `/sm/transport` (N=21)
- `/vgr/pick_up_and_transport` (N=126)
- `/wt/pick_up_and_transport` (N=37)

Note: `/hbw/unload` (N=36) and `/hbw/store_empty_bucket` (N=35) had N ≥ 30 but no parametric distribution passed the bootstrap KS test.

### 3.3 Triangular Fallbacks (7 activities)

Activities with N < 10 use triangular(min, median, max):

| Activity | N | Min | Median | Max |
|----------|---|-----|--------|-----|
| `/dm/cylindrical_drill` | 4 | 26.91 | 31.77 | 32.81 |
| `/dm/lower` | 4 | 13.81 | 13.95 | 14.03 |
| `/mm/drill` | 7 | 5.28 | 15.43 | 15.66 |
| `/mm/transport_from_to` | 3 | 11.75 | 12.22 | 23.05 |
| `/pm/punch_gill` | 3 | 27.45 | 27.51 | 28.28 |
| `/pm/punch_recesses` | 5 | 23.16 | 23.38 | 23.61 |
| `/pm/punch_ribbing` | 5 | 22.83 | 23.19 | 31.36 |

## 4. Failure Probabilities

| Activity | Failures | Attempts | Failure Probability |
|----------|----------|----------|---------------------|
| `/wt/pick_up_and_transport` | 4 | 41 | 0.0976 |
| `/hbw/store_empty_bucket` | 2 | 37 | 0.0541 |
| `/hbw/unload` | 2 | 38 | 0.0526 |
| `/vgr/pick_up_and_transport` | 1 | 127 | 0.0079 |
| All other activities | 0 | — | 0.0000 |
| **Total** | **9** | **461** | **0.0195** |

Failures are modelled as binary outcomes with `on_failure = "retry"` for all activities.

## 5. Flagged Outliers (Retained)

The following activities exhibit high variability (high CV) due to outlier service times. These are **retained** as they represent genuine process variability:

| Activity | Outlier Value(s) | CV | Notes |
|----------|-----------------|------|-------|
| `/ov/burn` | 218.69 s (max) | 0.991 | Extreme tail; weibull_min fit captures this |
| `/hw/human_review` | 98.14 s (max), 87.84 s | 1.431 | Highly variable human task |
| `/sm/sort` | 47.39 s (max) | 0.668 | Long tail in sorting times |
| `/hbw/unload` | 0.02 s (min) | 0.281 | Very short unload (possible sensor artifact, retained) |
| `/mm/mill` | 14.66 s (max) vs median 5.28 s | 0.543 | Bimodal-like distribution |
| `/hbw/store_empty_bucket` | 9.30 s (min) | 0.156 | Short store time, retained |

No outliers were removed. All flagged values represent real process variability or are too few to justify removal without a documented data-quality defect.

## 6. Low-Sample Activities

Five activities have ≤ 5 instances and use triangular fallbacks:

| Activity | N | Mean (s) | Confidence |
|----------|---|----------|------------|
| `/mm/transport_from_to` | 3 | 15.67 | Low — only 3 observations |
| `/pm/punch_gill` | 3 | 27.75 | Low — only 3 observations |
| `/dm/cylindrical_drill` | 4 | 30.82 | Low — only 4 observations |
| `/dm/lower` | 4 | 13.93 | Low — only 4 observations |
| `/pm/punch_recesses` | 5 | 23.35 | Low — only 5 observations |

These activities appear in only 1–2 product variants each. Their triangular distributions are bounded by observed (min, median, max) and should be treated as low-confidence estimates.

## 7. Assumptions

1. **Grouping by activity name:** Service times are pooled across resources for the same activity. No resource-specific differences were detected or modelled.
2. **Failures excluded from duration fitting:** Failed attempts are excluded from service time estimation but counted for failure probability.
3. **No data-quality removals:** No outliers were removed. All durations are treated as valid observations.
4. **No censored cases:** All 38 cases are fully included. Early exits represent genuine process terminations.
5. **Triangular fallback for N < 10:** Very small samples use triangular(min, median, max) as a bounded empirical approximation.
