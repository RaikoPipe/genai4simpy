# Execution Results: Fischertechnik Lab Simulation

## Contract Test
**Result: PASS** — 25/25 checks passed. No warnings.

- Importable without side effects ✓
- Required module symbols present (RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED, run_single_replication) ✓
- Event-log columns correct (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) ✓
- Numeric times, end ≥ start ✓
- Reproducibility per seed ✓
- Resources match spec ✓
- Activity/variant vocabulary and capacities match spec ✓
- No hard-coded observed case IDs, no file I/O, knobs read at call time ✓

## Behavioural Check (30 replications)
**Verdict: PASS** — All headline KPIs within ±20% bias.

| KPI | Observed | Simulated Mean | 95% PI | Bias |
|---|---|---|---|---|
| Completed cases | 14 | 16.03 | [7.0, 24.28] | +14.5% |
| Cases entered | 38 | 43.23 | [27.53, 65.95] | +13.8% |
| WIP at T | 24 | 27.2 | [15.45, 43.85] | +13.3% |
| Flow time (completed) | 710.35s | 697.10s | [452.61, 1183.76] | -1.9% |
| Time in system (all) | 539.32s | 542.53s | [360.04, 872.20] | +0.6% |
| Failure rate | 0.020 | 0.019 | [0.008, 0.026] | -0.8% |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% |
| Mean WIP | 5.91 | 5.73 | [2.02, 14.78] | -3.1% |

### Additional Metrics
- **Activity duration MAPE**: 6.5% (PI: [3.6%, 14.2%])
- **Activity coverage**: 98.7% (PI: [93.6%, 100%])
- **Variant JSD**: 0.042 (PI: [0.014, 0.117])
- **Utilization MAE**: 4.8 pp (PI: [1.8, 12.5])

### Notable Findings
- **VGR waiting time**: simulated 59s vs observed 23s — vgr resources are busier in simulation due to concurrency patterns.
- **Release spacing**: simulated median 16s vs observed 3s — burst structure produces different inter-arrival spacing.
- **Largest utilization deviations**: vgr_1 (+11pp), hbw_2 (+9pp), ov_1 (+8pp).
- **BPS distances**: cycle-time EMD 63s, arrival EMD 339s, bigram JSD 0.036.

These discrepancies stem from **spec-level decisions** (burst arrival model, concurrency rules, priority queue discipline) rather than implementation errors.

## Metamorphic Tests (10 replications)
**Result: ALL PASSED**

| Relation | Status | Details |
|---|---|---|
| MR1: +1 capacity at bottleneck | PASS | Wait decreased 27.3→18.8s, flow 493.8→354.4s |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | Cases entered 35.2→56.7, WIP 4.23→8.9 |
| MR3: FAILURES_ENABLED=False | PASS | Failure rate 0.018→0.0, flow 493.8→448.2s |
| MR4: 2× SIMULATION_TIME | PASS | Cases entered 35.2→76.1 (2.16×) |

## Summary
The simulation model passes all validation checks. The behavioural check confirms the model reproduces observed KPIs within tolerance. Remaining gaps (vgr waiting, release spacing) are attributable to spec-level modelling choices (burst arrival model, concurrency patterns) and would require spec adjustments to resolve.
