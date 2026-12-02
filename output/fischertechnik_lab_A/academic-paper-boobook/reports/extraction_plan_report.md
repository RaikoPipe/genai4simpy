# Extraction Plan Report — Fischertechnik Lab A

## 1. Extraction Scope

| Parameter Type | Extract? | Rationale |
|---|---|---|
| Service times per activity | **YES** | Start/complete timestamps available for all 192 activity instances. Compute as `complete.timestamp - start.timestamp`. |
| Inter-arrival times | **YES** | Bursty arrival pattern observed (7 bursts, mean size 2.57, mean gap 377 s). Model as two-phase: initial burst (first 8 cases) + steady-state. |
| Quantities/quality | **PARTIAL** | `quantity` parsed from parameters; `workpiece_size`, `workpiece_thickness`, `temper_intensity`, `use_nfc`, `hbw_slot`, `sorting_machine_ejection_position` are activity parameters. Extract where they affect processing times. |
| Failure rates | **YES** | 8 failures (7× 418, 1× 401) across 192 attempts = 4.2% failure rate. Model as per-activity retry mechanism. |
| Distribution fitting | **YES** | Required for all extracted durations and inter-arrival times. |

## 2. Sub-Agent Deployment

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **YES** | Extract service times per activity. Pool by activity name, not by activity×resource, except where resource-specific behavior is evident. |
| `inter-arrival-times-agent` | **YES** | Extract case arrival times. Model two-phase: initial burst (first 8 cases near-simultaneous) followed by steady-state arrivals. |
| `quantities-quality-agent` | **YES (limited)** | Extract `workpiece_size` at `/ov/burn` (categorical: regular/maxi, deterministic per variant) and at drill steps (numeric). Extract `sorting_machine_ejection_position` (uniform over {1,2,3}). Skip other parameters unless they correlate with duration variation. |
| `distribution-fitting-agent` | **YES** | Fit distributions to all extracted service times, transport times, and inter-arrival times. |

## 3. Grouping Strategy

### 3.1 Service Times

**Rule**: Group by **activity name** (e.g., `/ov/burn`, `/mm/mill`), NOT by activity×resource, unless the topology shows resource-specific behavior.

**Pooling decisions**:
- **`/vgr/pick_up_and_transport`**: Pool across `vgr_1` and `vgr_2` (identical hardware). Single transport-time distribution per VGR resource class. Flag for revisit at modeling stage if route-specific differences emerge.
- **`/ov/burn`**: Pool across `ov_1` and `ov_2` (identical laser cutters).
- **`/mm/drill`**: Pool across `mm_1` (WF_1107) and `mm_2` (WF_102, WF_108) — same activity, same machine type.
- **`/mm/deburr`**: Pool across `mm_1` and `mm_2`.
- **`/sm/sort`**: Pool across `sm_1` and `sm_2`.
- **`/sm/transport`**: Pool across `sm_1` and `sm_2`.
- **`/wt/pick_up_and_transport`**: Pool across `wt_1` and `wt_2`.
- **All other activities**: Already resource-specific (only one resource performs them), so grouping by activity name is equivalent to grouping by activity×resource.

**Exception — Resource-specific grouping**: Do NOT pool across different activities even if they share a resource. For example, `/mm/mill` and `/mm/drill` are different activities and must have separate distributions, even though both use `mm` resources.

### 3.2 Transport Times

**Rule**: Use a **single transport-time distribution per VGR resource** (pool `vgr_1` and `vgr_2`). All `/vgr/pick_up_and_transport` instances share one distribution regardless of route (start_position → end_position).

**Justification**: VGRs are identical hardware; route differences (distance) are expected to be small relative to stochastic variation. Flag this assumption for revisit at the modeling stage if simulation results show transport time is a bottleneck.

### 3.3 Failure Rates

**Rule**: Model failures with **per-activity rates**. Treat HTTP status codes 418 (precondition failure) and 401 (auth failure) as a single unified retry mechanism.

**Semantics**: One `event_id` = one attempt. The complete row is terminal. A retry appears as a new `event_id` repeating the same process. Extract the number of attempts per activity instance to compute per-activity failure rates.

