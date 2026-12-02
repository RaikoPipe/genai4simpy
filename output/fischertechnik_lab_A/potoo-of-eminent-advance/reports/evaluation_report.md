# Evaluation Report — Fischertechnik Lab A Simulation

## Verdict: **PARTIAL**

**Worst deterministic verdict:** FAIL (behavioural check)

| Check | Status | Details |
|---|---|---|
| Contract Test v2 | ✅ PASS | 25/25 checks passed |
| Metamorphic Tests | ✅ PASS | 4/4 relations passed |
| Behavioural Check | ❌ FAIL | 3 KPIs exceed 20% bias threshold |

---

## Contract Test Results

All 25 contract checks passed:
- Module imports without side effects
- Required symbols present: `run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`
- Event-log columns correct: case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state
- Numeric times validated; end ≥ start constraints satisfied
- Reproducibility confirmed per seed
- Resources match spec; activity/variant vocabulary validated
- No hard-coded observed case IDs (trace replay) detected
- No file I/O or stale knob reads

---

## Behavioural KPIs (30 Replications)

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % | Covered |
|---|---|---|---|---|---|
| **completed_cases** | 3 | 10.1 | [5.7, 14.3] | **+236%** | ❌ |
| cases_entered | 18 | 20.8 | [11.7, 32.0] | +15.4% | ✅ |
| wip_at_T | 15 | 10.7 | [2.0, 23.4] | -28.7% | ✅ |
| **flow_time_completed_s** | 657.1 | 872.2 | [554.1, 1469.3] | **+32.7%** | ✅ |
| time_in_system_all_s | 662.0 | 725.8 | [418.8, 1180.5] | +9.6% | ✅ |
| failure_rate | 0.042 | 0.042 | [0.022, 0.064] | +0.9% | ✅ |
| **overlapping_steps_per_case** | 1.67 | 1.25 | [0.50, 2.11] | **-25.2%** | ✅ |
| mean_wip | 7.10 | 5.88 | [2.0, 12.4] | -17.2% | ✅ |
| activity_mape | — | 11.3 | [3.5, 20.8] | — | — |
| variant_jsd | — | 0.096 | [0.024, 0.249] | — | — |
| utilization_mae_pp | — | 6.6 | [2.2, 13.2] | — | — |

### Waiting Time by Resource Class

| Resource | Observed (s) | Sim (s) | Δ |
|---|---|---|---|
| hbw | 289.0 | 49.6 | -239.4 |
| vgr | 26.4 | 81.7 | +55.3 |
| sm | 2.7 | 7.4 | +4.7 |
| wt | 5.5 | 0.7 | -4.8 |
| mm | 6.2 | 0.2 | -6.0 |
| ov | 6.2 | 1.6 | -4.6 |
| dm | 4.1 | 0.2 | -3.9 |
| hw | 3.9 | 0.3 | -3.6 |
| pm | 3.2 | 0.5 | -2.7 |

### Distributional Distances

| Metric | Value |
|---|---|
| Cycle-time EMD | 284.4 s |
| Arrival EMD | 473.9 s |
| Bigram JSD | 0.052 |

---

## Metamorphic Test Results

| Relation | Status | Base | Follow-up |
|---|---|---|---|
| MR1: +1 capacity at bottleneck | ✅ PASS | wait=21.1s, flow=583.2s | wait=13.5s, flow=534.7s |
| MR2: ARRIVAL_RATE_SCALE=1.5 | ✅ PASS | entered=16.1, wip=3.83 | entered=22.9, wip=5.65 |
| MR3: FAILURES_ENABLED=False | ✅ PASS | fail=0.039, flow=583.2s | fail=0.0, flow=554.8s |
| MR4: 2× SIMULATION_TIME | ✅ PASS | entered=16.1 | entered=37.6 (2.3×) |

---

## Spec ↔ Evidence Deviations

The following spec deviations from the discovery evidence were identified. All are **explicit modelling decisions** per user guidance:

| Variant | Spec early_exit_probability | Observed | Rationale |
|---|---|---|---|
| WF_103 | 0.00 | 1.00 (2/2 cases stop mid-process) | Treated as window truncation |
| WF_104 | 0.00 | 1.00 (1/1 cases stop mid-process) | Treated as window truncation |
| WF_105 | 0.00 | 1.00 (2/2 cases stop mid-process) | Treated as window truncation |
| WF_108 | 0.00 | 1.00 (1/1 cases stop mid-process) | Treated as window truncation |
| WF_109 | 0.00 | 1.00 (1/1 cases stop mid-process) | Treated as window truncation |
| WF_1106 | 0.00 | 0.50 (1/2 cases stop mid-process) | Treated as window truncation |
| WF_1107 | 0.00 | 1.00 (2/2 cases stop mid-process) | Treated as window truncation |

**Correctly modelled:** WF_101 (50% exit after human_review) and WF_102 (50% exit after human_review) match evidence.

---

## Root Cause Analysis

### completed_cases: +236% bias (Primary Failure)
**Cause:** Spec deviation — early exits not modelled for 7 of 9 variants. Without early exits, cases run to completion (~15 steps each) instead of terminating mid-process as observed. This directly inflates completed cases from 3 (observed) to ~10 (simulated).

**Attribution:** Modelling decision (spec deviation), not implementation error.

### flow_time_completed_s: +32.7% bias
**Cause:** Cases that do complete in the simulation tend to be longer-running variants (those without early exits), inflating average flow time. The 95% PI [554, 1469] covers the observed 657s, indicating this is within statistical noise for the small sample.

**Attribution:** Small-sample noise + spec deviation interaction.

### overlapping_steps_per_case: -25.2% bias
**Cause:** Only 4 step pairs across all variants have `concurrent_with_previous=true` (the /hbw/store_empty_bucket || /ov/burn and /hbw/store_empty_bucket || /vgr/pick_up_and_transport pairs). The observed overlap rate of 1.67 suggests additional concurrency patterns not captured in the spec. The 95% PI [0.50, 2.11] covers the observed value.

**Attribution:** Spec limitation — concurrency model may be incomplete.

### hbw waiting: -239s gap
**Cause:** Without early exits creating mid-process queue buildup, hbw resources are less contended than observed. The arrival model's long inter-burst gaps (mean 472s) also reduce sustained contention.

**Attribution:** Spec deviation (early exits) + arrival model sampling variance.

### vgr waiting: +55s gap
**Cause:** Role-based VGR routing concentrates load on vgr_1 (utilization deviation 18pp), creating asymmetric queuing not present in the observed log where vgr_1 and vgr_2 were more balanced.

**Attribution:** Spec decision (role-based routing) — conservative given limited data.

---

## Implementation Quality

The simulation.py implementation is **correct** with respect to the spec:
- All 20 activities modelled with correct duration distributions
- Failure retry mechanism correctly implemented for /hbw/store_empty_bucket (15.4%) and /vgr/pick_up_and_transport (9.4%)
- Priority queue discipline correctly applied to hbw resources
- FIFO discipline correctly applied to vgr resources
- Intra-case concurrency correctly implemented via background processes
- Early exits correctly implemented for WF_101 and WF_102
- Arrival model correctly implements two_regime_bursts with ARRIVAL_RATE_SCALE support
- All OUTPUT CONTRACT v2 requirements satisfied

---

## Summary

| Aspect | Assessment |
|---|---|
| Contract compliance | ✅ Full |
| Metamorphic relations | ✅ All pass |
| Behavioural fidelity | ❌ FAIL — 3 KPIs exceed 20% bias |
| Implementation correctness | ✅ Correct w.r.t. spec |
| Spec deviations | 7 variants (early exits) — modelling decisions |

**Overall: PARTIAL** — The simulation correctly implements the spec and passes all structural and metamorphic checks. The behavioural failures are attributable to explicit modelling decisions (early exit probabilities set to 0 for 7 variants) rather than implementation errors. To improve behavioural fidelity, the early exit probabilities could be revised to match the observed evidence, though this would require revisiting the "window truncation" assumption.
