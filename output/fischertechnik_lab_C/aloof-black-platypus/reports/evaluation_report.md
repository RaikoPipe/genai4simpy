# Evaluation Report — Fischertechnik Lab C Simulation

## Status: FAIL

**Worst verdict**: FAIL (behavioural check — `overlapping_steps_per_case` bias 59.7% > 50% threshold)

## Compiler Bug (Blocking)

**Issue**: `CONCURRENCY_JOIN = "end"` is hardcoded at line 2301 of `simulation.py` instead of reading `"next"` from the spec (`control_policies.concurrency_join_mode = "next"` at line 1407).

**Impact**: 
- Causes incorrect intra-case concurrency behavior — concurrent steps are joined only at case end rather than before the next non-concurrent step
- Directly responsible for `overlapping_steps_per_case` bias of 59.7% (sim mean 2.334 vs observed 1.462)
- Likely contributes to MR1 metamorphic test failure (flow time increases when adding capacity)

**Fix required**: Compiler must read `control_policies.concurrency_join_mode` from spec instead of hardcoding `"end"`. Manual patch: change line 2301 from `CONCURRENCY_JOIN = "end"` to `CONCURRENCY_JOIN = "next"`.

## Contract Test: PASSED (26/26)

| Check | Status |
|-------|--------|
| Importable without side effects | ✓ |
| Required symbols (ARRIVAL_RATE_SCALE, FAILURES_ENABLED, etc.) | ✓ |
| Event-log columns (case_arrival, queue_enter, etc.) | ✓ |
| Numeric times, end ≥ start | ✓ |
| Reproducibility per seed | ✓ |
| Resources in RESOURCE_CAPACITIES | ✓ |
| Activity/variant vocabulary | ✓ |
| No hard-coded observed case IDs | ✓ |

**Warnings**: Activities `/dm/cylindrical_drill` and `/pm/punch_ribbing` never emitted in seed 1 (low-probability variants)

## Behavioural Check: FAIL

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % | Status |
|-----|--------------|----------|--------|--------|--------|
| completed_cases | 13 | 14.4 | [5.6, 22.0] | 10.5% | ✓ |
| flow_time_completed_s | 597.5 | 590.0 | [421.5, 880.0] | -1.3% | ✓ |
| time_in_system_all_s | 430.6 | 384.3 | [245.4, 604.1] | -10.7% | ✓ |
| overlapping_steps_per_case | 1.46 | 2.33 | [1.41, 3.17] | **59.7%** | ✗ |
| cases_entered | 37 | 42.2 | [22.9, 56.4] | 14.1% | ✓ |
| wip_at_T | 24 | 27.8 | [15.5, 40.1] | 16.0% | ✓ |
| failure_rate | 0.013 | 0.014 | [0.008, 0.022] | 5.4% | ✓ |
| activity_mape | — | 10.9 | [8.3, 17.6] | — | ✓ |
| variant_jsd | — | 0.045 | [0.021, 0.099] | — | ✓ |
| utilization_mae_pp | — | 4.8 | [1.7, 8.6] | — | ✓ |

**Waiting time by resource class** (observed vs sim):
- hbw: 177.9s vs 96.0s (under-simulated)
- vgr: 19.4s vs 29.1s (over-simulated)
- wt: 6.5s vs 0.2s (under-simulated)

**Distances**:
- Cycle-time EMD: 82.0s
- Arrival EMD: 299.2s
- Bigram JSD: 0.099

## Metamorphic Tests: FAIL

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at bottleneck | ✗ FAIL | Flow time increased 333.6→403.4s (should decrease) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | ✓ PASS | Cases entered 37.1→52.0, WIP 3.4→7.34 |
| MR3: FAILURES_ENABLED=False | ✓ PASS | Failure rate 0.0, flow time decreased |
| MR4: SIMULATION_TIME×2 | ✓ PASS | Cases entered 37.1→77.8 (~2.1×) |

MR1 failure is likely caused by the CONCURRENCY_JOIN bug creating artificial resource contention patterns.

## Spec vs Evidence: No Deviations

The simulation spec is consistent with all discovery evidence. No modelling decisions contradict the observed data.

## Root Cause Analysis

1. **overlapping_steps_per_case bias (59.7%)**: Directly caused by `CONCURRENCY_JOIN = "end"` compiler bug. With "end" mode, all concurrent steps remain overlapping until case completion, inflating the overlap count. The spec correctly specifies "next" mode.

2. **MR1 failure**: The wrong concurrency join mode creates incorrect resource usage patterns. Adding capacity to hbw_2 doesn't help because the concurrency logic keeps cases occupying resources longer than they should.

3. **Waiting time discrepancies**: hbw waiting under-simulated (96s vs 178s) likely due to incorrect concurrency patterns affecting queue dynamics.

## Recommendation

**Fix the compiler** to read `control_policies.concurrency_join_mode` from the spec and generate the correct `CONCURRENCY_JOIN` value. This single fix should resolve:
- The overlapping_steps_per_case KPI failure
- The MR1 metamorphic test failure  
- Likely improve the waiting time and utilization discrepancies

After the compiler fix, re-run all verification checks. The model is otherwise well-constructed with correct arrival modeling, activity routing, priority queuing, and failure handling.
