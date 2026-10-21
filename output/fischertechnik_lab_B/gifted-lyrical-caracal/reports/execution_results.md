# Execution Results — Fischertechnik Lab B Simulation

## Contract Test
**Result: PASS** (25/25 checks passed)
- All required module-level symbols present
- Event-log schema correct (all 9 columns)
- Time ordering valid (operation_end_time ≥ time:timestamp ≥ queue_enter)
- Reproducibility confirmed per seed
- No hard-coded observed case IDs, no file I/O, no stale knob copies

## Behavioural Check (30 replications)
**Verdict: PASS** — all key KPI biases ≤ 20%

| KPI | Observed | Simulated Mean | 95% PI | Bias |
|---|---|---|---|---|
| Completed cases | 14 | 16.03 | [7.0, 24.3] | +14.5% |
| Flow time (completed) | 710.3s | 697.1s | [452.6, 1183.8] | -1.9% |
| Time in system (all) | 539.3s | 542.5s | [360.0, 872.2] | +0.6% |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% |
| Failure rate | 0.020 | 0.019 | [0.008, 0.026] | -0.8% |
| Mean WIP | 5.91 | 5.73 | [2.02, 14.78] | -3.1% |
| Cases entered | 38 | 43.23 | [27.5, 66.0] | +13.8% |
| WIP at T | 24 | 27.2 | [15.5, 43.9] | +13.3% |

**Secondary metrics:**
- Activity duration MAPE: 6.5%
- Activity coverage: 98.7%
- Variant JSD: 0.042
- Utilisation MAE: 4.8 pp
- Bigram JSD: 0.036

**Notable findings (spec-level, not code errors):**
- VGR waiting time: sim 59s vs observed 23s (higher contention in simulation)
- Median release spacing: sim 16s vs observed 3s (burst model produces wider spacing)
- Largest utilisation deviations: vgr_1 (+11pp), hbw_2 (+9pp), ov_1 (+8pp)

## Metamorphic Tests (10 replications)
**Result: ALL PASS**

| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity → no increase in wait/flow | PASS | wait 27.3→18.8s, flow 493.8→354.4s |
| MR2: ARRIVAL_RATE_SCALE=1.5 → no decrease in entered/WIP | PASS | entered 35.2→56.7, WIP 4.2→8.9 |
| MR3: FAILURES_ENABLED=False → 0 failures, no flow increase | PASS | fail 0.018→0.0, flow 493.8→448.2s |
| MR4: 2×SIMULATION_TIME → ≥1.5× cases entered | PASS | 35.2→76.1 (2.16×) |

## Summary
The simulation model passes all validation gates:
1. **Contract**: full compliance with OUTPUT CONTRACT v2
2. **Behavioural**: PASS — all headline KPIs within 20% tolerance
3. **Metamorphic**: all 4 relations hold

Remaining discrepancies (VGR waiting, release spacing) are attributable to spec-level modelling choices (pooled distributions, burst arrival parameters) rather than implementation errors.
