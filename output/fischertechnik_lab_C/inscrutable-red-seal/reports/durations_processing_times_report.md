# Durations & Processing Times Report

## 1. Overview

| Metric | Value |
|--------|-------|
| Total activity instances (success) | 374 |
| Failed instances excluded | 5 |
| Distinct activities | 21 |
| Resource-split groups (Group B) | 3 activities × 2 resources = 6 entries |
| Total distribution groups | 24 |
| Duration unit | seconds |
| Service time formula | `operation_end_time − time:timestamp` (on `start` row) |

## 2. Exclusion Rules Applied

| Exclusion | Count | Rationale |
|-----------|-------|-----------|
| Failed instances (`lifecycle:state = failure`) | 5 | Precondition failures (HTTP 418/401), not representative of actual processing |
| Partial instances (no `complete` event) | — | Right-censored service times excluded |
| Early-exit completed activities | **Included** | Valid observations from activities that completed before early exit |
| WF_104 completed activities | **Included** | Shared activity instances are valid despite 100% early-exit variant |

## 3. Service Time Statistics by Activity

### Group A — Per-Activity (single resource or pooled)

| Activity | Resource(s) | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Recommended Distribution | Failure p |
|----------|-------------|---|----------|---------|-----|---------|------------|---------|--------------------------|-----------|
| `/dm/cylindrical_drill` | dm_2 | 2 | 42.95 | 5.48 | 0.13 | 39.08 | 42.95 | 46.83 | triang (fallback) | 0.000 |
| `/dm/drill` | dm_2 | 4 | 27.13 | 10.93 | 0.40 | 15.81 | 25.38 | 41.95 | triang (fallback) | 0.000 |
| `/dm/lower` | dm_2 | 4 | 13.84 | 0.01 | 0.00 | 13.83 | 13.84 | 13.84 | triang (fallback) | 0.000 |
| `/hbw/get_empty_bucket` | hbw_1 | 14 | 38.38 | 4.23 | 0.11 | 32.95 | 36.73 | 48.11 | empirical_quantiles | 0.000 |
| `/hbw/store` | hbw_1 | 13 | 37.20 | 3.44 | 0.09 | 30.73 | 39.30 | 40.19 | empirical_quantiles | 0.000 |
| `/hbw/store_empty_bucket` | hbw_2 | 34 | 37.01 | 3.70 | 0.10 | 31.73 | 36.14 | 44.03 | uniform | 0.000 |
| `/hbw/unload` | hbw_2 | 35 | 38.25 | 5.22 | 0.14 | 31.59 | 36.05 | 51.20 | triang | 0.054 |
| `/hw/human_review` | hw_1 | 15 | 46.81 | 54.25 | 1.16 | 0.33 | 27.13 | 185.06 | empirical_quantiles | 0.000 |
| `/mm/deburr` | mm_1, mm_2 | 19 | 17.05 | 15.47 | 0.91 | 13.84 | 14.24 | 66.56 | empirical_quantiles | 0.000 |
| `/mm/drill` | mm_2 | 8 | 13.71 | 9.06 | 0.66 | 5.08 | 14.75 | 32.20 | triang (fallback) | 0.000 |
| `/mm/mill` | mm_1, mm_2 | 11 | 8.71 | 4.53 | 0.52 | 5.08 | 6.11 | 14.45 | empirical_quantiles | 0.000 |
| `/mm/transport_from_to` | mm_1, mm_2 | 3 | 12.35 | 0.13 | 0.01 | 12.20 | 12.35 | 12.45 | triang (fallback) | 0.000 |
| `/ov/temper` | ov_1 | 8 | 51.72 | 0.52 | 0.01 | 51.44 | 51.55 | 53.00 | triang (fallback) | 0.000 |
| `/pm/punch_gill` | pm_1 | 4 | 26.56 | 1.81 | 0.07 | 23.86 | 27.34 | 27.69 | triang (fallback) | 0.000 |
| `/pm/punch_recesses` | pm_1 | 2 | 23.75 | 0.11 | 0.00 | 23.67 | 23.75 | 23.83 | triang (fallback) | 0.000 |
| `/pm/punch_ribbing` | pm_1 | 2 | 23.57 | 0.32 | 0.01 | 23.34 | 23.57 | 23.80 | triang (fallback) | 0.000 |
| `/sm/sort` | sm_1, sm_2 | 13 | 11.78 | 3.77 | 0.32 | 8.58 | 10.78 | 21.27 | empirical_quantiles | 0.000 |
| `/sm/transport` | sm_1, sm_2 | 19 | 18.92 | 10.03 | 0.53 | 14.22 | 18.96 | 58.33 | empirical_quantiles | 0.000 |

### Group B — Per-Activity × Resource (split by resource)

