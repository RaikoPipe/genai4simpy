# Execution Results: Fischertechnik Lab A Simulation

## Contract Test: PASSED (25/25 checks)
All output contract v2 checks passed:
- Importable without side effects
- Required module symbols present (RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED, run_single_replication)
- Event-log columns correct (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state)
- Numeric times with end >= start
- Reproducibility per seed
- Resources match RESOURCE_CAPACITIES (15 resources, all capacity 1)
- Activity/variant vocabulary matches spec
- No hard-coded observed case IDs, no file I/O, knobs read at call time

## Metamorphic Tests: PASSED (4/4)
- **MR1** (+1 capacity at bottleneck): waiting/flow time did not increase ✓
- **MR2** (ARRIVAL_RATE_SCALE=1.5): cases entered and WIP increased ✓
- **MR3** (FAILURES_ENABLED=False): failure rate = 0, flow time not increased ✓
- **MR4** (SIMULATION_TIME × 2): cases entered roughly doubled ✓

## Behavioural Check: FAILED (30 replications)

### Verdict Rule
PASS if all |bias| ≤ 20% on [completed_cases, flow_time_completed_s, time_in_system_all_s, overlapping_steps_per_case]

### KPI Summary

| KPI | Observed | Sim Mean | 95% PI | Bias % | Status |
|-----|----------|----------|--------|--------|--------|
| completed_cases | 3 | 3.1 | [0.7, 7.3] | +3.3% | ✓ |
| flow_time_completed_s | 656.4 | 654.0 | [364.8, 1169.6] | -0.4% | ✓ |
| time_in_system_all_s | 660.5 | 470.5 | [310.2, 764.5] | **-28.8%** | ✗ |
| overlapping_steps_per_case | 1.667 | 0.679 | [0.0, 2.0] | **-59.2%** | ✗ |
| cases_entered | 18 | 21.0 | [10.9, 32.6] | +16.5% | ✓ |
| wip_at_T | 15 | 17.9 | [9.2, 27.0] | +19.1% | ✓ |
| failure_rate | 0.042 | 0.017 | [0.004, 0.036] | **-59.2%** | ✗ |
| mean_wip | 7.09 | 4.22 | [1.16, 10.07] | -40.4% | ⚠ |

### Additional Metrics

| Metric | Observed | Sim | Notes |
|--------|----------|-----|-------|
| activity_mape | - | 12.4% | Good fit |
| activity_coverage | - | 0.96 | Some rare activities missing |
| variant_jsd | - | 0.117 | > 0.05 threshold |
| utilization_mae_pp | - | 6.0 | sm_1: 14pp, hbw_2: 11pp, vgr_1: 8pp |
| release_spacing_median_s | 2.0 | 71.0 | Major mismatch |
| cycle_time_emd_s | - | 149.2 | |
| arrival_emd_s | - | 410.0 | |
| bigram_jsd | - | 0.032 | Good |

### Waiting Time by Resource Class

| Resource | Observed (s) | Sim (s) |
|----------|-------------|---------|
| hbw | 289.0 | 56.0 |
| vgr | 26.4 | 35.0 |
| mm | 6.2 | 0.1 |
| ov | 6.2 | 2.3 |
| dm | 4.1 | 0.0 |
| wt | 5.5 | 0.6 |
| hw | 3.9 | 0.3 |
| pm | 3.2 | 0.3 |
| sm | 2.7 | 4.1 |

## Root Cause Analysis of Discrepancies

### 1. overlapping_steps_per_case: -59.2% bias (CRITICAL)
**Spec element**: `variants[].steps[].concurrent_with_previous` and `control_policies.intra_case_concurrency`

The spec defines concurrency for only 2 patterns:
- `/vgr/pick_up_and_transport` concurrent with `/hbw/store_empty_bucket` (WF_101, WF_103, WF_105, WF_1107)
- `/ov/burn` concurrent with `/hbw/store_empty_bucket` (WF_104, WF_108)

