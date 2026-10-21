# Processing Durations Extraction Report

**Phase:** 4a — Processing Durations Extraction  
**Dataset:** 1,383 rows, 461 activity instances, 38 workpiece cases  
**Observation window:** ~5,944 s (~99 min)  
**Duration unit:** seconds

---

## 1. Extraction Methodology

- **Duration computation:** `actual_duration = operation_end_time − time:timestamp` from `start` lifecycle transitions only
- **Failed instances excluded:** 9 failed instances excluded from duration fitting (included in failure probability extraction)
- **Successful instances used:** 452
- **Distribution fitting gate:** Moment/tail gate + bootstrap KS test (B=99). Parametric fits only used when passing all gates; otherwise empirical quantile tables or triangular fallbacks (n<10)
- **Grouping:** Activity level (pooled across resources). Activity-resource level analysis performed to detect resource-specific differences

---

## 2. Activity-Level Duration Statistics

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | 30.82 | 2.65 | 0.09 | 26.91 | 32.81 | triang (fallback, n<10) | 0.000 |
| /dm/lower | 4 | 13.93 | 0.11 | 0.01 | 13.81 | 14.03 | triang (fallback, n<10) | 0.000 |
| /hbw/get_empty_bucket | 15 | 39.40 | 5.11 | 0.13 | 33.59 | 51.72 | empirical_quantiles | 0.000 |
| /hbw/store | 14 | 37.73 | 2.80 | 0.07 | 33.77 | 42.23 | empirical_quantiles | 0.000 |
| /hbw/store_empty_bucket | 35 | 36.82 | 5.95 | 0.16 | 9.30 | 44.34 | empirical_quantiles | 0.054 |
| /hbw/unload | 36 | 39.87 | 5.75 | 0.14 | 32.53 | 52.36 | triang (KS passed) | 0.053 |
| /hw/human_review | 24 | 20.92 | 29.94 | 1.43 | 0.11 | 98.14 | empirical_quantiles | 0.000 |
| /mm/deburr | 25 | 14.39 | 0.67 | 0.05 | 13.84 | 16.45 | empirical_quantiles | 0.000 |
| /mm/drill | 7 | 11.13 | 5.46 | 0.49 | 5.28 | 15.66 | triang (fallback, n<10) | 0.000 |
| /mm/mill | 19 | 7.61 | 4.10 | 0.54 | 4.91 | 14.66 | empirical_quantiles | 0.000 |
| /mm/transport_from_to | 3 | 15.67 | 6.65 | 0.42 | 11.75 | 23.05 | triang (fallback, n<10) | 0.000 |
| /ov/burn | 33 | 34.15 | 28.50 | 0.83 | 9.25 | 218.69 | weibull_min | 0.000 |
| /ov/temper | 14 | 52.69 | 1.28 | 0.02 | 50.92 | 54.36 | empirical_quantiles | 0.000 |
| /pm/punch_gill | 3 | 27.75 | 0.46 | 0.02 | 27.45 | 28.28 | triang (fallback, n<10) | 0.000 |
| /pm/punch_recesses | 5 | 23.35 | 0.18 | 0.01 | 23.16 | 23.61 | triang (fallback, n<10) | 0.000 |
| /pm/punch_ribbing | 5 | 24.75 | 3.70 | 0.15 | 22.83 | 31.36 | triang (fallback, n<10) | 0.000 |
| /sm/sort | 16 | 14.11 | 5.80 | 0.41 | 8.73 | 47.39 | empirical_quantiles | 0.000 |
| /sm/transport | 21 | 19.87 | 4.60 | 0.23 | 14.09 | 44.47 | empirical_quantiles | 0.000 |
| /vgr/pick_up_and_transport | 126 | 37.94 | 11.00 | 0.29 | 11.03 | 55.31 | empirical_quantiles | 0.008 |
| /wt/pick_up_and_transport | 37 | 27.45 | 1.80 | 0.07 | 25.92 | 29.85 | empirical_quantiles | 0.098 |

---

## 3. Activity-Resource Level Duration Statistics

### 3.1 Significant Resource Differences

The following activities show statistically meaningful differences between resources:

