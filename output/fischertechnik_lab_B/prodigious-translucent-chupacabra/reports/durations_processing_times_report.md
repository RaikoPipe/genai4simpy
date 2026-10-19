# Durations & Processing Times Report

**Project:** Fischertechnik Lab B — Phase 4a: Service Time & Failure Probability Extraction
**Data source:** `eventlog_cleaned.parquet` (1383 lifecycle rows, 461 activity instances)
**Excluded cases (WIP at simulation start):** WF_101_13, WF_102_14, WF_103_14, WF_104_7, WF_108_9
**Service time definition:** `operation_end_time` − `time:timestamp` on the `start` row (excludes queueing delay)
**Unit:** seconds

---

## 1. Activity-Level Service Time Summary

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | 30.82 | 2.65 | 0.086 | 26.91 | 32.81 | triang (fallback, N<30) | 0.000 |
| /dm/lower | 3 | 13.97 | 0.11 | 0.008 | 13.81 | 14.03 | triang (fallback, N<30) | 0.000 |
| /hbw/get_empty_bucket | 13 | 38.88 | 5.11 | 0.130 | 33.59 | 51.72 | empirical_quantiles (N<30) | 0.000 |
| /hbw/store | 13 | 37.78 | 2.80 | 0.074 | 33.77 | 42.23 | empirical_quantiles (N<30) | 0.000 |
| /hbw/store_empty_bucket | 29 | 37.63 | 5.95 | 0.162 | 9.30 | 44.34 | empirical_quantiles | 0.065 |
| /hbw/unload | 31 | 39.53 | 5.75 | 0.144 | 32.53 | 52.36 | triang (parametric, KS pass) | 0.061 |
| /hw/human_review | 22 | 16.94 | 29.94 | 1.431 | 0.11 | 98.14 | empirical_quantiles (N<30) | 0.000 |
| /mm/deburr | 23 | 14.41 | 0.67 | 0.046 | 13.84 | 16.45 | empirical_quantiles (N<30) | 0.000 |
| /mm/drill | 5 | 11.39 | 5.46 | 0.491 | 5.28 | 15.66 | triang (fallback, N<30) | 0.000 |
| /mm/mill | 18 | 7.74 | 4.18 | 0.540 | 4.91 | 14.66 | empirical_quantiles (N<30) | 0.000 |
| /mm/transport_from_to | 3 | 15.67 | 6.24 | 0.398 | 11.75 | 23.05 | triang (fallback, N<30) | 0.000 |
| /ov/burn | 29 | 29.26 | 6.19 | 0.211 | 20.78 | 43.48 | empirical_quantiles (N<30) | 0.000 |
| /ov/temper | 13 | 52.74 | 1.28 | 0.024 | 50.92 | 54.36 | empirical_quantiles (N<30) | 0.000 |
| /pm/punch_gill | 3 | 27.75 | 0.46 | 0.017 | 27.45 | 28.28 | triang (fallback, N<30) | 0.000 |
| /pm/punch_recesses | 5 | 23.35 | 0.18 | 0.008 | 23.16 | 23.61 | triang (fallback, N<30) | 0.000 |
| /pm/punch_ribbing | 5 | 24.75 | 3.70 | 0.150 | 22.83 | 31.36 | triang (fallback, N<30) | 0.000 |
| /sm/sort | 14 | 14.62 | 9.94 | 0.680 | 8.73 | 47.39 | empirical_quantiles (N<30) | 0.000 |
| /sm/transport | 20 | 20.14 | 7.17 | 0.356 | 14.09 | 44.47 | empirical_quantiles (N<30) | 0.000 |
| /vgr/pick_up_and_transport | 111 | 38.35 | 11.81 | 0.308 | 11.03 | 55.31 | empirical_quantiles | 0.009 |
| /wt/pick_up_and_transport | 34 | 27.36 | 8.48 | 0.310 | 25.92 | 58.05 | empirical_quantiles (N<30) | 0.105 |

**Notes:**
- N counts exclude censored cases (WIP at simulation start).
- CV = coefficient of variation (std/mean).
- Distribution families: `triang` = triangular, `empirical_quantiles` = inverse-CDF from observed quantile table.
- Only `/hbw/unload` (N=31) passed the parametric gate (triang, bootstrap KS p=0.48). All other activities use empirical quantiles or triangular fallbacks due to N<30 or failed KS tests.

---

## 2. Failure Probabilities

9 failures observed across 461 activity instances (452 successes, 9 failures).

| Activity | Total Attempts | Failures | Failure Probability | Response Codes |
|---|---|---|---|---|
| /hbw/unload | 33 | 2 | 6.06% | 418, 401 |
| /hbw/store_empty_bucket | 31 | 2 | 6.45% | 418, 401 |
| /wt/pick_up_and_transport | 38 | 4 | 10.53% | 418, 401 |
| /vgr/pick_up_and_transport | 112 | 1 | 0.89% | 418 |
| All other activities | 247 | 0 | 0.00% | — |

