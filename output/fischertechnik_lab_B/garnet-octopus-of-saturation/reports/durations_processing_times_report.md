# Durations & Processing Times Report — Fischertechnik Lab B

## 1. Overview

This report documents the extraction of service (processing) times and failure probabilities from the cleaned event log for the Fischertechnik Lab B manufacturing simulation.

| Metric | Value |
|--------|-------|
| Total event log rows | 1,383 |
| Activity instances (start events) | 461 |
| Successful completions | 452 |
| Failed completions | 9 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Observation horizon | ~5,944 s |

## 2. Service Time Extraction

### 2.1 Methodology

- **Primary grouping**: Activity level (pooled across resources within the same resource class)
- **Secondary review**: Activity × resource splits evaluated for all multi-resource activities
- **Failure handling**: Failed instances excluded from service time estimation
- **Distribution fitting**: Parametric fits tested via moment/tail gate + bootstrap KS (B=99); fallback to empirical quantiles (n≥10) or triangular (n<10)
- **Unit**: Seconds

### 2.2 Per-Activity Service Time Statistics (Success Only)

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Median (s) | Recommended Distribution |
|----------|---|----------|---------|----|---------|---------|------------|--------------------------|
| /dm/cylindrical_drill | 4 | 30.82 | 2.65 | 0.086 | 26.91 | 32.81 | 31.77 | triang (fallback, n<10) |
| /dm/lower | 4 | 13.93 | 0.11 | 0.008 | 13.81 | 14.03 | 13.95 | triang (fallback, n<10) |
| /hbw/get_empty_bucket | 15 | 39.40 | 5.11 | 0.130 | 33.59 | 51.72 | 37.25 | empirical_quantiles |
| /hbw/store | 14 | 37.73 | 2.80 | 0.074 | 33.77 | 42.23 | 37.20 | empirical_quantiles |
| /hbw/store_empty_bucket | 35 | 36.82 | 5.95 | 0.162 | 9.30 | 44.34 | 37.34 | empirical_quantiles |
| /hbw/unload | 36 | 39.87 | 5.75 | 0.144 | 32.53 | 52.36 | 38.38 | triang (parametric) |
| /hw/human_review | 24 | 20.92 | 29.94 | 1.431 | 0.11 | 98.14 | 5.63 | empirical_quantiles |
| /mm/deburr | 25 | 14.39 | 0.67 | 0.046 | 13.84 | 16.45 | 14.22 | empirical_quantiles |
| /mm/drill | 7 | 11.13 | 5.46 | 0.491 | 5.28 | 15.66 | 15.43 | triang (fallback, n<10) |
| /mm/mill | 19 | 7.61 | 4.11 | 0.469 | 4.91 | 15.98 | 6.51 | empirical_quantiles |
| /mm/transport_from_to | 3 | 15.67 | 6.24 | 0.376 | 11.75 | 23.05 | 13.03 | triang (fallback, n<10) |
| /ov/burn | 33 | 34.15 | 33.85 | 0.960 | 9.25 | 218.69 | 29.32 | weibull_min (parametric) |
| /ov/temper | 14 | 52.69 | 1.28 | 0.024 | 50.92 | 54.36 | 52.41 | empirical_quantiles |
| /pm/punch_gill | 3 | 27.75 | 0.46 | 0.017 | 27.45 | 28.28 | 27.51 | triang (fallback, n<10) |
| /pm/punch_recesses | 5 | 23.35 | 0.18 | 0.008 | 23.16 | 23.61 | 23.38 | triang (fallback, n<10) |
| /pm/punch_ribbing | 5 | 24.75 | 3.70 | 0.150 | 22.83 | 31.36 | 23.19 | triang (fallback, n<10) |
| /sm/sort | 16 | 14.11 | 9.34 | 0.597 | 8.73 | 48.49 | 12.59 | empirical_quantiles |
| /sm/transport | 21 | 19.87 | 7.10 | 0.336 | 14.09 | 45.29 | 19.67 | empirical_quantiles |
| /vgr/pick_up_and_transport | 126 | 37.94 | 11.33 | 0.284 | 11.03 | 55.34 | 44.24 | empirical_quantiles |
| /wt/pick_up_and_transport | 37 | 27.45 | 1.78 | 0.057 | 25.92 | 35.31 | 30.12 | empirical_quantiles |

