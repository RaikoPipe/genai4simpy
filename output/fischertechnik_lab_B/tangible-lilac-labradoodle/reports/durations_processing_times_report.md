# Durations & Processing Times Report

## 1. Overview

| Metric | Value |
|--------|-------|
| Total activity instances (start rows) | 461 |
| Successful instances (used for fitting) | 452 |
| Failed instances (excluded) | 9 |
| Activities extracted | 20 |
| Product variants | 9 |
| Cases | 38 |

## 2. Exclusion Rules Applied

| Exclusion Type | Count | Action | Rationale |
|----------------|-------|--------|-----------|
| Failed activity instances (lifecycle:state = "failure", response codes 418/401) | 9 | **Excluded** | Retries with non-representative durations |
| Early-exit cases (24 incomplete cases) | — | **Included** (completed steps) | Completed steps have valid service times |
| Right-censored cases | 0 | N/A | No cases truncated at window end |
| Left-censored cases | 0 | N/A | No initial WIP at window start |

### Failed Instances Detail

| Instance ID | Activity | Resource | Case |
|-------------|----------|----------|------|
| a_13354 | /hbw/store_empty_bucket | hbw_2 | WF_102_15 |
| a_13611 | /hbw/store_empty_bucket | hbw_2 | WF_104_8 |
| a_14015 | /wt/pick_up_and_transport | wt_1 | WF_104_8 |
| a_14055 | /wt/pick_up_and_transport | wt_1 | WF_104_8 |
| a_15150 | /hbw/unload | hbw_2 | WF_104_9 |
| a_15339 | /vgr/pick_up_and_transport | vgr_1 | WF_102_16 |
| a_16268 | /hbw/unload | hbw_2 | WF_102_17 |
| a_16539 | /wt/pick_up_and_transport | wt_1 | WF_109_6 |
| a_17498 | /wt/pick_up_and_transport | wt_1 | WF_1107_7 |

## 3. Service Time Statistics per Activity

Service time = `operation_end_time` − `time:timestamp` on the `start` lifecycle row, linked via `identifier:id`. All durations in **seconds**.

