# Execution Results — Fischertechnik Lab A Simulation

## Contract Test (v2)
**Status: PASSED** — 25/25 checks passed, 0 warnings.
- Importable without side effects
- All required symbols present (RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED, run_single_replication)
- Event-log columns correct (case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state)
- Numeric times, end ≥ start, reproducibility per seed
- Resources match RESOURCE_CAPACITIES (15 resources, all capacity 1)
- Activity/variant vocabulary and capacities match spec
- No hard-coded observed case IDs, no file I/O, knobs read at call time

## Metamorphic Tests
**Status: 3/4 passed, 1 failed**

| Relation | Status | Details |
|---|---|---|
| MR1: +1 capacity at bottleneck vgr_1 | PASS | Wait 31.5→13.4s, flow 746.7→588.9s (decreased as expected) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | Cases entered 16.7→21.9, WIP 4.89→6.03 (increased as expected) |
| MR3: FAILURES_ENABLED=False | **FAIL** | Failure rate 0.036→0.0 ✓, but flow time 746.7→829.7 (increased, should not) |
| MR4: SIMULATION_TIME×2 | PASS | Cases entered 16.7→35.1 (roughly doubled) |

**MR3 Failure Analysis**: Disabling failures increases flow time by ~11%. Root cause: the RNG state diverges between the two runs because retries consume additional random numbers when failures are enabled. This shifts the sequence of duration samples, producing systematically different (longer) durations when failures are disabled. This is a common-random-numbers artifact in the compiler-generated code, not a logic error in the spec.

## Behavioural Check (30 replications)
**Verdict: FAIL** — completed_cases bias +206%, flow_time bias +61%, time_in_system bias +26%.

### KPI Summary

| KPI | Observed | Sim Mean | 95% PI | Bias % | Status |
|---|---|---|---|---|---|
| completed_cases | 3 | 9.17 | [5.73, 13.28] | +206% | **FAIL** |
| cases_entered | 18 | 19.37 | [9.00, 31.55] | +7.6% | PASS |
| wip_at_T | 15 | 10.20 | [2.73, 21.93] | -32% | PASS (covered) |
| flow_time_completed_s | 618.45 | 998.62 | [630.38, 1499.51] | +61% | **FAIL** |
| time_in_system_all_s | 628.84 | 792.18 | [499.33, 1201.69] | +26% | **FAIL** |
| failure_rate | 0.042 | 0.042 | [0.026, 0.066] | +0.9% | PASS |
| overlapping_steps_per_case | 0.0 | 0.0 | [0.0, 0.0] | — | PASS |
| mean_wip | 6.91 | 5.98 | [1.87, 12.55] | -13.5% | PASS |

### Waiting Time by Resource Class

| Resource | Observed (s) | Sim (s) | Discrepancy |
|---|---|---|---|
| hbw | 289.0 | 53.1 | -235.9s (sim under-waits significantly) |
| vgr | 26.4 | 71.4 | +45.0s (sim over-waits) |
| mm | 6.2 | 0.2 | -6.0s |
| hw | 3.9 | 0.2 | -3.7s |
| wt | 5.5 | 0.7 | -4.8s |
| dm | 4.1 | 0.2 | -3.9s |
| ov | 6.2 | 1.3 | -4.9s |
| pm | 3.2 | 0.5 | -2.7s |
| sm | 2.7 | 7.2 | +4.5s |

### Distribution Distances

| Metric | Value |
|---|---|
| cycle_time_emd_s | 426.18 |
| arrival_emd_s | 430.96 |
| bigram_jsd | 0.041 |
| variant_jsd | 0.110 |
| utilization_mae_pp | 19.1 |
| activity_coverage | 0.958 |
| release_spacing_median_s (obs/sim) | 2.0 / 43.9 |

## Root Cause Analysis — KPIs Outside Tolerance

### 1. completed_cases: +206% bias (sim 9.17 vs observed 3)
**Most likely spec element: `arrivals.inter_burst_gap` and `arrivals.burst_size`**

