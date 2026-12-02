# Durations & Processing Times Report

## 1. Overview

| Parameter | Value |
|-----------|-------|
| Total activity instances | 192 |
| Successful completions used for duration estimation | 184 |
| Failed attempts (excluded from durations, used for failure rates) | 8 |
| Cases excluded from estimation | 4 (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) |
| Distinct activities | 20 |
| Duration unit | seconds |
| Duration formula | `operation_end_time − time:timestamp` at `lifecycle:transition = 'start'` |

## 2. Per-Activity Processing Time Statistics

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|---------|--------------------------|-----------|
| /dm/cylindrical_drill | 2 | 23.99 | 2.86 | 0.12 | 21.97 | 26.02 | triang | 0.000 |
| /dm/lower | 2 | 14.01 | 0.19 | 0.01 | 13.88 | 14.14 | triang | 0.000 |
| /hbw/get_empty_bucket | 11 | 37.06 | 5.04 | 0.14 | 30.80 | 48.59 | empirical_quantiles | 0.000 |
| /hbw/store | 3 | 37.98 | 3.95 | 0.10 | 34.64 | 42.34 | triang | 0.000 |
| /hbw/store_empty_bucket | 11 | 38.65 | 3.85 | 0.10 | 32.64 | 44.87 | empirical_quantiles | 0.154 |
| /hbw/unload | 13 | 38.95 | 5.80 | 0.15 | 32.74 | 52.25 | empirical_quantiles | 0.000 |
| /hw/human_review | 14 | 14.00 | 19.21 | 1.37 | 0.44 | 62.25 | empirical_quantiles | 0.000 |
| /mm/deburr | 9 | 14.46 | 0.38 | 0.03 | 14.05 | 15.05 | triang | 0.000 |
| /mm/drill | 4 | 14.44 | 6.07 | 0.49 | 5.28 | 20.91 | triang | 0.000 |
| /mm/mill | 6 | 6.67 | 3.80 | 0.57 | 5.05 | 14.44 | triang | 0.000 |
| /mm/transport_from_to | 2 | 12.87 | 0.39 | 0.03 | 12.59 | 13.14 | triang | 0.000 |
| /ov/burn | 12 | 29.58 | 5.67 | 0.21 | 21.42 | 41.78 | empirical_quantiles | 0.000 |
| /ov/temper | 5 | 51.54 | 0.06 | 0.00 | 51.45 | 51.61 | triang | 0.000 |
| /pm/punch_gill | 1 | 27.48 | 0.00 | — | 27.48 | 27.48 | constant | 0.000 |
| /pm/punch_recesses | 2 | 23.64 | 0.27 | 0.01 | 23.45 | 23.83 | triang | 0.000 |
| /pm/punch_ribbing | 2 | 27.39 | 5.41 | 0.20 | 23.56 | 31.22 | triang | 0.000 |
| /sm/sort | 6 | 50.15 | 95.83 | 1.91 | 8.36 | 245.70 | triang | 0.000 |
| /sm/transport | 9 | 17.52 | 3.01 | 0.17 | 14.39 | 21.58 | triang | 0.000 |
| /vgr/pick_up_and_transport (vgr_1) | 32 | 42.64 | 15.81 | 0.37 | 13.11 | 88.38 | **norm** (μ=42.64, σ=15.56) | 0.135 |
| /vgr/pick_up_and_transport (vgr_2) | 18 | 40.76 | 3.73 | 0.09 | 35.73 | 45.30 | empirical_quantiles | 0.000 |
| /wt/pick_up_and_transport | 14 | 27.38 | 1.55 | 0.06 | 25.91 | 29.24 | empirical_quantiles | 0.000 |

**Note:** `/vgr/pick_up_and_transport` is modeled with **separate distributions per VGR resource** (see Section 4).

## 3. Failure Rates

| Activity | Total Attempts | Failures | Failure Probability |
|----------|---------------|----------|---------------------|
| /hbw/store_empty_bucket | 15 | 2 | 0.133 |
| /vgr/pick_up_and_transport (vgr_1) | 37 | 5 | 0.135 |
| /hbw/unload | 17 | 1 | 0.059 |
| All other activities | — | 0 | 0.000 |