| # | Activity | Resource(s) | N | Mean | Std | CV | Min | Median | Max | Recommended Distribution | Failure Prob. |
|---|----------|-------------|---|------|-----|-----|-----|--------|-----|--------------------------|---------------|
| 1 | /hbw/unload | hbw_2 | 36 | 39.87 | 5.75 | 0.144 | 32.53 | 38.38 | 52.36 | triang | 0.0526 |
| 2 | /hbw/store_empty_bucket | hbw_2 | 35 | 36.82 | 5.86 | 0.159 | 9.30 | 37.30 | 44.34 | empirical_quantiles | 0.0541 |
| 3 | /hbw/get_empty_bucket | hbw_1 | 15 | 39.40 | 5.11 | 0.130 | 33.59 | 37.25 | 51.72 | empirical_quantiles | 0.0000 |
| 4 | /hbw/store | hbw_1 | 14 | 37.73 | 2.80 | 0.074 | 33.77 | 37.20 | 42.23 | empirical_quantiles | 0.0000 |
| 5 | /vgr/pick_up_and_transport | vgr_1, vgr_2 | 126 | 37.94 | 11.70 | 0.308 | 11.03 | 42.98 | 55.31 | empirical_quantiles | 0.0079 |
| 6 | /ov/burn | ov_1, ov_2 | 33 | 34.15 | 33.83 | 0.991 | 9.25 | 28.38 | 218.69 | weibull_min | 0.0000 |
| 7 | /ov/temper | ov_1 | 14 | 52.69 | 1.28 | 0.024 | 50.92 | 52.41 | 54.36 | empirical_quantiles | 0.0000 |
| 8 | /mm/mill | mm_1, mm_2 | 19 | 7.61 | 4.13 | 0.543 | 4.91 | 5.28 | 14.66 | empirical_quantiles | 0.0000 |
| 9 | /mm/deburr | mm_1, mm_2 | 25 | 14.39 | 0.61 | 0.042 | 13.84 | 14.23 | 16.45 | empirical_quantiles | 0.0000 |
| 10 | /mm/drill | mm_2 | 7 | 11.13 | 5.46 | 0.491 | 5.28 | 15.43 | 15.66 | triang | 0.0000 |
| 11 | /mm/transport_from_to | mm_1 | 3 | 15.67 | 6.39 | 0.408 | 11.75 | 12.22 | 23.05 | triang | 0.0000 |
| 12 | /sm/sort | sm_1, sm_2 | 16 | 14.11 | 9.43 | 0.668 | 8.73 | 10.80 | 47.39 | empirical_quantiles | 0.0000 |
| 13 | /sm/transport | sm_1, sm_2 | 21 | 19.87 | 7.21 | 0.363 | 14.09 | 18.91 | 44.47 | empirical_quantiles | 0.0000 |
| 14 | /wt/pick_up_and_transport | wt_1, wt_2 | 37 | 27.45 | 1.69 | 0.061 | 25.92 | 26.14 | 29.85 | empirical_quantiles | 0.0976 |
| 15 | /dm/lower | dm_2 | 4 | 13.93 | 0.11 | 0.008 | 13.81 | 13.95 | 14.03 | triang | 0.0000 |
| 16 | /dm/cylindrical_drill | dm_2 | 4 | 30.82 | 2.65 | 0.086 | 26.91 | 31.77 | 32.81 | triang | 0.0000 |
| 17 | /pm/punch_gill | pm_1 | 3 | 27.75 | 0.46 | 0.017 | 27.45 | 27.51 | 28.28 | triang | 0.0000 |
| 18 | /pm/punch_recesses | pm_1 | 5 | 23.35 | 0.18 | 0.008 | 23.16 | 23.38 | 23.61 | triang | 0.0000 |
| 19 | /pm/punch_ribbing | pm_1 | 5 | 24.75 | 3.70 | 0.150 | 22.83 | 23.19 | 31.36 | triang | 0.0000 |
| 20 | /hw/human_review | hw_1 | 24 | 20.92 | — | — | 0.11 | 5.63 | 98.14 | empirical_quantiles | 0.0000 |

## 4. Distribution Fitting Summary

The fitting gate applies three checks: moment matching, tail behavior, and bootstrap Kolmogorov–Smirnov test. Activities passing all three receive a parametric distribution; others fall back to empirical quantiles. Activities with N < 10 receive triangular fits.

| Activity | N | Fit Result | Distribution Family | Parameters |
|----------|---|------------|---------------------|------------|
| /hbw/unload | 36 | Triangular (N < 30 gate not met for parametric) | triang | c=1e-06, loc=32.53, scale=22.09 |
| /hbw/store_empty_bucket | 35 | Empirical (parametric gate failed) | empirical_quantiles | 21-point quantile table |
| /hbw/get_empty_bucket | 15 | Empirical (N < 30) | empirical_quantiles | 21-point quantile table |
| /hbw/store | 14 | Empirical (N < 30) | empirical_quantiles | 21-point quantile table |
| /vgr/pick_up_and_transport | 126 | Empirical (parametric gate failed) | empirical_quantiles | 21-point quantile table |
| /ov/burn | 33 | **Parametric** (passed all gates) | weibull_min | c=0.555, loc=20.78, scale=9.53 |
| /ov/temper | 14 | Empirical (N < 30) | empirical_quantiles | 21-point quantile table |
| /mm/mill | 19 | Empirical (N < 30) | empirical_quantiles | 21-point quantile table |
| /mm/deburr | 25 | Empirical (N < 30) | empirical_quantiles | 21-point quantile table |
| /mm/drill | 7 | Triangular (N < 10) | triang | c=0.978, loc=5.28, scale=10.38 |
| /mm/transport_from_to | 3 | Triangular (N < 10) | triang | c=0.041, loc=11.75, scale=11.30 |
| /sm/sort | 16 | Empirical (N < 30) | empirical_quantiles | 21-point quantile table |
| /sm/transport | 21 | Empirical (N < 30) | empirical_quantiles | 21-point quantile table |
| /wt/pick_up_and_transport | 37 | Empirical (parametric gate failed) | empirical_quantiles | 21-point quantile table |
| /dm/lower | 4 | Triangular (N < 10) | triang | c=0.614, loc=13.81, scale=0.22 |
| /dm/cylindrical_drill | 4 | Triangular (N < 10) | triang | c=0.824, loc=26.91, scale=5.91 |
| /pm/punch_gill | 3 | Triangular (N < 10) | triang | c=0.073, loc=27.45, scale=0.83 |
| /pm/punch_recesses | 5 | Triangular (N < 10) | triang | c=0.482, loc=23.16, scale=0.45 |
| /pm/punch_ribbing | 5 | Triangular (N < 10) | triang | c=0.042, loc=22.83, scale=8.53 |
| /hw/human_review | 24 | Empirical (N < 30) | empirical_quantiles | 21-point quantile table |

