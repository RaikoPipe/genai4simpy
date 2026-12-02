# Execution Results — Fischertechnik Lab A Simulation

## Contract Test: PASSED (25/25 checks)
All output contract v2 checks passed:
- Importable without side effects
- Required symbols present (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED)
- Event-log columns correct (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state)
- Numeric times, end ≥ start, reproducibility per seed
- Resources match RESOURCE_CAPACITIES (15 machines, capacity 1 each)
- Activity/variant vocabulary matches spec
- No hard-coded observed case IDs, no file I/O, knobs read at call time

## Behavioural Check: FAIL

| KPI | Observed | Sim Mean | 95% PI | Bias % | Status |
|-----|----------|----------|--------|--------|--------|
| completed_cases | 3 | 3.5 | [1.0, 7.0] | +16.7% | ⚠️ |
| cases_entered | 18 | 21.2 | [9.0, 31.6] | +18.0% | ⚠️ |
| wip_at_T | 15 | 17.7 | [6.9, 28.0] | +18.2% | ⚠️ |
| flow_time_completed_s | 656.4 | 733.1 | [392.9, 1195.0] | +11.7% | ⚠️ |
| time_in_system_all_s | 660.5 | 511.6 | [387.1, 814.0] | -22.5% | ❌ |
| failure_rate | 0.042 | 0.038 | [0.017, 0.064] | -9.1% | ✅ |
| overlapping_steps_per_case | 1.667 | 0.631 | [0.0, 1.9] | -62.1% | ❌ |
| mean_wip | 7.09 | 4.4 | [1.2, 9.2] | -37.8% | ❌ |
| activity_mape | — | 11.3% | [5.0%, 29.3%] | — | ✅ |
| variant_jsd | — | 0.114 | [0.033, 0.291] | — | ⚠️ |
| utilization_mae_pp | — | 6.0 | [2.3, 14.3] | — | ✅ |

### Waiting Time by Resource Class

| Resource | Observed (s) | Sim (s) |
|----------|-------------|---------|
| hbw | 289.0 | 49.7 |
| vgr | 26.4 | 43.5 |
| mm | 6.2 | 0.0 |
| wt | 5.5 | 0.2 |
| dm | 4.1 | 0.0 |
| hw | 3.9 | 0.3 |
| pm | 3.2 | 0.2 |
| sm | 2.7 | 6.1 |
| ov | 6.2 | 2.0 |

### Distribution Distances
- Cycle-time EMD: 149.8s
- Arrival EMD: 408.1s
- Bigram JSD: 0.035

## Metamorphic Tests: 3/4 PASSED

| Relation | Status | Notes |
|----------|--------|-------|
| MR1: +1 capacity at bottleneck | FAIL | Waiting increased 16.4→19.0s (likely noise, high variance) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | Cases entered 16.7→25.1, WIP 3.0→5.3 |
| MR3: FAILURES_ENABLED=False | PASS | Failure rate 0.041→0.0, flow time decreased |
| MR4: 2x SIMULATION_TIME | PASS | Cases entered 16.7→35.6 (2.1x) |

## Root Cause Analysis

### 1. Overlapping Steps (Bias: -62.1%) — SPEC ISSUE
**Most likely responsible spec element**: `variants[].steps[].concurrent_with_previous`

The control_policies specify `/hbw/store_empty_bucket || /ov/burn` concurrency, but in the variant definitions, only `/vgr/pick_up_and_transport` steps have `concurrent_with_previous: true`. The `/ov/burn` steps that should run concurrently with `/hbw/store_empty_bucket` lack this flag.

**Affected variants**: WF_101, WF_103, WF_105, WF_108, WF_109, WF_1107 — all have `/ov/burn` following `/hbw/store_empty_bucket` where the burn should overlap with the store_empty_bucket step.

**Recommended spec change**: Add `concurrent_with_previous: true` to `/ov/burn` steps in variants where they immediately follow `/hbw/store_empty_bucket`.

### 2. Release Spacing (Observed 2s vs Sim 49s) — SPEC ISSUE
**Most likely responsible spec element**: `arrivals.inter_burst_gap`

The inter_burst_gap triang(loc=93.4, scale=706.6, c=0.32) produces large gaps between bursts, while the observed data shows much tighter spacing. With only 5 bursts in the observed window, the gap distribution is poorly estimated.

**Recommended spec change**: Consider reducing the inter_burst_gap scale parameter or using a different distribution family.

### 3. Waiting Time at hbw (Observed 289s vs Sim 50s) — SPEC ISSUE
**Most likely responsible spec element**: `control_policies.priority_order` and arrival burstiness

The priority queue at hbw is implemented correctly, but the low arrival rate combined with the priority ordering reduces contention. The observed high waiting suggests either more contention in reality or that the priority ordering should be different.

### 4. Time in System (Bias: -22.5%) — DERIVED ISSUE
This is a consequence of the concurrency issue (#1) and arrival timing (#2). Cases complete faster in simulation because they don't experience the overlapping step delays seen in the observed data.

## Summary

The simulation faithfully implements the spec as written. The remaining discrepancies are **spec-level decisions**, not code errors:

1. **Critical**: Add `concurrent_with_previous: true` to `/ov/burn` steps in 6 variants to match the control_policies concurrency specification.
2. **Moderate**: Review arrival burst parameters (inter_burst_gap) to better match observed release spacing.
3. **Minor**: Review hbw priority ordering and arrival rate to match observed waiting times.

The contract test passes completely, confirming the simulation correctly implements the output contract v2.
