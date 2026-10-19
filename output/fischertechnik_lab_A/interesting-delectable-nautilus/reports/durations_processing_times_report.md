# Durations & Processing Times Report — Fischertechnik Lab A

## 1. Overview

This report documents service time extraction from the cleaned event log (`eventlog_cleaned.parquet`, 576 rows / 192 activity instances / 18 cases).

**Service time formula:** `actual_duration = operation_end_time − time:timestamp` (where lifecycle transition = 'start'). This measures pure processing duration, excluding queueing delay.

**Excluded cases (right-censored):** WF_104_21, WF_108_18, WF_109_16, WF_1107_17 — excluded from all parameter estimation.

**Failure handling:** 8 failures (codes 418/401) excluded from duration estimation but used for failure rate computation. Retries (new event_id for same activity) are valid observations.

**Unit:** All durations in **seconds**.

---

## 2. Activity-Level Service Time Statistics

### 2.1 Pooled Activities (by activity name)

| Activity | Grouping | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | dm_2 only | 2 | 23.99 | 2.86 | 0.12 | 21.97 | 26.02 | triang(min,median,max) | 0.000 |
| `/dm/lower` | dm_2 only | 2 | 14.01 | 0.19 | 0.01 | 13.88 | 14.14 | triang(min,median,max) | 0.000 |
| `/hbw/get_empty_bucket` | hbw_1 only | 11 | 37.06 | 5.04 | 0.14 | 30.80 | 48.59 | empirical_quantiles | 0.000 |
| `/hbw/store` | hbw_1 only | 3 | 37.98 | 3.95 | 0.10 | 34.64 | 42.34 | triang(min,median,max) | 0.000 |
| `/hbw/store_empty_bucket` | hbw_2 only | 11 | 38.65 | 3.63 | 0.09 | 32.64 | 44.80 | empirical_quantiles | **0.154** |
| `/hbw/unload` | hbw_2 only | 13 | 38.95 | 6.29 | 0.16 | 32.74 | 52.25 | empirical_quantiles | 0.000 |
| `/hw/human_review` | hw_1 only | 14 | 14.00 | 19.21 | 1.37 | 0.44 | 62.25 | empirical_quantiles | 0.000 |
| `/mm/deburr` | mm_1 + mm_2 | 9 | 14.46 | 0.37 | 0.03 | 14.05 | 15.05 | triang(min,median,max) | 0.000 |
| `/mm/drill` | mm_1 + mm_2 | 4 | 14.44 | 5.78 | 0.40 | 5.28 | 20.91 | triang(min,median,max) | 0.000 |
| `/mm/mill` | mm_1 + mm_2 | 6 | 6.67 | 3.66 | 0.55 | 5.05 | 14.44 | triang(min,median,max) | 0.000 |
| `/mm/transport_from_to` | mm_2 only | 2 | 12.87 | 0.39 | 0.03 | 12.59 | 13.14 | triang(min,median,max) | 0.000 |
| `/ov/burn` | ov_1 + ov_2 | 12 | 29.58 | 5.67 | 0.19 | 21.42 | 41.78 | empirical_quantiles | 0.000 |
| `/ov/temper` | ov_1 only | 5 | 51.54 | 0.06 | 0.00 | 51.45 | 51.61 | triang(min,median,max) | 0.000 |
| `/pm/punch_gill` | pm_1 only | 1 | 27.48 | 0.00 | — | 27.48 | 27.48 | constant | 0.000 |
| `/pm/punch_recesses` | pm_1 only | 2 | 23.64 | 0.27 | 0.01 | 23.45 | 23.83 | triang(min,median,max) | 0.000 |
| `/pm/punch_ribbing` | pm_1 only | 2 | 27.39 | 5.41 | 0.20 | 23.56 | 31.22 | triang(min,median,max) | 0.000 |
| `/sm/sort` | sm_1 + sm_2 | 6 | 50.15 | 88.33 | 1.76 | 8.36 | 245.70 | triang(min,median,max) | 0.000 |
| `/sm/transport` | sm_1 + sm_2 | 9 | 17.52 | 2.58 | 0.15 | 14.39 | 21.58 | triang(min,median,max) | 0.000 |
| `/wt/pick_up_and_transport` | wt_1 + wt_2 | 14 | 27.38 | 1.37 | 0.05 | 25.91 | 29.24 | empirical_quantiles | 0.000 |

