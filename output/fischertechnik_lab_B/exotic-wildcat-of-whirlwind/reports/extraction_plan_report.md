# Extraction Plan Report — Fischertechnik Lab B

## 1. Parameters to Extract

| Parameter | Source Columns | Grouping | Notes |
|---|---|---|---|
| **Service times** | `operation_end_time` − `time:timestamp` (on `start` row) | Per activity | 20 distinct activities; resource is deterministic per variant step, so activity-level grouping suffices |
| **Inter-arrival times** | `time:timestamp` of `/hbw/unload` (`scheduled` row) per case | Global (all variants) | Bursty two-regime process: bursts (mean 2.7 cases, IAT ~2.4 s) and gaps (IAT ~395 s) |
| **Quantities / quality** | — | — | **Skipped** — no quantity or quality columns retained; `parameters` column was dropped during cleaning |
| **Distribution fitting** | Derived from service times + IATs | Per activity + arrival process | Fit candidate distributions to all extracted durations |

## 2. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **Yes** | Start/end timestamps available for all 461 activity instances; service time = `operation_end_time` − `time:timestamp` (start row) |
| `inter-arrival-times-agent` | **Yes** | 38 case arrivals observed via `/hbw/unload`; bursty two-regime pattern requires extraction of burst IATs and gap IATs separately |
| `quantities-quality-agent` | **No** | No quantity, batch size, or quality columns in the cleaned dataset. The `parameters` column (potential source) was dropped. Failure codes (`response_status_code`) are modelled as early exits, not quality metrics. |
| `distribution-fitting-agent` | **Yes** | Required to fit distributions to service times (per activity) and inter-arrival times (burst and gap regimes) |

**Execution order:**
1. `durations-processing-times-agent` — extract service times
2. `inter-arrival-times-agent` — extract arrival times (burst/gap decomposition)
3. `distribution-fitting-agent` — fit distributions to outputs from agents 1 and 2

## 3. Grouping Strategy

### Service Times: Per Activity
- **20 distinct activities** across 9 variants and 15 resources.
- Resource assignment is **deterministic per variant step** (e.g., `/ov/burn` always uses `ov_1` or `ov_2` depending on variant). No evidence of resource-specific performance differences within the same activity name.
- **Group by activity name only** (not activity × resource). This provides sufficient sample sizes per group.
- Exception: `/vgr/pick_up_and_transport` appears with both `vgr_1` and `vgr_2`. However, the resource is determined by variant position (early steps → `vgr_2`, later steps → `vgr_1`), not by performance differences. Single activity-level group is appropriate.

### Inter-Arrival Times: Two-Regime Global
- Arrivals follow a **burst/gap pattern**. Extract:
  - **Burst IATs**: time between consecutive case arrivals within a burst (threshold: arrivals closer than ~60 s)
  - **Gap IATs**: time between the last arrival of one burst and the first arrival of the next burst
- No variant-specific arrival patterns detected; all variants share the same arrival process.

## 4. Cases to Exclude

| Exclusion Criterion | Count | Rationale |
|---|---|---|
| **Failed activity instances** (`lifecycle:state` = `failure`) | 9 instances | These represent precondition failures (HTTP 418) or unauthorized errors (HTTP 401). Their durations are not representative of normal processing. Modelled as early exits in the topology. |
| **No right-censored cases** | 0 | All cases that started within the window have complete lifecycle data for their executed steps. |
| **No left-censored cases** | 0 | No cases were in progress at window start (WIP = 0). |

**Early exits (24 cases)** are **NOT excluded** from duration estimation. Their completed activity instances have valid service times and should be included. The early exit behavior is modelled separately via variant-specific exit probabilities.

## 5. Special Considerations

### Small Sample Size
- Only **38 cases** and **461 activity instances** total.
- Some activities have very few observations (e.g., `/pm/punch_gill`: ~4 instances, `/dm/cylindrical_drill`: ~3 instances).
- Distribution fitting should use **parsimonious models** (exponential, uniform, or deterministic) for low-count activities. Avoid overfitting with complex distributions.

### WF_103 and WF_109 (No Complete Cases)
- Both variants have **100% early exit probability** with zero complete cases.
- Their activity instances are still valid for duration estimation (the steps that *were* executed have real service times).
- Include all instances from these variants in the per-activity duration pools.

### Planned Operation Time Reference
- `planned_operation_time` column provides nominal durations (e.g., `"0 days 00:00:47"`).
- Use as a **sanity check** for extracted durations and as a fallback for activities with very few observations.
- Must be parsed from string format to timedelta.

### Intra-Case Concurrency
- 5 step pairs have overlapping execution (next step scheduled before previous completes).
- Service times are measured from `start` to `operation_end_time`, which correctly captures the actual processing duration regardless of scheduling overlap. No adjustment needed.

### Priority Queue at hbw
- hbw resources use priority discipline (not FIFO). This affects **waiting times** but not **service times**.
- Service time extraction is unaffected; waiting time decomposition is handled in the topology report.

### Bursty Arrival Decomposition
- The inter-arrival extraction must identify burst boundaries. Recommended approach:
  1. Sort all `/hbw/unload` timestamps.
  2. Compute consecutive IATs.
  3. Classify each IAT as "burst" (< 60 s threshold) or "gap" (≥ 60 s).
  4. Extract separate distributions for burst IATs and gap IATs.
- The threshold of 60 s is informed by the topology report (burst IAT mean = 2.4 s, gap IAT mean = 395 s), which shows a clear bimodal separation.

## 6. Expected Outputs

| Agent | Output | Format |
|---|---|---|
| `durations-processing-times-agent` | Service time samples per activity | CSV: `activity, duration_s, variant, resource` |
| `inter-arrival-times-agent` | Burst IATs and gap IATs | CSV: `iat_type, iat_s` |
| `distribution-fitting-agent` | Fitted distribution parameters | JSON: per-activity distribution type, parameters, goodness-of-fit stats |
