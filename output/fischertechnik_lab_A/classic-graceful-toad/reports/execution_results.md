# Execution Results — Fischertechnik Lab A Simulation

## Contract Test
**PASSED** — 25/25 checks passed. No warnings.

- Importable without side effects
- All required module symbols present (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`)
- Event-log columns correct (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state)
- Numeric times, end ≥ start, reproducibility per seed confirmed
- Resources match RESOURCE_CAPACITIES (15 resources, capacity 1 each)
- Activity/variant vocabulary and capacities match spec
- No hard-coded observed case IDs, no file I/O, no stale knob copies

## Behavioural Check (30 replications)
**Verdict: PARTIAL**

| KPI | Observed | Sim Mean | 95% PI | Bias % | Status |
|---|---|---|---|---|---|
| completed_cases | 3 | 3.9 | [1.0, 7.55] | +30.0% | ⚠️ Outside tolerance |
| cases_entered | 18 | 21.7 | [9.0, 33.3] | +20.4% | ⚠️ Borderline |
| wip_at_T | 15 | 17.8 | [6.9, 28.6] | +18.4% | ✅ Within tolerance |
| flow_time_completed_s | 656.4 | 669.9 | [408.8, 1133.4] | +2.1% | ✅ Within tolerance |
| time_in_system_all_s | 660.5 | 519.9 | [325.9, 831.0] | -21.3% | ⚠️ Outside tolerance |
| failure_rate | 0.042 | 0.041 | [0.021, 0.062] | -2.5% | ✅ Within tolerance |
| overlapping_steps_per_case | 1.667 | 1.0 | [0.0, 2.42] | -40.1% | ❌ Outside tolerance |
| mean_wip | 7.09 | 4.69 | [1.15, 10.24] | -33.8% | ⚠️ Outside tolerance |
| activity_mape | — | 10.7 | [5.0, 20.7] | — | ✅ Good |
| variant_jsd | — | 0.112 | [0.029, 0.257] | — | ⚠️ Slightly elevated |
| utilization_mae_pp | — | 6.3 | [2.1, 12.3] | — | ✅ Acceptable |

### Waiting Time by Resource Class
| Class | Observed (s) | Sim (s) | Δ |
|---|---|---|---|
| hbw | 289.0 | 53.3 | -235.7 |
| vgr | 26.4 | 52.9 | +26.5 |
| dm | 4.1 | 0.0 | -4.1 |
| mm | 6.2 | 0.0 | -6.2 |
| sm | 2.7 | 5.5 | +2.8 |

### Distribution Distances
- Cycle-time EMD: 147.4 s
- Arrival EMD: 377.1 s
- Bigram JSD: 0.053

### Release Spacing
- Observed median: 2.0 s
- Simulated median: 49.9 s

## Key Findings & Spec Elements Responsible

### 1. overlapping_steps_per_case: -40% bias (sim 1.0 vs observed 1.667)
**Most likely spec element:** `variants[].early_exit_probability` and `variants[].early_exit_after_n_steps`

Many variants have early exits that truncate cases before they reach later concurrent step pairs. For example, WF_101 has two concurrent pairs (steps 2-3 and steps 12-13), but with 50% early exit probability after step 12, half the cases never reach the second concurrent pair. The spec's early exit model may be too aggressive, reducing the average number of overlapping steps per case.

Additionally, the `control_policies.intra_case_concurrency` defines three overlapping pairs, but the `concurrent_with_previous` flags in the variants may not capture all of them. The spec lists `/hbw/store_empty_bucket || /ov/burn` as a concurrent pair, but in variants like WF_101, `/ov/burn` (step 4) follows `/vgr/pick_up_and_transport` (step 3, concurrent with step 2), so `/ov/burn` is not concurrent with `/hbw/store_empty_bucket`.

### 2. time_in_system_all_s: -21% bias (sim 520s vs observed 660s)
**Most likely spec element:** `variants[].early_exit_after_n_steps` (early exit truncation)

Cases that exit early have shorter time in system, pulling the mean down. With early exit probabilities of 0.5-1.0 across variants, a significant fraction of cases are truncated, reducing their time in system below what would be observed if they completed.

### 3. completed_cases: +30% bias (sim 3.9 vs observed 3)
**Most likely spec element:** `arrivals.burst_size` distribution and `variants[].early_exit_probability`

The burst size distribution (50% size-1, 33% size-2, 17% size-8) generates more cases than observed (sim ~22 vs observed 18). Combined with early exit probabilities, this leads to more completed cases than observed. The `arrivals.inter_burst_gap` mean of 397s may be too short for the 3183s horizon, allowing more bursts (and thus more cases) than observed.

### 4. mean_wip: -34% bias (sim 4.7 vs observed 7.1)
**Most likely spec element:** `activities[].duration` (duration distributions) and `variants[].early_exit_probability`

Lower WIP suggests cases are flowing through the system faster than observed. This could be due to:
- Activity durations being slightly shorter than observed (activity MAPE is 10.7%, which is reasonable but could accumulate)
- Early exits removing cases from WIP before they would have completed
- Less resource contention than observed (hbw waiting is 53s vs 289s observed)

### 5. hbw waiting time: sim 53s vs observed 289s
**Most likely spec element:** `control_policies.queue_discipline.hbw = "priority"` and `control_policies.priority_order.hbw`

The priority queue discipline for hbw resources may be reducing waiting times compared to the observed data. The spec notes 97.1% agreement with activity priority vs 55.9% for FIFO, but the observed waiting times may include hand-off/transport delays (the spec notes "64% of hbw waiting time is extraneous") that are not captured by resource contention alone.

### 6. Release spacing median: sim 50s vs observed 2s
**Most likely spec element:** `arrivals.burst_size` distribution

With 50% of bursts having size 1, half the inter-release spacings are inter-burst gaps (~397s) rather than intra-burst spacings (~1.1s). This inflates the median spacing. The observed median of 2s suggests that in the real data, most releases were within bursts (i.e., burst sizes were typically larger than the model's 50% size-1 distribution).

## Summary
The simulation correctly implements the spec (contract test passed). The behavioural discrepancies are attributable to spec-level modeling decisions, particularly:
1. **Early exit model** — too aggressive, truncating cases before concurrent steps
2. **Burst size distribution** — too many size-1 bursts, inflating release spacing
3. **Extraneous hbw waiting** — not captured by resource contention model (spec acknowledges this as hand-off/transport delay)

These are spec calibration issues, not compiler bugs.
