# Extraction Plan Report — Fischertechnik Lab B

## 1. Scope and Data Summary

| Property | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` (1,383 rows, 19 columns) |
| Activity instances | 461 (452 success, 9 failure) |
| Cases (workpieces) | 38 (14 complete, 24 early-exit) |
| Activities | 20 distinct |
| Resources | 15 (9 classes, all capacity 1) |
| Variants | 9 |
| Observation window | 5,943.71 s (~99 min) |
| Duration columns | `time:timestamp` (start), `operation_end_time` (end), `planned_operation_time` (planned) |

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | **YES** | Start/end timestamps available for all 461 instances; `planned_operation_time` available for planned-vs-actual comparison. Extract actual service durations per activity-resource combination. |
| **inter-arrival-times-agent** | **YES** | 38 case arrival times available. Use **all 38 cases** (including 3 failure-only cases) — arrivals are real system inputs regardless of downstream outcome. Bursty release pattern (14 bursts, mean 2.7/burst) requires distribution fitting. |
| **quantities-quality-agent** | **YES** | 9 failure outcomes observed across multiple activities. Extract explicit failure probability per activity and retry-delay parameters. Do not defer to manual modeling. |
| **distribution-fitting-agent** | **YES** | Required for all extracted parameters: service times, inter-arrival times, retry delays. Small sample sizes (38 cases, ~25 samples per activity) necessitate careful distribution selection. |

## 3. Processing Time Extraction

### 3.1 Grouping Strategy

**Primary level: Activity × Resource**

The spec assigns deterministic resources to each variant step (e.g., `/vgr/pick_up_and_transport` → `vgr_1` or `vgr_2` depending on variant). Extract durations at the **activity-resource** level first, then evaluate pooling.

**Pooling rules:**
1. **High-volume activities** (≥10 samples at activity-resource level): keep separate.
2. **Low-sample combos** (<5 samples): pool within resource class (e.g., pool `vgr_1` and `vgr_2` durations for `/vgr/pick_up_and_transport` if individual resource samples are too few).
3. **Split only where difference is real**: compare mean and variance between resources within the same activity. Split only if the difference is statistically meaningful (not just noise from small samples).

**Activities expected to need splitting by resource:**
- `/vgr/pick_up_and_transport`: used by both `vgr_1` and `vgr_2` across variants — check if durations differ.
- `/ov/burn`: used by both `ov_1` and `ov_2` — check for differences.
- `/mm/mill`, `/mm/deburr`, `/mm/drill`: used by both `mm_1` and `mm_2` — check for differences.
- `/sm/sort`, `/sm/transport`: used by both `sm_1` and `sm_2` — check for differences.
- `/wt/pick_up_and_transport`: used by both `wt_1` and `wt_2` — check for differences.
- `/hbw/unload`, `/hbw/store`, etc.: used by both `hbw_1` and `hbw_2` — check for differences.

**Activities with single resource (no pooling needed):**
- `/hw/human_review` → `hw_1` only
- `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing` → `pm_1` only
- `/dm/lower`, `/dm/cylindrical_drill` → `dm_2` only
- `/ov/temper` → `ov_1` only

### 3.2 Duration Computation

- **Actual service duration**: `operation_end_time` − `time:timestamp` from the `start` lifecycle transition row only.
- **Planned duration**: Parse `planned_operation_time` (format `"0 days HH:MM:SS"`) to seconds. Extract as a separate dataset for validation/comparison against actual durations.
- **Exclude from processing time extraction**: Failed activity instances (9 total). Use only `lifecycle:state = "success"` rows. Failed instances are handled by the quantities-quality agent for failure probability and retry-delay extraction.

### 3.3 Planned vs. Actual

Extract planned durations as a parallel dataset:
- Group by activity-resource (same grouping as actual durations).
- Compute mean planned duration per group.
- Compare planned vs. actual means and variances for validation.
- Flag activities where planned and actual differ significantly (>20% deviation) for manual review.

## 4. Inter-Arrival Time Extraction

### 4.1 Case Selection

**Use all 38 cases** — including the 3 cases that consist only of failure events (no successful completion). Arrivals represent real system inputs and must be included in the arrival process characterization.

### 4.2 Computation

- **Arrival time per case**: Timestamp of the first `scheduled` transition for `/hbw/unload` (the inferred first activity).
- **Inter-arrival times**: Differences between consecutive case arrival times (sorted chronologically).
- **Expected output**: 37 inter-arrival time observations.

### 4.3 Distribution Characteristics

The release pattern is **bursty** (open release, no WIP cap):
- 14 bursts of 1–9 cases (mean 2.7/burst)
- Burst IAT: mean 2.4 s
- Gap IAT: mean 394.7 s
- Modest completion-triggered lift (1.39× over chance)

**Fitting approach**: The distribution-fitting agent should evaluate:
1. Simple distributions (exponential, gamma, lognormal) on the full 37 IATs.
2. Two-phase/mixture model: burst IATs vs. gap IATs (if simple distributions fit poorly).
3. Document the chosen model and goodness-of-fit statistics.

## 5. Quantities and Quality (Failure/Rework) Extraction

### 5.1 Failure Probability

**Per-activity failure rate**: For each activity, compute:

```
failure_probability = failed_instances / total_instances
```

- Group by activity (not activity-resource, unless evidence shows resource-specific failure rates).
- Use all 461 instances (both success and failure).
- Activities with 0 failures: report as 0 with note on sample size.

**Expected failure points** (from topology report):
- `/hbw/unload`: 2 failures (cases WF_102, WF_104)
- `/vgr/pick_up_and_transport`: 1 failure (case WF_102)
- `/hw/human_review`: 1 failure (case WF_109)
- Additional 5 failures at other activities (to be identified during extraction)

### 5.2 Retry Delay

For each failed instance:
1. Identify the failure event (transition to `failure` state).
2. Find the subsequent retry on the same resource (next `start` transition for the same activity on the same case).
3. Compute **retry delay** = retry start time − failure time.
4. Group retry delays by activity and fit a distribution.

**Assumption**: Failures are modeled as retry-on-same-resource with a delay. If a failed case does not have a retry (case exits after failure), the retry delay is undefined for that instance.

### 5.3 Early Exit (Scrap/Abandonment)

24 cases exit early (before reaching `/hbw/store`). These are **not failures** in the activity sense — they are routing-level early exits already captured in the variant spec (`early_exit_probability` and `early_exit_after` fields). Do not extract these as quality metrics; they are handled by the variant routing probabilities.

## 6. Distribution Fitting Approach

### 6.1 General Strategy

Given small sample sizes (38 cases, ~25 samples per activity on average):

1. **Candidate distributions**: Exponential, Gamma, Lognormal, Weibull, Normal (for symmetric data).
2. **Selection criterion**: AIC/BIC for model comparison; Kolmogorov-Smirnov test for goodness-of-fit (with caution on small samples).
3. **Fallback**: If no distribution fits well (p < 0.05 for all candidates), use the empirical distribution or the best-fitting parametric distribution with a note on poor fit.
4. **Minimum sample threshold**: Require ≥5 observations per group for parametric fitting. Below 5, pool with resource class or use empirical mean ± range.

### 6.2 Parameters to Fit

| Parameter | Samples (est.) | Notes |
|---|---|---|
| Service times per activity-resource | 5–40 per group | Pool low-sample groups within resource class |
| Inter-arrival times | 37 | Bursty pattern; consider mixture model |
| Retry delays | ≤9 | Very small sample; use empirical if <5 |
| Planned durations | Same as actual | For comparison, not simulation input |

### 6.3 Low-Sample Handling

- **<5 samples**: Pool within resource class (e.g., all `vgr` durations for a given activity).
- **1–2 samples**: Use empirical mean only; flag for manual review.
- **0 samples**: Use planned duration as proxy; flag as assumption.

## 7. Cases and Instances to Exclude

| Extraction | Excluded | Reason |
|---|---|---|
| Processing times | 9 failed instances | Failures handled separately by quality agent |
| Processing times | `dm_1` (no instances) | Resource unused in data |
| Inter-arrival times | None | All 38 cases included |
| Failure probability | None | All 461 instances included |
| Retry delay | Failed instances without retry | No retry observed (case exited) |

## 8. Execution Order

1. **durations-processing-times-agent**: Extract actual and planned service durations per activity-resource group.
2. **inter-arrival-times-agent**: Extract 37 inter-arrival times from all 38 case arrivals.
3. **quantities-quality-agent**: Extract failure probabilities per activity and retry delays.
4. **distribution-fitting-agent**: Fit distributions to all extracted parameters; produce final parameter table for simulation.

## 9. Assumptions and Notes

1. **Service duration definition**: Actual service time = `operation_end_time` − `time:timestamp` from the `start` row. This excludes queueing time. Queueing is handled by the control policies (hbw priority, vgr FIFO).
2. **Resource-specific durations**: Start at activity-resource level; pool within resource class only for low-sample combos.
3. **Failure modeling**: All failures modeled as retry-on-same-resource with delay. No separate scrap/rework routing needed beyond what's in the variant spec.
4. **Bursty arrivals**: The inter-arrival distribution may require a mixture or phase-type model to capture burst/gap structure.
5. **Planned durations**: Extracted for validation only; actual durations are used for simulation parameters.
6. **`dm_1`**: No observed activity; excluded from all extractions. If the simulation requires `dm_1` as a resource, its parameters must be provided manually.