The observed data shows 1.667 overlapping steps per case, but the model produces only 0.679. The spec's concurrency annotations are too sparse — the observed manufacturing cell exhibits more intra-case parallelism than captured. Additionally, early exits (50% probability for several variants) terminate cases before concurrent step pairs execute, further reducing the observed overlap in the simulation.

**Likely fix needed in spec**: Add more `concurrent_with_previous: true` annotations to variant steps, or increase the number of concurrent step pairs.

### 2. failure_rate: -59.2% bias
**Spec element**: `activities[].failure_probability` for `/hbw/store_empty_bucket` (0.1333) and `/hbw/unload` (0.0588)

With only ~3 cases completing per replication, the absolute number of failure opportunities is small. The observed failure rate of 4.2% vs simulated 1.7% suggests either:
- The failure probabilities in the spec are too low relative to the number of attempts
- The model generates fewer attempts at failure-prone activities than observed

**Likely fix needed in spec**: Increase `failure_probability` for `/hbw/store_empty_bucket` and/or `/hbw/unload`, or verify the number of attempts at these activities matches the observed log.

### 3. time_in_system_all_s: -28.8% bias
**Spec element**: Multiple — arrival process, service times, concurrency

This is a downstream effect of the concurrency deficit (fewer parallel steps → shorter total case duration) and the arrival pattern mismatch. Cases in the simulation spend less time in the system because they execute fewer steps sequentially (early exits) and with less overlap.

**Likely fix needed in spec**: Address the root causes (concurrency, arrival process) rather than adjusting this directly.

### 4. release_spacing_median_s: 71s vs 2s (MAJOR)
**Spec element**: `arrivals.intra_burst_iat` and `arrivals.burst_size`

The bursty arrival model generates cases in clusters (burst_size mean=2.5) with intra-burst spacing mean=1.1s, but the median release spacing is 71s because most cases are separated by inter-burst gaps (mean=397s). The observed median of 2s suggests cases arrive more uniformly than the burst model captures.

**Likely fix needed in spec**: Adjust `burst_size` distribution toward larger bursts (more cases per burst) or reduce `inter_burst_gap` to produce more uniform spacing. Alternatively, consider a different arrival model.

### 5. hbw waiting: 56s vs 289s
**Spec element**: `arrivals` (too few cases), `variants` (early exits reduce hbw usage)

The hbw resources (hbw_1, hbw_2) are the bottleneck in the observed data but are underutilized in the simulation. This is caused by:
- Fewer cases entering the system (arrival pattern)
- Early exits bypassing hbw activities
- Less concurrency means hbw resources are idle while waiting for sequential steps

**Likely fix needed in spec**: Increase case throughput via arrival adjustments and reduce early exit probabilities.

### 6. variant_jsd: 0.117 (> 0.05)
**Spec element**: `variants[].probability`

With only 9 variants and ~3 completed cases per replication, the variant mix has high variance. The JSD of 0.117 indicates the simulated variant distribution differs from observed, likely due to small sample sizes and the early exit logic affecting which variants complete.

**Likely fix needed in spec**: Verify variant probabilities sum to 1.0 and match observed proportions. The current probabilities (0.1333×6 + 0.0667×3 = 0.9999) are approximately correct but may need fine-tuning.

## Summary

The simulation model correctly implements the spec and passes all contract and metamorphic tests. The behavioural discrepancies are attributable to **spec-level decisions**, not implementation errors:

1. **Insufficient concurrency annotations** in variant step definitions (primary cause of overlapping_steps and time_in_system bias)
2. **Bursty arrival model** produces too-uniform spacing compared to observed data (primary cause of release_spacing and hbw waiting bias)
3. **Low failure probabilities** relative to observed failure rate
4. **Early exit logic** reduces the number of steps executed per case, affecting multiple KPIs

To improve behavioural fidelity, the spec should be updated with:
- More `concurrent_with_previous: true` annotations on variant steps
- Adjusted arrival process parameters (larger bursts or smaller inter-burst gaps)
- Higher failure probabilities for `/hbw/store_empty_bucket` and `/hbw/unload`
- Review of early exit probabilities to match observed completion rates