### 2.3 Distribution Fitting Summary

| Distribution Type | Activities | Notes |
|-------------------|------------|-------|
| Parametric (passed gate) | /hbw/unload (triang), /ov/burn (weibull_min) | Moments/tail/bootstrap KS passed |
| Empirical quantiles (n≥10) | 12 activities | n<30, parametric fits failed gate |
| Triangular fallback (n<10) | 6 activities | n<10, bounded by (min, median, max) |

## 3. Resource-Level Duration Analysis

### 3.1 Multi-Resource Activities Reviewed

| Activity | Resource A | n_A | Mean_A (s) | Resource B | n_B | Mean_B (s) | Ratio | Split? |
|----------|-----------|-----|------------|------------|-----|------------|-------|--------|
| /ov/burn | ov_1 | 21 | 26.79 | ov_2 | 12 | 47.03 | 1.75× | **No** — ov_2 has extreme outlier (218.7s); pooled |
| /mm/mill | mm_1 | 15 | 5.80 | mm_2 | 4 | 14.40 | 2.48× | **No** — mm_2 n=4 too small for split |
| /mm/deburr | mm_1 | 21 | 14.41 | mm_2 | 4 | 14.32 | 1.01× | No — identical means |
| /sm/sort | sm_1 | 10 | 16.92 | sm_2 | 6 | 9.43 | 1.79× | **No** — both small n, pooled |
| /sm/transport | sm_1 | 13 | 23.20 | sm_2 | 8 | 14.46 | 1.60× | **No** — both small n, pooled |
| /vgr/pick_up_and_transport | vgr_1 | 84 | 36.50 | vgr_2 | 42 | 40.83 | 1.12× | No — <20% difference |
| /wt/pick_up_and_transport | wt_1 | 23 | 26.20 | wt_2 | 14 | 29.50 | 1.13× | No — <20% difference |

**Decision**: All activities modeled at the activity level. No resource-specific splits applied. The /mm/mill ratio (2.48×) and /ov/burn ratio (1.75×) exceed the 20% threshold, but sample sizes for the minority resources (mm_2: n=4, ov_2: n=12 with outlier) are insufficient for reliable resource-specific distributions. These are noted in assumptions.

### 3.2 Low-Sample Pooling

Activities with n<5 observations were pooled within their resource class:
- /mm/transport_from_to: mm_1 (n=1) + mm_2 (n=2) → pooled n=3
- /hbw/store_empty_bucket: hbw_1 (n=1) + hbw_2 (n=34) → pooled n=35

## 4. Planned vs. Actual Durations

| Activity | Planned (s) | Actual Mean (s) | Ratio (actual/planned) | Assessment |
|----------|-------------|-----------------|----------------------|------------|
| /dm/cylindrical_drill | 47.0 | 30.82 | 0.66 | Actual shorter |
| /dm/lower | 14.0 | 13.93 | 1.00 | Matches |
| /hbw/get_empty_bucket | 46.0 | 39.40 | 0.86 | Actual shorter |
| /hbw/store | 46.0 | 37.73 | 0.82 | Actual shorter |
| /hbw/store_empty_bucket | 47.0 | 36.82 | 0.78 | Actual shorter |
| /hbw/unload | 52.0 | 39.87 | 0.77 | Actual shorter |
| /hw/human_review | 102.0 | 20.92 | 0.21 | **Much shorter** — review is quick |
| /mm/deburr | 14.2 | 14.39 | 1.01 | Matches |
| /mm/drill | 17.7 | 11.13 | 0.63 | Actual shorter |
| /mm/mill | 7.4 | 7.61 | 1.03 | Matches |
| /mm/transport_from_to | 12.0 | 15.67 | 1.31 | Actual longer |
| /ov/burn | 222.0 | 34.15 | 0.15 | **Much shorter** — planned includes idle/wait |
| /ov/temper | 56.0 | 52.69 | 0.94 | Close |
| /pm/punch_gill | 35.0 | 27.75 | 0.79 | Actual shorter |
| /pm/punch_recesses | 39.0 | 23.35 | 0.60 | Actual shorter |
| /pm/punch_ribbing | 39.0 | 24.75 | 0.63 | Actual shorter |
| /sm/sort | 11.6 | 14.11 | 1.22 | Actual longer |
| /sm/transport | 16.9 | 19.87 | 1.18 | Actual longer |
| /vgr/pick_up_and_transport | 36.5 | 37.94 | 1.04 | Matches |
| /wt/pick_up_and_transport | 23.7 | 27.45 | 1.16 | Actual longer |

