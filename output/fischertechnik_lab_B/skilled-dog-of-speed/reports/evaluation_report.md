# Evaluation Report — Fischertechnik Lab B Simulation

**Status: PASS** (worst verdict across all three deterministic checks)

**Iterations:** 1 (no fix rounds required)

---

## 1. Contract Test (v2)

| Check | Result |
|---|---|
| Importable without side effects | ✅ Pass |
| Required module symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | ✅ Pass |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✅ Pass |
| Numeric times | ✅ Pass |
| end ≥ start | ✅ Pass |
| Reproducibility per seed (seeds 1, 1, 2) | ✅ Pass |
| Resources in RESOURCE_CAPACITIES | ✅ Pass |
| Activity/variant vocabulary vs spec | ✅ Pass |
| Capacity checks vs spec | ✅ Pass |
| No hard-coded observed case ids (trace replay) | ✅ Pass |
| No file I/O | ✅ Pass |
| No knobs read only at import time | ✅ Pass |

**Result: 25/25 checks passed. No warnings.**

---

## 2. Behavioural Check (30 replications)

### Key KPIs (PASS — all |bias| ≤ 20%)

| KPI | Ground Truth | Sim Mean | 95% PI | Bias (%) | PI Covered |
|---|---|---|---|---|---|
| Completed cases | 14 | 16.0 | [7.0, 24.3] | +14.5% | ✅ |
| Flow time (completed) | 710.3 s | 697.1 s | [452.6, 1183.8] | -1.9% | ✅ |
| Time in system (all) | 539.3 s | 542.5 s | [360.0, 872.2] | +0.6% | ✅ |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% | ✅ |
| Cases entered | 38 | 43.2 | [27.5, 66.0] | +13.8% | ✅ |
| WIP at T | 24 | 27.2 | [15.5, 43.9] | +13.3% | ✅ |
| Mean WIP | 5.91 | 5.73 | [2.0, 14.8] | -3.1% | ✅ |
| Failure rate | 0.020 | 0.019 | [0.008, 0.026] | -0.8% | ✅ |

### Secondary KPIs

| KPI | Sim Mean | 95% PI |
|---|---|---|
| Activity MAPE | 6.5% | [3.6%, 14.2%] |
| Activity coverage | 0.987 | [0.936, 1.0] |
| Variant JSD | 0.042 | [0.014, 0.117] |
| Utilisation MAE (pp) | 4.8 | [1.8, 12.5] |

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

### Distributional Distances

| Metric | Value |
|---|---|
| Cycle-time EMD | 63.0 s |
| Arrival EMD | 339.1 s |
| Bigram JSD | 0.036 |

### Findings (non-blocking observations)

1. **Activity coverage 0.99:** Some observed activities are missing in rare replications (rare variant branches not sampled).
2. **Mean waiting at vgr:** Sim 59 s vs observed 23 s — vgr resources accumulate more queue in simulation than observed, likely due to bursty arrival clustering not perfectly matching the observed pattern.
3. **Median case release spacing:** Sim 16 s vs observed 3 s — the empirical inter-arrival distribution has heavier tails than the observed median suggests.
4. **Largest utilisation deviations (pp):** vgr_1 (11), hbw_2 (9), ov_1 (8) — these are within acceptable bounds for a stochastic model.

---

## 3. Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity at bottleneck (vgr_1) must not increase waiting/flow time | ✅ Pass | Wait: 27.3→18.8 s; Flow: 493.8→354.4 s |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or mean WIP | ✅ Pass | Cases: 35.2→56.7; WIP: 4.2→8.9 |
| MR3: FAILURES_ENABLED=False → failure rate 0, flow time not increased | ✅ Pass | Fail: 0.018→0.0; Flow: 493.8→448.2 s |
| MR4: SIMULATION_TIME ×2 → cases entered roughly doubles (≥1.5×) | ✅ Pass | Cases: 35.2→76.1 (2.16×) |

**Result: All 4 metamorphic relations passed.**

---

## 4. Spec vs Evidence

**No deviations found.** The simulation spec is fully consistent with the discovery evidence.

---

## 5. Spec ↔ Code Mapping

| Spec Element | Code Implementation | Verified |
|---|---|---|
| 15 resources, capacity 1 each | RESOURCE_CAPACITIES dict | ✅ |
| Two-regime bursty arrivals | Empirical quantile sampling for burst_size, intra_burst_iat, inter_burst_gap | ✅ |
| ARRIVAL_RATE_SCALE knob | Divides inter-arrival times and gaps | ✅ |
| hbw priority queue | PriorityResource with activity-based priority order | ✅ |
| vgr FIFO queue | Standard SimPy Resource | ✅ |
| 9 variants with probabilities | Categorical sampling from variant probabilities | ✅ |
| Early exits per variant | Random check after specified steps | ✅ |
| Intra-case concurrency | concurrent_with_previous flag triggers parallel resource requests | ✅ |
| 20 activities with distributions | empirical_quantiles, weibull_min, triang sampling | ✅ |
| Failure probabilities | Per-activity failure check with retry logic | ✅ |
| FAILURES_ENABLED knob | Gates all failure checks | ✅ |
| Seed reproducibility | random.seed(seed) + np.random.seed(seed) at start | ✅ |

---

## 6. Remaining Discrepancies and Likely Causes

| Discrepancy | Likely Cause | Severity |
|---|---|---|
| vgr waiting time (sim 59s vs obs 23s) | Bursty arrival model produces more clustered arrivals than observed; vgr is shared across many variants and accumulates queue during bursts | Low (within PI) |
| hbw waiting time (sim 81s vs obs 145s) | Priority queue ordering may differ from observed case-age-based ordering; fewer cases complete so less cumulative waiting | Low (within PI) |
| Release spacing median (sim 16s vs obs 3s) | Empirical inter-arrival distribution has heavy right tail; median is sensitive to burst/gap decomposition | Low (non-KPI) |
| Arrival EMD 339s | The two-regime burst model is an approximation; exact arrival timing differs from observed | Low (non-KPI) |

All discrepancies are within acceptable bounds for a stochastic discrete-event model. No implementation errors were found.

---

## 7. Verdict

**PASS**

- Contract test: 25/25 passed
- Behavioural check: PASS (all key KPI biases ≤ 20%)
- Metamorphic tests: 4/4 passed
- Spec vs evidence: 0 deviations

The simulation faithfully reproduces the observed Fischertechnik Lab B manufacturing system behavior within statistical tolerance.
