# Extraction Plan Report — Fischertechnik Lab B

## 1. Overview

This plan specifies which parameter extraction sub-agents to deploy, what data each should extract, and the grouping/exclusion strategy. The source event log contains 1,383 rows (461 activity instances across 38 cases, 20 distinct activities, 15 resources, 9 product variants) over a ~99-minute observation window.

## 2. Agent Deployment Recommendation

| # | Sub-Agent | Deploy? | Reason |
|---|-----------|---------|--------|
| 1 | `durations-processing-times-agent` | ✅ Yes | Service times are fully observable (start→complete timestamps for all 461 instances). Must extract per-activity durations and failure probabilities (9 failures / 461 instances = 2.0% failure rate). |
| 2 | `inter-arrival-times-agent` | ✅ Yes | Arrival process is bursty (two-regime: burst IAT ≈ 2.4 s, gap IAT ≈ 394.7 s, mean burst size ≈ 2.7, 14 bursts). Must extract inter-arrival times from case start timestamps (`/hbw/unload` `start` events). |
| 3 | `quantities-quality-agent` | ❌ No | No quantity columns (batch sizes, lot sizes) or quality metrics beyond binary success/failure exist in the log. The `lifecycle:state` outcome is already handled by the durations agent as failure probabilities. |
| 4 | `distribution-fitting-agent` | ✅ Yes | Required to fit distributions to extracted service times and inter-arrival times, and to finalize all parameter estimates. |

**Execution order:** 1 → 2 → 4 (durations and inter-arrival times can run in parallel; distribution fitting runs after both complete).

## 3. Durations / Processing Times Extraction

### 3.1 Grouping Strategy

**Group by activity name** (not activity × resource). Rationale:
- The topology shows strict shop floor separation (Phase 1 = `_2` resources, Phase 2 = `_1` resources), but the same activity type (e.g., `/ov/burn`) is performed on equivalent machines across floors.
- No evidence of resource-specific service time differences in the topology report.
- Pooling by activity name increases sample size per group, which is important given the small dataset (38 cases, 461 instances).

### 3.2 Activities to Extract

All 20 distinct activities. Key activities with sufficient samples:

| Activity | Approx. Instances | Notes |
|----------|-------------------|-------|
| `/vgr/pick_up_and_transport` | ~100+ | Most frequent; appears in all variants multiple times |
| `/hbw/unload` | ~38 | One per case |
| `/hbw/store_empty_bucket` | ~30 | Most variants |
| `/ov/burn` | ~38 | All variants |
| `/ov/temper` | ~15 | WF_101, WF_103, WF_105, WF_109 |
| `/mm/mill` | ~20 | Multiple variants |
| `/mm/deburr` | ~25 | Multiple variants |
| `/mm/drill` | ~10 | WF_102, WF_108 |
| `/sm/sort` | ~15 | Multiple variants |
| `/sm/transport` | ~15 | Multiple variants |
| `/hw/human_review` | ~35 | All variants (common gate) |
| `/hbw/store` | ~14 | Only completed cases |
| `/hbw/get_empty_bucket` | ~14 | Only completed cases |
| `/wt/pick_up_and_transport` | ~30 | All variants |
| `/pm/punch_recesses` | ~5 | WF_103 only |
| `/pm/punch_gill` | ~5 | WF_104 only |
| `/pm/punch_ribbing` | ~7 | WF_109, WF_1107 |
| `/dm/lower` | ~5 | WF_102 only |
| `/dm/cylindrical_drill` | ~4 | WF_1106 only |
| `/mm/transport_from_to` | ~2 | WF_1107 only |

### 3.3 Failure Probabilities

Extract per-activity failure rates from `lifecycle:state` = `failure` on the `complete` row. 9 failed instances total (2.0% overall). Key failure-prone activities:
- `/hbw/unload` — failures observed (WF_102, WF_104 early exits)
- `/ov/burn` — failures observed (WF_103, WF_104 early exits)
- `/vgr/pick_up_and_transport` — failures observed (WF_102 early exit)

