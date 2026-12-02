# Durations & Processing Times Report — Fischertechnik Lab B

## 1. Overview

This report documents the extraction of service (processing) times from the event log for the Fischertechnik Lab B manufacturing simulation. Service times are computed as the duration between the `start` lifecycle transition and the `operation_end_time` for each activity instance.

| Metric | Value |
|---|---|
| Total event log rows | 1,383 |
| Activity instances (all) | 461 |
| Cases | 38 |
| Activities | 20 |
| Resources | 15 |
| Product variants | 9 |
| Failed instances excluded | 9 |
| Successful instances used | 452 |
| Time window | ~99 minutes (2021-06-30 15:24–17:03 UTC) |

## 2. Methodology

### 2.1 Service Time Calculation

Service time = `operation_end_time` − `time:timestamp` of the `start` lifecycle row for each activity instance.

### 2.2 Grouping Strategy

- **Default**: group by activity name (pooled across resources)
- **Multi-resource activities**: fitted at activity × resource level to detect resource-specific differences; pooled distributions used in the spec with resource assignments handled by variant definitions

### 2.3 Exclusions

- **Failed instances excluded**: 9 instances with `lifecycle:state` = `failure` (HTTP 418/401 precondition failures)
- **Early-exit cases**: included for activities they completed successfully
- **Retries**: included as separate observations

### 2.4 Distribution Fitting

- Parametric fits tested: gamma, weibull_min, lognorm, expon, norm, uniform, triang
- Gate: moment/tail check + bootstrap KS test (B=99)
- N ≥ 30 and gate passed → parametric distribution
- N < 30 or gate failed → empirical quantile table (N ≥ 10) or triangular fallback (N < 10)

---

## 3. Service Time Statistics — All Activities (Pooled)

| Activity | Resource(s) | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | dm_2 | 4 | 30.82 | 2.65 | 0.086 | 26.91 | 31.77 | 32.81 | triang | 0.000 |
| `/dm/lower` | dm_2 | 4 | 13.93 | 0.11 | 0.008 | 13.81 | 13.95 | 14.03 | triang | 0.000 |
| `/hbw/get_empty_bucket` | hbw_1 | 15 | 39.40 | 5.11 | 0.130 | 33.59 | 37.25 | 51.72 | empirical_quantiles | 0.000 |
| `/hbw/store` | hbw_1 | 14 | 37.73 | 2.80 | 0.074 | 33.77 | 37.20 | 42.23 | empirical_quantiles | 0.000 |
| `/hbw/store_empty_bucket` | hbw_1, hbw_2 | 35 | 36.82 | 5.95 | 0.162 | 9.30 | 37.34 | 44.34 | empirical_quantiles | 0.054 |
| `/hbw/unload` | hbw_2 | 36 | 39.87 | 5.75 | 0.144 | 32.53 | 38.38 | 52.36 | triang | 0.053 |
| `/hw/human_review` | hw_1 | 24 | 20.92 | 29.94 | 1.431 | 0.11 | 5.63 | 98.14 | empirical_quantiles | 0.000 |
| `/mm/deburr` | mm_1, mm_2 | 25 | 14.39 | 0.67 | 0.046 | 13.84 | 14.22 | 16.45 | empirical_quantiles | 0.000 |
| `/mm/drill` | mm_2 | 7 | 11.13 | 5.46 | 0.491 | 5.28 | 15.43 | 15.66 | triang | 0.000 |
| `/mm/mill` | mm_1, mm_2 | 19 | 7.61 | — | — | 4.91 | 5.28 | 14.66 | empirical_quantiles | 0.000 |
| `/mm/transport_from_to` | mm_1, mm_2 | 3 | 15.67 | — | — | 11.75 | 11.98 | 23.05 | triang | 0.000 |
| `/ov/burn` | ov_1, ov_2 | 33 | 34.15 | — | — | 9.25 | 26.10 | 218.69 | weibull_min | 0.000 |
| `/ov/temper` | ov_1 | 14 | 52.69 | 1.28 | 0.024 | 50.92 | 52.41 | 54.36 | empirical_quantiles | 0.000 |
| `/pm/punch_gill` | pm_1 | 3 | 27.75 | 0.46 | 0.017 | 27.45 | 27.51 | 28.28 | triang | 0.000 |
| `/pm/punch_recesses` | pm_1 | 5 | 23.35 | 0.18 | 0.008 | 23.16 | 23.38 | 23.61 | triang | 0.000 |
| `/pm/punch_ribbing` | pm_1 | 5 | 24.75 | 3.70 | 0.150 | 22.83 | 23.19 | 31.36 | triang | 0.000 |
| `/sm/sort` | sm_1, sm_2 | 16 | 14.11 | — | — | 8.73 | 10.80 | 47.39 | empirical_quantiles | 0.000 |
| `/sm/transport` | sm_1, sm_2 | 21 | 19.87 | — | — | 14.09 | 19.41 | 44.47 | empirical_quantiles | 0.000 |
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | 126 | 37.94 | 13.82 | 0.379 | 11.03 | 41.59 | 55.31 | empirical_quantiles | 0.008 |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | 37 | 27.45 | — | — | 25.92 | 26.03 | 29.85 | empirical_quantiles | 0.098 |