- Failed operations are retried as new activity instances of the same case.
- Response code 418 = precondition not met; 401 = not authorised.

---

## 3. Resource-Specific Duration Differences

Service times are modeled at the **activity level** (pooled across resources) due to small per-resource sample sizes. The following notable differences were observed but not modeled separately:

| Activity | Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|---|
| /ov/burn | ov_1 | 21 | 26.79 | 5.27 | 0.197 |
| /ov/burn | ov_2 | 12 | 47.03 | 54.72 | 1.164 |
| /mm/mill | mm_1 | 15 | 5.80 | 2.30 | 0.396 |
| /mm/mill | mm_2 | 4 | 14.40 | 0.21 | 0.014 |
| /sm/sort | sm_1 | 10 | 16.92 | 11.15 | 0.659 |
| /sm/sort | sm_2 | 6 | 9.43 | 0.78 | 0.083 |
| /sm/transport | sm_1 | 13 | 23.20 | 7.43 | 0.320 |
| /sm/transport | sm_2 | 8 | 14.46 | 0.25 | 0.018 |
| /wt/pick_up_and_transport | wt_1 | 23 | 26.20 | 0.59 | 0.023 |
| /wt/pick_up_and_transport | wt_2 | 14 | 29.50 | 0.13 | 0.004 |
| /vgr/pick_up_and_transport | vgr_1 | 84 | 36.50 | 13.82 | 0.379 |
| /vgr/pick_up_and_transport | vgr_2 | 42 | 40.83 | 4.23 | 0.104 |

**Key observations:**
- `/ov/burn` on ov_2 has a much higher mean (47.0s vs 26.8s) and extreme variability (CV=1.16) driven by one outlier at 218.7s. This is kept as real variability.
- `/mm/mill` on mm_2 (mean 14.4s) is significantly longer than on mm_1 (mean 5.8s), but N=4 on mm_2 is too small for a separate model.
- `/sm/sort` and `/sm/transport` show higher means and variability on sm_1 vs sm_2.
- `/wt/pick_up_and_transport` is slightly longer on wt_2 (29.5s) than wt_1 (26.2s), with all 4 failures occurring on wt_1.

---

## 4. Outliers (Flagged, Kept)

No outliers were removed. The following extreme values are retained as real process variability:

| Activity | Resource | Value (s) | Context |
|---|---|---|---|
| /ov/burn | ov_2 | 218.69 | Single extreme value; N=12 on ov_2, CV=1.16 |
| /hw/human_review | hw_1 | 98.14 | High variability activity (CV=1.43); human-dependent timing |
| /hbw/store_empty_bucket | hbw_2 | 9.30 | Low outlier; possible rapid cycle |
| /hbw/unload | hbw_2 | 52.36 | Upper tail of distribution |
| /sm/sort | sm_1 | 47.39 | Upper tail; CV=0.66 |
| /sm/transport | sm_1 | 44.47 | Upper tail; CV=0.32 |
| /vgr/pick_up_and_transport | vgr_1 | 11.03 | Lower tail; rapid transport |
| /wt/pick_up_and_transport | wt_1 | 58.05 | Upper tail; includes failed attempts |

---

## 5. Data Quality Notes

- **No data-defect removals.** All observed durations are retained.
- **Censored cases excluded:** 5 cases (WF_101_13, WF_102_14, WF_103_14, WF_104_7, WF_108_9) were in progress at simulation start and excluded from parameter estimation per `initial_state.excluded_from_estimation`.
- **Small samples:** 11 of 20 activities have N<15. Triangular fallbacks (min/median/max) are used for N<10; empirical quantile tables for 10≤N<30.
- **Fitting gate:** Only `/hbw/unload` (N=31) passed the parametric fitting gate (triangular distribution, bootstrap KS p=0.48). All other activities use empirical quantile tables or triangular fallbacks.

---

## 6. Distribution Parameters (Spec Reference)

The `activities` section of the simulation spec contains the full distribution parameters. Summary of families used:

| Family | Activities | Rationale |
|---|---|---|
| triang (parametric, KS-passed) | /hbw/unload | N=31, bootstrap KS p=0.48 |
| triang (fallback) | /dm/cylindrical_drill, /dm/lower, /mm/drill, /mm/transport_from_to, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing | N<10, bounded by min/median/max |
| empirical_quantiles | /hbw/get_empty_bucket, /hbw/store, /hbw/store_empty_bucket, /hw/human_review, /mm/deburr, /mm/mill, /ov/burn, /ov/temper, /sm/sort, /sm/transport, /vgr/pick_up_and_transport, /wt/pick_up_and_transport | 10≤N<30 or N≥30 but no parametric fit passed KS |
