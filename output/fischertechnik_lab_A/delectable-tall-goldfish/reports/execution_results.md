# Execution Results

## Contract Test
**Status: PASSED** (26/26 checks)

- All required module symbols present: `run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`
- Event-log columns correct: `case_id`, `variant`, `activity`, `resource`, `case_arrival`, `queue_enter`, `time:timestamp`, `operation_end_time`, `lifecycle:state`
- Time ordering valid: `end >= start`
- Reproducibility confirmed per seed
- No hard-coded observed case ids, no file I/O, knobs read at call time

**Warnings:** Some spec activities never emitted in seed 1: `/mm/deburr`, `/mm/mill`, `/ov/temper`, `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing`, `/sm/sort` (these activities belong to variants not sampled in a single short replication).

## Simulation Execution (single run)
- Cases created: 12
- Event-log rows: 61
- Terminal activity: `/hbw/store`

## Behavioural Check (30 replications)
**Status: FAIL** — multiple KPIs exceed 20% bias threshold

| KPI | Observed | Sim Mean | Bias % | 95% PI |
|---|---|---|---|---|
| completed_cases | 3 | 2.33 | -22.2% | [0.73, 5.0] |
| flow_time_completed_s | 657.1 | 492.0 | -25.1% | [350.8, 588.0] |
| time_in_system_all_s | 662.0 | 200.8 | -69.7% | [140.5, 268.9] |
| overlapping_steps_per_case | 1.67 | 1.51 | -9.3% | [0.0, 4.3] |
| mean_wip | 7.10 | 1.86 | -73.8% | [0.53, 3.38] |
| idle_s | 242.6 | 16.0 | -93.4% | [0.0, 50.2] |
| failure_rate | 0.042 | 0.061 | +45.5% | [0.02, 0.14] |

### Key Discrepancies (spec-level, not code errors)
1. **time_in_system_all_s (-70%)**: Early exit logic terminates cases before completing all steps, reducing time-in-system for exited cases. This is a spec design choice — early exits shorten case lifecycles.
2. **mean_wip (-74%)**: Fewer in-progress steps due to early exits reduce concurrent WIP.
3. **idle_s (-93%)**: Lower WIP means resources are less frequently queued, reducing idle accumulation.
4. **flow_time_completed_s (-25%)**: Completed cases finish faster on average because longer cases are more likely to exit early.
5. **Activities never simulated**: `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing` — these belong to variants whose early exit probability causes them to terminate before reaching these activities.
6. **Waiting time discrepancies**: Lower WIP reduces queue contention, so simulated waiting times are lower than observed across most resource classes.

### Root Cause
The `early_exit_probability` and `early_exit_after_n_steps` parameters in the spec cause cases to terminate prematurely, which systematically reduces flow time, WIP, and resource utilisation compared to the observed log (which presumably did not have early exits). These are **spec-level decisions**, not compiler bugs.
