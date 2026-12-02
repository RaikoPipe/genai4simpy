# Durations & Processing Times Report

## 1. Overview

| Metric | Value |
|--------|-------|
| Total activity instances | 461 |
| Unique activities | 20 |
| Unique resources | 15 |
| Duration source | `operation_end_time − time:timestamp` on **start rows** (planned service time, excludes queueing) |
| Overall failure rate | 9/461 = **1.95%** |
| Cases | 38 |

## 2. Activity-Level Processing Times

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|---------|--------------------------|-----------|
| /dm/cylindrical_drill | 4 | 32.00 | 2.95 | 0.09 | 27.73 | 34.50 | triang (min,median,max) | 0.00 |
| /dm/lower | 4 | 16.10 | 2.05 | 0.13 | 14.81 | 19.15 | triang (min,median,max) | 0.00 |
| /hbw/get_empty_bucket | 15 | 40.44 | 5.23 | 0.13 | 34.34 | 52.51 | empirical_quantiles | 0.00 |
| /hbw/store | 14 | 38.95 | 2.82 | 0.07 | 34.98 | 43.41 | empirical_quantiles | 0.00 |
| /hbw/store_empty_bucket | 35 | 38.06 | 6.12 | 0.16 | 9.39 | 45.53 | empirical_quantiles | 0.05 |
| /hbw/unload | 36 | 41.14 | 5.74 | 0.14 | 33.42 | 53.46 | triang (KS-passed) | 0.05 |
| /hw/human_review | 30 | 17.90 | 28.05 | 1.57 | 0.73 | 98.39 | empirical_quantiles | 0.00 |
| /mm/deburr | 25 | 15.68 | 0.92 | 0.06 | 14.81 | 18.42 | empirical_quantiles (pooled) | 0.00 |
| /mm/drill | 7 | 12.21 | 5.62 | 0.46 | 6.12 | 17.42 | triang (min,median,max) | 0.00 |
| /mm/mill | 19 | 8.76 | 4.80 | 0.55 | 5.92 | 15.98 | **resource-specific** | 0.00 |
| /mm/transport_from_to | 3 | 16.62 | 5.61 | 0.34 | 12.99 | 23.82 | triang (min,median,max) | 0.00 |
| /ov/burn | 33 | 35.28 | 22.00 | 0.62 | 9.53 | 219.82 | empirical_quantiles (pooled) | 0.00 |
| /ov/temper | 14 | 53.62 | 1.44 | 0.03 | 51.33 | 55.81 | empirical_quantiles | 0.00 |
| /pm/punch_gill | 3 | 29.65 | 1.94 | 0.07 | 28.28 | 31.86 | triang (min,median,max) | 0.00 |
| /pm/punch_recesses | 5 | 24.74 | 0.71 | 0.03 | 23.93 | 25.89 | triang (min,median,max) | 0.00 |
| /pm/punch_ribbing | 5 | 25.77 | 3.79 | 0.15 | 23.96 | 32.54 | triang (min,median,max) | 0.00 |
| /sm/sort | 16 | 15.64 | 5.90 | 0.38 | 9.96 | 48.49 | empirical_quantiles (pooled) | 0.00 |
| /sm/transport | 21 | 21.12 | 5.50 | 0.26 | 15.15 | 45.29 | **resource-specific** | 0.00 |
| /vgr/pick_up_and_transport | 126 | 39.92 | 10.80 | 0.27 | 12.20 | 55.34 | empirical_quantiles (pooled) | 0.01 |
| /wt/pick_up_and_transport | 37 | 31.09 | 3.30 | 0.11 | 29.18 | 35.31 | **resource-specific** | 0.10 |

## 3. Resource-Specific Splits

Three activities show **statistically significant** resource-level duration differences (Welch's t-test, p<0.05, Cohen's d>0.5):