**Key observations**:
- `/ov/burn` planned=222s vs actual=34.2s: Planned duration includes idle/wait time (burning cycle), not just active processing. Actual service time is much shorter.
- `/hw/human_review` planned=102s vs actual=20.9s: Human review is typically quick; planned may include setup/wait.
- PM activities (punch_gill, punch_recesses, punch_ribbing) are consistently 30-40% faster than planned.
- Transport activities (sm/transport, wt/pick_up_and_transport) are slightly longer than planned.

## 5. Failure Probabilities

### 5.1 Per-Activity Failure Rates

| Activity | Total Attempts | Failures | Failure Probability |
|----------|---------------|----------|---------------------|
| /hbw/unload | 38 | 2 | 5.26% |
| /hbw/store_empty_bucket | 37 | 2 | 5.41% |
| /vgr/pick_up_and_transport | 127 | 1 | 0.79% |
| /wt/pick_up_and_transport | 41 | 4 | 9.76% |
| All other activities | 218 | 0 | 0.00% |
| **Total** | **461** | **9** | **1.95%** |

### 5.2 Failure Behavior

- Failed cases exit immediately with no retry on the same resource
- No rework loops observed in the data
- Failures at `/hbw/unload` and `/hbw/store_empty_bucket` occur at the beginning of the process (raw material handling)
- Failures at `/wt/pick_up_and_transport` occur during transport operations
- One failure at `/vgr/pick_up_and_transport` (vgr_1)

### 5.3 Failed Instance Durations (Excluded from Service Time Estimation)

Failed instances were excluded from service time fitting because error conditions may produce atypical durations. The 9 failed instances had the following characteristics:
- 2 failures at /hbw/unload (hbw_2)
- 2 failures at /hbw/store_empty_bucket (hbw_2)
- 1 failure at /vgr/pick_up_and_transport (vgr_1)
- 4 failures at /wt/pick_up_and_transport (wt_1)

## 6. Outliers (Flagged, Not Removed)

The following activities show high variability (CV > 0.5) or extreme values that were **kept** as real process variability:

| Activity | CV | Max (s) | Notes |
|----------|----|---------|-------|
| /hw/human_review | 1.43 | 98.14 | Highly variable; most reviews <10s, some >70s |
| /ov/burn | 0.96 | 218.69 | One extreme value (218.7s) on ov_2; kept as real variability |
| /sm/sort | 0.60 | 48.49 | Right-skewed; most <15s, some >40s |
| /hbw/store_empty_bucket | 0.16 | 44.34 | One low value (9.3s) on hbw_2; kept |
| /mm/mill | 0.47 | 15.98 | Bimodal: mm_1 ~5s, mm_2 ~14s |
| /mm/drill | 0.49 | 15.66 | Low n=7, wide range |

## 7. Simulation Spec Activities Section

The `activities` section has been written to the simulation spec with:
- 20 activities, each with eligible resources, duration distribution, and failure probability
- Distributions: 2 parametric (triang, weibull_min), 12 empirical quantile tables, 6 triangular fallbacks
- Failure probabilities: 4 activities with non-zero failure rates
- All durations in seconds

## 8. Assumptions

1. Service times are modeled at the activity level, pooling across resources within the same resource class.
2. Resource-level duration differences for /mm/mill (mm_2 genuinely longer) and /ov/burn (ov_2 with outlier) are noted but not split due to insufficient samples.
3. Failed instances are excluded from service time estimation but included in failure probability extraction.
4. Actual durations are used as primary model input; planned durations serve as validation only.
5. Low-sample activities (n<10) use triangular fallbacks bounded by (min, median, max).
6. All durations are in seconds.
