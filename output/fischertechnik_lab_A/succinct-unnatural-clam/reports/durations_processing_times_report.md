# Durations & Processing Times Report

## 1. Data Summary

| Item | Value |
|------|-------|
| Source | `eventlog.parquet` (576 rows, lifecycle layout) |
| Service time formula | `operation_end_time − time:timestamp` on 'start' lifecycle row |
| Total activity instances | 192 (184 success, 8 failure) |
| Censored cases excluded | WF_104_21, WF_108_18, WF_109_16 |
| Valid service time samples | **179** (success instances, excluding censored cases) |
| Failed instances excluded from durations | 8 (failure probabilities estimated separately) |
| Unit | seconds |

## 2. Failure Probabilities

| Activity | Total Attempts | Failures | Failure Rate |
|----------|---------------|----------|-------------|
| `/hbw/store_empty_bucket` | 14 | 2 | **14.3%** |
| `/vgr/pick_up_and_transport` | 54 | 5 | **9.3%** |
| All other activities | — | 0 | 0.0% |

## 3. Per-Activity Service Time Statistics

### 3.1 Single-Resource Activities (activity-level grouping)

| Activity | Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution |
|----------|----------|---|----------|---------|-----|---------|---------|-------------------------|
| `/dm/cylindrical_drill` | dm_2 | 2 | 23.99 | 2.86 | 0.12 | 21.97 | 26.02 | triang (fallback) |
| `/dm/lower` | dm_2 | 2 | 14.01 | 0.19 | 0.01 | 13.88 | 14.14 | triang (fallback) |
| `/hbw/get_empty_bucket` | hbw_1 | 11 | 37.06 | 5.04 | 0.14 | 30.80 | 48.59 | empirical_quantiles |
| `/hbw/store` | hbw_1 | 3 | 37.98 | 3.95 | 0.10 | 34.64 | 42.34 | triang (fallback) |
| `/hbw/store_empty_bucket` | hbw_2 | 12 | 39.17 | 3.90 | 0.10 | 32.64 | 44.87 | empirical_quantiles |
| `/hbw/unload` | hbw_2 | 14 | 39.35 | 6.22 | 0.16 | 32.74 | 52.25 | empirical_quantiles |
| `/hw/human_review` | hw_1 | 14 | 14.00 | 19.21 | 1.37 | 0.44 | 62.25 | empirical_quantiles |
| `/ov/temper` | ov_1 | 5 | 51.54 | 0.06 | 0.00 | 51.45 | 51.61 | triang (fallback) |
| `/pm/punch_gill` | pm_1 | 1 | 27.48 | — | — | 27.48 | 27.48 | constant |
| `/pm/punch_recesses` | pm_1 | 2 | 23.64 | 0.27 | 0.01 | 23.45 | 23.83 | triang (fallback) |
| `/pm/punch_ribbing` | pm_1 | 2 | 27.39 | 5.41 | 0.20 | 23.56 | 31.22 | triang (fallback) |
| `/mm/transport_from_to` | mm_2 | 2 | 12.87 | 0.39 | 0.03 | 12.59 | 13.14 | triang (fallback) |

### 3.2 Multi-Resource Activities (activity-level pooled, resource breakdown below)

| Activity | N (pooled) | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution |
|----------|-----------|----------|---------|-----|---------|---------|-------------------------|
| `/vgr/pick_up_and_transport` | 49 | 42.07 | 12.90 | 0.31 | 13.11 | 88.38 | empirical_quantiles |
| `/ov/burn` | 12 | 29.58 | 6.63 | 0.22 | 21.42 | 41.78 | empirical_quantiles |
| `/mm/mill` | 6 | 6.67 | 3.80 | 0.57 | 5.05 | 14.44 | triang (fallback) |
| `/mm/deburr` | 9 | 14.46 | 0.36 | 0.03 | 14.05 | 15.05 | triang (fallback) |
| `/mm/drill` | 4 | 14.44 | 6.57 | 0.45 | 5.28 | 20.91 | triang (fallback) |
| `/sm/sort` | 6 | 50.15 | 95.83 | 1.91 | 8.36 | 245.70 | triang (fallback) |
| `/sm/transport` | 9 | 17.52 | 3.01 | 0.17 | 14.39 | 21.58 | triang (fallback) |
| `/wt/pick_up_and_transport` | 14 | 27.38 | 1.55 | 0.06 | 25.91 | 29.24 | empirical_quantiles |

### 3.3 Resource-Level Breakdown (Multi-Resource Activities)

#### `/vgr/pick_up_and_transport`

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|----------|---|----------|---------|-----|---------|---------|
| vgr_1 | 32 | 42.64 | 15.81 | 0.37 | 13.11 | 88.38 |
| vgr_2 | 17 | 41.00 | 3.70 | 0.09 | 35.73 | 45.30 |

**Note:** vgr_1 has much higher variability (CV=0.37) than vgr_2 (CV=0.09). vgr_1 includes 5 failures (13.5% failure rate). Means are similar (~42s).

#### `/ov/burn`

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|----------|---|----------|---------|-----|---------|---------|
| ov_1 | 8 | 27.20 | 5.67 | 0.21 | 21.42 | 36.67 |
| ov_2 | 4 | 34.35 | 6.41 | 0.19 | 26.89 | 41.78 |

**Note:** ov_2 appears ~7s slower than ov_1, but sample sizes are small.

#### `/mm/mill`

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|----------|---|----------|---------|-----|---------|---------|
| mm_1 | 5 | 5.12 | 0.10 | 0.02 | 5.05 | 5.28 |
| mm_2 | 1 | 14.44 | — | — | 14.44 | 14.44 |

