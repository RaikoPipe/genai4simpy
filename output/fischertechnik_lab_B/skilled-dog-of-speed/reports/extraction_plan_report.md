# Extraction Plan Report — Fischertechnik Lab B

## 1. Overview

This plan specifies the parameter extractions required for Phase 4 (simulation model parameterization) based on the cleaned event log (1,383 rows, 461 activity instances, 38 cases, 99-minute observation window).

## 2. Extraction Scope

| Parameter | Needed? | Source Columns | Notes |
|---|---|---|---|
| Service times per activity | ✅ Yes | `time:timestamp` (start row), `operation_end_time` | 20 activities, 452 successful instances |
| Failure probabilities per activity | ✅ Yes | `lifecycle:state`, `response_status_code` | 9 failures (1.95%); already partially characterized |
| Inter-arrival times | ✅ Yes | `time:timestamp` on `scheduled` rows of `/hbw/unload` | 38 releases, bursty pattern |
| Quantity statistics | ❌ No | — | No quantity/batch columns in log |
| Quality statistics | ⚠️ Partial | `lifecycle:state` | Derived from failure/early exit analysis; no separate yield metrics |
| Distribution fitting | ✅ Yes | All extracted durations and IATs | Small samples; may require pooling |

## 3. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | ✅ YES | Primary extraction: service time distributions for all 20 activities. Start and end timestamps available for every instance. |
| **inter-arrival-times-agent** | ✅ YES | Required: characterize bursty arrival process (38 releases, burst/gap structure identified). |
| **quantities-quality-agent** | ❌ NO | No quantity columns exist in the log. Quality is captured via failure states and early exits, which are already characterized in the topology report. |
| **distribution-fitting-agent** | ✅ YES | Required: review and finalize all fitted distributions. Small sample sizes (38 cases) necessitate careful distribution selection and potential pooling. |

**Execution order:**
1. `durations-processing-times-agent` — extract raw service times
2. `inter-arrival-times-agent` — extract raw inter-arrival times
3. `distribution-fitting-agent` — fit and validate distributions for both service times and IATs

## 4. Service Time Extraction Plan

### 4.1 Grouping Strategy

**Group by activity name** (not activity × resource), with the following rationale:

- Most activities map to a single resource (e.g., `/mm/mill` → mm_1 or mm_2 depending on variant).
- Shared activities that run on multiple resources of the same class (e.g., `/vgr/pick_up_and_transport` on vgr_1 and vgr_2, `/ov/burn` on ov_1 and ov_2) are assumed to have similar service time distributions because resources within a class are functionally identical machines.
- Given the small sample size (38 cases), splitting by resource would yield too few observations per group for reliable distribution fitting.

**Exception — resource-specific splitting only if warranted:** If the distribution-fitting-agent finds statistically significant differences between resource instances of the same activity (e.g., vgr_1 vs vgr_2), it may recommend separate distributions. This is a post-hoc decision, not the default grouping.

### 4.2 Calculation Method

Service time = `operation_end_time` − `time:timestamp` on the `start` lifecycle row.

This excludes queueing time (which is captured in `complete_service_time` but is not the processing duration).

### 4.3 Cases to Exclude

| Exclusion | Reason |
|---|---|
| Failed instances (9 total, 1.95%) | Failed operations may have truncated or anomalous durations; exclude from service time estimation. Failure probabilities are extracted separately. |
| Incomplete interior cases (24 cases) | These are genuine early exits (scrap/rejection). Include their completed activity durations in service time estimation — the activities they did complete were performed normally. |
| Right-censored instances | None (0 cases cut by window end). |
| Left-censored instances | None (0 cases started before window). |

### 4.4 Reference Durations

The `planned_operation_time` column provides nominal planned durations for each activity. These serve as:
- Sanity checks for extracted service times
- Potential deterministic fallbacks if sample sizes are too small for distribution fitting

### 4.5 Activities Requiring Extraction

All 20 unique activities observed in the log:

| # | Activity | Resource(s) | Est. Observations |
|---|---|---|---|
| 1 | `/hbw/unload` | hbw_2 | ~38 |
| 2 | `/hbw/store_empty_bucket` | hbw_1, hbw_2 | ~30 |
| 3 | `/hbw/get_empty_bucket` | hbw_1 | ~14 |
| 4 | `/hbw/store` | hbw_1 | ~14 |
| 5 | `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | ~100+ (most frequent) |
| 6 | `/ov/burn` | ov_1, ov_2 | ~35 |
| 7 | `/ov/temper` | ov_1 | ~10 |
| 8 | `/wt/pick_up_and_transport` | wt_1, wt_2 | ~30 |
| 9 | `/mm/mill` | mm_1, mm_2 | ~15 |
| 10 | `/mm/deburr` | mm_1, mm_2 | ~20 |
| 11 | `/mm/drill` | mm_2 | ~5 |
| 12 | `/mm/transport_from_to` | mm_1 | ~2 |
| 13 | `/sm/sort` | sm_1, sm_2 | ~10 |
| 14 | `/sm/transport` | sm_1, sm_2 | ~10 |
| 15 | `/dm/lower` | dm_2 | ~2 |
| 16 | `/dm/cylindrical_drill` | dm_2 | ~2 |
| 17 | `/pm/punch_recesses` | pm_1 | ~1 |
| 18 | `/pm/punch_gill` | pm_1 | ~2 |
| 19 | `/pm/punch_ribbing` | pm_1 | ~2 |
| 20 | `/hw/human_review` | hw_1 | ~30 |

**Low-sample warning:** Activities 12, 15, 16, 17, 18, 19 have ≤2 observations. The distribution-fitting-agent should consider pooling with similar activities or using the planned duration as a deterministic value.

## 5. Failure Probability Extraction

### 5.1 Method

Failure probabilities are derived from the `lifecycle:state` column on `complete` rows:
- `success` → successful completion
- `failure` → failed operation

### 5.2 Grouping

**Per-activity failure rates**, not per activity × resource. This provides:
- Overall failure rate per activity type
- Context for early exit probabilities (which are already characterized in the topology report)

### 5.3 Integration with Early Exits

Early exit probabilities (already in the topology report) capture case-level abandonment. Activity-level failure rates capture operation-level errors. Both are needed:
- **Activity failure rate**: P(failure | activity attempted) — used for retry logic or scrap at the operation level
- **Early exit probability**: P(case exits | reaches step N) — used for routing/flow control

The 9 failed instances correspond to specific activities. Map these to activity-level failure rates.

## 6. Inter-Arrival Time Extraction

### 6.1 Source

Extract from `time:timestamp` of `scheduled` lifecycle events for the first activity `/hbw/unload`. This identifies the 38 case release times.

### 6.2 Characterization

Based on the topology report findings:
- **Two-regime process**: bursts of ~2.7 cases (IAT ~2.4s) separated by gaps (~395s)
- **Not completion-triggered**: modest lift (23.7% within 30s of completion) is insufficient to conclude dependency
- **Open system**: model as an external arrival stream

### 6.3 Extraction Requirements

1. **Burst IATs**: Inter-arrival times within bursts (expected: short, ~2.4s mean)
2. **Gap IATs**: Inter-arrival times between bursts (expected: long, ~395s mean)
3. **Burst sizes**: Number of cases per burst (expected: mean ~2.7)
4. **Burst detection**: Algorithm to identify burst boundaries (e.g., IAT threshold)

The distribution-fitting-agent will fit appropriate distributions to each regime.

## 7. Distribution Fitting Plan

### 7.1 Scope

The distribution-fitting-agent will:
1. Fit candidate distributions to all extracted service times (per activity)
2. Fit candidate distributions to burst IATs, gap IATs, and burst sizes
3. Select the best-fitting distribution using goodness-of-fit tests (KS, AD, or AIC/BIC given small samples)
4. Flag activities with insufficient data for reliable fitting

### 7.2 Small Sample Handling

Given 38 cases and 20 activities, many activities have fewer than 10 observations. Strategy:

| Sample Size | Strategy |
|---|---|
| ≥10 observations | Fit parametric distributions (exponential, lognormal, gamma, Weibull); select via goodness-of-fit |
| 5–9 observations | Fit distributions but flag as low-confidence; consider pooling with similar activities |
| <5 observations | Use planned duration as deterministic value; or pool with functionally similar activities (e.g., all `/pm/*` activities) |

### 7.3 Pooling Candidates

Activities that may be pooled if individual samples are too small:
- **Punching activities**: `/pm/punch_recesses`, `/pm/punch_gill`, `/pm/punch_ribbing` (all on pm_1, similar mechanical operation)
- **Drilling activities**: `/mm/drill`, `/dm/cylindrical_drill` (both drilling operations)
- **Transport activities**: `/sm/transport`, `/mm/transport_from_to` (both short transport steps)

Pooling decisions are made by the distribution-fitting-agent based on statistical similarity of observed durations.

## 8. Summary of Decisions

| Decision | Rationale |
|---|---|
| Group service times by activity (not activity × resource) | Small samples; same-class resources are functionally identical |
| Exclude failed instances from service time estimation | Failed durations may be truncated/anomalous |
| Include completed activities from early-exit cases | Those activities were performed normally before exit |
| Skip quantities-quality-agent | No quantity columns in log; quality captured via failures/early exits |
| Model arrivals as two-regime bursty process | Evidence from topology report (burst size ~2.7, gap ~395s) |
| Use planned durations as fallback for low-sample activities | 6 activities have ≤2 observations |
| Consider pooling similar activities | Punching, drilling, and transport activities are candidates |

## 9. Deliverables for Phase 4

| Deliverable | Source Agent |
|---|---|
| Service time distributions per activity (20 activities) | durations-processing-times-agent → distribution-fitting-agent |
| Failure probabilities per activity | durations-processing-times-agent (derived from lifecycle:state) |
| Inter-arrival time distributions (burst IAT, gap IAT, burst size) | inter-arrival-times-agent → distribution-fitting-agent |
| Final distribution selection report | distribution-fitting-agent |