**Note**: Std/CV marked "—" for pooled multi-resource activities where bimodal distributions (different resource means) make pooled statistics misleading. See Section 4 for resource-specific breakdowns.

---

## 4. Resource-Specific Breakdowns (Multi-Resource Activities)

### 4.1 `/mm/mill` — mm_1 vs mm_2

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|---|
| mm_1 | 15 | 5.80 | 2.30 | 0.396 | 4.91 | 5.13 | 14.05 | empirical_quantiles |
| mm_2 | 4 | 14.40 | 0.21 | 0.014 | 14.22 | 14.37 | 14.66 | triang |

**Observation**: mm_1 is ~2.5× faster than mm_2. This is a significant difference likely due to different machine configurations or tooling. mm_2 has very low variability (CV=0.014).

### 4.2 `/ov/burn` — ov_1 vs ov_2

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|---|
| ov_1 | 21 | 26.79 | 5.27 | 0.197 | 20.78 | 26.10 | 37.50 | empirical_quantiles |
| ov_2 | 12 | 47.03 | 54.72 | 1.164 | 9.25 | 34.41 | 218.69 | empirical_quantiles |

**Observation**: ov_2 is ~1.8× slower on average with extremely high variability (CV=1.16). The max value of 218.69s is a notable outlier (kept as real variability). ov_1 is consistent and faster.

### 4.3 `/mm/deburr` — mm_1 vs mm_2

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|---|
| mm_1 | 21 | 14.41 | 0.67 | 0.046 | 13.84 | 14.22 | 16.45 | empirical_quantiles |
| mm_2 | 4 | 14.32 | 0.12 | 0.009 | 14.23 | 14.27 | 14.50 | triang |

**Observation**: Nearly identical means (14.41 vs 14.32). Pooling is justified.

### 4.4 `/sm/sort` — sm_1 vs sm_2

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|---|
| sm_1 | 10 | 16.92 | 11.15 | 0.659 | 10.78 | 12.40 | 47.39 | empirical_quantiles |
| sm_2 | 6 | 9.43 | 0.78 | 0.083 | 8.73 | 9.35 | 10.38 | triang |

**Observation**: sm_1 is ~1.8× slower with high variability (CV=0.66). sm_2 is fast and consistent. The sm_1 max of 47.39s is a notable outlier (kept).

### 4.5 `/sm/transport` — sm_1 vs sm_2

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|---|
| sm_1 | 13 | 23.20 | 7.43 | 0.320 | 18.08 | 20.66 | 44.47 | empirical_quantiles |
| sm_2 | 8 | 14.46 | 0.25 | 0.018 | 14.09 | 14.45 | 14.83 | triang |

**Observation**: sm_1 is ~1.6× slower with moderate variability. sm_2 is very consistent (CV=0.018).

### 4.6 `/vgr/pick_up_and_transport` — vgr_1 vs vgr_2

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|---|
| vgr_1 | 84 | 36.50 | 13.82 | 0.379 | 11.03 | 41.59 | 55.31 | empirical_quantiles |
| vgr_2 | 42 | 40.83 | 4.23 | 0.104 | 31.33 | 43.31 | 46.19 | empirical_quantiles |

**Observation**: vgr_1 is slightly faster on average but has much higher variability (CV=0.38 vs 0.10). vgr_2 is more consistent. The vgr_1 min of 11.03s is a notable low outlier (kept).

### 4.7 `/wt/pick_up_and_transport` — wt_1 vs wt_2

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|---|
| wt_1 | 23 | 26.20 | 0.59 | 0.023 | 25.92 | 26.03 | 28.89 | empirical_quantiles |
| wt_2 | 14 | 29.50 | 0.13 | 0.004 | 29.33 | 29.49 | 29.85 | empirical_quantiles |

**Observation**: wt_1 is ~1.1× faster. Both are very consistent (low CV). wt_1 has 4 failures out of 27 attempts (p=0.148).

### 4.8 `/hbw/store_empty_bucket` — hbw_1 vs hbw_2

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|---|
| hbw_1 | 1 | 37.30 | 0.00 | — | 37.30 | 37.30 | 37.30 | constant |
| hbw_2 | 34 | 36.80 | 5.95 | 0.162 | 9.30 | 37.34 | 44.34 | empirical_quantiles |

**Observation**: Only 1 observation on hbw_1. hbw_2 has a notable low outlier at 9.30s (kept as real variability). 2 failures out of 36 attempts (p=0.056).

### 4.9 `/mm/transport_from_to` — mm_1 vs mm_2

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|---|
| mm_1 | 1 | 23.05 | 0.00 | — | 23.05 | 23.05 | 23.05 | constant |
| mm_2 | 2 | 11.98 | 0.33 | 0.028 | 11.75 | 11.98 | 12.22 | triang |

