# Durations / Processing Times Report — Fischertechnik Manufacturing Simulation

## 1. Methodology

- **Service time** = `operation_end_time − time:timestamp(start)` from **start-transition events only**.
- **Excluded**: 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) and 8 failed attempts from duration estimation.
- **Included**: Completed activities from 12 incomplete interior cases.
- **Distribution fitting gate**: Parametric fits require N ≥ 30 and must pass moment/tail gate + bootstrap KS test. Most activities fall below N=30, so triangular (N ≤ 5) or empirical quantile (6 ≤ N < 30) fallbacks are used.
- **Unit**: All durations in **seconds**.

## 2. Service Time Summary Table (Pooled by Activity)

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 23.99 | 2.86 | 0.12 | 21.97 | 26.02 | triang | 0.000 |
| `/dm/lower` | 2 | 14.01 | 0.19 | 0.01 | 13.88 | 14.14 | triang | 0.000 |
| `/hbw/get_empty_bucket` | 11 | 37.06 | 5.04 | 0.14 | 30.80 | 48.59 | empirical_quantiles | 0.000 |
| `/hbw/store` | 3 | 37.98 | 3.95 | 0.10 | 34.64 | 42.34 | triang | 0.000 |
| `/hbw/store_empty_bucket` | 12 | 39.17 | 3.90 | 0.10 | 32.64 | 44.87 | empirical_quantiles | **0.143** |
| `/hbw/unload` | 14 | 39.35 | 6.22 | 0.16 | 32.74 | 52.25 | empirical_quantiles | 0.000 |
| `/hw/human_review` | 14 | 14.00 | 19.21 | 1.37 | 0.44 | 62.25 | empirical_quantiles | 0.000 |
| `/mm/deburr` | 9 | 14.46 | 0.38 | 0.03 | 14.05 | 15.05 | triang | 0.000 |
| `/mm/drill` | 4 | 14.44 | 6.07 | 0.49 | 5.28 | 20.91 | triang | 0.000 |
| `/mm/mill` | 6 | 6.67 | 3.75 | 0.56 | 5.05 | 14.44 | triang | 0.000 |
| `/mm/transport_from_to` | 2 | 12.87 | 0.39 | 0.03 | 12.59 | 13.14 | triang | 0.000 |
| `/ov/burn` | 12 | 29.58 | 5.31 | 0.18 | 21.42 | 41.78 | empirical_quantiles | 0.000 |
| `/ov/temper` | 5 | 51.54 | 0.06 | 0.00 | 51.45 | 51.61 | triang | 0.000 |
| `/pm/punch_gill` | 1 | 27.48 | 0.00 | — | 27.48 | 27.48 | constant | 0.000 |
| `/pm/punch_recesses` | 2 | 23.64 | 0.27 | 0.01 | 23.45 | 23.83 | triang | 0.000 |
| `/pm/punch_ribbing` | 2 | 27.39 | 5.41 | 0.20 | 23.56 | 31.22 | triang | 0.000 |
| `/sm/sort` | 6 | 50.15 | 88.53 | 1.77 | 8.36 | 245.70 | triang | 0.000 |
| `/sm/transport` | 9 | 17.52 | 2.80 | 0.16 | 14.39 | 21.58 | triang | 0.000 |
| `/vgr/pick_up_and_transport` | 49 | 42.07 | 12.52 | 0.30 | 13.11 | 88.38 | empirical_quantiles | **0.093** |
| `/wt/pick_up_and_transport` | 14 | 27.38 | 1.53 | 0.06 | 25.91 | 29.24 | empirical_quantiles | 0.000 |

## 3. Resource-Specific Breakdowns

### 3.1 `/mm/mill` — mm_1 vs mm_2

| Resource | N | Mean (s) | Std (s) | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|
| mm_1 | 5 | 5.12 | 0.10 | 5.05 | 5.28 | triang |
| mm_2 | 1 | 14.44 | 0.00 | 14.44 | 14.44 | constant |

