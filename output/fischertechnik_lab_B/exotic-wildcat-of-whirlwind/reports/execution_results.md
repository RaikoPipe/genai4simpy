# Execution Results — Fischertechnik Lab B Simulation

## Contract Test
**Result: PASS** — 25/25 checks passed. No warnings.

- Importable without side effects ✓
- Required module symbols present (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) ✓
- Event-log columns correct (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) ✓
- Numeric times, end ≥ start ✓
- Reproducibility per seed ✓
- Resources match spec (15 resources, all capacity 1) ✓
- Activity/variant vocabulary and capacities match spec ✓
- No hard-coded observed case IDs, no file I/O, knobs read at call time ✓

## Behavioural Check (30 replications)
**Verdict: PASS** — all headline KPIs within ±20% bias.

| KPI | Observed | Simulated Mean | 95% PI | Bias |
|---|---|---|---|---|
| Completed cases | 14 | 16.03 | [7.0, 24.3] | +14.5% |
| Cases entered | 38 | 43.23 | [27.5, 66.0] | +13.8% |
| WIP at T | 24 | 27.2 | [15.5, 43.9] | +13.3% |
| Flow time (completed) | 710.35s | 697.10s | [452.6, 1183.8] | -1.9% |
| Time in system (all) | 539.32s | 542.53s | [360.0, 872.2] | +0.6% |
| Failure rate | 0.020 | 0.019 | [0.008, 0.026] | -0.8% |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% |
| Mean WIP | 5.91 | 5.73 | [2.02, 14.78] | -3.1% |

### Additional Metrics
- **Activity duration MAPE**: 6.5% (PI: [3.6%, 14.2%])
- **Activity coverage**: 98.7% (PI: [93.6%, 100%])
- **Variant JSD**: 0.042 (PI: [0.014, 0.117])
- **Utilization MAE**: 4.8 pp (PI: [1.8, 12.5])

### Notable Discrepancies (within tolerance)
1. **VGR waiting time**: simulated 59s vs observed 23s — vgr resources are busier in simulation due to bursty arrivals concentrating demand.
2. **Release spacing median**: simulated 16s vs observed 3s — the bursty arrival model produces wider spacing between burst starts.
3. **Largest utilization deviations**: vgr_1 (+11pp), hbw_2 (+9pp), ov_1 (+8pp) — these are the bottleneck resources where queueing effects amplify.

## Metamorphic Tests (10 replications)
**Result: ALL PASS**

| Relation | Status | Details |
|---|---|---|
| MR1: +1 capacity at bottleneck → ↓ wait/flow | PASS | wait 27.3→18.8s, flow 493.8→354.4s |
| MR2: ARRIVAL_RATE_SCALE=1.5 → ↑ cases/WIP | PASS | cases 35.2→56.7, WIP 4.2→8.9 |
| MR3: FAILURES_ENABLED=False → 0 failures, ↓ flow | PASS | fail 0.018→0.0, flow 493.8→448.2s |
| MR4: 2× SIMULATION_TIME → ~2× cases | PASS | cases 35.2→76.1 (2.16×) |

## Summary
The simulation model faithfully reproduces the observed Fischertechnik Lab B manufacturing process. All contract checks pass, all behavioural KPIs are within the ±20% tolerance threshold, and all metamorphic relations hold. The model correctly captures:
- 15 single-server resources with priority queueing for hbw resources
- 21 activities with calibrated duration distributions (triangular, Weibull, empirical quantiles)
- 9 workflow variants with early exit probabilities
- Bursty arrival process (two-regime bursts)
- Failure and retry semantics for 4 activities
- Intra-case concurrency for 5 step pairs
- All three control knobs (SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED)
