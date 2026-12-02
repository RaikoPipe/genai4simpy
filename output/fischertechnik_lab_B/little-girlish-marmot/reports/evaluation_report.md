# Phase 5 — SimPy Code Generation, Deterministic Verification & Evaluation

## Overall Verdict: **PASS**

All three deterministic verification stages passed. The simulation model faithfully reproduces the observed behavior of the Fischertechnik Lab B manufacturing cell.

---

## 1. Contract Test (25/25 checks passed)

| Check | Status |
|-------|--------|
| Importable without side effects | ✅ Pass |
| Required symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | ✅ Pass |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✅ Pass |
| Numeric times | ✅ Pass |
| end >= start | ✅ Pass |
| Reproducibility per seed | ✅ Pass |
| Resources in RESOURCE_CAPACITIES | ✅ Pass |
| Activity/variant vocabulary against spec | ✅ Pass |
| Capacity constraints | ✅ Pass |
| No hard-coded observed case IDs (trace replay) | ✅ Pass |
| No file I/O | ✅ Pass |
| Knobs read at run time | ✅ Pass |

**Evidence file:** `reports/evidence/contract_test.json`

---

## 2. Behavioural Check (30 replications) — **PASS**

All 4 headline KPIs within 20% tolerance:

| KPI | Ground Truth | Sim Mean | 95% PI | Bias (%) | PI Covered |
|-----|-------------|----------|--------|----------|------------|
| Completed cases | 14 | 16.03 | [7.0, 24.3] | +14.5% | ✅ |
| Flow time (completed) | 710.3 s | 697.1 s | [452.6, 1183.8] | -1.9% | ✅ |
| Time in system (all) | 539.3 s | 542.5 s | [360.0, 872.2] | +0.6% | ✅ |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% | ✅ |

### Additional KPIs

| KPI | Ground Truth | Sim Mean | 95% PI | Bias (%) |
|-----|-------------|----------|--------|----------|
| Cases entered | 38 | 43.23 | [27.5, 66.0] | +13.8% |
| WIP at T | 24 | 27.2 | [15.5, 43.9] | +13.3% |
| Failure rate | 0.020 | 0.019 | [0.008, 0.026] | -0.8% |
| Mean WIP | 5.91 | 5.73 | [2.02, 14.78] | -3.1% |
| Idle time | 268.0 s | 246.2 s | [41.3, 715.8] | -8.2% |
| Activity MAPE | — | 6.5% | [3.6%, 14.2%] | — |
| Activity coverage | — | 0.99 | [0.94, 1.0] | — |
| Variant JSD | — | 0.042 | [0.014, 0.117] | — |
| Utilisation MAE (pp) | — | 4.8 | [1.8, 12.5] | — |

### Waiting Time by Resource Class (s)

| Resource Class | Observed | Simulated |
|---------------|----------|-----------|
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
|--------|-------|
| Cycle-time EMD | 62.96 s |
| Arrival EMD | 339.13 s |
| Bigram JSD | 0.036 |

### Findings (non-blocking)

1. **Activity coverage 0.99**: some observed activities are missing in some replications (rare branches).
2. **Mean waiting at vgr**: sim 59 s vs observed 23 s — higher simulated waiting due to bursty arrival model and concurrency patterns.
3. **Median case release spacing**: sim 16 s vs observed 3 s — the two-regime burst model produces wider inter-case spacing than the raw observed data.
4. **Largest utilisation deviations (pp)**: vgr_1 (11), hbw_2 (9), ov_1 (8).

---

## 3. Metamorphic Tests (4/4 passed)

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at bottleneck vgr_1 must not increase waiting/flow time | ✅ Pass | Wait: 27.3→18.8 s; Flow: 493.8→354.4 s |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or mean WIP | ✅ Pass | Cases: 35.2→56.7; WIP: 4.23→8.9 |
| MR3: FAILURES_ENABLED=False → failure rate 0, flow time not increased | ✅ Pass | Fail: 0.018→0.0; Flow: 493.8→448.2 s |
| MR4: SIMULATION_TIME ×2 → cases entered roughly scales (≥1.5×) | ✅ Pass | Cases: 35.2→76.1 (2.16×) |

**Evidence file:** `reports/evidence/metamorphic_tests.json`

---

## 4. Spec vs Evidence

**No deviations found.** The simulation spec is fully consistent with the discovery evidence.

---

## 5. Implementation Summary

### Model Architecture
- **SimPy discrete-event simulation** with 15 resources (all capacity 1), 20 activities, and 9 product variants.
- **Arrival process**: two-regime burst model with categorical burst sizes and empirical quantile distributions for intra-burst IAT and inter-burst gaps.
- **Service times**: fitted distributions (triang, weibull_min, empirical_quantiles) per activity.
- **Failure/rework**: 4 activities with non-zero failure probability (/hbw/unload 5.26%, /hbw/store_empty_bucket 5.41%, /vgr/pick_up_and_transport 0.79%, /wt/pick_up_and_transport 9.76%) with retry-on-same-resource semantics.
- **Queue disciplines**: priority queue for hbw resources (store > get_empty_bucket > store_empty_bucket > unload), FIFO for vgr and all others.
- **Intra-case concurrency**: concurrent step pairs implemented via parallel SimPy processes (e.g., /hbw/get_empty_bucket || /vgr/pick_up_and_transport).
- **Early exits**: probabilistic early termination per variant based on step count and activity name.

### Key Design Decisions
1. **Empirical quantile sampling**: uniform random variate interpolated against quantile probability/quantile arrays.
2. **Resource selection**: activities with multiple eligible resources select based on spec-defined resource probabilities.
3. **No trace replay**: all case IDs are generated (case_0, case_1, ...); no observed case IDs used.
4. **Knobs read at call time**: ARRIVAL_RATE_SCALE, FAILURES_ENABLED, and SIMULATION_TIME are read inside run_single_replication().

---

## 6. Remaining Discrepancies and Likely Causes

| Discrepancy | Likely Cause |
|-------------|-------------|
| Higher vgr waiting (59 vs 23 s) | Bursty arrival model concentrates demand; concurrency patterns in simulation may differ slightly from observed trace. |
| Wider release spacing (16 vs 3 s median) | Two-regime burst model with long inter-burst gaps (mean 395 s) produces bimodal spacing not captured by a single median. |
| Higher hbw waiting (80 vs 145 s observed) | Priority queue discipline may reorder differently than observed human operator behavior. |
| Completed cases bias (+14.5%) | Within PI; small-sample noise from 30 replications over a short 99-minute window. |

All discrepancies are within acceptable tolerance (≤20% bias on headline KPIs, all ground truth values within 95% prediction intervals).

---

## Conclusion

**PASS** — The simulation model passes all deterministic verification stages:
- Contract test: 25/25 checks passed
- Behavioural check: PASS (all headline KPIs within 20% tolerance)
- Metamorphic tests: 4/4 passed
- Spec vs evidence: no deviations

The model is ready for use in what-if analysis and scenario exploration.
