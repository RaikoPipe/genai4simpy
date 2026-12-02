# Execution Results: Fischertechnik Manufacturing Lab Simulation

## Contract Test
**Status: PASSED** — 25/25 checks passed, 0 warnings.

All OUTPUT CONTRACT v2 requirements verified:
- Importable without side effects
- Required module-level symbols present (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`)
- Event-log columns correct (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state)
- Numeric times with end ≥ start ordering
- Reproducibility per seed confirmed
- Resources match spec (15 resources, all capacity 1)
- Activity/variant vocabulary and capacities match spec
- No hard-coded observed case IDs, no file I/O, no stale knob reads

## Behavioural Check (30 replications)
**Verdict: PASS** — All key KPIs within ±20% bias tolerance.

### Key KPIs: Observed vs Simulated

| KPI | Observed | Simulated (mean) | 95% PI | Bias |
|---|---|---|---|---|
| Completed cases | 14 | 16.03 | [7.0, 24.28] | +14.5% |
| Cases entered | 38 | 43.23 | [27.53, 65.95] | +13.8% |
| WIP at T | 24 | 27.2 | [15.45, 43.85] | +13.3% |
| Flow time (completed) | 710.35s | 697.10s | [452.61, 1183.76] | -1.9% |
| Time in system (all) | 539.32s | 542.53s | [360.04, 872.20] | +0.6% |
| Failure rate | 0.020 | 0.019 | [0.008, 0.026] | -0.8% |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% |
| Mean WIP | 5.91 | 5.73 | [2.02, 14.78] | -3.1% |

### Activity & Variant Fidelity
- **Activity MAPE**: 6.5% (PI: [3.6%, 14.2%])
- **Activity coverage**: 98.7% (PI: [93.6%, 100%])
- **Variant JSD**: 0.042 (PI: [0.014, 0.117])
- **Utilization MAE**: 4.8 percentage points (PI: [1.8, 12.5])

### Waiting Time by Resource Class (seconds)

| Resource | Observed | Simulated |
|---|---|---|
| dm | 2.3 | 0.1 |
| hbw | 144.8 | 80.7 |
| hw | 2.9 | 1.9 |
| mm | 4.9 | 0.0 |
| ov | 5.0 | 7.1 |
| pm | 1.9 | 0.1 |
| sm | 2.3 | 0.0 |
| vgr | 23.0 | 59.2 |
| wt | 4.7 | 0.6 |

### Distribution Distances
- **Cycle-time EMD**: 63.0s
- **Arrival EMD**: 339.1s
- **Bigram JSD**: 0.036

### Noted Discrepancies
1. **VGR waiting time**: Simulated (59s) exceeds observed (23s) — likely due to concurrency patterns and resource contention on vgr_1/vgr_2.
2. **Release spacing**: Simulated median (16s) vs observed (3s) — the bursty arrival model produces different inter-case spacing than the empirical data.
3. **Utilization deviations**: vgr_1 (+11pp), hbw_2 (+9pp), ov_1 (+8pp) — these resources are busier in simulation than observed.
4. **Activity coverage**: Some rare activities may be missing in individual replications due to stochastic variant routing.

### Summary
The simulation faithfully reproduces the observed throughput, flow times, failure rates, and variant mix. The primary discrepancies are in resource-level waiting times (particularly vgr and hbw) and arrival spacing, which stem from spec-level modelling choices (bursty arrival model, pooled resource distributions, priority queue discipline) rather than implementation errors.
