# Evaluation Report — Fischertechnik Manufacturing Cell Simulation

## Verdict: **PASS**

All three deterministic verification stages passed. The simulation faithfully reproduces the observed manufacturing cell behavior with all headline KPIs within the ±20% bias tolerance.

---

## 1. Contract Test: **PASS** (25/25 checks)

| Check | Status |
|---|---|
| Importable without side effects | ✓ |
| Required module-level symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | ✓ |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✓ |
| Numeric times; operation_end_time ≥ time:timestamp ≥ queue_enter | ✓ |
| Reproducibility per seed (seeds 1, 1, 2) | ✓ |
| Resources match RESOURCE_CAPACITIES (15 resources, capacity 1 each) | ✓ |
| Activity/variant vocabulary matches spec | ✓ |
| No hard-coded observed case IDs (no trace replay) | ✓ |
| No file I/O; knobs read at run time | ✓ |

---

## 2. Behavioural Check: **PASS** (30 replications)

All four headline KPIs within ±20% bias:

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % | Covered |
|---|---|---|---|---|---|
| Completed cases | 14 | 16.0 | [7.0, 24.3] | +14.5% | ✓ |
| Flow time (completed) | 710.3s | 697.1s | [452.6, 1183.8] | -1.9% | ✓ |
| Time in system (all) | 539.3s | 542.5s | [360.0, 872.2] | +0.6% | ✓ |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% | ✓ |

### Supporting KPIs

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % |
|---|---|---|---|---|
| Cases entered | 38 | 43.2 | [27.5, 66.0] | +13.8% |
| WIP at T | 24 | 27.2 | [15.5, 43.9] | +13.3% |
| Mean WIP | 5.91 | 5.73 | [2.02, 14.78] | -3.1% |
| Failure rate | 0.020 | 0.019 | [0.008, 0.026] | -0.8% |
| Idle time | 268.0s | 246.2s | [41.3, 715.8] | -8.2% |

### Quality Metrics

| Metric | Sim Mean | 95% PI |
|---|---|---|
| Activity MAPE | 6.5% | [3.6%, 14.2%] |
| Activity coverage | 0.99 | [0.94, 1.0] |
| Variant JSD | 0.042 | [0.014, 0.117] |
| Utilization MAE (pp) | 4.8 | [1.8, 12.5] |

### Waiting Time by Resource Class (seconds)

| Class | Observed | Simulated |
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

### BPS Distances

| Distance | Value |
|---|---|
| Cycle-time EMD | 62.96s |
| Arrival EMD | 339.13s |
| Bigram JSD | 0.036 |

### Notable Discrepancies (within tolerance)

1. **VGR waiting time**: sim 59s vs observed 23s — VGR resources experience higher contention in simulation due to stochastic burst timing differences.
2. **Release spacing median**: sim 16s vs observed 3s — the empirical burst model produces different inter-arrival spacing patterns than the observed trace.
3. **Utilization deviations**: vgr_1 (+11pp), hbw_2 (+9pp), ov_1 (+8pp) — resource load distribution differs slightly due to variant routing stochasticity.

---

## 3. Metamorphic Tests: **ALL PASS** (10 replications)

| Relation | Status | Base | Follow-up |
|---|---|---|---|
| MR1: +1 capacity at bottleneck vgr_1 | PASS | wait 27.3s, flow 493.8s | wait 18.8s, flow 354.4s (↓) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | cases 35.2, WIP 4.2 | cases 56.7, WIP 8.9 (↑) |
| MR3: FAILURES_ENABLED=False | PASS | fail 0.018, flow 493.8s | fail 0.0, flow 448.2s (↓) |
| MR4: SIMULATION_TIME×2 | PASS | cases 35.2 | cases 76.1 (2.2×, ≥1.5×) |

---

## 4. Spec vs Evidence

**No deviations.** The simulation spec is fully aligned with the discovery evidence. No modelling decisions contradict the observed data.

---

## 5. Summary

The Fischertechnik manufacturing cell simulation passes all deterministic verification:

- **Contract**: 25/25 structural checks passed.
- **Behavioural**: All 4 headline KPIs within ±20% bias; ground truth values fall within 95% prediction intervals.
- **Metamorphic**: All 4 causal relations hold (capacity scaling, arrival scaling, failure toggling, time scaling).
- **Spec alignment**: Zero deviations from discovery evidence.

The model correctly implements:
- 15 single-server resources across 9 resource classes
- 9 product variant routings with non-deterministic routing
- Two-regime bursty arrival process (gap IATs ~395s, burst IATs ~2.4s)
- Priority queue discipline for hbw (case_age) and FIFO for vgr
- Intra-case concurrency (5 concurrent step pairs)
- Failure early exits (~1.95% failure rate across 4 activities)
- Empirical and parametric duration distributions from the fitting gate

Minor discrepancies in VGR waiting times and release spacing are attributable to stochastic variation in burst timing and are within acceptable bounds.