### 3.1 /mm/mill (SPLIT: mm_1 vs mm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|----------|---|----------|---------|-----|---------|---------|--------------|
| mm_1 | 15 | 6.96 | 2.24 | 0.32 | 5.92 | 14.93 | empirical_quantiles |
| mm_2 | 4 | 15.54 | 0.34 | 0.02 | 15.19 | 15.98 | triang (min,median,max) |

**Test:** Welch's t = −14.29, p < 0.001, Cohen's d = 5.27. **Very large effect.** mm_2 is ~2.2× slower than mm_1.

### 3.2 /wt/pick_up_and_transport (SPLIT: wt_1 vs wt_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution | Failure p |
|----------|---|----------|---------|-----|---------|---------|--------------|-----------|
| wt_1 | 23 | 29.84 | 0.68 | 0.02 | 29.18 | 32.48 | empirical_quantiles | 0.15 |
| wt_2 | 14 | 33.14 | 0.80 | 0.02 | 32.47 | 35.31 | empirical_quantiles | 0.00 |

**Test:** Welch's t = −29.84, p < 0.001, Cohen's d = 8.31. **Extremely large effect.** wt_2 is ~11% slower. All failures (4/27) occur on wt_1.

### 3.3 /sm/transport (SPLIT: sm_1 vs sm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|----------|---|----------|---------|-----|---------|---------|--------------|
| sm_1 | 13 | 24.43 | 7.27 | 0.30 | 19.46 | 45.29 | empirical_quantiles |
| sm_2 | 8 | 15.97 | 0.64 | 0.04 | 15.15 | 17.14 | triang (min,median,max) |

**Test:** Welch's t = 4.24, p = 0.001, Cohen's d = 1.66. **Large effect.** sm_1 is ~53% slower than sm_2.

## 4. Activities Pooled Across Resources

The following activities were tested for resource differences but **pooled** due to insufficient evidence:

| Activity | Resource 1 (mean, n) | Resource 2 (mean, n) | p-value | Cohen's d | Decision |
|----------|---------------------|---------------------|---------|-----------|----------|
| /vgr/pick_up_and_transport | vgr_1: 36.62s (85) | vgr_2: 40.83s (42) | 0.011 | 0.41 | POOL (small effect) |
| /ov/burn | ov_1: 26.79s (21) | ov_2: 47.03s (12) | 0.227 | 0.52 | POOL (not significant) |
| /mm/deburr | mm_1: 14.41s (21) | mm_2: 14.32s (4) | 0.584 | 0.18 | POOL (no difference) |
| /sm/sort | sm_1: 16.92s (10) | sm_2: 9.43s (6) | 0.063 | 0.95 | POOL (borderline, low n) |

## 5. Failure Analysis

| Activity | Attempts | Failures | Failure p | Resources Affected |
|----------|----------|----------|-----------|-------------------|
| /hbw/unload | 38 | 2 | 5.26% | hbw_2 |
| /hbw/store_empty_bucket | 36 | 2 | 5.56% | hbw_2 |
| /wt/pick_up_and_transport | 27 | 4 | 14.81% | wt_1 only |
| /vgr/pick_up_and_transport | 85 | 1 | 1.18% | vgr_1 |
| **Total** | **461** | **9** | **1.95%** | — |

**Note:** All failures on /wt/pick_up_and_transport occur on wt_1 (4/27). wt_2 has zero failures (0/14). Failures are modeled as retry-on-same-resource. Insufficient failure data to fit a separate retry delay distribution.

## 6. Planned vs Actual Duration Comparison

