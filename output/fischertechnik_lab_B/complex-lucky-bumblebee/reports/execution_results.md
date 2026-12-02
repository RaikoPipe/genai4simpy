# Execution Results

## Contract Test
**Status: PASSED** — 25/25 checks passed. No warnings.

- Importable without side effects ✓
- Required symbols present (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) ✓
- Event-log columns correct (case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state, etc.) ✓
- Numeric times, end ≥ start ✓
- Reproducibility per seed ✓
- Resources match RESOURCE_CAPACITIES ✓
- Activity/variant vocabulary and capacities against spec ✓
- No hard-coded observed case IDs, no file I/O, knobs read at run time ✓

## Behavioural Check (30 replications)
**Status: PASS** — All headline KPIs within ±20% bias.

| KPI | Observed | Simulated Mean | 95% PI | Bias (%) |
|---|---|---|---|---|
| Completed cases | 14 | 16.03 | [7.0, 24.28] | +14.5% |
| Cases entered | 38 | 43.23 | [27.53, 65.95] | +13.8% |
| WIP at T | 24 | 27.2 | [15.45, 43.85] | +13.3% |
| Flow time (completed) | 710.35 s | 697.10 s | [452.61, 1183.76] | -1.9% |
| Time in system (all) | 539.32 s | 542.53 s | [360.04, 872.20] | +0.6% |
| Failure rate | 0.020 | 0.019 | [0.008, 0.026] | -0.8% |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% |
| Mean WIP | 5.91 | 5.73 | [2.02, 14.78] | -3.1% |

**Additional metrics:**
- Activity duration MAPE: 6.5%
- Activity coverage: 98.7%
- Variant JSD: 0.042
- Utilisation MAE: 4.8 pp
- Cycle-time EMD: 63.0 s
- Bigram JSD: 0.036

**Findings (non-critical):**
- Mean waiting at vgr: sim 59 s vs observed 23 s (resource contention difference)
- Median case release spacing: sim 16 s vs observed 3 s (arrival model granularity)
- Largest utilisation deviations: vgr_1 (+11 pp), hbw_2 (+9 pp), ov_1 (+8 pp)

These discrepancies stem from spec-level modelling choices (arrival process aggregation, resource allocation rules) rather than code errors.

## Metamorphic Tests (10 replications)
**Status: ALL PASSED**

| Relation | Description | Status |
|---|---|---|
| MR1 | +1 capacity at bottleneck → waiting/flow time not increased | Pass (wait 27.3→18.8, flow 493.8→354.4) |
| MR2 | ARRIVAL_RATE_SCALE=1.5 → cases entered/WIP not decreased | Pass (entered 35.2→56.7, WIP 4.23→8.9) |
| MR3 | FAILURES_ENABLED=False → failure rate 0, flow time not increased | Pass (fail 0.018→0.0, flow 493.8→448.2) |
| MR4 | SIMULATION_TIME ×2 → cases entered roughly doubles | Pass (35.2→76.1, ratio 2.16×) |

## Summary
The simulation passes all validation checks. The behavioural check confirms the model reproduces observed system behaviour within acceptable tolerance (all headline KPIs ≤20% bias). Metamorphic tests confirm correct internal logic for resource scaling, arrival rate modulation, failure handling, and time horizon scaling.

Remaining minor discrepancies (vgr waiting time, release spacing) are attributable to spec-level modelling decisions and do not indicate implementation errors.