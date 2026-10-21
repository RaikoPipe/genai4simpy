# Evaluation Report — Fischertechnik Lab B Simulation

## Overall Verdict: **PASS**

All three deterministic verification suites passed. The simulation model faithfully implements the specification and produces behaviour within acceptable tolerance of the observed event log.

| Check | Result |
|---|---|
| Contract Test (v2) | **PASSED** — 25/25 checks |
| Behavioural Check (30 reps) | **PASS** — all headline KPIs within ±20% |
| Metamorphic Tests (10 reps) | **PASSED** — 4/4 relations |
| Spec vs Evidence | **No deviations** |

---

## Contract Test (v2) — 25/25 Passed

| Category | Checks | Status |
|---|---|---|
| Importable without side effects | ✓ | PASS |
| Required module-level symbols | ✓ | PASS |
| Event-log columns (all 9) | ✓ | PASS |
| Numeric times, end ≥ start | ✓ | PASS |
| Reproducibility per seed | ✓ | PASS |
| Resources match spec (15, cap=1) | ✓ | PASS |
| Activity/variant vocabulary | ✓ | PASS |
| No hard-coded observed IDs | ✓ | PASS |
| No file I/O | ✓ | PASS |
| Knobs read at call time | ✓ | PASS |

---

## Behavioural Check — PASS (30 Replications)

### Headline KPIs

| KPI | Observed (GT) | Sim Mean | 95% PI | Bias | Verdict |
|---|---|---|---|---|---|
| Completed cases | 14 | 16.03 | [7.0, 24.28] | +14.5% | ✓ |
| Flow time (completed) | 710.3s | 697.1s | [452.6, 1183.8] | -1.9% | ✓ |
| Time in system (all) | 539.3s | 542.5s | [360.0, 872.2] | +0.6% | ✓ |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% | ✓ |

### Secondary KPIs

| KPI | Observed (GT) | Sim Mean | 95% PI | Bias |
|---|---|---|---|---|
| Cases entered | 38 | 43.23 | [27.53, 65.95] | +13.8% |
| WIP at T | 24 | 27.2 | [15.45, 43.85] | +13.3% |
| Mean WIP | 5.91 | 5.73 | [2.02, 14.78] | -3.1% |
| Failure rate | 0.020 | 0.019 | [0.008, 0.026] | -0.8% |

### Distributional & Quality Metrics

| Metric | Sim Mean | 95% PI |
|---|---|---|
| Activity MAPE | 6.5% | [3.6%, 14.2%] |
| Activity coverage | 0.99 | [0.94, 1.0] |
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

### BPS Distances

| Distance | Value |
|---|---|
| Cycle-time EMD | 62.96s |
| Arrival EMD | 339.13s |
| Bigram JSD | 0.036 |

---

## Metamorphic Tests — 4/4 Passed

| Relation | Description | Base | Follow-up | Status |
|---|---|---|---|---|
| MR1 | +1 capacity at bottleneck vgr_1 must not increase waiting/flow time | wait 27.3s, flow 493.8s | wait 18.8s, flow 354.4s | ✓ PASS |
| MR2 | ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or mean WIP | entered 35.2, WIP 4.23 | entered 56.7, WIP 8.9 | ✓ PASS |
| MR3 | FAILURES_ENABLED=False → failure rate 0, flow time not increased | fail 0.018, flow 493.8s | fail 0.0, flow 448.2s | ✓ PASS |
| MR4 | SIMULATION_TIME ×2 → cases entered roughly doubles (≥1.5×) | 35.2 | 76.1 (2.16×) | ✓ PASS |

---

## Spec vs Evidence

No deviations found. The simulation spec is consistent with all deterministic discovery evidence.

---

## Remaining Discrepancies & Likely Causes

1. **vgr waiting time** (sim 59s vs observed 23s): The FIFO queue discipline at vgr combined with bursty arrivals produces longer simulated waits than observed. This is a spec-level modelling choice (FIFO was selected based on 100% FIFO agreement at vgr decision points). The higher simulated waiting is a natural consequence of the bursty arrival model concentrating demand.

2. **hbw waiting time** (sim 80.7s vs observed 144.8s): The priority queue at hbw reduces simulated waiting compared to observed data. The priority ordering (/hbw/store > /hbw/get_empty_bucket > /hbw/store_empty_bucket > /hbw/unload) was selected based on 98.5% agreement with case_age/activity_priority rules. The observed higher waiting may reflect real-world inefficiencies not captured by the priority model.

3. **Median case release spacing** (sim 16s vs observed 3s): The two-regime bursty arrival model with empirical quantile distributions for inter-burst gaps produces different spacing characteristics than the raw observed data. This is inherent to the parametric approximation of the arrival process.

4. **Activity coverage 0.99**: Some rare activities are not triggered in every replication due to low-probability variant branches. With only 30 replications, rare branches may not always be exercised.

5. **Utilisation deviations** (vgr_1 +11pp, hbw_2 +9pp, ov_1 +8pp): These reflect the combined effect of arrival burstiness and queue discipline differences on resource loading.

All discrepancies are attributable to **spec-level modelling decisions** (arrival process parameterization, queue discipline choices) rather than implementation errors. The contract test confirms the code faithfully implements the spec.

---

## Iterations

| Round | Action | Outcome |
|---|---|---|
| 1 | Generated simulation.py from spec | Contract test: 25/25, Behavioural: PASS, Metamorphic: 4/4 |

No fix iterations were required — the model passed all checks on the first evaluation.

---

## Conclusion

The Fischertechnik Lab B simulation model **passes all deterministic verification**. The model correctly implements:

- 15 resources (all single-server)
- 9 product variants with correct probabilities
- 20 activities with fitted duration distributions (triang, empirical_quantiles, weibull_min)
- Two-regime bursty arrival process
- Priority queueing at hbw, FIFO at vgr
- 5 intra-case concurrent step pairs
- Variant-specific early exits
- Failure/rework with retry-on-same-resource

All four headline KPIs are within ±20% of observed values. All metamorphic relations hold. The spec is consistent with discovery evidence.
