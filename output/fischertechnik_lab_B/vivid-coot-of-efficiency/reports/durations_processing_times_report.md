# Durations & Processing Times Report — Fischertechnik Lab B

**Data source**: `eventlog_cleaned.parquet` (1,383 rows, 461 activity instances, 38 cases)
**Observation window**: 2021-06-30 15:24:34 → 17:03:18 (~99 min)
**Service time unit**: seconds

---

## 1 Methodology

### 1.1 Service Time Computation

Service time for each activity instance is computed as:

```
service_time = complete_service_time (from log column)
```

This equals `operation_end_time(complete) − time:timestamp(start)` and excludes queueing delay. Failed instances are **excluded** from duration estimation (truncated/anomalous service times) but **included** in failure probability estimation.

### 1.2 Aggregation Strategy

- **Primary level**: Activity × Resource (e.g., `/mm/mill` on `mm_1`)
- **Pooling rule**: When an activity × resource combination has fewer than 5 observations, durations are pooled across all resources in the resource class for the spec. This applies to rare variant activities.
- **Distribution fitting gate**: Parametric fits require N ≥ 30 and must pass moment/tail gate + bootstrap KS test (B=99). Otherwise, empirical quantile tables (N ≥ 10) or triangular fallbacks (N < 10) are used.

### 1.3 Cases Excluded from Duration Estimation

| Exclusion | Reason |
|---|---|
| 9 failed activity instances | Truncated/anomalous service times |
| `WF_102_16` single event | Truncation artifact |

---

## 2 Service Time Statistics per Activity × Resource

### 2.1 Full Activity × Resource Breakdown

| Activity | Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | `dm_2` | 4 | 30.82 | 2.65 | 0.086 | 26.91 | 32.81 | triang (fallback) | 0.000 |
| `/dm/lower` | `dm_2` | 4 | 13.93 | 0.11 | 0.008 | 13.81 | 14.03 | triang (fallback) | 0.000 |
| `/hbw/get_empty_bucket` | `hbw_1` | 15 | 39.40 | 5.11 | 0.130 | 33.59 | 51.72 | empirical_quantiles | 0.000 |
| `/hbw/store` | `hbw_1` | 14 | 37.73 | 2.80 | 0.074 | 33.77 | 42.23 | empirical_quantiles | 0.000 |
| `/hbw/store_empty_bucket` | `hbw_1` | 1 | 37.30 | 0.00 | — | 37.30 | 37.30 | constant (fallback) | 0.000 |
| `/hbw/store_empty_bucket` | `hbw_2` | 34 | 36.80 | 5.95 | 0.162 | 9.30 | 44.34 | empirical_quantiles | 0.056 |
| `/hbw/unload` | `hbw_2` | 36 | 39.87 | 5.75 | 0.144 | 32.53 | 52.36 | triang (parametric) | 0.053 |
| `/hw/human_review` | `hw_1` | 24 | 20.92 | 29.94 | 1.431 | 0.11 | 98.14 | empirical_quantiles | 0.000 |
| `/mm/deburr` | `mm_1` | 21 | 14.41 | 0.67 | 0.046 | 13.84 | 16.45 | empirical_quantiles | 0.000 |
| `/mm/deburr` | `mm_2` | 4 | 14.32 | 0.12 | 0.009 | 14.23 | 14.50 | triang (fallback) | 0.000 |
| `/mm/drill` | `mm_2` | 7 | 11.13 | 5.46 | 0.491 | 5.28 | 15.66 | triang (fallback) | 0.000 |
| `/mm/mill` | `mm_1` | 15 | 5.80 | 2.30 | 0.396 | 4.91 | 14.05 | empirical_quantiles | 0.000 |
| `/mm/mill` | `mm_2` | 4 | 14.40 | 0.21 | 0.014 | 14.22 | 14.66 | triang (fallback) | 0.000 |
| `/mm/transport_from_to` | `mm_1` | 1 | 23.05 | 0.00 | — | 23.05 | 23.05 | constant (fallback) | 0.000 |
| `/mm/transport_from_to` | `mm_2` | 2 | 11.98 | 0.33 | 0.028 | 11.75 | 12.22 | triang (fallback) | 0.000 |
| `/ov/burn` | `ov_1` | 21 | 26.79 | 5.27 | 0.197 | 20.78 | 37.50 | empirical_quantiles | 0.000 |
| `/ov/burn` | `ov_2` | 12 | 47.03 | 54.72 | 1.164 | 9.25 | 218.69 | empirical_quantiles | 0.000 |
| `/ov/temper` | `ov_1` | 14 | 52.69 | 1.28 | 0.024 | 50.92 | 54.36 | empirical_quantiles | 0.000 |
| `/pm/punch_gill` | `pm_1` | 3 | 27.75 | 0.46 | 0.017 | 27.45 | 28.28 | triang (fallback) | 0.000 |
| `/pm/punch_recesses` | `pm_1` | 5 | 23.35 | 0.18 | 0.008 | 23.16 | 23.61 | triang (fallback) | 0.000 |
| `/pm/punch_ribbing` | `pm_1` | 5 | 24.75 | 3.70 | 0.150 | 22.83 | 31.36 | triang (fallback) | 0.000 |
| `/sm/sort` | `sm_1` | 10 | 16.92 | 11.15 | 0.659 | 10.78 | 47.39 | empirical_quantiles | 0.000 |
| `/sm/sort` | `sm_2` | 6 | 9.43 | 0.78 | 0.083 | 8.73 | 10.38 | triang (fallback) | 0.000 |
| `/sm/transport` | `sm_1` | 13 | 23.20 | 7.43 | 0.320 | 18.08 | 44.47 | empirical_quantiles | 0.000 |
| `/sm/transport` | `sm_2` | 8 | 14.46 | 0.25 | 0.018 | 14.09 | 14.83 | triang (fallback) | 0.000 |
| `/vgr/pick_up_and_transport` | `vgr_1` | 84 | 36.50 | 13.82 | 0.379 | 11.03 | 55.31 | empirical_quantiles | 0.012 |
| `/vgr/pick_up_and_transport` | `vgr_2` | 42 | 40.83 | 4.23 | 0.104 | 31.33 | 46.19 | empirical_quantiles | 0.000 |
| `/wt/pick_up_and_transport` | `wt_1` | 23 | 26.20 | 0.59 | 0.023 | 25.92 | 28.89 | empirical_quantiles | 0.148 |
| `/wt/pick_up_and_transport` | `wt_2` | 14 | 29.50 | 0.13 | 0.004 | 29.33 | 29.85 | empirical_quantiles | 0.000 |