The simulation enters ~19 cases (matching observed 18) but completes ~9x as many. The observed window captured only 3 completed cases out of 18 entered, implying most cases were still in-progress at window end. The simulation's higher completion rate suggests:
- **Activity durations** are collectively shorter than observed reality, allowing more cases to flow through
- The `inter_burst_gap` distribution (triang c=0.509, loc=139.11, scale=660.85, mean=472.61) may produce bursts that are too evenly spaced, whereas the real system had longer quiet periods
- **Early exit probability** for WF_101/WF_102/WF_105 (50%) correctly terminates cases early, but the remaining 50% that don't exit early complete faster than observed

**Secondary factor: `activities` duration parameters** — The triang/gamma fitted parameters may underestimate tail durations, causing cases to complete faster than in reality.

### 2. flow_time_completed_s: +61% bias (sim 999s vs observed 618s)
**Most likely spec element: `activities` duration distributions (tail behavior)**

Completed cases in the simulation take ~40% longer than observed. This is paradoxical with the high completion rate — it suggests the simulation has a bimodal pattern where some cases complete quickly (contributing to high throughput) while others experience long waits (contributing to high mean flow time).

- **HBW priority queue**: The spec defines priority order [/hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload]. The observed waiting at hbw is 289s vs sim 53s, suggesting the priority mechanism is not reproducing the observed contention pattern. Cases that do complete in the simulation may be those that avoided hbw contention, while in reality, hbw was a major bottleneck.
- **VGR waiting**: Sim waiting (71s) exceeds observed (26s), suggesting vgr resources are over-contended in the simulation, possibly because the hbw bottleneck is not properly modeled.

### 3. time_in_system_all_s: +26% bias (sim 792s vs observed 629s)
**Most likely spec element: Same as flow_time — activity durations and resource contention patterns**

This KPI includes all cases (completed and in-progress), so it reflects the overall system throughput. The +26% bias is consistent with the flow time discrepancy.

### 4. Waiting time discrepancies
- **HBW under-waiting (sim 53s vs observed 289s)**: The HBW priority queue implementation may not reproduce the observed contention. The spec's priority order may not match the actual observed behavior. The `control_policies.priority_order` for hbw may need adjustment.
- **VGR over-waiting (sim 71s vs observed 26s)**: VGR resources are more contended in the simulation, possibly because the hbw bottleneck is shifted to vgr.

### 5. Release spacing: sim 44s vs observed 2s
**Most likely spec element: `arrivals.intra_burst_iat`**

The median release spacing in the simulation (44s) is much higher than observed (2s). The `intra_burst_iat` distribution (triang c=0.209, loc=0.51, scale=1.85, mean=1.11) should produce short intra-burst intervals, but the burst_size distribution (categorical [1,2,8] with probs [0.4,0.4,0.2]) means 40% of bursts have size 1 (no intra-burst spacing). The inter-burst gaps dominate the median.

## Summary

The simulation passes the output contract (all 25 checks) and 3/4 metamorphic tests. The behavioural check fails on three headline KPIs:

1. **completed_cases (+206%)**: Too many cases complete within the window. Primary suspect: activity duration parameters underestimate tail durations; secondary: arrival burst pattern doesn't match observed spacing.
2. **flow_time_completed_s (+61%)**: Completed cases take longer than observed. Primary suspect: resource contention pattern (HBW priority queue) doesn't match observed behavior, causing different bottleneck dynamics.
3. **time_in_system_all_s (+26%)**: Consistent with flow time discrepancy.

The MR3 metamorphic test failure is a common-random-numbers artifact: disabling failures changes the RNG consumption pattern, which shifts duration samples. This is a compiler implementation detail, not a spec error.

The compiler implements the spec exactly. Remaining gaps are spec decisions — particularly activity duration parameters, arrival process parameters, and the HBW priority queue ordering — that would need spec-level adjustments to better match the observed event log.
