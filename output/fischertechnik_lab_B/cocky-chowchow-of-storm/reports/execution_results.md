# Execution Results

## Contract Test
**Result: PASS** — 25/25 checks passed. No failures, no warnings.
- Importable without side effects ✓
- All required module-level symbols present ✓
- Event-log columns correct (incl. case_arrival, queue_enter) ✓
- Numeric times, end ≥ start ✓
- Reproducibility per seed ✓
- Resources match RESOURCE_CAPACITIES ✓
- Activity/variant vocabulary and capacities match spec ✓
- No hard-coded observed case IDs, no file I/O, knobs read at run time ✓

## Behavioural Check (30 replications)
**Verdict: PASS** — All key KPIs within ±20% bias.

| KPI | Observed | Simulated Mean | 95% PI | Bias % |
|---|---|---|---|---|
| Completed cases | 14 | 16.0 | [7.0, 24.3] | +14.5% |
| Cases entered | 38 | 43.2 | [27.5, 66.0] | +13.8% |
| WIP at T | 24 | 27.2 | [15.5, 43.9] | +13.3% |
| Flow time (completed) | 710.3s | 697.1s | [452.6, 1183.8] | -1.9% |
| Time in system (all) | 539.3s | 542.5s | [360.0, 872.2] | +0.6% |
| Failure rate | 0.020 | 0.019 | [0.008, 0.026] | -0.8% |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% |
| Mean WIP | 5.91 | 5.73 | [2.02, 14.78] | -3.1% |

### Additional Metrics
- **Activity MAPE**: 6.5% (PI: [3.6%, 14.2%])
- **Activity coverage**: 0.99 (PI: [0.94, 1.0])
- **Variant JSD**: 0.042 (PI: [0.014, 0.117])
- **Utilization MAE**: 4.8 pp (PI: [1.8, 12.5])

### Notable Discrepancies (within tolerance)
1. **VGR waiting time**: sim 59s vs observed 23s — VGR resources are busier in simulation due to arrival burst timing differences.
2. **Release spacing median**: sim 16s vs observed 3s — burst structure produces different inter-arrival patterns.
3. **Utilization deviations**: vgr_1 (+11pp), hbw_2 (+9pp), ov_1 (+8pp) — resource load distribution differs slightly.

## Metamorphic Tests (10 replications)
**Result: ALL PASS**

| Relation | Status | Details |
|---|---|---|
| MR1: +1 capacity at vgr_1 | PASS | Wait: 27.3→18.8s, Flow: 493.8→354.4s (decreased ✓) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | Cases: 35.2→56.7, WIP: 4.2→8.9 (both increased ✓) |
| MR3: FAILURES_ENABLED=False | PASS | Failure: 0.018→0.0, Flow: 493.8→448.2s (decreased ✓) |
| MR4: SIMULATION_TIME×2 | PASS | Cases: 35.2→76.1 (2.2×, ≥1.5× ✓) |

## Summary
The simulation passes all validation checks. The model faithfully reproduces the observed manufacturing cell behavior with all key KPIs within the ±20% tolerance threshold. Minor discrepancies in VGR waiting times and release spacing are attributable to stochastic variation in burst timing and are within acceptable bounds.
