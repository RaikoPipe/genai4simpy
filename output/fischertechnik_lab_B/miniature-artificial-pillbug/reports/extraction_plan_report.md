# Extraction Plan Report — Fischertechnik Lab B (Miniature Artificial Pillbug)

## 1. Overview

This plan specifies which parameter extractions are required for simulation model calibration, based on the column mapping report, topology report, and process specification.

| Parameter Type | Needed | Sub-Agent |
|---|---|---|
| Service times (durations) | ✅ Yes | `durations-processing-times-agent` |
| Arrival process | ✅ Yes | `inter-arrival-times-agent` |
| Quantities / Quality | ❌ No | `quantities-quality-agent` |
| Distribution fitting | ✅ Yes | `distribution-fitting-agent` |

---

## 2. Service Time Extraction (`durations-processing-times-agent`)

### 2.1 Data Availability

- **Start timestamp**: `time:timestamp` on `lifecycle:transition = start`
- **End timestamp**: `operation_end_time` (or `time:timestamp` on `lifecycle:transition = complete`)
- **Instance link**: `identifier:id` joins start and complete rows
- **Total activity instances**: 461 (across 20 distinct activities, 38 cases)

### 2.2 Grouping Strategy

Group service times **per activity name** (not per activity × resource), with the following rationale:

- **Activities on a single resource** (13 of 20): No ambiguity. Examples: `/hbw/unload` (hbw_2 only), `/hw/human_review` (hw_1 only), `/pm/punch_gill` (pm_1 only).
- **Activities on multiple resources** (7 of 20): Pool across resources because (a) sample sizes per resource are very small (often ≤5 observations), (b) the topology report shows no evidence of resource-specific service time differences, and (c) the same activity name represents the same physical operation regardless of station. These activities are:

| Activity | Resources | Pool? |
|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | ✅ Pool |
| `/ov/burn` | ov_1, ov_2 | ✅ Pool |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | ✅ Pool |
| `/mm/mill` | mm_1, mm_2 | ✅ Pool |
| `/mm/deburr` | mm_1, mm_2 | ✅ Pool |
| `/sm/sort` | sm_1, sm_2 | ✅ Pool |
| `/sm/transport` | sm_1, sm_2 | ✅ Pool |

### 2.3 Cases to Exclude

- **9 failed activity instances** (`lifecycle:state = failure`): Exclude from service time estimation. Failures may have truncated or anomalous durations that do not represent normal processing.
- **24 early-exit cases**: **Include** in service time estimation. Early exits are genuine process outcomes (scrap/abandonment), not window truncation. All completed steps within these cases have valid service times.
- **No censored observations**: All activity instances that started also completed (either success or failure). No right-censored durations.

### 2.4 Reference Durations

The `planned_operation_time` column provides nominal planned durations for each activity instance. Use these as sanity checks against extracted empirical distributions.

### 2.5 Expected Sample Sizes

With 461 instances across 20 activities, average sample size is ~23 per activity. Some rare variant-specific activities (e.g., `/pm/punch_gill`, `/dm/cylindrical_drill`, `/mm/transport_from_to`) may have fewer than 10 observations. Distribution fitting for these will be constrained.

---

## 3. Arrival Process Extraction (`inter-arrival-times-agent`)

### 3.1 Data Availability

- **Case release times**: First `time:timestamp` per `case` (i.e., the `/hbw/unload` start time for each case)
- **Total cases**: 38
- **Time span**: ~99 minutes (5,944 s)

### 3.2 Arrival Pattern

The topology report identifies a **bursty open arrival** process:

- **14 bursts** of case releases
- **Mean burst size**: 2.7 cases
- **Burst IAT** (within-burst): mean 2.4 s
- **Gap IAT** (between-bursts): mean 394.7 s
- **No WIP cap**: WIP at release ranges from 0 to 8
- **Not completion-triggered**: Only 2.6% of releases within 5 s of a completion

### 3.3 Extraction Approach

