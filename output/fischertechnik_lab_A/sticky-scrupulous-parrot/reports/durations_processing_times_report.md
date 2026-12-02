# Durations & Processing Times Report

## 1. Overview

Service times were extracted from the Fischertechnik Lab A event log (576 rows, 192 activity instances, 18 cases, 20 activities, 15 resources, 9 variants). Service time is defined as `operation_end_time − time:timestamp` on the `start` row for each activity instance.

**Exclusions applied:**
- 8 failed instances (HTTP 418/401) excluded — only successful completions (`lifecycle:state = success`) used.
- 3 right-censored cases excluded: `WF_104_21`, `WF_108_18`, `WF_109_16` (cut by simulation window end).
- 12 early-exit cases: all successfully completed activities included as valid service times.

**Effective sample:** ~184 successful instances from 15 cases (3 complete + 12 early-exit), minus instances from the 3 right-censored cases.

**Unit:** All durations in **seconds**.

## 2. Service Time Summary Table

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 23.99 | 2.86 | 0.12 | 21.97 | 26.02 | triang (min, median, max) | 0.000 |
| /dm/lower | 2 | 14.01 | 0.19 | 0.01 | 13.88 | 14.14 | triang (min, median, max) | 0.000 |
| /hbw/get_empty_bucket | 11 | 37.06 | 5.04 | 0.14 | 30.80 | 48.59 | empirical_quantiles | 0.000 |
| /hbw/store | 3 | 37.98 | 3.95 | 0.10 | 34.64 | 42.34 | triang (min, median, max) | 0.000 |
| /hbw/store_empty_bucket | 12 | 39.17 | 3.85 | 0.10 | 32.64 | 44.87 | empirical_quantiles | 0.143 |
| /hbw/unload | 14 | 39.35 | 5.80 | 0.15 | 32.74 | 52.25 | empirical_quantiles | 0.000 |
| /hw/human_review | 14 | 14.00 | 19.21 | 1.37 | 0.44 | 62.25 | empirical_quantiles | 0.000 |
| /mm/deburr | 9 | 14.46 | — | — | 14.05 | 15.05 | triang (pooled mm_1+mm_2) | 0.000 |
| /mm/drill | 4 | 14.44 | — | — | 5.28 | 20.91 | triang (pooled mm_1+mm_2) | 0.000 |
| /mm/mill | 6 | 6.67 | — | — | 5.05 | 14.44 | triang (pooled mm_1+mm_2) | 0.000 |
| /mm/transport_from_to | 2 | 12.87 | 0.39 | 0.03 | 12.59 | 13.14 | triang (min, median, max) | 0.000 |
| /ov/burn | 12 | 29.58 | — | — | 21.42 | 41.78 | empirical_quantiles | 0.000 |
| /ov/temper | 5 | 51.54 | 0.06 | 0.00 | 51.45 | 51.61 | triang (min, median, max) | 0.000 |
| /pm/punch_gill | 1 | 27.48 | 0.00 | — | 27.48 | 27.48 | constant | 0.000 |
| /pm/punch_recesses | 2 | 23.64 | 0.27 | 0.01 | 23.45 | 23.83 | triang (min, median, max) | 0.000 |
| /pm/punch_ribbing | 2 | 27.39 | 5.41 | 0.20 | 23.56 | 31.22 | triang (min, median, max) | 0.000 |
| /sm/sort | 6 | 50.15 | — | — | 8.36 | 245.70 | triang (pooled sm_1+sm_2) | 0.000 |
| /sm/transport | 9 | 17.52 | — | — | 14.39 | 21.58 | triang (pooled sm_1+sm_2) | 0.000 |
| /vgr/pick_up_and_transport | 49 | 42.07 | — | — | 13.11 | 88.38 | empirical_quantiles | 0.093 |
| /wt/pick_up_and_transport | 14 | 27.38 | — | — | 25.91 | 29.24 | empirical_quantiles | 0.000 |