### 2.2 VGR Split by Resource

| Activity | Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | **vgr_1** | 32 | 42.64 | 15.81 | 0.37 | 13.11 | 88.38 | **norm(μ=42.64, σ=15.56)** | **0.135** |
| `/vgr/pick_up_and_transport` | **vgr_2** | 16 | 40.85 | 3.76 | 0.09 | 35.73 | 45.30 | empirical_quantiles | 0.000 |

**Rationale for VGR split:** vgr_1 performs diverse internal transport routes (high variability, CV=0.37), while vgr_2 performs a single hbw_2 pickup route (low variability, CV=0.09). The distributions are clearly different and should not be pooled.

---

## 3. Resource-Level Breakdown (for reference)

### Activities with Multiple Resources — Resource Comparison

| Activity | Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|---|
| `/mm/deburr` | mm_1 | 8 | 14.49 | 0.38 | 0.03 |
| `/mm/deburr` | mm_2 | 1 | 14.24 | 0.00 | — |
| `/mm/drill` | mm_1 | 1 | 20.91 | 0.00 | — |
| `/mm/drill` | mm_2 | 3 | 12.29 | 6.07 | 0.49 |
| `/mm/mill` | mm_1 | 5 | 5.12 | 0.10 | 0.02 |
| `/mm/mill` | mm_2 | 1 | 14.44 | 0.00 | — |
| `/ov/burn` | ov_1 | 8 | 27.20 | 5.67 | 0.21 |
| `/ov/burn` | ov_2 | 4 | 34.35 | 6.41 | 0.19 |
| `/sm/sort` | sm_1 | 4 | 11.70 | 2.28 | 0.20 |
| `/sm/sort` | sm_2 | 2 | 127.03 | 167.82 | 1.32 |
| `/sm/transport` | sm_1 | 5 | 19.92 | 1.41 | 0.07 |
| `/sm/transport` | sm_2 | 4 | 14.53 | 0.13 | 0.01 |
| `/wt/pick_up_and_transport` | wt_1 | 8 | 26.09 | 0.18 | 0.01 |
| `/wt/pick_up_and_transport` | wt_2 | 6 | 29.09 | 0.16 | 0.01 |

**Notes on resource-level differences:**
- **sm/sort**: sm_2 shows extreme values (8.36s and 245.70s) vs sm_1 (8.58–13.95s). The 245.70s observation is kept as real process variability (not flagged as data defect).
- **mm/mill**: mm_2 single observation (14.44s) is much higher than mm_1 mean (5.12s). Pooled but flagged for review.
- **mm/drill**: mm_1 single observation (20.91s) vs mm_2 mean (12.29s). Pooled but flagged for review.
- **ov/burn**: ov_1 mean 27.20s vs ov_2 mean 34.35s — moderate difference, pooled per plan.
- **wt/pick_up_and_transport**: wt_1 (26.09s) vs wt_2 (29.09s) — small difference, pooled per plan.

---

## 4. Failure Rates

| Activity | Resource | Total Attempts | Failures | Failure Rate |
|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1 | 37 | 5 | **13.51%** |
| `/hbw/store_empty_bucket` | hbw_2 | 13 | 2 | **15.38%** |
| All other activities | — | — | 0 | 0.00% |

**Total failures in log:** 8 (codes 418/401). All failures are treated as a unified retry mechanism.

---

## 5. Distribution Fitting Summary

