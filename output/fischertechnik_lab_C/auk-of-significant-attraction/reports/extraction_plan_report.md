# Extraction Plan Report

## 1. Overview

This plan specifies parameter extraction from the Fischertechnik Lab C event log (`eventlog.parquet`, 1,137 rows, 379 activity instances, 37 cases, 91-minute window). The lifecycle layout provides `scheduled` → `start` → `complete` transitions, enabling direct computation of service times and waiting times.

## 2. Agent Deployment Recommendation

| # | Sub-Agent | Deploy? | Reason |
|---|---|---|---|
| 1 | `durations-processing-times-agent` | ✅ Yes | Service times derivable from `start` → `complete` timestamps for all 21 activities |
| 2 | `inter-arrival-times-agent` | ✅ Yes | Bursty arrival pattern confirmed (12 bursts, mean gap 418.8 s, mean burst IAT 2.0 s) |
| 3 | `quantities-quality-agent` | ❌ No | No batch/quantity columns exist; quality is binary (success/failure) already captured in `lifecycle:state` and spec |
| 4 | `distribution-fitting-agent` | ✅ Yes | Required to fit distributions to extracted service times and inter-arrival times |

**Execution order:** 1 → 2 → 4 (durations and arrivals in parallel, then distribution fitting on both outputs).

## 3. durations-processing-times-agent

### Task
Extract observed service times (processing durations) for each activity from the event log.

### Method
- Compute service time as `time:timestamp` on `complete` row minus `time:timestamp` on `start` row, linked by `identifier:id`.
- Include only instances with `lifecycle:state = "success"` (374 of 379 instances).
- Exclude the 5 failed instances (`lifecycle:state = "failure"`) — these are retried as new instances and may have anomalous durations.

### Grouping Strategy
- **Primary grouping:** Per activity name (`concept:name`).
- **Resource-specific grouping** where the topology shows the same activity running on different resources with potentially different durations:
  - `/vgr/pick_up_and_transport` — runs on both `vgr_1` and `vgr_2`; extract per activity × resource.
  - `/hbw/unload`, `/hbw/store_empty_bucket`, `/hbw/get_empty_bucket`, `/hbw/store` — run on both `hbw_1` and `hbw_2`; extract per activity × resource.
  - `/ov/burn` — runs on both `ov_1` and `ov_2`; extract per activity × resource.
  - `/wt/pick_up_and_transport` — runs on both `wt_1` and `wt_2`; extract per activity × resource.
  - `/mm/deburr`, `/mm/drill`, `/mm/mill`, `/mm/transport_from_to` — runs on both `mm_1` and `mm_2`; extract per activity × resource.
  - `/sm/sort`, `/sm/transport` — runs on both `sm_1` and `sm_2`; extract per activity × resource.
- All other activities use a single resource and are grouped by activity name only.

### Activities to Extract (21 unique)
Entry/exit activities: `/hbw/unload`, `/hbw/store_empty_bucket`, `/hbw/get_empty_bucket`, `/hbw/store`
Transport activities: `/vgr/pick_up_and_transport`, `/wt/pick_up_and_transport`, `/sm/transport`, `/mm/transport_from_to`
Processing activities: `/ov/burn`, `/ov/temper`, `/mm/mill`, `/mm/deburr`, `/mm/drill`, `/dm/lower`, `/dm/drill`, `/dm/cylindrical_drill`, `/pm/punch_gill`, `/pm/punch_ribbing`, `/pm/punch_recesses`, `/sm/sort`
Human activity: `/hw/human_review`

### Censoring / Exclusions
- Exclude 5 failed instances (1.3%) — retry behavior means these durations are not representative.
- Include all steps from incomplete/early-exit cases — their completed steps have valid service times.
- No right-censored or left-censored instances (all activity instances have both `start` and `complete` rows).

## 4. inter-arrival-times-agent

### Task
Extract inter-arrival times of case releases into the system.

### Method
- Identify case arrival times as the `time:timestamp` of the first `scheduled` event for each `case`.
- Compute inter-arrival times between consecutive case arrivals.
- Separate into two streams based on the bursty pattern identified in the topology:
  - **Gap IATs:** Time between the last case of one burst and the first case of the next burst (mean ~419 s).
  - **Burst IATs:** Time between consecutive cases within the same burst (mean ~2.0 s).
- A burst boundary is defined as a gap exceeding a threshold (e.g., >30 s, well above the burst IAT mean of 2.0 s).

### Grouping Strategy
- Single stream (no variant-specific arrivals — all variants share the same release mechanism).
- Extract burst sizes (number of cases per burst) as a separate distribution.

### Censoring / Exclusions
- No censoring — all 37 cases have their first event within the observation window.
- Include all cases regardless of completion status.

## 5. distribution-fitting-agent

### Task
Fit probability distributions to the extracted service times and inter-arrival times.

### Input Data
1. Service time samples per activity (from `durations-processing-times-agent`)
2. Gap IAT samples (from `inter-arrival-times-agent`)
3. Burst IAT samples (from `inter-arrival-times-agent`)
4. Burst size samples (from `inter-arrival-times-agent`)

### Method
- For each service time dataset, fit candidate distributions (exponential, lognormal, gamma, Weibull, normal) and select the best fit using AIC/BIC and goodness-of-fit tests (Kolmogorov-Smirnov, Anderson-Darling).
- For gap IATs, fit continuous distributions (exponential, lognormal, gamma).
- For burst IATs, fit continuous distributions (exponential, lognormal).
- For burst sizes, fit discrete distributions (Poisson, geometric, negative binomial).
- Report fitted parameters, selected distribution, and goodness-of-fit statistics for each.

### Sample Size Considerations
- Some activities have very few observations (e.g., `/dm/cylindrical_drill`, `/pm/punch_ribbing` may have <5 samples). For low-sample activities, report descriptive statistics (mean, std, min, max) and note insufficient data for reliable distribution fitting.
- High-sample activities (e.g., `/vgr/pick_up_and_transport`, `/hbw/unload`) should yield robust fits.

## 6. Summary of Data Requirements

| Parameter | Source Columns | Transformation |
|---|---|---|
| Service time | `identifier:id`, `time:timestamp`, `lifecycle:transition`, `lifecycle:state`, `concept:name`, `org:resource` | `complete.timestamp − start.timestamp` per instance |
| Waiting time | `identifier:id`, `time:timestamp`, `lifecycle:transition` | `start.timestamp − scheduled.timestamp` per instance |
| Case arrival time | `case`, `time:timestamp`, `lifecycle:transition` | First `scheduled` timestamp per case |
| Inter-arrival time | Derived from case arrival times | Difference between consecutive arrivals |
| Burst membership | Derived from IAT thresholding | Group arrivals by gap > threshold |

## 7. Notes

- The `planned_operation_time` column is excluded — it represents nominal/reference durations, not observed behavior.
- Intra-case concurrency (e.g., `/hbw/store_empty_bucket` || `/ov/burn`) does not affect service time extraction — each activity instance has its own start/complete timestamps regardless of concurrency.
- Priority queue behavior at `hbw` affects waiting times but not service times; no special handling needed for duration extraction.
