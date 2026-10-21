# Extraction Plan Report — Fischertechnik Lab B

## 1. Parameter Extractions Required

| Parameter | Needed? | Data Available? | Notes |
|---|---|---|---|
| Service times per activity | ✅ Yes | ✅ `time:timestamp` (start) + `operation_end_time` | 461 activity instances, 20 distinct activities |
| Failure probabilities per activity | ✅ Yes | ✅ `lifecycle:state` (success/failure) | 9 failures / 461 instances = 1.9% overall |
| Inter-arrival times | ✅ Yes | ✅ Case start timestamps | Bursty arrivals: 14 bursts, mean gap ~395s |
| Quantity statistics | ❌ No | ❌ No quantity columns | Each case = 1 workpiece; no batch quantities |
| Quality statistics | ❌ No | ❌ No quality measurement columns | Quality captured via success/failure + early exits |

## 2. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | ✅ Yes | Extract service times from start→complete timestamps for all 20 activities |
| `inter-arrival-times-agent` | ✅ Yes | Extract bursty arrival pattern (burst IAT + gap IAT) from case start times |
| `quantities-quality-agent` | ❌ No | No quantity or quality measurement columns exist in the dataset |
| `distribution-fitting-agent` | ✅ Yes | Fit distributions to service times (per activity) and inter-arrival times |

**Deployment order**: durations-processing-times-agent → inter-arrival-times-agent → distribution-fitting-agent

## 3. Extraction Methodology

### 3.1 Service Times (Processing Times)

**Source**: `operation_end_time` − `time:timestamp` (on the `start` lifecycle row)

**Grouping strategy**: Per activity name (not per activity × resource).

**Rationale**: While some activities use multiple resources (e.g., `/vgr/pick_up_and_transport` on `vgr_1` and `vgr_2`), the topology shows no evidence of resource-specific duration differences. Activities are functionally identical regardless of which machine instance performs them. Grouping by activity name maximizes sample size per group.

**Sample sizes by activity** (from 452 successful instances):

| Activity | N (success) | Activity | N (success) |
|---|---|---|---|
| `/vgr/pick_up_and_transport` | ~378 | `/hbw/unload` | ~113 |
| `/wt/pick_up_and_transport` | ~122 | `/hbw/store_empty_bucket` | ~110 |
| `/hbw/unload` | ~113 | `/ov/burn` | ~98 |
| `/hbw/store_empty_bucket` | ~110 | `/hw/human_review` | ~89 |
| `/ov/burn` | ~98 | `/mm/deburr` | ~74 |
| `/hw/human_review` | ~89 | `/sm/transport` | ~62 |
| `/mm/deburr` | ~74 | `/mm/mill` | ~56 |
| `/sm/transport` | ~62 | `/sm/sort` | ~47 |
| `/mm/mill` | ~56 | `/hbw/get_empty_bucket` | ~44 |
| `/sm/sort` | ~47 | `/ov/temper` | ~41 |
| `/hbw/get_empty_bucket` | ~44 | `/hbw/store` | ~41 |
| `/ov/temper` | ~41 | `/mm/drill` | ~20 |
| `/hbw/store` | ~41 | `/pm/punch_recesses` | ~14 |
| `/mm/drill` | ~20 | `/pm/punch_ribbing` | ~14 |
| `/pm/punch_recesses` | ~14 | `/dm/lower` | ~11 |
| `/pm/punch_ribbing` | ~14 | `/dm/cylindrical_drill` | ~11 |
| `/dm/lower` | ~11 | `/pm/punch_gill` | ~8 |
| `/dm/cylindrical_drill` | ~11 | `/mm/transport_from_to` | ~8 |
| `/pm/punch_gill` | ~8 | | |
| `/mm/transport_from_to` | ~8 | | |

**Exclusions**:
- **Failed instances** (9 total): Exclude from service time estimation. Failed activities may have truncated or anomalous durations.
- **No censored cases**: All 461 activity instances have complete lifecycle (scheduled→start→complete). No right-censored observations.

**Reference**: `planned_operation_time` column retained as nominal target for validation, but not used in distribution fitting.

### 3.2 Failure Probabilities

**Source**: `lifecycle:state` = `failure` vs `success`

**Method**: Compute empirical failure rate per activity (failures / total instances). With only 9 failures across 461 instances, most activities will have 0–2 failures. Report per-activity failure counts and overall rate. Low-count activities may share a pooled failure probability.

**Failure breakdown** (from column mapping):
- HTTP 418 (precondition not met): 7 cases
- HTTP 401 (unauthorized): 2 cases

### 3.3 Inter-Arrival Times

**Source**: `time:timestamp` of `scheduled` events for the first activity (`/hbw/unload`) of each case.

**Method**: Two-regime extraction reflecting bursty arrivals:

1. **Burst IAT**: Time between consecutive case releases within the same burst (mean ~2.4s, N=14 bursts)
2. **Gap IAT**: Time between the last case of one burst and the first case of the next burst (mean ~395s)

**Burst detection**: Identify bursts as sequences of case releases separated by <60s (well within the mean gap of ~395s). This separates the 14 observed bursts from inter-burst gaps.

**Distribution fitting**: Fit separate distributions to burst IATs and gap IATs. The burst IAT is likely exponential or deterministic (near-constant ~2.4s). The gap IAT may be exponential or lognormal.

### 3.4 Distribution Fitting

**Scope**: Fit parametric distributions to:
1. Service times for each of the 20 activities
2. Burst inter-arrival times
3. Gap inter-arrival times

**Candidate distributions** (in priority order):
- Exponential (for memoryless processes)
- Lognormal (for right-skewed positive data)
- Gamma (flexible shape for positive data)
- Normal (only if data is approximately symmetric)

**Sample size considerations**:
- High-sample activities (N > 50): Full distribution fitting with goodness-of-fit tests (KS, AD)
- Medium-sample activities (20 ≤ N ≤ 50): Distribution fitting with caution; may default to exponential if tests are inconclusive
- Low-sample activities (N < 20): Use empirical distribution or share parameters with similar activities (e.g., all `/pm/*` activities may share a common distribution)

## 4. Cases and Data Handling

| Aspect | Decision |
|---|---|
| Complete cases (14) | Include all activity instances |
| Incomplete cases (24) | Include all completed activity instances; exclude any in-progress instances (none — all 461 have complete lifecycle) |
| Failed instances (9) | Exclude from service times; include in failure probability estimation |
| Early exits | Not data quality issues — these are valid process outcomes (scrap/rejection after quality gate) |
| `planned_operation_time` | Retained as reference; not used in estimation |

## 5. Summary

This extraction plan covers three parameter types: **service times** (20 activities, ~452 successful observations), **failure probabilities** (9 failures across 461 instances), and **inter-arrival times** (bursty two-regime pattern). No quantity or quality statistics are extracted as no relevant columns exist. The `distribution-fitting-agent` will fit parametric distributions to all extracted parameters, with special handling for low-sample activities.
