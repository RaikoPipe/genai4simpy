# Durations & Processing Times Report

## 1. Overview

Processing times were extracted from the cleaned event log (576 rows, 192 activity instances, 18 cases) using the formula:

**duration = operation_end_time − time:timestamp** (where `lifecycle:transition = "start"`)

Failed attempts (HTTP 418/401) were excluded from duration estimation. Successful retries were included as normal observations. Right-censored cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) were included for service time estimation.

**Total successful observations: 209** | **Total attempts: 220** | **Total failures: 8** | **Overall failure rate: 3.64%**

## 2. Activity Processing Times Summary

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure Rate |
|----------|---|----------|---------|----|---------|---------|--------------------------|-------------|
| /dm/cylindrical_drill | 2 | 25.39 | 2.37 | 0.09 | 23.71 | 27.07 | triang (fallback) | 0.0% |
| /dm/lower | 2 | 15.24 | 0.11 | 0.01 | 15.16 | 15.32 | triang (fallback) | 0.0% |
| /hbw/get_empty_bucket | 11 | 38.84 | 5.40 | 0.14 | 32.04 | 50.01 | empirical_quantiles | 0.0% |
| /hbw/store | 3 | 38.69 | 3.47 | 0.09 | 35.44 | 42.34 | triang (fallback) | 0.0% |
| /hbw/store_empty_bucket | 13 | 40.73 | 3.72 | 0.09 | 34.18 | 46.03 | empirical_quantiles | **13.3%** |
| /hbw/unload | 16 | 41.18 | 6.02 | 0.15 | 33.80 | 53.55 | empirical_quantiles | **5.9%** |
| /hw/human_review | 14 | 15.46 | 19.43 | 1.26 | 1.29 | 63.08 | empirical_quantiles | 0.0% |
| /mm/deburr | 9 | 16.25 | 1.84 | 0.11 | 14.90 | 20.90 | triang (fallback) | 0.0% |
| /mm/drill | 4 | 15.78 | 6.78 | 0.43 | 6.15 | 22.06 | triang (fallback) | 0.0% |
| /mm/mill | 6 | 9.25 | 4.01 | 0.43 | 6.24 | 15.60 | triang (fallback) | 0.0% |
| /mm/transport_from_to | 2 | 13.69 | 0.30 | 0.02 | 13.48 | 13.90 | triang (fallback) | 0.0% |
| /ov/burn | 13 | 31.35 | 7.09 | 0.23 | 21.44 | 43.07 | empirical_quantiles | 0.0% |
| /ov/temper | 5 | 53.47 | 1.13 | 0.02 | 52.57 | 55.19 | triang (fallback) | 0.0% |
| /pm/punch_gill | 1 | 28.27 | 0.00 | — | 28.27 | 28.27 | constant | 0.0% |
| /pm/punch_recesses | 2 | 33.65 | 13.30 | 0.40 | 24.24 | 43.05 | triang (fallback) | 0.0% |
| /pm/punch_ribbing | 2 | 36.82 | 5.79 | 0.16 | 32.73 | 40.91 | triang (fallback) | 0.0% |
| /sm/sort | 6 | 52.00 | 95.55 | 1.84 | 9.68 | 246.97 | triang (fallback) | 0.0% |
| /sm/transport | 9 | 20.40 | 3.18 | 0.16 | 15.69 | 25.23 | triang (fallback) | 0.0% |
| /vgr/pick_up_and_transport | 50 | 43.85 | 12.48 | 0.28 | 16.33 | 92.49 | empirical_quantiles | **9.1%** |
| /wt/pick_up_and_transport | 14 | 31.09 | 2.45 | 0.08 | 26.00 | 35.60 | empirical_quantiles | 0.0% |

## 3. Pooling Strategy Applied

Activities were pooled across machines performing the same activity:

| Activity | Machines Pooled |
|----------|----------------|
| /ov/burn | ov_1, ov_2 |
| /mm/mill | mm_1, mm_2 |
| /mm/deburr | mm_1, mm_2 |
| /mm/drill | mm_1, mm_2 |
| /sm/sort | sm_1, sm_2 |
| /sm/transport | sm_1, sm_2 |
| /wt/pick_up_and_transport | wt_1, wt_2 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 (single distribution) |

Single-machine activities (no pooling): /ov/temper, /mm/transport_from_to, /dm/lower, /dm/cylindrical_drill, /pm/punch_recesses, /pm/punch_gill, /pm/punch_ribbing, /hw/human_review, /hbw/unload, /hbw/store_empty_bucket, /hbw/get_empty_bucket, /hbw/store.

## 4. Failure Rates

8 failures observed across 220 total attempts (3.64% overall failure rate). Failures concentrated in 3 activities:

| Activity | Attempts | Failures | Failure Rate |
|----------|----------|----------|-------------|
| /vgr/pick_up_and_transport | 55 | 5 | 9.1% |
| /hbw/store_empty_bucket | 15 | 2 | 13.3% |
| /hbw/unload | 17 | 1 | 5.9% |
| All other activities | 133 | 0 | 0.0% |

All failures are modeled as retryable (immediate re-attempt with same service time distribution).

## 5. Flagged Outliers (Retained)

| Activity | Observation | Value (s) | Note |
|----------|-----------|-----------|------|
| /sm/sort | 1 | 246.97 | Extreme value (CV=1.84); retained as real variability |
| /hw/human_review | 1 | 63.08 | High value (CV=1.26); retained as real variability |
| /vgr/pick_up_and_transport | 1 | 92.49 | High value; retained as real variability |

No outliers were removed. Long service times represent real process variability that the simulation must reproduce.

## 6. Sparse Data Warnings

The following activities have fewer than 5 observations and use fallback distributions (triangular or constant). These should be revisited with planned durations or expert estimates:

| Activity | N | Distribution | Warning |
|----------|---|-------------|---------|
| /pm/punch_gill | 1 | constant | Single observation only |
| /dm/cylindrical_drill | 2 | triang | Very few observations |
| /dm/lower | 2 | triang | Very few observations |
| /mm/transport_from_to | 2 | triang | Very few observations |
| /pm/punch_recesses | 2 | triang | Very few observations |
| /pm/punch_ribbing | 2 | triang | Very few observations |
| /hbw/store | 3 | triang | Few observations |
| /mm/drill | 4 | triang | Few observations |
| /ov/temper | 5 | triang | Borderline sample size |

## 7. Distribution Fitting Notes

- **N < 30 threshold:** No activity reached N ≥ 30 for parametric fitting. All distributions are empirical fallbacks.
- **empirical_quantiles:** Used for activities with N ≥ 10 (inverse-CDF sampling from observed quantile table).
- **triang fallback:** Used for activities with N < 10 (triangular bounded by min, median, max).
- **constant:** Used for /pm/punch_gill (single observation, zero spread).
- **/vgr/pick_up_and_transport (N=50):** Largest sample. No parametric fit passed the bootstrap KS test; empirical quantiles used.
- **/sm/sort (N=6):** Extremely high CV (1.84) driven by one observation at 246.97s. Triangular fallback used; revisit with expert estimate recommended.

## 8. Methodology

1. Duration computed as `operation_end_time − time:timestamp` on `start` transition rows.
2. Failed attempts excluded from duration estimation; successful retries included.
3. Right-censored cases included for service time estimation.
4. Distribution fitting gate: moments → tail → bootstrap KS. No parametric fit passed for any activity.
5. Fallback hierarchy: empirical_quantiles (N ≥ 10) → triang (N < 10) → constant (N = 1).