## 4. Exclusion Rules

### 4.1 Cases Excluded from Routing Inference

Per topology report, exclude these cases from **routing/variant probability** estimation:
- `WF_104_21`, `WF_108_18`, `WF_109_16` (right-censored)
- `WF_1107_17` (incomplete interior)

### 4.2 Cases Included for Duration Extraction

**Include all complete activity instances** (those with both `start` and `complete` lifecycle transitions) from ALL cases, including censored ones. Right-censored cases may have complete activity instances for earlier steps.

**Exclude from duration extraction**:
- Activity instances that are right-censored (missing `complete` transition)
- Activity instances from incomplete-interior cases that are missing `complete` transitions

### 4.3 Censored Activity Handling

For right-censored cases (`WF_104_21`, `WF_108_18`, `WF_109_16`):
- Include activity instances that have both `start` and `complete` timestamps
- Exclude activity instances that only have `start` (no `complete`) — these are right-censored durations

For incomplete-interior cases:
- Include complete activity instances
- Exclude incomplete ones

## 5. Activity-Specific Extraction Notes

### 5.1 `burn_workpiece_size`

**Context-dependent semantics**:
- At `/ov/burn`: Categorical (`regular`/`maxi`), deterministic per variant. Extract as categorical parameter; do NOT fit a distribution. Use variant routing to determine size.
- At drill steps (`/mm/drill`, `/dm/cylindrical_drill`): Numeric value. Extract and check if it correlates with processing time. If correlation is strong, consider stratifying drill durations by workpiece size.

### 5.2 `sorting_machine_ejection_position`

Stochastic, uniform over {1, 2, 3}. Extract as categorical parameter for sorting activities. No distribution fitting needed; model as discrete uniform in simulation.

### 5.3 Concurrent Activities

Three canonical concurrent pairs identified:
1. `/hbw/store_empty_bucket` || `/ov/burn`
2. `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`
3. `/vgr/pick_up_and_transport` || `/hbw/get_empty_bucket`

Extract durations for concurrent activities independently. Concurrency is handled in the simulation model via process logic, not via duration extraction.

## 6. Extraction Order

1. **Service times**: Extract per-activity durations from complete activity instances. Group by activity name, pooling across identical resources.
2. **Transport times**: Extract all `/vgr/pick_up_and_transport` durations into a single pooled distribution.
3. **Inter-arrival times**: Extract case arrival timestamps. Separate into initial burst (first 8 cases) and steady-state (remaining 10 cases).
4. **Failure rates**: Count attempts per activity (event_ids with same case+activity but different event_ids). Compute per-activity failure rates.
5. **Activity parameters**: Extract `workpiece_size` at burn and drill steps; `sorting_machine_ejection_position` at sort steps.
6. **Distribution fitting**: Fit distributions to all extracted durations and inter-arrival times.

## 7. Data Quality Notes

- **Sample sizes**: With only 18 cases and 192 activity instances, many activities have small samples (2-6 observations per activity). Distribution fitting will be constrained; prefer simple distributions (exponential, normal) over complex ones.
- **Sparse data**: Some activities (e.g., `/pm/punch_gill`, `/pm/punch_recesses`) have very few observations. Pooling across variants is not appropriate (different activities); accept higher uncertainty in these estimates.
- **Planned vs actual**: Use actual durations (complete - start timestamps), not `planned_operation_time` or `operation_end_time` from start rows.

## 8. Summary

| Extraction | Grouping | Samples (est.) | Distribution |
|---|---|---|---|
| Processing times | Per activity (pool identical resources) | 2-20 per activity | To be fitted |
| Transport times | Single VGR pool (vgr_1 + vgr_2) | ~40+ | To be fitted |
| Inter-arrivals | Two-phase (burst + steady-state) | 18 cases | To be fitted |
| Failure rates | Per activity | 8 failures / 192 attempts | Bernoulli per attempt |
| Workpiece size | Categorical at burn; numeric at drill | Per variant | Deterministic / to be checked |
| Ejection position | Uniform {1,2,3} | At sort steps | Discrete uniform |