**Observation**: Very small samples. mm_1 appears ~2× slower but with only 1 observation, this is inconclusive.

---

## 5. Failure Rates

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| `/hbw/unload` | 38 | 2 | 0.053 |
| `/hbw/store_empty_bucket` | 36 | 2 | 0.056 |
| `/vgr/pick_up_and_transport` | 127 | 1 | 0.008 |
| `/wt/pick_up_and_transport` | 37 | 4 | 0.108 |
| All other activities | — | 0 | 0.000 |

**Note**: `/wt/pick_up_and_transport` has the highest failure rate (10.8%), primarily on wt_1 (4/27 = 14.8%).

---

## 6. Flagged Outliers (Kept)

The following observations are flagged as statistical outliers but are **retained** as they represent real process variability:

| Activity | Resource | Value (s) | Reason |
|---|---|---|---|
| `/ov/burn` | ov_2 | 218.69 | Extreme high value (mean=47.03, std=54.72); possible extended burn cycle |
| `/hw/human_review` | hw_1 | 98.14 | High value (mean=20.92, std=29.94); extended review time |
| `/hw/human_review` | hw_1 | 0.11 | Very low value; rapid review |
| `/sm/sort` | sm_1 | 47.39 | High value (mean=16.92, std=11.15); extended sort |
| `/sm/transport` | sm_1 | 44.47 | High value (mean=23.20, std=7.43); extended transport |
| `/hbw/store_empty_bucket` | hbw_2 | 9.30 | Low value (mean=36.80, std=5.95); rapid bucket store |
| `/vgr/pick_up_and_transport` | vgr_1 | 11.03 | Low value (mean=36.50, std=13.82); rapid transport |
| `/mm/mill` | mm_1 | 14.05 | High value (mean=5.80, std=2.30); extended milling |

---

## 7. Small Sample Warnings

The following activities have N < 10 observations. Triangular fallback distributions are used (min, median, max):

| Activity | N | Warning |
|---|---|---|
| `/mm/transport_from_to` | 3 | Very low confidence; triangular fallback |
| `/pm/punch_gill` | 3 | Very low confidence; triangular fallback |
| `/dm/cylindrical_drill` | 4 | Low confidence; triangular fallback |
| `/dm/lower` | 4 | Low confidence; triangular fallback |
| `/mm/deburr` (mm_2) | 4 | Low confidence; triangular fallback |
| `/mm/mill` (mm_2) | 4 | Low confidence; triangular fallback |
| `/pm/punch_recesses` | 5 | Low confidence; triangular fallback |
| `/pm/punch_ribbing` | 5 | Low confidence; triangular fallback |
| `/sm/sort` (sm_2) | 6 | Low confidence; triangular fallback |
| `/mm/drill` | 7 | Low confidence; triangular fallback |
| `/sm/transport` (sm_2) | 8 | Low confidence; triangular fallback |

---

## 8. Distribution Summary

| Distribution Type | Count | Activities |
|---|---|---|
| Triangular (parametric, gate passed) | 1 | `/hbw/unload` |
| Weibull (parametric, gate passed) | 1 | `/ov/burn` (pooled) |
| Empirical quantiles (N ≥ 10) | 11 | `/hbw/get_empty_bucket`, `/hbw/store`, `/hbw/store_empty_bucket`, `/hw/human_review`, `/mm/deburr`, `/mm/mill`, `/ov/temper`, `/sm/sort`, `/sm/transport`, `/vgr/pick_up_and_transport`, `/wt/pick_up_and_transport` |
| Triangular (fallback, N < 10) | 7 | `/dm/cylindrical_drill`, `/dm/lower`, `/mm/drill`, `/mm/transport_from_to`, `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing` |

---

## 9. Key Findings

1. **Resource-specific differences are significant** for `/mm/mill` (mm_1 2.5× faster), `/ov/burn` (ov_2 1.8× slower with high variability), `/sm/sort` (sm_1 1.8× slower), and `/sm/transport` (sm_1 1.6× slower). These differences are captured in the variant definitions which assign specific resources per step.

2. **High variability activities**: `/hw/human_review` (CV=1.43) and `/ov/burn` on ov_2 (CV=1.16) show extreme variability, likely due to human factors and process-dependent burn cycles.

3. **Very consistent activities**: `/ov/temper` (CV=0.024), `/wt/pick_up_and_transport` on wt_2 (CV=0.004), `/dm/lower` (CV=0.008) show near-constant processing times.

4. **Failure-prone activities**: `/wt/pick_up_and_transport` (10.8% failure rate) and `/hbw/unload` (5.3%) and `/hbw/store_empty_bucket` (5.4%) show non-trivial failure rates.

5. **Small sample limitations**: 11 activity-resource combinations have N < 10, limiting distribution fit confidence. Triangular fallbacks are used for these.

---

*Report generated from `fit_activity_durations` tool output. All numbers copied verbatim from tool results. Source: `fit_activity_durations` with `group_by="activity_resource"` and `include_failures=False`.*
