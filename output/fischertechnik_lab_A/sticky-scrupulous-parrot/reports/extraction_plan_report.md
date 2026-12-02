# Extraction Plan Report — Fischertechnik Lab A

## 1. Overview

This plan specifies parameter extraction from the 576-row event log (192 activity instances, 18 cases, 20 activities, 15 resources, 9 variants) to populate the simulation model.

## 2. Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **Yes** | Service times available via `time:timestamp` (start) and `operation_end_time` (end) for all 192 instances. Extract per-activity durations. |
| `inter-arrival-times-agent` | **Yes** | Bursty release pattern confirmed (7 bursts, mean 2.57 cases/burst). Extract inter-arrival times between case releases. |
| `quantities-quality-agent` | **No** | No quantity or quality columns in the event log. All cases are single workpieces; no batch sizes or defect rates to extract. |
| `distribution-fitting-agent` | **Yes** | Required to fit probability distributions to extracted service times and inter-arrival times. |

## 3. Service Time Extraction

### 3.1 Grouping Strategy

**Primary grouping: by activity name** — most activities are executed on a single dedicated resource (e.g., `/ov/burn` on `ov_1` or `ov_2` depending on variant, `/mm/mill` on `mm_1` or `mm_2`).

**Exception — activity × resource grouping** for `/vgr/pick_up_and_transport`:
- This activity is the only one executed on both `vgr_1` (shop floor 1, finishing) and `vgr_2` (shop floor 2, initial processing).
- Transport distances and payloads likely differ between shop floors.
- Extract separate service time distributions for `/vgr/pick_up_and_transport` on `vgr_1` and `vgr_2`.

All other activities are grouped by activity name only, even when executed on different resource instances (e.g., `/ov/burn` on `ov_1` vs `ov_2`), because the operation is the same and sample sizes are too small to justify separate distributions.

### 3.2 Cases and Instances Excluded

| Exclusion Category | Count | Rationale |
|---|---|---|
| Failed instances | 8 of 192 (4.2%) | HTTP 418/401 failures are retried as new instances; include only successful completions (`lifecycle:state = success`) in service time estimation. |
| Right-censored cases | 3 (WF_104_21, WF_108_18, WF_109_16) | Cut by simulation window end; excluded from estimation per `initial_state` spec. |
| Early exit cases | 12 | **Not excluded** — all successfully completed activities within these cases are valid for service time estimation. Only the missing terminal activities are absent. |

**Effective sample**: 184 successful instances from 15 cases (3 complete + 12 early-exit), minus any instances belonging to the 3 right-censored cases.

### 3.3 Planned Operation Time Reference

The `planned_operation_time` column provides nominal durations for each activity. Use these as sanity checks against extracted empirical distributions, but do not use them as the primary parameter source.

## 4. Inter-Arrival Time Extraction

### 4.1 What to Extract

- **Case release timestamps**: First `scheduled` event per case (the `/hbw/unload` or first activity start).
- **Inter-arrival times**: Differences between consecutive case release timestamps, sorted chronologically.
- **Burst structure**: 7 bursts identified; extract within-burst IATs (mean ~1.6 s) and between-burst gaps (mean ~377.5 s) separately.

### 4.2 Modelling Approach

Model arrivals as a **compound process**:
1. **Burst arrival process**: Time between burst starts (6 inter-burst gaps from 7 bursts).
2. **Burst size distribution**: Number of cases per burst (7 observations, mean 2.57).
3. **Within-burst IAT**: Time between cases within the same burst.

This captures the open, bursty release pattern confirmed in Phase 2.

## 5. Distribution Fitting

### 5.1 Service Time Distributions

For each activity (or activity × resource pair for `/vgr/pick_up_and_transport`):
1. Collect all successful service times (end − start).
2. Fit candidate distributions: exponential, lognormal, gamma, Weibull.
3. Select best fit via AIC/BIC and Kolmogorov-Smirnov test.
4. Report fitted parameters and goodness-of-fit statistics.

**Small sample warning**: Many activities have fewer than 10 observations. Where sample size is very small (<5), consider pooling across similar activities or using the planned operation time as a fixed duration with added variability.

### 5.2 Inter-Arrival Distributions

Fit distributions to:
- Between-burst gaps (6 observations)
- Within-burst IATs (11 observations across 7 bursts)
- Burst sizes (7 observations)

Given small samples, consider using empirical distributions or simple parametric forms (exponential for gaps, geometric/Poisson for burst sizes).

## 6. Summary of Extractions

| Parameter | Source | Grouping | Observations (approx.) |
|---|---|---|---|
| Service times | 184 successful instances | Per activity (20 activities), except `/vgr/pick_up_and_transport` split by resource (vgr_1, vgr_2) | 5–25 per activity |
| Between-burst IAT | Case release timestamps | Single distribution | 6 gaps |
| Within-burst IAT | Case release timestamps | Single distribution | ~11 gaps |
| Burst size | Case release timestamps | Single distribution | 7 bursts |

## 7. Execution Order

1. **durations-processing-times-agent**: Extract service times per activity (and per resource for VGR transport).
2. **inter-arrival-times-agent**: Extract case release timestamps and compute IATs (between-burst, within-burst, burst sizes).
3. **distribution-fitting-agent**: Fit distributions to all extracted parameters and produce the final parameter table for simulation.