| Activity | Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|---|
| /mm/mill | mm_1 | 15 | 5.80 | 2.30 | 0.40 | 4.91 | 14.05 |
| /mm/mill | mm_2 | 4 | 14.40 | 0.21 | 0.01 | 14.22 | 14.66 |
| /ov/burn | ov_1 | 21 | 26.79 | 5.27 | 0.20 | 20.78 | 37.50 |
| /ov/burn | ov_2 | 12 | 47.03 | 54.72 | 1.16 | 9.25 | 218.69 |
| /sm/sort | sm_1 | 10 | 16.92 | 11.15 | 0.66 | 10.78 | 47.39 |
| /sm/sort | sm_2 | 6 | 9.43 | 0.78 | 0.08 | 8.73 | 10.38 |
| /sm/transport | sm_1 | 13 | 23.20 | 7.43 | 0.32 | 18.08 | 44.47 |
| /sm/transport | sm_2 | 8 | 14.46 | 0.25 | 0.02 | 14.09 | 14.83 |
| /vgr/pick_up_and_transport | vgr_1 | 84 | 36.50 | 13.82 | 0.38 | 11.03 | 55.31 |
| /vgr/pick_up_and_transport | vgr_2 | 42 | 40.83 | 4.23 | 0.10 | 31.33 | 46.19 |
| /wt/pick_up_and_transport | wt_1 | 23 | 26.20 | 0.59 | 0.02 | 25.92 | 28.89 |
| /wt/pick_up_and_transport | wt_2 | 14 | 29.50 | 0.13 | 0.00 | 29.33 | 29.85 |

**Key observations:**
- `/mm/mill`: mm_1 is ~2.5x faster than mm_2 (5.80s vs 14.40s). This is a major difference likely due to different milling operations.
- `/ov/burn`: ov_2 has much higher variability (CV=1.16) and longer mean (47.03s vs 26.79s). The max value of 218.69s on ov_2 is an outlier (kept, not removed).
- `/sm/sort` and `/sm/transport`: sm_1 has higher means and much higher variability than sm_2.
- `/wt/pick_up_and_transport`: wt_1 is faster (26.20s) than wt_2 (29.50s), but both have very low CV (<0.03).

### 3.2 All Activity-Resource Combinations

| Activity | Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | dm_2 | 4 | 30.82 | 2.65 | 0.09 | 26.91 | 32.81 | triang |
| /dm/lower | dm_2 | 4 | 13.93 | 0.11 | 0.01 | 13.81 | 14.03 | triang |
| /hbw/get_empty_bucket | hbw_1 | 15 | 39.40 | 5.11 | 0.13 | 33.59 | 51.72 | empirical_quantiles |
| /hbw/store | hbw_1 | 14 | 37.73 | 2.80 | 0.07 | 33.77 | 42.23 | empirical_quantiles |
| /hbw/store_empty_bucket | hbw_1 | 1 | 37.30 | 0.00 | — | 37.30 | 37.30 | constant |
| /hbw/store_empty_bucket | hbw_2 | 34 | 36.80 | 5.95 | 0.16 | 9.30 | 44.34 | empirical_quantiles |
| /hbw/unload | hbw_2 | 36 | 39.87 | 5.75 | 0.14 | 32.53 | 52.36 | triang |
| /hw/human_review | hw_1 | 24 | 20.92 | 29.94 | 1.43 | 0.11 | 98.14 | empirical_quantiles |
| /mm/deburr | mm_1 | 21 | 14.41 | 0.67 | 0.05 | 13.84 | 16.45 | empirical_quantiles |
| /mm/deburr | mm_2 | 4 | 14.32 | 0.12 | 0.01 | 14.23 | 14.50 | triang |
| /mm/drill | mm_2 | 7 | 11.13 | 5.46 | 0.49 | 5.28 | 15.66 | triang |
| /mm/mill | mm_1 | 15 | 5.80 | 2.30 | 0.40 | 4.91 | 14.05 | empirical_quantiles |
| /mm/mill | mm_2 | 4 | 14.40 | 0.21 | 0.01 | 14.22 | 14.66 | triang |
| /mm/transport_from_to | mm_1 | 1 | 23.05 | 0.00 | — | 23.05 | 23.05 | constant |
| /mm/transport_from_to | mm_2 | 2 | 11.98 | 0.33 | 0.03 | 11.75 | 12.22 | triang |
| /ov/burn | ov_1 | 21 | 26.79 | 5.27 | 0.20 | 20.78 | 37.50 | empirical_quantiles |
| /ov/burn | ov_2 | 12 | 47.03 | 54.72 | 1.16 | 9.25 | 218.69 | empirical_quantiles |
| /ov/temper | ov_1 | 14 | 52.69 | 1.28 | 0.02 | 50.92 | 54.36 | empirical_quantiles |
| /pm/punch_gill | pm_1 | 3 | 27.75 | 0.46 | 0.02 | 27.45 | 28.28 | triang |
| /pm/punch_recesses | pm_1 | 5 | 23.35 | 0.18 | 0.01 | 23.16 | 23.61 | triang |
| /pm/punch_ribbing | pm_1 | 5 | 24.75 | 3.70 | 0.15 | 22.83 | 31.36 | triang |
| /sm/sort | sm_1 | 10 | 16.92 | 11.15 | 0.66 | 10.78 | 47.39 | empirical_quantiles |
| /sm/sort | sm_2 | 6 | 9.43 | 0.78 | 0.08 | 8.73 | 10.38 | triang |
| /sm/transport | sm_1 | 13 | 23.20 | 7.43 | 0.32 | 18.08 | 44.47 | empirical_quantiles |
| /sm/transport | sm_2 | 8 | 14.46 | 0.25 | 0.02 | 14.09 | 14.83 | triang |
| /vgr/pick_up_and_transport | vgr_1 | 84 | 36.50 | 13.82 | 0.38 | 11.03 | 55.31 | empirical_quantiles |
| /vgr/pick_up_and_transport | vgr_2 | 42 | 40.83 | 4.23 | 0.10 | 31.33 | 46.19 | empirical_quantiles |
| /wt/pick_up_and_transport | wt_1 | 23 | 26.20 | 0.59 | 0.02 | 25.92 | 28.89 | empirical_quantiles |
| /wt/pick_up_and_transport | wt_2 | 14 | 29.50 | 0.13 | 0.00 | 29.33 | 29.85 | empirical_quantiles |