**Fitting breakdown:**
- **Parametric (passed all gates):** 1 activity (`/ov/burn` → weibull_min)
- **Empirical quantiles (N ≥ 10, parametric gate failed):** 9 activities
- **Triangular (N < 10):** 10 activities

## 5. Flagged Outliers (Retained)

Outliers were detected using Tukey far fences (k=3 IQR multiplier) but **retained** as they represent real process variability:

| Activity | Flagged Values (seconds) | Notes |
|----------|--------------------------|-------|
| /ov/burn | 218.69 | High CV (0.991); long tail consistent with burning process variability |
| /hbw/store_empty_bucket | 9.30 | Low outlier; possible rapid cycle |
| /hw/human_review | 98.14, 87.84, 72.95 | High CV (1.672); human review times are inherently variable |
| /sm/sort | 47.39 | High CV (0.668); sort variability |
| /sm/transport | 44.47 | Moderate outlier in transport times |
| /mm/mill | 14.66, 14.50, 14.30 | Bimodal pattern (fast ~5s vs slow ~14s) |
| /mm/drill | 5.28 | Low outlier vs cluster at ~15s |

**No data-defect removals were performed.** All flagged values are retained as legitimate process variability.

## 6. Failure Probabilities

| Activity | Failure Count | Total Attempts | Failure Probability |
|----------|--------------|----------------|---------------------|
| /hbw/unload | 2 | 38 | 0.0526 |
| /hbw/store_empty_bucket | 2 | 37 | 0.0541 |
| /vgr/pick_up_and_transport | 1 | 127 | 0.0079 |
| /wt/pick_up_and_transport | 4 | 41 | 0.0976 |
| All other activities | 0 | — | 0.0000 |

**Overall failure rate:** 9 / 461 = **1.95%**

## 7. Resource Assignment Notes

- Each activity maps to exactly one resource per variant (deterministic assignment).
- No resource-specific service time splitting was performed — the extraction plan confirms deterministic resource assignment per activity.
- Activities shared across resources: `/vgr/pick_up_and_transport` (vgr_1, vgr_2), `/ov/burn` (ov_1, ov_2), `/mm/mill` (mm_1, mm_2), `/mm/deburr` (mm_1, mm_2), `/sm/sort` (sm_1, sm_2), `/sm/transport` (sm_1, sm_2), `/wt/pick_up_and_transport` (wt_1, wt_2).

## 8. Data Quality Notes

- **Service time calculation:** `operation_end_time` − `time:timestamp` on `start` lifecycle rows, linked via `identifier:id`.
- **Concurrent activities:** 68.4% of cases have overlapping steps. Service times for concurrent pairs are extracted independently.
- **Early-exit cases:** 24 cases exit before completing all steps. Their completed steps are included in estimation.
- **No censored cases:** No left-censored (initial WIP) or right-censored (window truncation) cases.