Extract two sets of inter-arrival times:
1. **Within-burst IATs**: Short intervals between cases in the same burst (mean ~2.4 s). Model as a short fixed delay or exponential with small mean.
2. **Between-burst gaps**: Long intervals between bursts (mean ~394.7 s). Fit a distribution (likely exponential or lognormal) to these gaps.

This two-phase model (burst generation → within-burst releases) captures the observed release pattern more accurately than a single inter-arrival distribution.

### 3.4 Variant Mix

Extract the empirical variant mix from the 38 released cases:

| Variant | Count | Probability |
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

Use these as the variant routing probabilities in the simulation.

---

## 4. Quantities / Quality (`quantities-quality-agent`)

### 4.1 Decision: NOT DEPLOYED

**Reason**: No quantity or quality measurement columns exist in the cleaned event log.

- **Quantities**: Each case represents a single workpiece. No batch sizes, lot quantities, or throughput counts are recorded.
- **Quality**: Quality outcomes are implicitly captured through:
  - `lifecycle:state` (success vs. failure) — 98.0% success rate
  - Early exits (63% of cases exit before `/hbw/store`) — modelled as mid-process scrap/abandonment in the routing
  - No explicit quality metrics (defect rates, measurements, grades) are available

Quality behavior is handled by the routing model (early exit probabilities per variant) and the failure rate, not by a separate quality parameter extraction.

---

## 5. Distribution Fitting (`distribution-fitting-agent`)

### 5.1 Scope

Fit distributions to:
1. **Service times** for each of the 20 activities (grouped per Section 2.2)
2. **Between-burst gaps** (arrival process)
3. **Within-burst IATs** (arrival process)

### 5.2 Candidate Distributions

Given small sample sizes (average ~23 per activity, some <10), prioritize:
- **Exponential**: Single-parameter, robust for small samples
- **Lognormal**: Two-parameter, handles right-skewed durations
- **Gamma**: Two-parameter, flexible shape
- **Normal**: Only if data is approximately symmetric (check with Shapiro-Wilk or visual inspection)

Avoid heavy-tailed or multi-parameter distributions (e.g., Weibull with shape estimation from <10 samples) unless the data strongly supports them.

### 5.3 Fitting Method

- Use maximum likelihood estimation (MLE)
- Compare candidate distributions using AIC/BIC
- For activities with <10 observations, default to exponential or use the planned duration as a fixed/constant service time if the empirical data is too sparse
- Validate fits with Q-Q plots and Kolmogorov-Smirnov tests where sample size permits

### 5.4 Reference Check

Compare fitted distribution means against `planned_operation_time` values. Large deviations (>30%) should be flagged for review, as they may indicate data quality issues or process changes.

---

## 6. Summary of Sub-Agent Deployment

| Sub-Agent | Deploy? | Scope |
|---|---|---|
| `durations-processing-times-agent` | ✅ | 20 activities, grouped by activity name, excluding 9 failures |
| `inter-arrival-times-agent` | ✅ | 38 case release times; extract burst/gap IATs and variant mix |
| `quantities-quality-agent` | ❌ | No quantity/quality columns in data |
| `distribution-fitting-agent` | ✅ | Fit distributions to all extracted service times and IATs |

---

## 7. Risk Notes

1. **Small samples**: Some variant-specific activities have ≤5 observations. Distribution fits for these will have high uncertainty. Consider using planned durations as fallback for very rare activities.
2. **Early exits**: 63% of cases exit before completion. While these are genuine process outcomes, the high scrap rate means the effective throughput is much lower than the arrival rate. Ensure the simulation model captures early exit probabilities per variant.
3. **Concurrency**: 5 activity pairs show intra-case overlap. Service time extraction is unaffected (each activity's duration is measured independently), but the simulation model must allow concurrent execution for these pairs.
4. **Priority queue at hbw**: Service times at `hbw` resources are not affected by the priority queue discipline (priority affects waiting, not service). No special handling needed for extraction.
