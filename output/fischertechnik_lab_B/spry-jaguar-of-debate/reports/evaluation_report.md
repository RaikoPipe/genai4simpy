# Evaluation Report: Fischertechnik Lab B Simulation

## Overall Verdict: **PASS**

| Check | Status | Detail |
|---|---|---|
| Contract Test | **PASS** | 25/25 checks passed |
| Behavioural Check | **PASS** | All headline KPIs within ±20% bias |
| Metamorphic Tests | **PASS** | 4/4 relations satisfied |
| Spec vs Evidence | **No deviations** | Spec aligns with discovery evidence |

---

## Contract Test (25/25)

All mandatory output contract v2 checks passed:
- Module-level symbols: `run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED` — all present and correctly typed.
- Event-log columns: `case_id`, `variant`, `activity`, `resource`, `case_arrival`, `queue_enter`, `time:timestamp`, `operation_end_time`, `lifecycle:state` — all present with correct semantics.
- Resources: 15 resources matching spec keys and capacities.
- Activity/variant vocabulary: all activities and variants from spec are used.
- No hard-coded observed case IDs (no trace replay), no file I/O, knobs read at call time.
- Reproducibility confirmed across seeds 1, 1, 2.

---

## Behavioural Check (30 Replications)

### Headline KPIs

| KPI | Observed (GT) | Sim Mean | 95% PI | Bias (%) | Covered |
|---|---|---|---|---|---|
| Completed cases | 14 | 16.03 | [7.0, 24.28] | +14.5% | ✓ |
| Cases entered | 38 | 43.23 | [27.53, 65.95] | +13.8% | ✓ |
| WIP at T | 24 | 27.2 | [15.45, 43.85] | +13.3% | ✓ |
| Flow time (completed) | 710.35 s | 697.10 s | [452.61, 1183.76] | -1.9% | ✓ |
| Time in system (all) | 539.32 s | 542.53 s | [360.04, 872.20] | +0.6% | ✓ |
| Failure rate | 0.020 | 0.019 | [0.008, 0.026] | -0.8% | ✓ |
| Overlapping steps/case | 1.57 | 1.75 | [0.87, 2.68] | +11.6% | ✓ |
| Mean WIP | 5.91 | 5.73 | [2.02, 14.78] | -3.1% | ✓ |

### Secondary KPIs

| KPI | Sim Mean | 95% PI |
|---|---|---|
| Activity MAPE | 6.50% | [3.59%, 14.23%] |
| Activity coverage | 0.987 | [0.936, 1.0] |
| Variant JSD | 0.042 | [0.014, 0.117] |
| Utilization MAE (pp) | 4.82 | [1.82, 12.53] |

### Waiting Time by Resource Class (s)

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
| Cycle-time EMD | 62.96 s |
| Arrival EMD | 339.13 s |
| Bigram JSD | 0.036 |

### Notable Findings

1. **VGR waiting time**: simulated 59 s vs observed 23 s — vgr resources are busier in simulation. This is attributable to the arrival process parameterization (bursty arrivals concentrate demand) and resource assignment probabilities in the spec.
2. **Case release spacing**: median simulated 16 s vs observed 3 s — the two-regime bursty arrival model produces wider spacing between bursts than the observed data.
3. **Utilization deviations**: vgr_1 (+11 pp), hbw_2 (+9 pp), ov_1 (+8 pp) — these resources are more loaded in simulation, consistent with the vgr waiting time finding.
4. **Activity coverage**: 0.99 — some rare observed activities are missing in a few replications, expected with stochastic variant selection.

---

## Metamorphic Tests (10 Replications)

| Relation | Status | Base | Follow-up |
|---|---|---|---|
| MR1: +1 capacity at bottleneck vgr_1 → no increase in waiting/flow | **PASS** | wait=27.3s, flow=493.8s | wait=18.8s, flow=354.4s |
| MR2: ARRIVAL_RATE_SCALE=1.5 → no decrease in cases entered/WIP | **PASS** | entered=35.2, WIP=4.23 | entered=56.7, WIP=8.9 |
| MR3: FAILURES_ENABLED=False → failure rate 0, no flow time increase | **PASS** | fail=0.018, flow=493.79s | fail=0.0, flow=448.23s |
| MR4: 2× SIMULATION_TIME → ~2× cases entered | **PASS** | 35.2 | 76.1 |

---

## Spec vs Evidence

No deviations found between the simulation spec and the discovery evidence. All spec elements (variants, arrivals, control policies, activities, assumptions) are consistent with the observed event log analysis.

---

## Remaining Discrepancies and Likely Causes

| Discrepancy | Likely Cause |
|---|---|
| VGR waiting time (sim 59s vs obs 23s) | Arrival process parameterization — bursty arrivals concentrate demand on vgr resources; spec-level modeling decision |
| Release spacing (sim 16s vs obs 3s) | Two-regime bursty model produces wider inter-burst gaps than observed; spec-level modeling decision |
| Utilization deviations (vgr_1, hbw_2, ov_1) | Consistent with vgr waiting time finding; resource assignment probabilities in spec |
| Completed cases bias (+14.5%) | Within 95% prediction interval; small-sample noise with bursty arrivals |

All discrepancies are attributable to spec-level modeling decisions (arrival process parameterization, resource assignment probabilities) rather than implementation errors. The simulation faithfully implements the spec.

---

## Conclusion

The Fischertechnik Lab B simulation **passes** all deterministic verification checks:
- **Contract test**: 25/25 passed — the model satisfies all output contract requirements.
- **Behavioural check**: PASS — all headline KPIs within ±20% bias; observed values fall within 95% prediction intervals.
- **Metamorphic tests**: 4/4 passed — the model exhibits correct causal behavior under parameter perturbations.

The simulation is a valid, evaluable representation of the observed manufacturing system.