#### `/vgr/pick_up_and_transport`

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|------------|---------|--------------------------|-----------|
| vgr_1 | 65 | 34.23 | 14.23 | 0.42 | 10.84 | 41.70 | 52.20 | empirical_quantiles | 0.044 |
| vgr_2 | 36 | 39.96 | 4.18 | 0.10 | 30.48 | 40.91 | 46.38 | empirical_quantiles | 0.000 |

**Note:** vgr_1 shows much higher variability (CV=0.42 vs 0.10) and a 4.4% failure rate. vgr_2 is more stable with a higher mean. The distributions are clearly different — split is justified.

#### `/ov/burn`

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|------------|---------|--------------------------|-----------|
| ov_1 | 14 | 27.29 | 5.54 | 0.20 | 21.42 | 26.60 | 36.78 | empirical_quantiles | 0.000 |
| ov_2 | 18 | 32.92 | 5.36 | 0.16 | 26.44 | 31.55 | 41.53 | empirical_quantiles | 0.000 |

**Note:** ov_2 has a ~5.6s longer mean burn time than ov_1, reflecting different oven thermal profiles. Split is justified.

#### `/wt/pick_up_and_transport`

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|------------|---------|--------------------------|-----------|
| wt_1 | 14 | 26.00 | 0.08 | 0.00 | 25.81 | 26.03 | 26.14 | empirical_quantiles | 0.000 |
| wt_2 | 15 | 29.32 | 0.13 | 0.00 | 29.09 | 29.31 | 29.53 | empirical_quantiles | 0.000 |

**Note:** Both resources show near-constant service times (CV ≈ 0). wt_2 is ~3.3s longer, reflecting different shop floor distances. Split is justified.

## 4. Flagged Outliers (Retained)

The following observations are flagged as statistical outliers but **retained** as they represent real process variability:

| Activity | Resource | Value (s) | Flag Reason |
|----------|----------|-----------|-------------|
| `/hw/human_review` | hw_1 | 185.06 | Extreme upper value (CV=1.16) |
| `/hw/human_review` | hw_1 | 0.33 | Extreme lower value |
| `/mm/deburr` | mm_1 | 66.56 | Far above median (14.16) |
| `/sm/transport` | sm_1 | 58.33 | Far above median (19.03) |
| `/mm/drill` | mm_2 | 5.08 | Far below median (14.75) |

No data-defect outlier removals were performed. All flagged values are kept as legitimate process variability.

## 5. Distribution Fitting Summary

| Category | Count | Details |
|----------|-------|---------|
| Parametric (passed gate) | 2 | `/hbw/store_empty_bucket` (uniform), `/hbw/unload` (triang) |
| Empirical quantiles (n≥10) | 10 | Activities with 10-34 observations, no parametric fit passed |
| Triangular fallback (n<10) | 12 | Activities with <10 observations |

**Fitting gate:** Parametric distributions must pass moment/tail gate AND bootstrap KS test (B=99). Most activities fell below the minimum sample size (n<30) for trusted parametric fitting.

## 6. Failure Probabilities

| Activity | Resource | Failure Rate | Total Attempts | Failures |
|----------|----------|-------------|----------------|----------|
| `/hbw/unload` | hbw_2 | 5.4% | 37 | 2 |
| `/vgr/pick_up_and_transport` | vgr_1 | 4.4% | 68 | 3 |
| `/vgr/pick_up_and_transport` | vgr_2 | 0.0% | 36 | 0 |

All other activities have 0% observed failure rate.

## 7. Small-Sample Warnings

The following activities have very few observations (n < 5) and use triangular fallback distributions:

| Activity | N | Warning |
|----------|---|---------|
| `/dm/cylindrical_drill` | 2 | Very small sample; triangular(min, median, max) |
| `/dm/drill` | 4 | Small sample; triangular fallback |
| `/dm/lower` | 4 | Small sample; near-constant (std=0.01s) |
| `/mm/transport_from_to` | 3 | Very small sample; near-constant |
| `/pm/punch_recesses` | 2 | Very small sample; near-constant |
| `/pm/punch_ribbing` | 2 | Very small sample; near-constant |
| `/pm/punch_gill` | 4 | Small sample |

## 8. Resource-Specific Notes

### Pooled Activities (not split despite multiple resources)

| Activity | Resources | Reason for pooling |
|----------|-----------|-------------------|
| `/mm/deburr` | mm_1 (n=14), mm_2 (n=5) | Small per-resource samples; mm_2 has near-constant ~14.2s, mm_1 has high variability (outlier at 66.56s) |
| `/mm/mill` | mm_1 (n=7), mm_2 (n=4) | Small per-resource samples; bimodal data (mm_1: ~5.5s, mm_2: ~14.3s) |
| `/sm/sort` | sm_1 (n=6), sm_2 (n=7) | Small per-resource samples; similar means (12.5s vs 11.1s) |
| `/sm/transport` | sm_1 (n=9), sm_2 (n=10) | Small per-resource samples; different means (23.6s vs 14.7s) but insufficient data for separate fits |
