# Extraction Plan Report — Fischertechnik Lab

## 1. Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **YES** | Start/end timestamps available for all 461 activity instances; planned durations available in `planned_operation_time` |
| inter-arrival-times-agent | **YES** | 38 cases with clear start events (`/hbw/unload` scheduled); bursty arrival pattern confirmed |
| quantities-quality-agent | **NO** | No quantity or quality columns in cleaned data; quality signal (success/failure) handled via failure probability extraction |
| distribution-fitting-agent | **YES** | Required to fit distributions to extracted durations and inter-arrival times |

## 2. Processing Time Extraction

### 2.1 Grouping Strategy

**Primary grouping**: activity-resource level.

- Each of the 20 activities is assigned to specific resources in the spec (e.g., `/ov/burn` → `ov_1` or `ov_2` depending on variant).
- Extract actual service duration as `operation_end_time − time:timestamp(start_row)` per instance.
- **High-volume activities requiring resource-level split check**:
  - `/vgr/pick_up_and_transport`: ~127 instances across `vgr_1` and `vgr_2`. Split by resource if duration differs measurably (e.g., transport distances differ between Line 1 and Line 2).
  - `/hbw/unload`, `/hbw/store`, `/hbw/store_empty_bucket`, `/hbw/get_empty_bucket`: ~104 instances across `hbw_1` and `hbw_2`. Split by resource (hbw_1 handles storage, hbw_2 handles loading — likely different durations).
  - `/mm/mill`, `/mm/deburr`, `/mm/drill`: ~54 instances across `mm_1` and `mm_2`. Pool within resource class unless variant-specific operations show different durations.
  - `/ov/burn`, `/ov/temper`: ~47 instances across `ov_1` and `ov_2`. Pool within resource class.
  - `/wt/pick_up_and_transport`: ~41 instances across `wt_1` and `wt_2`. Pool within resource class.
  - `/sm/sort`, `/sm/transport`: ~37 instances across `sm_1` and `sm_2`. Pool within resource class.
  - `/hw/human_review`: 30 instances on `hw_1` only. No split needed.
  - `/pm/punch_*`: ~13 instances on `pm_1` only. No split needed.
  - `/dm/lower`, `/dm/cylindrical_drill`: ~8 instances on `dm_2` only. No split needed.

**Low-sample pooling rule**: When an activity-resource combo has fewer than 5 instances, pool within the resource class (e.g., `mm_1` and `mm_2` durations for `/mm/mill` are pooled if each resource has <5 instances of that activity). This applies to:
- `/pm/punch_recesses` (pm_1), `/pm/punch_gill` (pm_1), `/pm/punch_ribbing` (pm_1): pool all pm activities if individual counts are low
- `/dm/lower` (dm_2), `/dm/cylindrical_drill` (dm_2): pool all dm activities

### 2.2 Planned vs. Actual Durations

Extract **two parallel sets** of durations:
1. **Actual durations**: computed from `operation_end_time − start_timestamp`
2. **Planned durations**: parsed from `planned_operation_time` ("0 days HH:MM:SS" → seconds)

Planned durations serve as:
- Validation benchmark for actual durations
- Fallback parameters if actual data is too sparse for distribution fitting
- Sensitivity analysis inputs

### 2.3 Cases to Exclude from Duration Estimation

- **Failed instances (9 total)**: Exclude from duration estimation. Failed activities may have truncated or abnormal durations that bias the distribution. Use these only for failure probability extraction.
- **No right/left censored cases**: All 24 incomplete cases are genuine early exits terminating well inside the observation window. Their completed activity instances are included in duration estimation.

### 2.4 Concurrent Steps

Concurrent step pairs (from spec) are extracted independently:
1. `/hbw/store_empty_bucket` || `/ov/burn`
2. `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`
3. `/hbw/get_empty_bucket` || `/vgr/pick_up_and_transport`

Each activity in a concurrent pair has its own duration distribution. No special handling needed — they are separate activity instances with separate start/end times.

## 3. Inter-Arrival Time Extraction

### 3.1 Scope

- **All 38 cases** included, including the 3 failure-only cases (WF_102 cases that failed at `/hbw/unload`, WF_104 cases that failed at `/hbw/unload`). These are genuine system arrivals, not artifacts.
- Case start time = `time:timestamp` of the `scheduled` event for `/hbw/unload` (first activity for all variants).

### 3.2 Bursty Arrival Model

