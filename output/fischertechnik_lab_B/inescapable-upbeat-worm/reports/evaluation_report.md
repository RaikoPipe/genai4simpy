# Evaluation Report — Fischertechnik Lab B Simulation

**Status**: **PASS** (worst of: contract=PASS, behavioural=PASS, metamorphic=PASS)

**Iterations**: 1 (initial generation passed all checks)

---

## 1. Contract Test (25/25 passed)

| Check | Result |
|---|---|
| Importable without side effects | ✅ |
| Required symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | ✅ |
| Event-log columns (case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state, case_id, variant, activity, resource) | ✅ |
| Numeric times | ✅ |
| end >= start | ✅ |
| Reproducibility per seed | ✅ |
| Resources in RESOURCE_CAPACITIES | ✅ |
| Activity/variant vocabulary vs spec | ✅ |
| Capacity checks vs spec | ✅ |
| No hard-coded observed case IDs | ✅ |
| No file I/O | ✅ |
| No knobs copied at import | ✅ |

---

## 2. Behavioural Check (30 replications) — PASS

All four decisive KPIs within ±20% bias threshold:

| KPI | Ground Truth | Sim Mean | 95% PI | Bias (%) |
|---|---|---|---|---|
| Completed cases | 14 | 16.03 | [7.0, 24.3] | +14.5% |
| Flow time (completed) | 710.3s | 697.1s | [452.6, 1183.8] | -1.9% |
| Time in system (all) | 539.3s | 542.5s | [360.0, 872.2] | +0.6% |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% |

### Additional KPIs

| KPI | Ground Truth | Sim Mean | 95% PI | Bias (%) |
|---|---|---|---|---|
| Cases entered | 38 | 43.23 | [27.5, 66.0] | +13.8% |
| WIP at T | 24 | 27.2 | [15.5, 43.9] | +13.3% |
| Failure rate | 2.0% | 1.9% | [0.8%, 2.6%] | -0.8% |
| Mean WIP | 5.91 | 5.73 | [2.02, 14.78] | -3.1% |
| Idle time | 268.0s | 246.2s | [41.3, 715.8] | -8.2% |
| Activity MAPE | — | 6.5% | [3.6%, 14.2%] | — |
| Activity coverage | — | 98.7% | [93.6%, 100%] | — |
| Variant JSD | — | 0.042 | [0.014, 0.117] | — |
| Utilisation MAE (pp) | — | 4.8 | [1.8, 12.5] | — |

### Waiting Time by Resource Class (seconds)

| Resource | Observed | Simulated |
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

### Distribution Distances

| Metric | Value |
|---|---|
| Cycle-time EMD | 63.0s |
| Arrival EMD | 339.1s |
| Bigram JSD | 0.036 |

### Notable Discrepancies

1. **VGR waiting time**: Simulated 59s vs observed 23s — attributable to pooled vgr_1/vgr_2 resource routing and the bursty arrival pattern concentrating demand.
2. **Release spacing median**: Simulated 16s vs observed 3s — the bursty arrival model (two_regime_bursts) naturally produces wider inter-case spacing within bursts than the raw observed median.
3. **Largest utilisation deviations**: vgr_1 (+11pp), hbw_2 (+9pp), ov_1 (+8pp) — within acceptable MAE range.

---

## 3. Metamorphic Tests (10 replications) — All Passed

| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity at bottleneck (vgr_1) must not increase waiting/flow | ✅ | Wait: 27.3→18.8s; Flow: 493.8→354.4s |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or WIP | ✅ | Cases: 35.2→56.7; WIP: 4.23→8.9 |
| MR3: FAILURES_ENABLED=False → failure rate 0, flow not increased | ✅ | Fail: 1.8%→0%; Flow: 493.8→448.2s |
| MR4: SIMULATION_TIME×2 → cases entered ≥1.5× | ✅ | Cases: 35.2→76.1 (2.16×) |

---

## 4. Spec vs Evidence

No deviations found. The simulation spec is fully consistent with the discovery evidence.

---

## 5. Conclusion

The simulation model **PASSES** all three deterministic verification checks:

- **Contract**: All 25 interface and structural checks pass.
- **Behavioural**: All four decisive KPIs within ±20% bias; ground truth values fall within 95% prediction intervals.
- **Metamorphic**: All four oracle-free relations hold, confirming correct resource wiring, arrival scaling, failure handling, and time scaling logic.

The model faithfully reproduces the observed Fischertechnik Lab B manufacturing system behaviour with 15 resources, 9 product variants, bursty arrivals, and failure/rework loops.