| Activity | N | Distribution Family | Fitting Method | Notes |
|---|---|---|---|---|
| `/vgr/pick_up_and_transport` (vgr_1) | 32 | **norm** | Parametric (passed moment/tail gate + bootstrap KS, p=0.17) | Only activity with valid parametric fit |
| `/hbw/get_empty_bucket` | 11 | empirical_quantiles | N < 30, no parametric passed gate | |
| `/hbw/store_empty_bucket` | 11 | empirical_quantiles | N < 30, no parametric passed gate | |
| `/hbw/unload` | 13 | empirical_quantiles | N < 30, no parametric passed gate | |
| `/hw/human_review` | 14 | empirical_quantiles | N < 30, no parametric passed gate | High CV (1.37) |
| `/ov/burn` | 12 | empirical_quantiles | N < 30, no parametric passed gate | |
| `/wt/pick_up_and_transport` | 14 | empirical_quantiles | N < 30, no parametric passed gate | |
| `/vgr/pick_up_and_transport` (vgr_2) | 16 | empirical_quantiles | N < 30, no parametric passed gate | |
| `/mm/deburr` | 9 | triang | N < 30, triang fallback (min, median, max) | |
| `/mm/drill` | 4 | triang | N < 30, triang fallback | Sparse: 1 obs on mm_1, 3 on mm_2 |
| `/mm/mill` | 6 | triang | N < 30, triang fallback | Sparse: 5 obs on mm_1, 1 on mm_2 |
| `/ov/temper` | 5 | triang | N < 30, triang fallback | Near-constant (CV=0.001) |
| `/sm/sort` | 6 | triang | N < 30, triang fallback | Extreme range due to sm_2 outlier |
| `/sm/transport` | 9 | triang | N < 30, triang fallback | |
| `/dm/cylindrical_drill` | 2 | triang | N < 30, triang fallback | Very sparse |
| `/dm/lower` | 2 | triang | N < 30, triang fallback | Very sparse |
| `/hbw/store` | 3 | triang | N < 30, triang fallback | Sparse |
| `/mm/transport_from_to` | 2 | triang | N < 30, triang fallback | Very sparse |
| `/pm/punch_recesses` | 2 | triang | N < 30, triang fallback | Very sparse |
| `/pm/punch_ribbing` | 2 | triang | N < 30, triang fallback | Very sparse |
| `/pm/punch_gill` | 1 | constant | N=1, single observation | Extremely sparse |

---

## 6. Flagged Outliers (Kept — Not Removed)

| Activity | Resource | Duration (s) | Reason Kept |
|---|---|---|---|
| `/sm/sort` | sm_2 | 245.70 | Real process variability (possible long sort cycle); not a data defect |
| `/hw/human_review` | hw_1 | 62.25 | High variability in review times; not a data defect |
| `/vgr/pick_up_and_transport` | vgr_1 | 88.38 | Long transport route; consistent with high CV |
| `/mm/mill` | mm_2 | 14.44 | Single observation; may indicate variant-specific behavior |
| `/mm/drill` | mm_1 | 20.91 | Single observation; may indicate variant-specific behavior |

**No data-defect removals were performed.** All observations are retained as real process variability.

---

## 7. Data Quality Notes

1. **Sparse data:** 11 of 21 activity-resource groups have N ≤ 3. Triangular or constant fallbacks are used. These should be revisited with more data.
2. **sm/sort extreme range:** The pooled distribution has CV=1.76 due to sm_2 observations (8.36s and 245.70s). This is kept but flagged for modeling review.
3. **mm/mill and mm/drill cross-resource differences:** Single observations on mm_1 (drill) and mm_2 (mill) differ substantially from their counterparts. Pooled per plan but flagged.
4. **ov/burn resource difference:** ov_1 mean (27.2s) vs ov_2 mean (34.3s) — moderate difference, pooled per plan.
5. **Failure rate uncertainty:** Only 8 total failures across all activities. Failure rates for vgr_1 (13.5%) and hbw/store_empty_bucket (15.4%) have low statistical power.

---

## 8. Spec Section Written

The `activities` section of the simulation spec has been written with:
- 21 activity entries (including 2 VGR resource-specific entries)
- Service time distributions (norm, empirical_quantiles, triang, constant)
- Failure probabilities per activity
- `on_failure: "retry"` for all activities
