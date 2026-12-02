# Extraction Plan Report

## 1. Scope and Data Summary

| Property | Value |
|---|---|
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Complete cases | 13 |
| Incomplete (early exit) cases | 24 |
| Success outcomes | 374 |
| Failure outcomes | 5 |
| Observation window | ~5,462 s |
| Distinct activities | 21 |
| Product variants | 9 |

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | **Yes** | Service times computable from `start` → `complete` lifecycle rows (379 instances, 374 successful). Core parameter for all activities. |
| **inter-arrival-times-agent** | **Yes** | Bursty open arrivals confirmed (12 bursts, mean burst size 3.1, gap IAT ~419 s). Need IAT distribution for simulation input. |
| **quantities-quality-agent** | **No** | No quantity or quality measurement columns exist in the log. Failure outcomes are captured via `lifecycle:state` (success/failure) and handled by the durations agent as failure probabilities. |
| **distribution-fitting-agent** | **Yes** | Required to fit distributions to extracted service times and inter-arrival times. Small sample sizes per activity require careful distribution selection. |

## 3. Service Time Extraction Plan

### 3.1 Grouping Strategy

**Primary grouping: per activity name** (`concept:name`).

Most activities are executed by a single dedicated resource (e.g., `/ov/burn` → `ov_1` or `ov_2` depending on variant, `/mm/mill` → `mm_1`). However, the following activities require **per-activity × resource** grouping because they span multiple resources with potentially different service characteristics:

| Activity | Resources | Reason |
|---|---|---|
| `/vgr/pick_up_and_transport` | `vgr_1`, `vgr_2` | Used across both shop floors; transport distances may differ |
| `/hbw/unload` | `hbw_2` only | Single resource, group by activity |
| `/hbw/store` | `hbw_1` only | Single resource, group by activity |
| `/hbw/store_empty_bucket` | `hbw_2` only | Single resource, group by activity |
| `/hbw/get_empty_bucket` | `hbw_1` only | Single resource, group by activity |

For `/vgr/pick_up_and_transport`, extract service times separately for `vgr_1` and `vgr_2` due to different transport distances between shop floors.

### 3.2 Service Time Calculation

```
service_time = operation_end_time − time:timestamp (on 'start' row)
```

Only use rows where `lifecycle:transition == 'start'` paired with the matching `identifier:id` row where `lifecycle:transition == 'complete'`.

### 3.3 Cases to Exclude

1. **Failed activity instances** (`lifecycle:state == 'failure'`): 5 instances. Exclude from service time estimation. These represent pre-condition failures (HTTP 418) or authorization failures (HTTP 401), not genuine processing times.
2. **Retries**: Failed operations that are retried appear as new activity instances. Include retry instances in service time estimation if they complete successfully, as they represent actual processing attempts.
3. **Early exit cases**: Do NOT exclude early exit cases from service time extraction. Their completed activity instances have valid service times. Early exits affect routing/variant-mix estimation, not service times.

### 3.4 Failure Probability Extraction

Extract per-activity failure rates from the 5 failure events:
- Count total attempts per activity (including retries)
- Count failures per activity
- Compute empirical failure probability = failures / total attempts

Note: With only 5 failures across 379 instances, failure probabilities will have high variance. Report point estimates with confidence intervals.

## 4. Inter-Arrival Time Extraction Plan

### 4.1 Arrival Definition

Arrivals are defined as the `scheduled` timestamp of the first activity (`/hbw/unload`) for each case.

### 4.2 Extraction Method

1. Extract `time:timestamp` from `scheduled` rows of `/hbw/unload` for all 37 cases
2. Sort by timestamp
3. Compute inter-arrival times as consecutive differences
4. Identify burst structure: group arrivals within burst IAT threshold (~2 s) vs gap IAT threshold (~419 s)

### 4.3 Distribution Fitting Targets

- **Burst size**: Distribution of cases per burst (observed mean ~3.1)
- **Burst IAT**: Distribution of inter-arrival times within bursts (observed mean ~2 s)
- **Gap IAT**: Distribution of inter-burst gaps (observed mean ~419 s)

Model as a compound process: number of bursts follows a Poisson-like process with gap IAT, and each burst contains a random number of cases with burst IAT spacing.

## 5. Distribution Fitting Plan

### 5.1 Service Time Distributions

For each activity (or activity × resource group):
1. Collect all successful service times
2. Assess sample size:
   - **n ≥ 20**: Fit multiple candidate distributions (Exponential, Weibull, Lognormal, Normal) and select via AIC/BIC
   - **10 ≤ n < 20**: Fit Exponential and Weibull only; prefer simpler distributions
   - **n < 10**: Report empirical mean and coefficient of variation; recommend Exponential as default with caution
3. Report fitted parameters, goodness-of-fit statistics, and sample size

### 5.2 Inter-Arrival Time Distributions

1. **Gap IAT**: Fit Exponential and Weibull to inter-burst gaps (n = 11 gaps for 12 bursts)
2. **Burst IAT**: Fit Exponential to within-burst spacing (small n, may use fixed value)
3. **Burst size**: Fit Poisson or Geometric to burst sizes (n = 12 bursts)

### 5.3 Small Sample Handling

Many activities have fewer than 10 observations per variant. Strategy:
- Pool observations across variants for activities with consistent behavior (e.g., `/hbw/unload`, `/hbw/store`)
- Keep variant-specific estimates only where evidence suggests different distributions
- Flag all estimates with n < 15 as "low confidence"

## 6. Parameters to Skip and Why

| Parameter | Skip? | Reason |
|---|---|---|
| Queueing times | Yes | Derived from service times + arrival process + queue discipline; not directly extracted |
| Waiting times | Yes | Extraneous waiting (hand-off delays) is structural, not stochastic; modelled via concurrency logic |
| Resource utilization | Yes | Emergent property of the simulation, not an input parameter |
| Variant probabilities | Partial | Use complete-case probabilities for routing; use all-case probabilities for arrival mix. Already estimated in topology report. |
| Early exit probabilities | No extraction needed | Already estimated in topology report from case-level outcomes |

## 7. Execution Order

1. **durations-processing-times-agent**: Extract service times per activity (and per resource for `/vgr/pick_up_and_transport`), compute failure probabilities
2. **inter-arrival-times-agent**: Extract arrival timestamps, compute IATs, identify burst structure
3. **distribution-fitting-agent**: Fit distributions to all extracted service times and IATs, report parameters and confidence levels

## 8. Risk Notes

- **Small samples**: 37 cases across 21 activities and 9 variants yields very few observations per activity-variant combination. Distribution fitting will be uncertain.
- **Failure data**: Only 5 failures total; failure probability estimates are unreliable. Consider treating failures as rare events with fixed low probability.
- **WF_104**: No complete cases; service times for late-stage activities in this variant are unavailable.
- **Burst structure**: Only 12 bursts observed; gap IAT distribution is based on 11 data points.