---

## 4. Failure Probabilities

### 4.1 Per-Activity Failure Rates

| Activity | Total Instances | Failures | Failure Rate |
|---|---|---|---|
| /hbw/unload | 38 | 2 | 5.26% |
| /hbw/store_empty_bucket | 36 | 2 | 5.56% |
| /wt/pick_up_and_transport | 41 | 4 | 9.76% |
| /vgr/pick_up_and_transport | 127 | 1 | 0.79% |
| All other activities | 219 | 0 | 0.00% |
| **Total** | **461** | **9** | **1.95%** |

### 4.2 Per-Activity-Resource Failure Rates

| Activity | Resource | Total | Failures | Failure Rate |
|---|---|---|---|---|
| /hbw/unload | hbw_2 | 38 | 2 | 5.26% |
| /hbw/store_empty_bucket | hbw_2 | 36 | 2 | 5.56% |
| /wt/pick_up_and_transport | wt_1 | 27 | 4 | 14.81% |
| /wt/pick_up_and_transport | wt_2 | 14 | 0 | 0.00% |
| /vgr/pick_up_and_transport | vgr_1 | 85 | 1 | 1.18% |
| /vgr/pick_up_and_transport | vgr_2 | 42 | 0 | 0.00% |

**Key finding:** All failures are concentrated on specific resources:
- `/wt/pick_up_and_transport`: All 4 failures on wt_1 (14.81%), none on wt_2
- `/hbw/unload` and `/hbw/store_empty_bucket`: All failures on hbw_2
- `/vgr/pick_up_and_transport`: 1 failure on vgr_1, none on vgr_2

### 4.3 Failure Behavior

Failed instances cause **immediate case termination** (no retry observed). The `on_failure` parameter is set to `scrap` for all activities.

---

## 5. Planned vs Actual Duration Comparison

| Activity | Mean Planned (s) | Mean Actual (s) | Ratio (actual/planned) | N |
|---|---|---|---|---|
| /dm/cylindrical_drill | 47.0 | 30.8 | 0.66 | 4 |
| /dm/lower | 14.0 | 13.9 | 1.00 | 4 |
| /hbw/get_empty_bucket | 46.0 | 39.4 | 0.86 | 15 |
| /hbw/store | 46.0 | 37.7 | 0.82 | 14 |
| /hbw/store_empty_bucket | 47.0 | 37.0 | 0.79 | 37 |
| /hbw/unload | 52.0 | 37.8 | 0.73 | 38 |
| /hw/human_review | 102.0 | 20.9 | 0.21 | 24 |
| /mm/deburr | 14.2 | 14.4 | 1.02 | 25 |
| /mm/drill | 17.7 | 11.1 | 0.63 | 7 |
| /mm/mill | 7.4 | 7.6 | 1.03 | 19 |
| /mm/transport_from_to | 12.0 | 15.7 | 1.31 | 3 |
| /ov/burn | 222.0 | 34.2 | 0.15 | 33 |
| /ov/temper | 56.0 | 52.7 | 0.94 | 14 |
| /pm/punch_gill | 35.0 | 27.8 | 0.79 | 3 |
| /pm/punch_recesses | 39.0 | 23.3 | 0.60 | 5 |
| /pm/punch_ribbing | 39.0 | 24.7 | 0.63 | 5 |
| /sm/sort | 11.6 | 14.1 | 1.21 | 16 |
| /sm/transport | 16.9 | 19.9 | 1.18 | 21 |
| /vgr/pick_up_and_transport | 36.5 | 38.0 | 1.04 | 127 |
| /wt/pick_up_and_transport | 23.7 | 27.3 | 1.15 | 41 |