**Note:** Std/CV marked "—" for pooled activities where the pooled distribution was fitted directly by `draft_activities_spec`. Resource-specific breakdowns are provided below.

## 3. Resource-Specific Breakdowns

### 3.1 /vgr/pick_up_and_transport (Split by Resource)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| vgr_1 | 32 | 42.64 | 15.81 | 0.37 | 13.11 | 88.38 | **norm(μ=42.64, σ=15.56)** | 0.135 |
| vgr_2 | 18 | 40.76 | 3.73 | 0.09 | 35.73 | 45.30 | empirical_quantiles | 0.000 |

**Observation:** vgr_1 (finishing area) shows much higher variability (CV=0.37) than vgr_2 (initial processing, CV=0.09). This reflects diverse transport distances and payloads in the finishing area vs. repetitive initial processing transports. The vgr_1 distribution passed the parametric fitting gate (norm, bootstrap KS p=0.17). A single pooled empirical_quantiles distribution (n=49) is used in the spec because variant definitions already route each step to the correct resource.

### 3.2 /sm/sort (Split by Resource)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| sm_1 | 4 | 11.70 | 2.28 | 0.20 | 8.58 | 13.95 |
| sm_2 | 2 | 127.03 | 167.82 | 1.32 | 8.36 | 245.70 |

**Observation:** Extreme difference between resources. sm_2 has one very long observation (245.70s) that dominates the pooled mean (50.15s). This is flagged as a data quality concern but kept as real variability. The pooled triangular distribution is heavily influenced by this outlier.

### 3.3 /ov/burn (Split by Resource)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| ov_1 | 8 | 27.20 | 5.67 | 0.21 | 21.42 | 36.67 |
| ov_2 | 5 | 34.85 | 5.67 | 0.16 | 26.89 | 41.78 |

**Observation:** ov_2 is ~28% slower than ov_1. Pooled due to small per-resource samples.

### 3.4 /mm/mill (Split by Resource)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| mm_1 | 5 | 5.12 | 0.10 | 0.02 | 5.05 | 5.28 |
| mm_2 | 1 | 14.44 | 0.00 | — | 14.44 | 14.44 |

**Observation:** mm_1 is ~3× faster than mm_2, but only 1 observation on mm_2. Pooled due to insufficient data.

### 3.5 /mm/drill (Split by Resource)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| mm_1 | 1 | 20.91 | 0.00 | — | 20.91 | 20.91 |
| mm_2 | 3 | 12.29 | 6.07 | 0.49 | 5.28 | 16.06 |

**Observation:** Very small samples on both resources. Pooled.

### 3.6 /mm/deburr (Split by Resource)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| mm_1 | 8 | 14.49 | 0.38 | 0.03 | 14.05 | 15.05 |
| mm_2 | 1 | 14.24 | 0.00 | — | 14.24 | 14.24 |

**Observation:** Very consistent on mm_1; only 1 observation on mm_2. Pooled.

### 3.7 /sm/transport (Split by Resource)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| sm_1 | 5 | 19.92 | 1.41 | 0.07 | 18.25 | 21.58 |
| sm_2 | 4 | 14.53 | 0.13 | 0.01 | 14.39 | 14.66 |

**Observation:** sm_1 is ~37% slower than sm_2. Pooled due to small samples.

### 3.8 /wt/pick_up_and_transport (Split by Resource)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| wt_1 | 8 | 26.09 | 0.18 | 0.01 | 25.91 | 26.37 |
| wt_2 | 6 | 29.09 | 0.16 | 0.01 | 28.88 | 29.24 |

**Observation:** Both resources show very low variability (CV < 0.01). wt_2 is ~11% slower. Pooled empirical_quantiles distribution adequate.