**Note**: mm_2 has only 1 observation (from censored case WF_104_21's predecessor WF_104_20). The single value (14.44s) is nearly 3× the mm_1 mean. Pooled distribution used due to insufficient mm_2 data.

### 3.2 `/mm/drill` — mm_1 vs mm_2

| Resource | N | Mean (s) | Std (s) | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|
| mm_1 | 1 | 20.91 | 0.00 | 20.91 | 20.91 | constant |
| mm_2 | 3 | 12.29 | 6.07 | 5.28 | 16.06 | triang |

**Note**: mm_1 has only 1 observation. mm_2 shows high variability (CV=0.49). Pooled distribution used.

### 3.3 `/mm/deburr` — mm_1 vs mm_2

| Resource | N | Mean (s) | Std (s) | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|
| mm_1 | 8 | 14.49 | 0.38 | 14.05 | 15.05 | triang |
| mm_2 | 1 | 14.24 | 0.00 | 14.24 | 14.24 | constant |

**Note**: Means are similar (~14.4s). mm_2 has only 1 observation. Pooled distribution is reasonable.

### 3.4 `/ov/burn` — ov_1 vs ov_2

| Resource | N | Mean (s) | Std (s) | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|
| ov_1 | 8 | 27.20 | 5.67 | 21.42 | 36.67 | triang |
| ov_2 | 4 | 34.35 | 6.41 | 26.89 | 41.78 | triang |

**Note**: ov_2 appears systematically ~26% slower than ov_1. With only 4 observations on ov_2, the pooled empirical quantile distribution is used but may under-represent ov_2's longer times.

### 3.5 `/sm/sort` — sm_1 vs sm_2

| Resource | N | Mean (s) | Std (s) | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|
| sm_1 | 4 | 11.70 | 2.28 | 8.58 | 13.95 | triang |
| sm_2 | 2 | 127.03 | 167.82 | 8.36 | 245.70 | triang |

**⚠ CRITICAL**: sm_2 shows dramatically longer sort times (mean 127s vs 12s on sm_1). One sm_2 observation is 245.7s. The pooled distribution is **unreliable** — the triangular fallback spans 8.36–245.70s with mean 50.15s. This likely reflects a data artifact or a genuine process difference (e.g., sm_2 handling different variant types). Flag for modeling-stage review.

### 3.6 `/sm/transport` — sm_1 vs sm_2

| Resource | N | Mean (s) | Std (s) | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|
| sm_1 | 5 | 19.92 | 1.41 | 18.25 | 21.58 | triang |
| sm_2 | 4 | 14.53 | 0.13 | 14.39 | 14.66 | triang |

**Note**: sm_1 is ~37% slower than sm_2. sm_2 has very low variability (CV=0.009). Pooled distribution used.

### 3.7 `/vgr/pick_up_and_transport` — vgr_1 vs vgr_2 (pooled)

| Resource | N | Mean (s) | Std (s) | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|
| vgr_1 | 32 | 42.64 | 15.81 | 13.11 | 88.38 | norm (passed KS) |
| vgr_2 | 17 | 41.00 | 3.70 | 35.73 | 45.30 | empirical_quantiles |

**Note**: vgr_1 has much higher variance (CV=0.37 vs 0.09). All 5 failures occurred on vgr_1. Pooled across both VGRs as identical hardware. The pooled empirical quantile distribution (N=49) is used in the spec.

### 3.8 `/wt/pick_up_and_transport` — wt_1 vs wt_2

| Resource | N | Mean (s) | Std (s) | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|
| wt_1 | 8 | 26.09 | 0.18 | 25.91 | 26.37 | triang |
| wt_2 | 6 | 29.09 | 0.16 | 28.88 | 29.24 | triang |

**Note**: wt_2 is ~11% slower than wt_1. Both have very low variability. Pooled empirical quantile used.

## 4. Failure Rates

| Activity | Total Attempts | Failures | Failure Probability | Status Codes |
|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | 54 | 5 | 0.093 | 418 (all on vgr_1) |
| `/hbw/store_empty_bucket` | 14 | 2 | 0.143 | 418 (all on hbw_2) |
| `/hbw/unload` | 14 | 0 | 0.000 | — (1 failure from censored case WF_108_18, excluded) |

**Total failures**: 8 across all activities (5 × 418 on `/vgr/pick_up_and_transport`, 2 × 418 on `/hbw/store_empty_bucket`, 1 × 401 on `/hbw/unload` from censored case).

## 5. Flagged Outliers (Retained)

| Activity | Resource | Duration (s) | Reason |
|---|---|---|---|
| `/sm/sort` | sm_2 | 245.70 | Extreme value; retained as real variability (N=2 too small to exclude) |
| `/sm/sort` | sm_2 | 8.36 | Very short; retained as real variability |
| `/hw/human_review` | hw_1 | 62.25 | Long review time; retained as real variability |
| `/hw/human_review` | hw_1 | 0.44 | Very short review; retained as real variability |
| `/vgr/pick_up_and_transport` | vgr_1 | 88.38 | Long transport; retained as real variability |
| `/vgr/pick_up_and_transport` | vgr_1 | 13.11 | Short transport; retained as real variability |
| `/mm/drill` | mm_2 | 5.28 | Short drill; retained as real variability |

No outliers were removed. All flagged values are retained as genuine process variability.

## 6. Low-Sample Warnings

The following activities have N ≤ 3 observations and use triangular or constant fallbacks:

| Activity | N | Distribution | Concern |
|---|---|---|---|
| `/pm/punch_gill` | 1 | constant | Single observation; no variability captured |
| `/dm/cylindrical_drill` | 2 | triang | Very low sample |
| `/dm/lower` | 2 | triang | Very low sample |
| `/hbw/store` | 3 | triang | Low sample |
| `/mm/transport_from_to` | 2 | triang | Very low sample |
| `/pm/punch_recesses` | 2 | triang | Very low sample |
| `/pm/punch_ribbing` | 2 | triang | Very low sample |
| `/mm/mill` (mm_2) | 1 | constant | Single observation |
| `/mm/drill` (mm_1) | 1 | constant | Single observation |
| `/mm/deburr` (mm_2) | 1 | constant | Single observation |

## 7. Data Quality Notes

1. **Censored cases**: WF_104_21, WF_108_18, WF_109_16 excluded entirely. WF_108_18 had a failure on `/hbw/unload` (status 401) — this failure is not counted in the failure rate because the case is excluded.
2. **Incomplete interior cases**: 12 cases with partial data contributed their completed activities to estimation.
3. **No data-defect removals**: No outliers were removed as data errors. All variability is preserved.
4. **`/sm/sort` anomaly**: The extreme difference between sm_1 (11.7s) and sm_2 (127s) warrants investigation. This may reflect different variant routing, a measurement artifact, or a genuine process difference.