### 3.4 Cases to Exclude

**None.** No right-censored cases (0 cases cut by window end). The 24 early-exit cases are real process exits (quality rejection after `/hw/human_review` or other termination points), not window truncation. All completed activity instances within early-exit cases should be included in duration estimation.

### 3.5 Low-Sample Activities

Activities with ≤5 instances (`/pm/punch_recesses`, `/pm/punch_gill`, `/dm/lower`, `/dm/cylindrical_drill`, `/mm/transport_from_to`) have very limited data. The distribution-fitting agent should:
- Use these samples if available
- Fall back to the planned_operation_time (nominal duration) from the dropped column if the sample is too small for reliable fitting
- Flag these as low-confidence estimates

## 4. Inter-Arrival Times Extraction

### 4.1 Data Source

Extract from `time:timestamp` of `start` lifecycle events for `/hbw/unload` (the first activity of every case). This gives 38 case arrival timestamps.

### 4.2 Extraction Approach

Given the bursty release pattern identified in the topology report:
- Extract raw inter-arrival times between consecutive case arrivals
- The distribution-fitting agent should model this as a **two-regime process**:
  - **Burst IAT:** short intervals within bursts (mean ≈ 2.4 s)
  - **Gap IAT:** long intervals between bursts (mean ≈ 394.7 s)
  - **Burst size:** number of cases per burst (mean ≈ 2.7, range 1–9)
- Do NOT fit a single distribution to the mixed IATs — this would produce a poor model

### 4.3 Sample Size

38 case arrivals over ~99 minutes provides limited data for distribution fitting. The burst/gap decomposition (14 bursts observed) should be used to improve the fit.

## 5. Distribution Fitting

### 5.1 Service Time Distributions

For each of the 20 activities:
- Fit candidate distributions (exponential, lognormal, gamma, Weibull) to the observed service times
- Select the best-fitting distribution using AIC/BIC or goodness-of-fit tests
- For low-sample activities (≤5 instances), use nominal planned durations as fallback
- Report mean, standard deviation, and fitted distribution parameters

### 5.2 Arrival Process Distributions

- Fit distributions to burst IATs (within-burst intervals)
- Fit distributions to gap IATs (between-burst intervals)
- Fit a distribution to burst sizes (discrete: geometric or Poisson)
- Report parameters for all three components

### 5.3 Failure Probabilities

- Report per-activity failure rates as empirical proportions
- No distribution fitting needed (binary outcome)

## 6. Summary of Extraction Tasks

| Task | Agent | Input | Output |
|------|-------|-------|--------|
| Service times per activity | durations-processing-times-agent | start→complete timestamps, grouped by activity name | Duration samples per activity |
| Failure probabilities | durations-processing-times-agent | lifecycle:state on complete rows | Per-activity failure rates |
| Inter-arrival times | inter-arrival-times-agent | /hbw/unload start timestamps | Raw IATs, burst/gap decomposition |
| Distribution fitting | distribution-fitting-agent | Duration samples + IAT samples | Fitted distributions + parameters |

## 7. Assumptions

1. **No resource-specific service times:** Activities are grouped by name, not by activity × resource, because the topology shows equivalent machines across shop floors with no evidence of performance differences.
2. **Early exits are real:** The 24 cases that exit before `/hbw/store` represent genuine process termination (quality rejection), not censoring. All their completed activity instances are valid for duration estimation.
3. **Bursty arrivals:** The arrival process must be modelled as a two-regime (burst + gap) process, not a single inter-arrival distribution.
4. **Low-sample fallback:** Activities with ≤5 instances may use nominal planned durations from the dropped `planned_operation_time` column if statistical fitting is unreliable.
5. **No quantity/quality extraction:** The log contains no batch size, lot size, or quality measurement columns beyond binary success/failure.