| Activity | Mean Planned (s) | Mean Lifecycle (s) | Difference (s) | Difference (%) |
|----------|-----------------|-------------------|----------------|----------------|
| /dm/cylindrical_drill | 30.82 | 32.00 | +1.18 | +3.8% |
| /dm/lower | 13.93 | 16.10 | +2.17 | +15.6% |
| /hbw/get_empty_bucket | 39.40 | 40.44 | +1.04 | +2.6% |
| /hbw/store | 37.73 | 38.95 | +1.22 | +3.2% |
| /hbw/store_empty_bucket | 36.95 | 38.24 | +1.29 | +3.5% |
| /hbw/unload | 37.78 | 38.97 | +1.19 | +3.2% |
| /hw/human_review | 16.74 | 17.90 | +1.16 | +6.9% |
| /mm/deburr | 14.39 | 15.68 | +1.29 | +9.0% |
| /mm/drill | 11.13 | 12.21 | +1.08 | +9.7% |
| /mm/mill | 7.61 | 8.76 | +1.15 | +15.1% |
| /mm/transport_from_to | 15.67 | 16.62 | +0.95 | +6.1% |
| /ov/burn | 34.15 | 35.28 | +1.13 | +3.3% |
| /ov/temper | 52.69 | 53.62 | +0.93 | +1.8% |
| /pm/punch_gill | 27.75 | 29.65 | +1.90 | +6.8% |
| /pm/punch_recesses | 23.35 | 24.74 | +1.39 | +6.0% |
| /pm/punch_ribbing | 24.75 | 25.77 | +1.02 | +4.1% |
| /sm/sort | 14.11 | 15.64 | +1.53 | +10.8% |
| /sm/transport | 19.87 | 21.12 | +1.25 | +6.3% |
| /vgr/pick_up_and_transport | 38.01 | 40.23 | +2.22 | +5.8% |
| /wt/pick_up_and_transport | 27.32 | 33.69 | +6.37 | +23.3% |

**Observation:** Lifecycle durations (start-to-complete) are consistently longer than planned durations (operation_end_time − start). The difference includes queueing/setup overhead. Planned durations are used as service times in the simulation. The largest discrepancy is /wt/pick_up_and_transport (+23.3%), likely due to mechanical variability.

## 7. Flagged Outliers (Retained)

The following outliers were detected (Tukey far fences, k=3) but **retained** as they represent real process variability:

| Activity | Resource | Outlier Value (s) | Reason for Retention |
|----------|----------|-------------------|---------------------|
| /ov/burn | ov_2 | 219.82 | Real process variability (low n=12, high CV=1.14) |
| /hw/human_review | hw_1 | 98.39 | Human-dependent variability (CV=1.57) |
| /sm/sort | sm_1 | 48.49 | Real variability (CV=0.61) |
| /sm/transport | sm_1 | 45.29 | Real variability (CV=0.30) |
| /vgr/pick_up_and_transport | vgr_1 | 12.20 | Low tail value, real variability |

## 8. Distribution Fitting Summary

| Sample Size Range | Fitting Strategy | Activities |
|-------------------|-----------------|------------|
| n ≥ 30 | Parametric fit (moment/tail gate + bootstrap KS); fallback to empirical_quantiles | /hbw/unload (triang, KS-passed), /vgr/pick_up_and_transport (empirical), /hbw/store_empty_bucket (empirical) |
| 10 ≤ n < 30 | empirical_quantiles (inverse-CDF sampling) | /hbw/get_empty_bucket, /hbw/store, /hw/human_review, /mm/deburr, /mm/mill(mm_1), /ov/burn, /ov/temper, /sm/sort, /sm/transport(sm_1), /wt/pick_up_and_transport(wt_1, wt_2) |
| n < 10 | triang(min, median, max) fallback | /dm/cylindrical_drill, /dm/lower, /mm/drill, /mm/transport_from_to, /mm/mill(mm_2), /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing, /sm/transport(sm_2), /sm/sort(sm_2) |

## 9. Assumptions

1. Service times are extracted from `operation_end_time − time:timestamp` on start rows (planned duration), not from lifecycle start-to-complete intervals.
2. Three activities use resource-specific distributions due to statistically significant duration differences: /mm/mill, /wt/pick_up_and_transport, /sm/transport.
3. Activities without significant resource differences are pooled across resources within the same class.
4. Failures are modeled as retry-on-same-resource with no separate retry delay distribution (insufficient data).
5. Outliers are retained as real process variability unless a documented data defect is identified.
6. Low-sample groups (n<10) use triangular distributions bounded by observed min/median/max.