**Notable deviations:**
- `/ov/burn`: Actual is only 15% of planned (34.2s vs 222.0s). Planned time likely includes cooling/wait time not captured in processing duration.
- `/hw/human_review`: Actual is only 21% of planned (20.9s vs 102.0s). High variability (CV=1.43) suggests human review is intermittent.
- `/mm/deburr`, `/mm/mill`, `/vgr/pick_up_and_transport`: Actual closely matches planned (within 5%).
- `/mm/transport_from_to`: Actual exceeds planned by 31% (small sample, n=3).

---

## 6. Flagged Outliers (Kept)

The following outliers were detected but **NOT removed** as they represent real system variability:

| Activity | Resource | Value (s) | Reason |
|---|---|---|---|
| /ov/burn | ov_2 | 218.69 | Extreme value in ov_2 burn times; kept as real variability |
| /hw/human_review | hw_1 | 98.14 | Long human review; kept as real variability |
| /sm/sort | sm_1 | 47.39 | Long sort time; kept as real variability |
| /sm/transport | sm_1 | 44.47 | Long transport time; kept as real variability |
| /mm/mill | mm_1 | 14.05 | Outlier in mm_1 milling; kept as real variability |
| /hbw/store_empty_bucket | hbw_2 | 9.30 | Very short store time; kept as real variability |
| /vgr/pick_up_and_transport | vgr_1 | 11.03 | Very short transport; kept as real variability |

---

## 7. Low-Sample Activities (n < 10)

| Activity | Resource | N | Distribution | Note |
|---|---|---|---|---|
| /dm/cylindrical_drill | dm_2 | 4 | triang | Bounded empirical fallback |
| /dm/lower | dm_2 | 4 | triang | Bounded empirical fallback |
| /mm/drill | mm_2 | 7 | triang | Bounded empirical fallback |
| /mm/transport_from_to | mm_1 | 1 | constant | Single observation |
| /mm/transport_from_to | mm_2 | 2 | triang | Very small sample |
| /pm/punch_gill | pm_1 | 3 | triang | Bounded empirical fallback |
| /pm/punch_recesses | pm_1 | 5 | triang | Bounded empirical fallback |
| /pm/punch_ribbing | pm_1 | 5 | triang | Bounded empirical fallback |
| /hbw/store_empty_bucket | hbw_1 | 1 | constant | Single observation |

---

## 8. Distribution Fitting Summary

| Distribution Family | Activities Using It | Count |
|---|---|---|
| empirical_quantiles | /hbw/get_empty_bucket, /hbw/store, /hbw/store_empty_bucket, /hw/human_review, /mm/deburr, /mm/mill, /ov/temper, /sm/sort, /sm/transport, /vgr/pick_up_and_transport, /wt/pick_up_and_transport | 11 |
| triang | /dm/cylindrical_drill, /dm/lower, /hbw/unload, /mm/drill, /mm/transport_from_to, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing | 8 |
| weibull_min | /ov/burn | 1 |

**Fitting methodology:**
- Activities with n ≥ 30: Full parametric fitting with moment/tail gate + bootstrap KS test (B=99)
- Activities with 10 ≤ n < 30: Empirical quantile tables (parametric fits not trusted at this sample size)
- Activities with n < 10: Triangular fallback using (min, median, max)
- Activities with n = 1: Constant distribution

---

## 9. Spec Activities Section Written

The `simulation_spec/activities` section has been written with:
- 20 activities with eligible resources, duration distributions, and failure probabilities
- `on_failure: "scrap"` for all activities (no retry observed)
- Duration distributions copied verbatim from `fit_activity_durations` tool output
- Failure probabilities computed from all 461 instances (including failures)

---

## 10. Assumptions Recorded

See `simulation_spec/assumptions` section for detailed assumptions including:
- Resource-specific duration differences (documented but pooled in spec)
- Failure concentration on specific resources
- Planned vs actual duration discrepancies
- Low-sample activity handling
- Distribution fitting methodology
