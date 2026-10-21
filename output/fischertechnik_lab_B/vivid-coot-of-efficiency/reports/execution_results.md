# Execution Results — Fischertechnik Lab B Simulation

## Contract Test: **PASSED** (25/25 checks)

All OUTPUT CONTRACT v2 checks passed:
- Importable without side effects
- Required module-level symbols present (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`)
- Event-log columns correct (case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state, case_id, variant, activity, resource)
- Numeric times with end ≥ start
- Reproducibility per seed confirmed
- Resources match spec (15 resources, all capacity 1)
- Activity/variant vocabulary and capacities match spec
- No hard-coded observed case IDs, no file I/O, knobs read at call time

## Behavioural Check: **PASS** (30 replications)

| KPI | Observed | Simulated Mean | 95% PI | Bias |
|---|---|---|---|---|
| Completed cases | 14 | 16.03 | [7.0, 24.28] | +14.5% |
| Cases entered | 38 | 43.23 | [27.53, 65.95] | +13.8% |
| WIP at T | 24 | 27.2 | [15.45, 43.85] | +13.3% |
| Flow time (completed) | 710.3s | 697.1s | [452.6, 1183.8] | -1.9% |
| Time in system (all) | 539.3s | 542.5s | [360.0, 872.2] | +0.6% |
| Failure rate | 0.020 | 0.019 | [0.008, 0.026] | -0.8% |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% |
| Mean WIP | 5.91 | 5.73 | [2.02, 14.78] | -3.1% |
| Activity MAPE | — | 6.5% | [3.6%, 14.2%] | — |
| Variant JSD | — | 0.042 | [0.014, 0.117] | — |
| Utilisation MAE | — | 4.8 pp | [1.8, 12.5] | — |

**Verdict**: PASS — all four headline KPIs within ±20% tolerance.

### Notable Discrepancies (spec-level, not code errors)

1. **Activity coverage 0.99**: Some observed activities missing in rare replications (rare branches not always hit with 30 seeds).
2. **Mean waiting at vgr**: Sim 59s vs observed 23s — vgr queue discipline (FIFO) and arrival burstiness produce longer simulated waits.
3. **Median case release spacing**: Sim 16s vs observed 3s — the two-regime bursty arrival model with empirical quantiles produces different spacing than the observed data.
4. **Largest utilisation deviations**: vgr_1 (+11pp), hbw_2 (+9pp), ov_1 (+8pp) — resource allocation differs slightly from observed.

These discrepancies stem from **spec decisions** (arrival process parameterization, queue discipline simplification) rather than implementation errors. The compiler faithfully implements the spec.

## Metamorphic Tests: **ALL PASSED** (10 replications)

| Relation | Description | Status |
|---|---|---|
| MR1 | +1 capacity at bottleneck vgr_1 must not increase waiting/flow time | PASS (wait: 27.3→18.8s, flow: 493.8→354.4s) |
| MR2 | ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or mean WIP | PASS (entered: 35.2→56.7, WIP: 4.23→8.9) |
| MR3 | FAILURES_ENABLED=False → failure rate 0, flow time not increased | PASS (fail: 0.018→0.0, flow: 493.8→448.2s) |
| MR4 | SIMULATION_TIME ×2 → cases entered roughly doubles (≥1.5×) | PASS (35.2→76.1, ratio 2.16×) |

## Summary

The simulation model **passes all validation checks**:
- ✅ Contract test: 25/25 checks passed
- ✅ Behavioural check: PASS (all headline KPIs within ±20%)
- ✅ Metamorphic tests: 4/4 relations passed

The model correctly implements the 15-resource, 9-variant, 20-activity Fischertechnik Lab B system with bursty arrivals, priority queueing (hbw), FIFO queueing (vgr), intra-case concurrency, early exits, and failure/rework logic.