### 2.2 Pooled Activity-Level Statistics (as written to spec)

The spec uses pooled distributions per activity (across resources) where resource-specific splits have low samples. The following table shows the pooled spec values:

| Activity | Eligible Resources | N (pooled) | Mean (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | `dm_2` | 4 | 30.82 | triang | 0.000 |
| `/dm/lower` | `dm_2` | 4 | 13.93 | triang | 0.000 |
| `/hbw/get_empty_bucket` | `hbw_1` | 15 | 39.40 | empirical_quantiles | 0.000 |
| `/hbw/store` | `hbw_1` | 14 | 37.73 | empirical_quantiles | 0.000 |
| `/hbw/store_empty_bucket` | `hbw_1`, `hbw_2` | 35 | 36.82 | empirical_quantiles | 0.054 |
| `/hbw/unload` | `hbw_2` | 36 | 39.87 | triang | 0.053 |
| `/hw/human_review` | `hw_1` | 24 | 20.92 | empirical_quantiles | 0.000 |
| `/mm/deburr` | `mm_1`, `mm_2` | 25 | 14.39 | empirical_quantiles | 0.000 |
| `/mm/drill` | `mm_2` | 7 | 11.13 | triang | 0.000 |
| `/mm/mill` | `mm_1`, `mm_2` | 19 | 7.61 | empirical_quantiles | 0.000 |
| `/mm/transport_from_to` | `mm_1`, `mm_2` | 3 | 15.67 | triang | 0.000 |
| `/ov/burn` | `ov_1`, `ov_2` | 33 | 34.15 | weibull_min | 0.000 |
| `/ov/temper` | `ov_1` | 14 | 52.69 | empirical_quantiles | 0.000 |
| `/pm/punch_gill` | `pm_1` | 3 | 27.75 | triang | 0.000 |
| `/pm/punch_recesses` | `pm_1` | 5 | 23.35 | triang | 0.000 |
| `/pm/punch_ribbing` | `pm_1` | 5 | 24.75 | triang | 0.000 |
| `/sm/sort` | `sm_1`, `sm_2` | 16 | 14.11 | empirical_quantiles | 0.000 |
| `/sm/transport` | `sm_1`, `sm_2` | 21 | 19.87 | empirical_quantiles | 0.000 |
| `/vgr/pick_up_and_transport` | `vgr_1`, `vgr_2` | 126 | 37.94 | empirical_quantiles | 0.008 |
| `/wt/pick_up_and_transport` | `wt_1`, `wt_2` | 37 | 27.45 | empirical_quantiles | 0.098 |

---

## 3 Resource-Specific Duration Differences

Several activities show notable differences between resources within the same class:

### 3.1 `/mm/mill`: `mm_1` vs `mm_2`

| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| `mm_1` | 15 | 5.80 | 2.30 | 0.396 |
| `mm_2` | 4 | 14.40 | 0.21 | 0.014 |

**Decision**: Pooled in spec. `mm_2` has only 4 observations; the large mean difference (5.8 vs 14.4 s) may reflect different milling operations per variant rather than resource capability. The pooled distribution (mean 7.61 s, N=19) captures the combined variability.

### 3.2 `/ov/burn`: `ov_1` vs `ov_2`

| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| `ov_1` | 21 | 26.79 | 5.27 | 0.197 |
| `ov_2` | 12 | 47.03 | 54.72 | 1.164 |

**Decision**: Pooled in spec. `ov_2` has extreme variability (CV=1.16) driven by one outlier at 218.69 s. The pooled weibull_min fit (mean 34.15 s, N=33) smooths this. The outlier is retained as real variability.

### 3.3 `/sm/sort`: `sm_1` vs `sm_2`

| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| `sm_1` | 10 | 16.92 | 11.15 | 0.659 |
| `sm_2` | 6 | 9.43 | 0.78 | 0.083 |

**Decision**: Pooled in spec. `sm_1` has high variability (outlier at 47.39 s); `sm_2` is very tight. The pooled empirical quantiles (N=16) capture the full range.

### 3.4 `/sm/transport`: `sm_1` vs `sm_2`

| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| `sm_1` | 13 | 23.20 | 7.43 | 0.320 |
| `sm_2` | 8 | 14.46 | 0.25 | 0.018 |

**Decision**: Pooled in spec. `sm_1` is highly variable; `sm_2` is nearly constant. The pooled empirical quantiles (N=21) capture both regimes.

### 3.5 `/vgr/pick_up_and_transport`: `vgr_1` vs `vgr_2`

| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| `vgr_1` | 84 | 36.50 | 13.82 | 0.379 |
| `vgr_2` | 42 | 40.83 | 4.23 | 0.104 |

**Decision**: Pooled in spec. `vgr_1` handles internal transport (highly variable, includes short hops); `vgr_2` handles entry transport (consistent ~41 s). The pooled empirical quantiles (N=126) capture both roles.

### 3.6 `/wt/pick_up_and_transport`: `wt_1` vs `wt_2`

| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| `wt_1` | 23 | 26.20 | 0.59 | 0.023 |
| `wt_2` | 14 | 29.50 | 0.13 | 0.004 |

**Decision**: Pooled in spec. Both resources are very tight (CV < 0.03). `wt_1` is faster (~26 s) than `wt_2` (~29.5 s). The pooled empirical quantiles (N=37) span both.

---

## 4 Failure Probabilities

### 4.1 Per-Activity Failure Rates

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| `/hbw/unload` | 38 | 2 | 0.0526 |
| `/hbw/store_empty_bucket` | 36 | 2 | 0.0556 |
| `/vgr/pick_up_and_transport` | 127 | 1 | 0.0079 |
| `/wt/pick_up_and_transport` | 41 | 4 | 0.0976 |
| All other activities | — | 0 | 0.0000 |

**Total failures**: 9 out of 461 activity instances (1.95% overall).

### 4.2 Failure Cases

| Case | Activity | Resource | Outcome |
|---|---|---|---|
| `WF_102_15` | `/hbw/unload` | `hbw_2` | failure → retry |
| `WF_104_8` | `/hbw/unload` | `hbw_2` | failure → retry |
| `WF_104_8` | `/wt/pick_up_and_transport` | `wt_1` | failure → failure → success (2 retries) |
| `WF_104_9` | `/hbw/unload` | `hbw_2` | failure → retry |
| `WF_102_16` | `/vgr/pick_up_and_transport` | `vgr_1` | failure (truncation artifact) |
| `WF_102_17` | `/hbw/unload` | `hbw_2` | failure → retry |
| `WF_109_6` | `/wt/pick_up_and_transport` | `wt_1` | failure → success |
| `WF_1107_7` | `/wt/pick_up_and_transport` | `wt_1` | failure → success |
| `WF_104_8` | `/hbw/store_empty_bucket` | `hbw_2` | failure → retry |

All failures are modeled as **retry-on-same-resource** with delay.

---

## 5 Retry Delay Statistics

Retry delays are computed as the time between a failed attempt's completion and the subsequent retry start. Only failure→retry transitions are counted (not repeated intra-case activity instances, which are separate routing steps).

| Case | Activity | Retry Delay (s) |
|---|---|---|
| `WF_104_8` | `/wt/pick_up_and_transport` | 69.77 |
| `WF_104_8` | `/wt/pick_up_and_transport` | 101.18 |
| `WF_109_6` | `/wt/pick_up_and_transport` | 45.27 |
| `WF_1107_7` | `/wt/pick_up_and_transport` | 50.48 |

**Retry delay summary** (failure→retry only):
- **N**: 4 observations
- **Mean**: 66.68 s
- **Std**: 23.37 s
- **Range**: 45.27 – 101.18 s

With only 4 observations, retry delay is modeled as a fixed delay or small-sample distribution in the simulation. The spec uses `on_failure="retry"` with the delay implicitly captured by the resource becoming available again.

---

## 6 Planned vs Actual Duration Comparison

| Activity | N | Actual Mean (s) | Planned Mean (s) | Difference (s) | % Deviation |
|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 4 | 34.39 | 47.00 | −12.61 | −26.8% |
| `/dm/lower` | 4 | 18.27 | 14.00 | +4.27 | +30.5% |
| `/hbw/get_empty_bucket` | 15 | 46.56 | 46.00 | +0.56 | +1.2% |
| `/hbw/store` | 14 | 42.38 | 46.00 | −3.62 | −7.9% |
| `/hbw/store_empty_bucket` | 37 | 47.12 | 46.97 | +0.14 | +0.3% |
| `/hbw/unload` | 38 | 424.60 | 52.00 | +372.60 | +716.5% |
| `/hw/human_review` | 30 | 20.89 | 102.00 | −81.11 | −79.5% |
| `/mm/deburr` | 25 | 20.59 | 14.16 | +6.43 | +45.4% |
| `/mm/drill` | 7 | 16.78 | 17.71 | −0.94 | −5.3% |
| `/mm/mill` | 19 | 13.44 | 7.37 | +6.08 | +82.5% |
| `/mm/transport_from_to` | 3 | 22.75 | 12.00 | +10.75 | +89.6% |
| `/ov/burn` | 33 | 40.55 | 222.00 | −181.45 | −81.7% |
| `/ov/temper` | 14 | 58.74 | 56.00 | +2.74 | +4.9% |
| `/pm/punch_gill` | 3 | 31.24 | 35.00 | −3.76 | −10.7% |
| `/pm/punch_recesses` | 5 | 26.52 | 39.00 | −12.48 | −32.0% |
| `/pm/punch_ribbing` | 5 | 27.92 | 39.00 | −11.08 | −28.4% |
| `/sm/sort` | 16 | 17.91 | 11.62 | +6.29 | +54.1% |
| `/sm/transport` | 21 | 23.39 | 16.86 | +6.53 | +38.8% |
| `/vgr/pick_up_and_transport` | 127 | 63.79 | 36.47 | +27.32 | +74.9% |
| `/wt/pick_up_and_transport` | 41 | 38.42 | 23.71 | +14.71 | +62.1% |

### 6.1 Key Observations

1. **`/hbw/unload`**: Actual mean (424.6 s) vastly exceeds planned (52 s). This is because `complete_service_time` includes queueing/waiting time for this entry activity. The spec uses the cleaned service time (39.87 s excluding queueing) which is close to planned.

2. **`/ov/burn`**: Planned (222 s) is much longer than actual (40.55 s). The planned time likely includes a fixed oven cycle time, while actual processing varies by variant and oven.

3. **`/hw/human_review`**: Planned (102 s) is 5× actual (20.89 s). Human review is highly variable (CV=1.43) with many quick reviews.

4. **`/vgr/pick_up_and_transport`**: Actual (63.79 s) exceeds planned (36.47 s) by 75%. This includes queueing in `complete_service_time`; the spec uses cleaned service time (37.94 s).

5. **`/wt/pick_up_and_transport`**: Actual (38.42 s) exceeds planned (23.71 s) by 62%. Again, `complete_service_time` includes queueing; spec uses cleaned service time (27.45 s).

**Note**: The `complete_service_time` column includes queueing delay for some activities. The spec uses cleaned service times (start-to-complete, excluding queueing) from `fit_activity_durations`.

---

## 7 Pooling Decisions for Low-Sample Combos

| Activity | Resource | N | Action | Rationale |
|---|---|---|---|---|
| `/hbw/store_empty_bucket` | `hbw_1` | 1 | Pooled with `hbw_2` | Single observation; pooled to N=35 |
| `/mm/deburr` | `mm_2` | 4 | Pooled with `mm_1` | Low N; means nearly identical (14.32 vs 14.41) |
| `/mm/mill` | `mm_2` | 4 | Pooled with `mm_1` | Low N; means differ (14.40 vs 5.80) but may reflect variant differences |
| `/mm/transport_from_to` | `mm_1` | 1 | Pooled with `mm_2` | Single observation; pooled to N=3 |
| `/mm/transport_from_to` | `mm_2` | 2 | Pooled with `mm_1` | Very low N; pooled to N=3 |
| `/ov/burn` | `ov_2` | 12 | Pooled with `ov_1` | Moderate N but extreme outlier; pooled weibull_min (N=33) more robust |
| `/sm/sort` | `sm_2` | 6 | Pooled with `sm_1` | Low N; pooled to N=16 |
| `/sm/transport` | `sm_2` | 8 | Pooled with `sm_1` | Low N; pooled to N=21 |

---

## 8 Flagged Outliers (Retained)

The following outliers were detected (Tukey far fences, k=3) but **retained** as real process variability:

| Activity | Resource | Outlier Value (s) | N | Notes |
|---|---|---|---|---|
| `/ov/burn` | `ov_2` | 218.69 | 12 | Extreme value; CV=1.16. Retained as real variability. |
| `/hw/human_review` | `hw_1` | 98.14 | 24 | High end of wide range (0.11–98.14). Retained. |
| `/sm/sort` | `sm_1` | 47.39 | 10 | High end of range (10.78–47.39). Retained. |
| `/sm/transport` | `sm_1` | 44.47 | 13 | High end of range (18.08–44.47). Retained. |
| `/hbw/store_empty_bucket` | `hbw_2` | 9.30 | 34 | Low end outlier; retained as real variability. |

No data-defect removals were applied. All flagged values represent genuine process variability.

---

## 9 Assumptions

1. **Service times are independent of variant**: Within the same activity, service times do not vary systematically by product variant. Resource-specific differences (e.g., `mm_1` vs `mm_2` for `/mm/mill`) may reflect variant-dependent routing rather than resource capability.

2. **Stationarity**: Processing times are stationary within the ~99-minute observation window.

3. **Failed instances excluded from durations**: Failed activity instances have truncated or anomalous service times and are excluded from duration estimation but included in failure probability estimation.

4. **Retry behavior**: Failures result in retry on the same resource after a short delay. With only 4 retry-delay observations (mean 66.7 s), the delay is modeled implicitly through resource availability.

5. **Pooling for low-sample combos**: Activity × resource combinations with N < 5 are pooled across resources within the same class. This trades resource-specific precision for statistical reliability.

6. **Distribution fitting gate**: Parametric distributions are only used when N ≥ 30 and the fit passes moment/tail gate + bootstrap KS test. Otherwise, empirical quantile tables (N ≥ 10) or triangular fallbacks (N < 10) are used.

7. **No right/left censoring**: All cases start and end within the observation window (or exit early by design). No censoring adjustments are needed.

8. **`complete_service_time` vs cleaned service times**: The `complete_service_time` log column includes queueing delay for some activities. The spec uses cleaned service times computed as `operation_end_time − time:timestamp(start)` which exclude queueing.

---

## 10 Summary

- **20 distinct activities** modeled with service time distributions
- **15 resources** (all single-server, capacity=1)
- **9 failures** observed across 4 activities (overall failure rate: 1.95%)
- **4 activities** with non-zero failure probability: `/hbw/unload` (5.3%), `/hbw/store_empty_bucket` (5.4%), `/vgr/pick_up_and_transport` (0.8%), `/wt/pick_up_and_transport` (9.8%)
- **1 parametric fit** passed the full gate (`/hbw/unload`: triang), **1 pooled parametric** (`/ov/burn`: weibull_min)
- **Most activities** use empirical quantile tables due to N < 30 threshold
- **6 low-sample combos** pooled within resource classes
- **All outliers retained** as real process variability