The topology report confirms bursty arrivals:
- **Burst size**: mean 2.7 cases per burst
- **Within-burst IAT**: mean 2.4 s
- **Gap IAT (between bursts)**: mean 394.7 s

Extraction approach:
1. Compute all 37 inter-arrival times between consecutive case starts.
2. Identify bursts using a threshold (e.g., IAT < 60 s = within burst; IAT ≥ 60 s = gap between bursts).
3. Extract three distributions:
   - **Burst size distribution**: count of cases per burst
   - **Within-burst IAT distribution**: inter-arrival times within identified bursts
   - **Gap IAT distribution**: inter-arrival times between bursts

### 3.3 Variant Mix

Extract variant probabilities from the 38-case mix:

| Variant | Cases | Probability |
|---|---|---|
| WF_101 | 6 | 0.158 |
| WF_102 | 5 | 0.132 |
| WF_103 | 5 | 0.132 |
| WF_104 | 5 | 0.132 |
| WF_105 | 4 | 0.105 |
| WF_108 | 3 | 0.079 |
| WF_109 | 4 | 0.105 |
| WF_1106 | 4 | 0.105 |
| WF_1107 | 2 | 0.053 |

## 4. Failure Probability Extraction

### 4.1 Overall Failure Rate

- 9 failures out of 461 activity instances = **2.0% overall failure rate**

### 4.2 Per-Activity Failure Probabilities

Extract failure counts per activity from the 9 failed instances:
- Failures observed in: WF_102 (3), WF_104 (4), WF_109 (1), WF_1107 (1)
- Activities with failures: `/hbw/unload` (step-0 failures in WF_102, WF_104), `/vgr/pick_up_and_transport` (WF_102), and others

For activities with 0 observed failures, use the overall 2.0% rate as a conservative estimate, or flag for manual review.

### 4.3 Failure Handling

- **No retry patterns observed**: Failed cases terminate without retry. Model failures as early exits (case removal from system).
- **No retry-delay extraction needed**: Since failures result in case termination, not rework loops.
- **Early exit probabilities** are already in the spec per variant.

## 5. Distribution Fitting Strategy

### 5.1 Duration Distributions

For each activity-resource group:
1. Compute summary statistics (mean, std, min, max, n).
2. Fit candidate distributions: Exponential, Lognormal, Gamma, Weibull.
3. Select best fit using AIC/BIC and Kolmogorov-Smirnov test.
4. For groups with n < 5, use the resource-class pooled distribution or the planned duration as a fixed value.

### 5.2 Inter-Arrival Distributions

- **Within-burst IAT**: Fit to short inter-arrival times (< 60 s). Likely Exponential or Uniform.
- **Gap IAT**: Fit to long inter-arrival times (≥ 60 s). Likely Exponential or Lognormal.
- **Burst size**: Fit to integer counts. Likely Poisson or Geometric.

### 5.3 Low-Sample Handling

- Groups with n < 5: Use pooled resource-class distribution.
- Groups with n < 3: Use planned duration as fixed value (deterministic).
- Always report sample size and confidence in the fitted parameters.

## 6. Edge Cases and Assumptions

1. **WF_103 and WF_109 have no complete cases**: Use partial sequences for duration estimation. Activities that appear in these variants' partial sequences are included in duration extraction.
2. **WF_102_16 (single-event truncation artifact)**: Excluded from all estimation per topology report.
3. **Duplicate `operation_end_time` values (2 out of 1,383)**: Coincidental timestamp collisions; no impact on instance identification.
4. **Planned duration parsing**: Handle "0 days HH:MM:SS" format robustly. Some planned durations may be 0 or very short for transport steps.
5. **Extraneous waiting**: All non-hbw/vgr resources show 100% extraneous waiting (hand-off delays). These are not resource contention and should not be included in service time distributions. Service time = `operation_end_time − start_timestamp` only.
6. **hbw priority queue**: Does not affect duration extraction, but affects queue discipline in simulation. Already captured in spec.

## 7. Output Artifacts

The extraction phase will produce:

1. **Duration parameters**: Per activity-resource group, with fitted distribution type and parameters.
2. **Planned duration parameters**: Per activity, parsed from `planned_operation_time`.
3. **Arrival parameters**: Burst size distribution, within-burst IAT distribution, gap IAT distribution.
4. **Variant mix**: Probability distribution over 9 variants.
5. **Failure parameters**: Per-activity failure probability and early exit probabilities per variant.
6. **Quality report**: Sample sizes, fit quality metrics, and flags for low-confidence estimates.