**Note:** mm_2 has only 1 sample and is ~3× slower than mm_1. Insufficient data for resource-specific model.

#### `/mm/deburr`

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|----------|---|----------|---------|-----|---------|---------|
| mm_1 | 8 | 14.49 | 0.38 | 0.03 | 14.05 | 15.05 |
| mm_2 | 1 | 14.24 | — | — | 14.24 | 14.24 |

**Note:** Similar means; mm_2 has only 1 sample.

#### `/mm/drill`

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|----------|---|----------|---------|-----|---------|---------|
| mm_1 | 1 | 20.91 | — | — | 20.91 | 20.91 |
| mm_2 | 3 | 12.29 | 6.07 | 0.49 | 5.28 | 16.06 |

**Note:** Very low sample counts for both resources.

#### `/sm/sort`

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|----------|---|----------|---------|-----|---------|---------|
| sm_1 | 4 | 11.70 | 2.28 | 0.20 | 8.58 | 13.95 |
| sm_2 | 2 | 127.03 | 167.82 | 1.32 | 8.36 | 245.70 |

**Note:** Extreme heterogeneity. sm_2 samples (8.36s, 245.70s) are highly variable. The pooled distribution is heavily influenced by the sm_2 outlier at 245.70s. This is a flagged data quality concern — the 245.70s sample may reflect atypical conditions (e.g., manual intervention, equipment issue). It is retained as observed variability.

#### `/sm/transport`

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|----------|---|----------|---------|-----|---------|---------|
| sm_1 | 5 | 19.92 | 1.41 | 0.07 | 18.25 | 21.58 |
| sm_2 | 4 | 14.53 | 0.13 | 0.01 | 14.39 | 14.66 |

**Note:** sm_1 is ~5s slower than sm_2. sm_2 has very low variability (CV=0.01).

#### `/wt/pick_up_and_transport`

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|----------|---|----------|---------|-----|---------|---------|
| wt_1 | 8 | 26.09 | 0.18 | 0.01 | 25.91 | 26.37 |
| wt_2 | 6 | 29.09 | 0.16 | 0.01 | 28.88 | 29.24 |

**Note:** wt_2 is ~3s slower than wt_1. Both have very low variability (CV < 0.01).

## 4. Flagged Outliers (Retained)

| Activity | Resource | Value (s) | Reason |
|----------|----------|-----------|--------|
| `/sm/sort` | sm_2 | 245.70 | Extreme value (sm_2 mean=127s vs sm_1 mean=11.7s). Retained as observed variability; may reflect atypical conditions. |
| `/hw/human_review` | hw_1 | 62.25 | High value in right-skewed distribution (median=3.75s). Retained as legitimate variability in human review times. |
| `/vgr/pick_up_and_transport` | vgr_1 | 88.38 | High value (mean=42.6s, std=15.8s). Retained as observed variability. |
| `/mm/drill` | mm_2 | 5.28 | Low value (mm_2 mean=12.3s). Retained as observed variability. |

## 5. Distribution Fitting Summary

| Activity | N | Best Fit | Reason |
|----------|---|----------|--------|
| `/vgr/pick_up_and_transport` (vgr_1) | 32 | **norm** (loc=42.64, scale=15.56) | Only group with N≥30 that passed bootstrap KS (p=0.17) |
| `/hbw/unload` | 14 | empirical_quantiles | N<30, no parametric fit passed KS gate |
| `/hbw/store_empty_bucket` | 12 | empirical_quantiles | N<30 |
| `/hbw/get_empty_bucket` | 11 | empirical_quantiles | N<30 |
| `/hw/human_review` | 14 | empirical_quantiles | N<30, high CV (1.37) |
| `/ov/burn` | 12 | empirical_quantiles | N<30 |
| `/wt/pick_up_and_transport` | 14 | empirical_quantiles | N<30 |
| `/vgr/pick_up_and_transport` (vgr_2) | 17 | empirical_quantiles | N<30 |
| `/mm/deburr` | 9 | triang | N<10, fallback |
| `/mm/mill` | 6 | triang | N<10, fallback |
| `/mm/drill` | 4 | triang | N<10, fallback |
| `/sm/sort` | 6 | triang | N<10, fallback |
| `/sm/transport` | 9 | triang | N<10, fallback |
| `/ov/temper` | 5 | triang | N<10, fallback |
| `/hbw/store` | 3 | triang | N<10, fallback |
| `/dm/cylindrical_drill` | 2 | triang | N<10, fallback |
| `/dm/lower` | 2 | triang | N<10, fallback |
| `/mm/transport_from_to` | 2 | triang | N<10, fallback |
| `/pm/punch_recesses` | 2 | triang | N<10, fallback |
| `/pm/punch_ribbing` | 2 | triang | N<10, fallback |
| `/pm/punch_gill` | 1 | constant | Single observation |

## 6. Methodology Notes

1. **Service time computation:** `operation_end_time − time:timestamp` on the 'start' lifecycle row (in seconds).
2. **Exclusions:** 8 failed instances excluded from duration estimation. 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) excluded entirely.
3. **Distribution fitting gate:** Parametric fits require N≥30 and must pass moment/tail checks plus bootstrap KS test (B=99). Groups below N=30 use empirical_quantiles (N≥10) or triang fallback (N<10).
4. **Failure probabilities:** Computed as failed_attempts / total_attempts (including failures), excluding censored cases.
5. **Retry instances:** Included in service time estimation (they appear as separate identifier:id entries with lifecycle:state='success').
6. **Outlier policy:** Outliers are flagged but retained unless a documented data-quality defect is identified. No outliers were removed.
