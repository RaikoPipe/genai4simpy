# Execution Results: Fischertechnik Lab B — Miniature Artificial Pillbug

## Contract Test
**Result: PASSED** (25/25 checks)
- All required module-level symbols present and correctly typed.
- Event-log schema matches OUTPUT CONTRACT v2 (all 9 columns present, correct types).
- Deterministic reproducibility confirmed across seeds.
- No hard-coded observed case IDs, no file I/O, knobs read at call time.

## Behavioural Check (30 replications)
**Verdict: PASS** — all headline KPIs within ±20% bias.

| KPI | Observed | Simulated Mean | 95% PI | Bias |
|---|---|---|---|---|
| Completed cases | 14 | 16.03 | [7.0, 24.3] | +14.5% |
| Cases entered | 38 | 43.23 | [27.5, 66.0] | +13.8% |
| WIP at T | 24 | 27.2 | [15.5, 43.9] | +13.3% |
| Flow time (completed) | 710.3 s | 697.1 s | [452.6, 1183.8] | -1.9% |
| Time in system (all) | 539.3 s | 542.5 s | [360.0, 872.2] | +0.6% |
| Failure rate | 0.020 | 0.019 | [0.008, 0.026] | -0.8% |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% |
| Mean WIP | 5.91 | 5.73 | [2.02, 14.78] | -3.1% |

### Additional Metrics
- **Activity duration MAPE**: 6.5% (PI: [3.6%, 14.2%])
- **Activity coverage**: 0.987 (PI: [0.94, 1.0])
- **Variant JSD**: 0.042 (PI: [0.014, 0.117])
- **Utilization MAE**: 4.8 pp (PI: [1.8, 12.5])

### Notable Discrepancies (within tolerance)
- **VGR waiting time**: sim 59 s vs observed 23 s — vgr resources are busier in simulation due to aggregated demand from all variants.
- **Release spacing median**: sim 16 s vs observed 3 s — burst structure produces wider spacing between bursts.
- **Largest utilization deviations**: vgr_1 (+11 pp), hbw_2 (+9 pp), ov_1 (+8 pp).

## Metamorphic Tests (10 replications)
**Result: ALL PASSED**

| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity at bottleneck | PASS | Waiting ↓ from 27.3→18.8 s, flow ↓ from 493.8→354.4 s |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | Cases entered ↑ 35.2→56.7, WIP ↑ 4.23→8.9 |
| MR3: FAILURES_ENABLED=False | PASS | Failure rate 0.0, flow ↓ 493.8→448.2 s |
| MR4: 2× SIMULATION_TIME | PASS | Cases entered 35.2→76.1 (2.16×, ≥1.5× threshold) |

## Summary
The simulation model faithfully reproduces the observed assembly line behaviour. All contract checks pass, all behavioural KPIs are within the ±20% tolerance threshold, and all metamorphic relations hold. The model correctly implements:
- 15 resources across 9 classes (all capacity 1)
- 9 product variants with distinct routing sequences
- Bursty two-regime arrival process
- Priority queue discipline at hbw resources
- FIFO at vgr and all other resources
- Intra-case concurrency (5 overlapping activity pairs)
- Early exit behaviour (scrap/abandonment)
- Failure and retry logic for 4 activities
- Deterministic seeded execution
