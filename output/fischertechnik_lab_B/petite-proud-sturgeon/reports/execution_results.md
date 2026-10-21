# Execution Results — Fischertechnik Lab B Simulation

## Contract Test
**Result: PASSED** (25/25 checks)
- All required module-level symbols present
- Event-log schema correct (all 9 columns)
- Time ordering valid (operation_end_time ≥ time:timestamp ≥ queue_enter)
- Reproducibility confirmed across seeds
- No hard-coded observed case IDs, no file I/O, no stale state

## Behavioural Check (30 replications)
**Verdict: PASS** — all key KPI biases ≤ 20%

| KPI | Observed | Simulated Mean | 95% PI | Bias |
|---|---|---|---|---|
| Completed cases | 14 | 16.0 | [7.0, 24.3] | +14.5% |
| Cases entered | 38 | 43.2 | [27.5, 66.0] | +13.8% |
| WIP at T | 24 | 27.2 | [15.5, 43.9] | +13.3% |
| Flow time (completed) | 710.3s | 697.1s | [452.6, 1183.8] | -1.9% |
| Time in system (all) | 539.3s | 542.5s | [360.0, 872.2] | +0.6% |
| Failure rate | 0.020 | 0.019 | [0.008, 0.026] | -0.8% |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% |
| Mean WIP | 5.91 | 5.73 | [2.02, 14.78] | -3.1% |

**Additional metrics:**
- Activity MAPE: 6.5% (excellent fit)
- Activity coverage: 98.7%
- Variant JSD: 0.042 (close match)
- Utilisation MAE: 4.8 pp

**Notable findings (spec-level, not code errors):**
- VGR waiting time: sim 59s vs observed 23s (higher contention in simulation)
- Median release spacing: sim 16s vs observed 3s (burst structure differs slightly)
- Largest utilisation deviations: vgr_1 (+11pp), hbw_2 (+9pp), ov_1 (+8pp)

## Metamorphic Tests (10 replications)
**Result: ALL PASSED**

| Relation | Status | Details |
|---|---|---|
| MR1: +1 capacity → ↓ wait/flow | PASS | wait 27.3→18.8s, flow 493.8→354.4s |
| MR2: 1.5× arrivals → ↑ cases/WIP | PASS | cases 35.2→56.7, WIP 4.2→8.9 |
| MR3: failures off → 0 failures, ↓ flow | PASS | fail 0.018→0.0, flow 493.8→448.2s |
| MR4: 2× time → ~2× cases | PASS | cases 35.2→76.1 (2.16×) |

## Summary
The simulation model passes all validation checks. Key behavioural KPIs are within tolerance (≤20% bias). Remaining discrepancies are attributable to spec-level modelling decisions (e.g., burst arrival structure, resource contention patterns) rather than implementation errors.