## 4. Failure Probabilities

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| /hbw/store_empty_bucket | 15 | 2 | 0.133 (13.3%) |
| /vgr/pick_up_and_transport (vgr_1) | 37 | 5 | 0.135 (13.5%) |
| /vgr/pick_up_and_transport (vgr_2) | 18 | 0 | 0.000 |
| /vgr/pick_up_and_transport (pooled) | 55 | 5 | 0.091 (9.1%) |
| /hbw/unload | 17 | 1 | 0.059 (5.9%) |

All other activities had 0 observed failures in the estimation window.

## 5. Distribution Fitting Summary

The fitting gate applies three checks: moment match, tail match, and bootstrap KS test (B=99). Parametric distributions are only recommended when all checks pass AND n ≥ 30.

| Activity | N | Gate Passed | Recommended | Reason |
|---|---|---|---|---|
| /vgr/pick_up_and_transport (vgr_1) | 32 | ✅ Yes | norm(μ=42.64, σ=15.56) | Only activity passing full gate |
| /hbw/get_empty_bucket | 11 | ❌ n<30 | empirical_quantiles | Fallback: inverse-CDF from quantile table |
| /hbw/store_empty_bucket | 12 | ❌ n<30 | empirical_quantiles | Fallback: inverse-CDF from quantile table |
| /hbw/unload | 14 | ❌ n<30 | empirical_quantiles | Fallback: inverse-CDF from quantile table |
| /hw/human_review | 14 | ❌ n<30 | empirical_quantiles | Fallback: inverse-CDF from quantile table |
| /ov/burn | 12 | ❌ n<30 | empirical_quantiles | Fallback: inverse-CDF from quantile table |
| /wt/pick_up_and_transport | 14 | ❌ n<30 | empirical_quantiles | Fallback: inverse-CDF from quantile table |
| /vgr/pick_up_and_transport (vgr_2) | 18 | ❌ n<30 | empirical_quantiles | Fallback: inverse-CDF from quantile table |
| All others (n<10) | 1–9 | ❌ n<30 | triang or constant | Fallback: triangular(min, median, max) or constant |

## 6. Flagged Outliers (Retained)

The following observations are flagged as statistical outliers but **retained** as real process variability:

| Activity | Resource | Value (s) | Reason |
|---|---|---|---|
| /sm/sort | sm_2 | 245.70 | Extreme value (sm_1 mean = 11.7s). Retained as real variability — possible long sort cycle. |
| /hw/human_review | hw_1 | 62.25 | High review time (median = 3.75s). Retained — human review is inherently variable. |
| /vgr/pick_up_and_transport | vgr_1 | 88.38 | Long transport (mean = 42.6s). Retained — diverse transport tasks. |
| /mm/drill | mm_2 | 5.28 | Short drill time (mm_2 mean = 12.3s). Retained — possible simple drill operation. |

No data-defect removals were performed. All flagged values represent genuine process variability.

## 7. Small Sample Warnings

The following activities have very small samples (n ≤ 3) and use triangular or constant fallbacks:

| Activity | N | Distribution | Caution |
|---|---|---|---|
| /pm/punch_gill | 1 | constant(27.48) | Single observation — no variability modeled |
| /dm/cylindrical_drill | 2 | triang | Very limited data |
| /dm/lower | 2 | triang | Very limited data |
| /hbw/store | 3 | triang | Limited data |
| /mm/transport_from_to | 2 | triang | Very limited data |
| /pm/punch_recesses | 2 | triang | Very limited data |
| /pm/punch_ribbing | 2 | triang | Very limited data |

These distributions should be validated against additional data when available.

## 8. Spec Activities Written

The `activities` section of the simulation spec has been written with 20 activity entries. Each entry includes:
- `name`: Activity identifier
- `eligible_resources`: List of resources that can perform the activity
- `duration`: Recommended distribution with parameters, mean, sample size, and source
- `failure_probability`: Estimated from observed failures / total attempts
- `on_failure`: "retry" for all activities

The `assumptions` section documents resource-specific differences, exclusion criteria, and fitting methodology.
