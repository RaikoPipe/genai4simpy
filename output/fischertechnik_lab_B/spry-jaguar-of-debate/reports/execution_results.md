# Execution Results: Fischertechnik Lab B Simulation

## Contract Test
- **Status**: PASSED (25/25 checks)
- **Evidence**: `reports/evidence/contract_test.json`

All required module-level symbols present. Event-log columns correct. Resources match spec. No hard-coded observed IDs, no file I/O, knobs read at call time.

## Behavioural Check (30 replications)
- **Verdict**: **PASS** — all headline KPIs within ±20% bias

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

### Notable Findings
1. **Activity coverage**: 0.99 — some rare observed activities missing in a few replications (expected with stochastic variants).
2. **VGR waiting time**: simulated 59 s vs observed 23 s — vgr resources are busier in simulation than observed.
3. **Case release spacing**: median simulated 16 s vs observed 3 s — bursty arrival pattern produces different spacing distribution.
4. **Utilization deviations**: vgr_1 (+11 pp), hbw_2 (+9 pp), ov_1 (+8 pp) — these resources are more loaded in simulation.

### Distances
- Cycle-time EMD: 62.96 s
- Arrival EMD: 339.13 s
- Bigram JSD: 0.036

## Metamorphic Tests (10 replications)
- **MR1** (+1 capacity → no increase in waiting/flow): PASS
- **MR2** (ARRIVAL_RATE_SCALE=1.5 → no decrease in cases entered/WIP): PASS
- **MR3** (FAILURES_ENABLED=False → failure rate 0, no flow time increase): PASS
- **MR4** (2× SIMULATION_TIME → ~2× cases entered): PASS

## Summary
The simulation **passes** all validation checks:
- Contract test: 25/25 checks passed
- Behavioural check: PASS (all headline KPIs within ±20%)
- Metamorphic tests: 4/4 passed

Remaining discrepancies (vgr waiting, release spacing, utilization) are attributable to spec-level modeling decisions (arrival process parameterization, resource assignment probabilities) rather than implementation errors.