- **8 total failures** observed across all activities (HTTP 418 precondition and 401 auth errors).
- Both failure codes are treated as a **unified retry mechanism**.
- Failed attempt durations are **excluded** from processing time estimation; only successful completions are used.

## 4. VGR Transport Time — Resource-Specific Modeling

Transport times are modeled separately for each VGR resource due to fundamentally different route profiles:

| Resource | N | Mean (s) | Std (s) | CV | Distribution | KS p-value |
|----------|---|----------|---------|-----|--------------|------------|
| vgr_1 | 32 | 42.64 | 15.81 | 0.37 | **norm(μ=42.64, σ=15.56)** | 0.17 (passed) |
| vgr_2 | 18 | 40.76 | 3.73 | 0.09 | empirical_quantiles | N/A |

- **vgr_1** serves longer, varied routes (all subsequent transports after initial pickup). High variance (CV=0.37) reflects diverse route lengths. The normal distribution passed the bootstrap KS test (p=0.17).
- **vgr_2** serves shorter initial routes (first transport from hbw_2). Low variance (CV=0.09) reflects consistent short distances. N=18 is below the parametric threshold (30), so empirical quantiles are used.

## 5. Machine Pair Pooling

Observations are pooled across identical machine pairs for the same activity:

| Activity | Machines Pooled | Combined N |
|----------|----------------|------------|
| /ov/burn | ov_1, ov_2 | 12 |
| /mm/mill | mm_1, mm_2 | 6 |
| /mm/drill | mm_1, mm_2 | 4 |
| /mm/deburr | mm_1, mm_2 | 9 |
| /wt/pick_up_and_transport | wt_1, wt_2 | 14 |
| /sm/sort | sm_1, sm_2 | 6 |
| /sm/transport | sm_1, sm_2 | 9 |

**Note on /sm/sort:** sm_1 (n=4, mean=11.70s) and sm_2 (n=2, mean=127.03s) show dramatically different means. The pooled distribution is dominated by one extreme observation at 245.7s on sm_2. This is retained as real variability but flagged for sensitivity analysis.

## 6. Flagged Outliers (Retained)

The following observations are flagged as statistical outliers but **retained** as real process variability:

| Activity | Value (s) | Reason |
|----------|-----------|--------|
| /sm/sort | 245.70 | Far exceeds other sort times (next highest: 13.95s). Retained as real variability — possible jam or unusual workpiece. |
| /hw/human_review | 62.25 | Far exceeds median (3.75s). Retained — human review times are inherently variable. |
| /vgr/pick_up_and_transport (vgr_1) | 88.38 | Upper tail of vgr_1 distribution. Retained — reflects longest route. |
| /vgr/pick_up_and_transport (vgr_1) | 13.11 | Lower tail of vgr_1 distribution. Retained — reflects shortest route. |

## 7. Distribution Fitting Summary

| Distribution Type | Activities Using It | Reason |
|-------------------|---------------------|--------|
| **norm** | /vgr/pick_up_and_transport (vgr_1) | Only activity with N≥30 that passed bootstrap KS test |
| **empirical_quantiles** | /hbw/get_empty_bucket, /hbw/store_empty_bucket, /hbw/unload, /hw/human_review, /ov/burn, /vgr/pick_up_and_transport (vgr_2), /wt/pick_up_and_transport | N < 30; parametric fits failed moment/tail gate or bootstrap KS |
| **triang** | /dm/cylindrical_drill, /dm/lower, /hbw/store, /mm/deburr, /mm/drill, /mm/mill, /mm/transport_from_to, /ov/temper, /pm/punch_recesses, /pm/punch_ribbing, /sm/sort, /sm/transport | N < 10; triangular(min, median, max) fallback |
| **constant** | /pm/punch_gill | N = 1; single observation |

## 8. Data Quality Notes

1. **Excluded cases:** WF_104_21, WF_108_18, WF_109_16 (right-censored at window end) and WF_1107_17 (incomplete interior) are excluded from all duration estimation.
2. **No data-defect removals:** No outliers were removed. All flagged values are retained as real process variability.
3. **Small sample sizes:** 14 of 20 activities have N < 10. Distribution fits carry high uncertainty and should be validated with additional data.
4. **Duration computation:** All durations computed from `operation_end_time − time:timestamp` at `lifecycle:transition = 'start'` (start-transition events only).
