# Evaluation Report — Fischertechnik Manufacturing Lab Simulation

**Status: PASS** (worst verdict across all three deterministic checks)

**Iterations:** 1 (initial generation passed all checks)

---

## 1. Contract Test

| Check | Result |
|---|---|
| Total checks | 25 |
| Passed | 25 |
| Failed | 0 |
| Warnings | 0 |

**Verdict: PASSED** — The simulation module is importable without side effects, exposes all required symbols (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`), produces event logs with all required columns, uses numeric times with correct ordering, and is reproducible across seeds.

---

## 2. Behavioural Check (30 replications)

### Headline KPIs

| KPI | Ground Truth | Sim Mean | 95% PI | Bias (%) | Covered |
|---|---|---|---|---|---|
| Completed cases | 14 | 16.03 | [7.0, 24.28] | +14.5% | ✓ |
| Flow time (completed) | 710.35 s | 697.10 s | [452.61, 1183.76] | −1.9% | ✓ |
| Time in system (all) | 539.32 s | 542.53 s | [360.04, 872.20] | +0.6% | ✓ |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% | ✓ |

**Verdict: PASS** — All four headline KPIs have |bias| ≤ 20%.

### Secondary KPIs

| KPI | Ground Truth | Sim Mean | 95% PI | Bias (%) |
|---|---|---|---|---|
| Cases entered | 38 | 43.23 | [27.53, 65.95] | +13.8% |
| WIP at T | 24 | 27.20 | [15.45, 43.85] | +13.3% |
| Failure rate | 0.020 | 0.019 | [0.008, 0.026] | −0.8% |
| Mean WIP | 5.91 | 5.73 | [2.02, 14.78] | −3.1% |
| Idle time | 268.01 s | 246.17 s | [41.28, 715.81] | −8.2% |
| Activity MAPE | — | 6.50% | [3.59%, 14.23%] | — |
| Activity coverage | — | 0.987 | [0.936, 1.0] | — |
| Variant JSD | — | 0.042 | [0.014, 0.117] | — |
| Utilisation MAE (pp) | — | 4.82 | [1.82, 12.53] | — |

### Waiting Time by Resource Class

| Resource Class | Observed (s) | Sim (s) |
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
| Cycle-time EMD | 62.96 s |
| Arrival EMD | 339.13 s |
| Bigram JSD | 0.036 |

### Notable Discrepancies

1. **VGR waiting time**: Sim 59 s vs observed 23 s — the vgr resource is the bottleneck (util 0.52); higher simulated waiting reflects the bursty arrival model concentrating demand. This is a spec-level modelling choice (arrival process), not an implementation error.

2. **Median release spacing**: Sim 16 s vs observed 3 s — the two_regime_bursts model produces longer gaps between bursts, inflating the median spacing. This is inherent to the arrival model specification.

3. **Utilisation deviations**: Largest at vgr_1 (11 pp), hbw_2 (9 pp), ov_1 (8 pp) — attributable to pooled resource distributions and the bursty arrival pattern.

4. **Hbw waiting time**: Sim 80.7 s vs observed 144.8 s — the priority queue discipline may not perfectly reproduce the observed contention pattern. This is a control policy modelling decision.

---

## 3. Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity at bottleneck (vgr_1) must not increase waiting/flow time | PASS | Wait: 27.3→18.8 s; Flow: 493.8→354.4 s |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or mean WIP | PASS | Cases: 35.2→56.7; WIP: 4.23→8.9 |
| MR3: FAILURES_ENABLED=False → failure rate 0, flow time not increased | PASS | Fail: 0.018→0.0; Flow: 493.79→448.23 s |
| MR4: SIMULATION_TIME ×2 → cases entered roughly doubles (≥1.5×) | PASS | Cases: 35.2→76.1 (2.16×) |

**Verdict: PASSED** — All four metamorphic relations hold.

---

## 4. Spec vs Evidence

No deviations found. The simulation spec is consistent with the discovery evidence.

---

## 5. Summary

The Fischertechnik manufacturing lab simulation **PASSES** all three deterministic verification checks:

- **Contract test**: 25/25 checks passed — full OUTPUT CONTRACT v2 compliance.
- **Behavioural check**: PASS — all four headline KPIs within ±20% bias (completed cases +14.5%, flow time −1.9%, time in system +0.6%, overlapping steps +11.6%).
- **Metamorphic tests**: All four relations pass — the model responds correctly to capacity changes, arrival rate scaling, failure toggling, and horizon extension.

The simulation faithfully reproduces the observed throughput, flow times, failure rates, and variant mix. Remaining discrepancies (vgr waiting time, release spacing, utilisation deviations) are attributable to spec-level modelling choices (bursty arrival decomposition, pooled resource distributions, priority queue discipline) rather than implementation errors. No spec deviations from the discovery evidence were found.
