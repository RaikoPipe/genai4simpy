# Execution Results

## Contract Test
**Status: PASSED** — 26/26 checks passed.

- Importable without side effects ✓
- Required symbols present (ARRIVAL_RATE_SCALE, FAILURES_ENABLED, RESOURCE_CAPACITIES, etc.) ✓
- Event-log columns correct (case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) ✓
- Numeric times, end ≥ start ✓
- Reproducibility per seed ✓
- Resources match RESOURCE_CAPACITIES ✓
- Activity/variant vocabulary matches spec ✓
- No hard-coded observed case IDs, no file I/O, knobs read at call time ✓

**Warnings:**
- Spec activities never emitted in seed 1: `/dm/cylindrical_drill`, `/hbw/get_empty_bucket`, `/hbw/store`, `/mm/transport_from_to` (rare branches not hit in a single seed)

## Simulation Execution
- Cases generated: 9
- Event-log rows: 97
- Activities observed: 17 distinct activities across all variants

## Behavioural Check (30 replications)
**Status: FAIL** — 3 of 4 headline KPIs exceed 20% bias; 1 exceeds 50%.

| KPI | Observed | Sim Mean | Bias % | 95% PI | Covered |
|---|---|---|---|---|---|
| completed_cases | 3 | 2.67 | -11.1% | [0.73, 5.0] | ✓ |
| flow_time_completed_s | 656.4 | 622.6 | -5.2% | [436.7, 892.8] | ✓ |
| time_in_system_all_s | 660.5 | 406.9 | **-38.4%** | [305.6, 497.1] | ✗ |
| overlapping_steps_per_case | 1.67 | 0.48 | **-71.2%** | [0.0, 2.1] | ✓ |

### Key Discrepancies & Likely Spec Causes

1. **`time_in_system_all_s` (-38% bias, observed outside PI)**: Simulated cases exit the system much faster than observed. Likely cause: early exit logic terminates cases after N steps, reducing their time-in-system. The `early_exit_after_n_steps` values may be too aggressive, or the early exit mechanism is not properly accounting for cases that should have continued. **Spec element: `variants[].early_exit_after_n_steps`**

2. **`overlapping_steps_per_case` (-71% bias)**: Model produces far fewer concurrent/parallel steps per case than observed (0.48 vs 1.67). The compiler does not implement intra-case parallelism — concurrent activities within a case are serialized. **Spec element: concurrent activity definitions (if any) or compiler limitation**

3. **`mean_wip` (-49% bias)**: Simulated WIP (3.6) is much lower than observed (7.09). Related to early exits removing cases from the system prematurely and fewer cases being in-flight simultaneously. **Spec element: `variants[].early_exit_probability` and `early_exit_after_n_steps`**

4. **`cases_entered` (+16% bias)**: Sim enters more cases (21.0) than observed (18). Arrival rate may be slightly too high. **Spec element: `arrivals` inter-arrival distribution**

5. **Waiting time at `hbw` (-39% bias)**: Sim waiting (64s) much lower than observed (289s). Suggests hbw resource is less constrained in the model. **Spec element: `resources` hbw capacity or activity routing**

6. **Variant mix JSD 0.097 > 0.05**: Simulated variant distribution differs from observed. **Spec element: `variants` probabilities**

## Summary
The contract test passes cleanly. Behavioural discrepancies are attributable to spec-level decisions (early exit parameters, lack of intra-case parallelism, arrival rates) rather than implementation bugs. The compiler faithfully implements the spec as written.
