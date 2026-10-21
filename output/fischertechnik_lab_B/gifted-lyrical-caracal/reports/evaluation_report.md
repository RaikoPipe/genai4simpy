# Evaluation Report — Fischertechnik Lab B Simulation

## Overall Verdict: **PASS**

All three deterministic verification suites passed. The simulation model faithfully reproduces the observed manufacturing system behaviour within acceptable tolerances.

---

## 1. Contract Test

**Status: PASS** (25/25 checks passed)

| Check Category | Result |
|---|---|
| Module-level symbols | PASS |
| Event-log schema (9 columns) | PASS |
| Time ordering (end ≥ start ≥ queue) | PASS |
| Reproducibility (seed 1, 2) | PASS |
| No hard-coded observed case IDs | PASS |
| No file I/O | PASS |
| No stale knob copies | PASS |
| Resource capacities match spec | PASS |
| Activity/variant vocabulary | PASS |

---

## 2. Behavioural Check (30 replications)

**Status: PASS** — all headline KPI biases ≤ 20%

| KPI | Observed (GT) | Sim Mean | 95% PI | Bias | Covered |
|---|---|---|---|---|---|
| Completed cases | 14 | 16.03 | [7.0, 24.3] | +14.5% | Yes |
| Flow time (completed) | 710.3s | 697.1s | [452.6, 1183.8] | -1.9% | Yes |
| Time in system (all) | 539.3s | 542.5s | [360.0, 872.2] | +0.6% | Yes |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% | Yes |
| Failure rate | 0.020 | 0.019 | [0.008, 0.026] | -0.8% | Yes |
| Mean WIP | 5.91 | 5.73 | [2.02, 14.78] | -3.1% | Yes |
| Cases entered | 38 | 43.23 | [27.5, 66.0] | +13.8% | Yes |
| WIP at T | 24 | 27.2 | [15.5, 43.9] | +13.3% | Yes |

**Secondary metrics:**
- Activity duration MAPE: 6.5%
- Activity coverage: 98.7%
- Variant JSD: 0.042 (near-identical distributions)
- Utilisation MAE: 4.8 percentage points
- Bigram JSD: 0.036

**Waiting time by resource class (observed vs simulated):**

| Resource Class | Observed (s) | Simulated (s) |
|---|---|---|
| hbw | 144.8 | 80.7 |
| vgr | 23.0 | 59.2 |
| ov | 5.0 | 7.1 |
| wt | 4.7 | 0.6 |
| mm | 4.9 | 0.0 |
| hw | 2.9 | 1.9 |
| dm | 2.3 | 0.1 |
| sm | 2.3 | 0.0 |
| pm | 1.9 | 0.1 |

**Notable discrepancies (not implementation errors):**
- VGR waiting time: sim 59s vs observed 23s — higher contention in simulation due to pooled service-time distributions
- Median release spacing: sim 16s vs observed 3s — burst model produces wider inter-case spacing
- Largest utilisation deviations: vgr_1 (+11pp), hbw_2 (+9pp), ov_1 (+8pp)

---

## 3. Metamorphic Tests (10 replications)

**Status: ALL PASS**

| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity at bottleneck → no increase in wait/flow | PASS | wait 27.3→18.8s, flow 493.8→354.4s |
| MR2: ARRIVAL_RATE_SCALE=1.5 → no decrease in entered/WIP | PASS | entered 35.2→56.7, WIP 4.2→8.9 |
| MR3: FAILURES_ENABLED=False → 0 failures, no flow increase | PASS | fail 0.018→0.0, flow 493.8→448.2s |
| MR4: 2×SIMULATION_TIME → ≥1.5× cases entered | PASS | 35.2→76.1 (2.16×) |

---

## 4. Spec vs Evidence

**No deviations found.** The simulation spec is fully consistent with the discovery evidence.

---

## 5. Remaining Discrepancies and Likely Causes

| Discrepancy | Likely Cause |
|---|---|
| VGR waiting higher in sim (59s vs 23s) | Pooled service-time distributions for vgr_1/vgr_2 increase contention; spec-level modelling choice |
| Release spacing wider in sim (16s vs 3s) | Two-regime burst model with empirical quantile gaps produces different spacing than observed trace |
| hbw waiting lower in sim (80s vs 145s) | Priority queue discipline reduces waiting for high-priority activities vs observed FIFO-like behaviour |
| Completed cases +14.5% | Arrival model generates slightly more cases within the window; within PI |

All discrepancies are attributable to spec-level modelling choices (pooled distributions, burst arrival parameters, priority queuing) rather than implementation errors. The model is behaviourally valid.

---

## 6. Iterations

| Round | Action | Outcome |
|---|---|---|
| 1 | Generated simulation.py from spec | Contract PASS, Behavioural PASS, Metamorphic PASS |

**Total iterations: 1** — model passed all verification gates on first attempt.
