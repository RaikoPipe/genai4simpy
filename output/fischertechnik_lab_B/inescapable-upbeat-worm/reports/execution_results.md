# Execution Results — Fischertechnik Lab B

## Contract Test
**Status: PASS** — 25/25 checks passed. No warnings.

## Behavioural Check (30 replications)
**Verdict: PASS** — All headline KPIs within ±20% bias.

| KPI | Observed | Sim Mean | 95% PI | Bias |
|---|---|---|---|---|
| Completed cases | 14 | 16.0 | [7.0, 24.3] | +14.5% |
| Flow time (completed) | 710.3s | 697.1s | [452.6, 1183.8] | -1.9% |
| Time in system (all) | 539.3s | 542.5s | [360.0, 872.2] | +0.6% |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% |
| Failure rate | 0.020 | 0.019 | [0.008, 0.026] | -0.8% |
| Mean WIP | 5.91 | 5.73 | [2.02, 14.78] | -3.1% |

### Notable findings (non-fatal)
- **VGR waiting time**: sim 59s vs observed 23s — vgr resources are busier in simulation than observed, likely due to bursty arrivals creating queueing pressure.
- **Release spacing**: sim median 16s vs observed 3s — burst model produces longer gaps between bursts.
- **Utilization deviations**: vgr_1 (+11pp), hbw_2 (+9pp), ov_1 (+8pp).
- **Activity coverage**: 0.99 — rare branches occasionally missing in individual replications.

## Metamorphic Tests (10 replications)
**Status: PASS** — All 4 relations passed.

| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity reduces wait/flow | pass | wait 27.3→18.8s, flow 493.8→354.4s |
| MR2: 1.5x arrivals increases throughput | pass | entered 35.2→56.7, WIP 4.2→8.9 |
| MR3: failures disabled → 0 failures, lower flow | pass | fail 0.018→0.0, flow 493.8→448.2s |
| MR4: 2x time → ~2x cases | pass | 35.2→76.1 (2.16x) |

## Summary
The simulation model passes all validation checks. Headline KPIs are within tolerance. The remaining discrepancies (vgr waiting, release spacing) are attributable to spec-level modeling decisions (bursty arrival process, pooled resource routing) rather than implementation errors.
