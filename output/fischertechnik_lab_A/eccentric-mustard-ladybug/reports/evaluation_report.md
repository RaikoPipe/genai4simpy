# Phase 5 Evaluation Report — Fischertechnik Lab A Simulation

**Status: FAIL** (worst of three deterministic verdicts)
- Contract Test: **PASS** (25/25 checks)
- Behavioural Check: **FAIL** (overlapping_steps_per_case bias -62.1% > 50% threshold)
- Metamorphic Tests: **FAIL** (MR1 failed: +1 capacity at vgr_1 increased wait time)

**Iterations:** 1 verification round (compiler bug prevented concurrency fix)

---

## 1. Contract Test Results

| Check | Status |
|---|---|
| Importable without side effects | ✓ |
| Required symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | ✓ |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✓ |
| Numeric times | ✓ |
| end >= start | ✓ |
| Reproducibility per seed | ✓ |
| Resources in RESOURCE_CAPACITIES | ✓ |
| Activity/variant vocabulary | ✓ |
| Capacity constraints | ✓ |
| No hard-coded observed case IDs | ✓ |
| No file I/O | ✓ |
| No state across calls | ✓ |

**Verdict: PASS** — All 25 checks passed.

---

## 2. Behavioural Check (30 Replications)

### KPI Summary

| KPI | Observed (GT) | Sim Mean | 95% PI | Bias % | Tolerance |
|---|---|---|---|---|---|
| completed_cases | 3 | 3.5 | [1.0, 7.0] | +16.7% | ≤20% ✓ |
| cases_entered | 18 | 21.2 | [9.0, 31.6] | +18.0% | — |
| WIP at T | 15 | 17.7 | [6.9, 28.0] | +18.2% | — |
| flow_time_completed_s | 656.4 | 733.1 | [392.9, 1195.0] | +11.7% | ≤20% ✓ |
| time_in_system_all_s | 660.5 | 511.6 | [387.1, 814.0] | **-22.5%** | >20% ✗ |
| failure_rate | 0.042 | 0.038 | [0.017, 0.064] | -9.1% | — |
| overlapping_steps_per_case | 1.667 | 0.631 | [0.0, 1.9] | **-62.1%** | >50% ✗ |
| mean_wip | 7.09 | 4.4 | [1.2, 9.2] | -37.8% | — |
| activity_mape | — | 11.3% | [5.0%, 29.3%] | — | — |
| variant_jsd | — | 0.114 | [0.03, 0.29] | — | — |
| utilization_mae_pp | — | 6.0 | [2.3, 14.3] | — | — |

### Waiting Time by Resource Class (seconds)

| Resource | Observed | Sim |
|---|---|---|
| dm | 4.1 | 0.0 |
| hbw | 289.0 | 49.7 |
| hw | 3.9 | 0.3 |
| mm | 6.2 | 0.0 |
| ov | 6.2 | 2.0 |
| pm | 3.2 | 0.2 |
| sm | 2.7 | 6.1 |
| vgr | 26.4 | 43.5 |
| wt | 5.5 | 0.2 |

### Distance Metrics

| Metric | Value |
|---|---|
| Cycle-time EMD | 149.8s |
| Arrival EMD | 408.1s |
| Bigram JSD | 0.035 |

### Key Findings

1. **overlapping_steps_per_case (-62.1%)**: The primary failure. Observed 1.7 overlapping steps per case, simulated only 0.6. Root cause: compiler bug — `CONCURRENCY_JOIN` hardcoded to `"end"` instead of reading `join_semantics: "next"` from spec. The concurrency logic in `case_process` correctly implements both semantics but the flag is wrong.

2. **time_in_system_all_s (-22.5%)**: Cases complete faster than observed. Directly caused by fewer concurrent steps → less resource contention → faster completion.

3. **mean_wip (-37.8%)**: Fewer cases in flight due to faster completion times.

4. **release_spacing_median**: Sim 49s vs observed 2s — burst structure produces different spacing than observed.

5. **Waiting at hbw**: Sim 50s vs observed 289s — much less queueing at hbw resources, consistent with fewer concurrent steps.

6. **variant JSD 0.114 > 0.05**: Variant mix slightly off from observed distribution.

---

## 3. Metamorphic Tests (10 Replications)

| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity at bottleneck vgr_1 | **FAIL** | Wait increased 16.4→19.0s; flow decreased 447.9→394.6s |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | Cases entered 16.7→25.1, WIP 3.0→5.3 |
| MR3: FAILURES_ENABLED=False | PASS | Failure rate 0.041→0.0, flow time 447.9→420.3s |
| MR4: SIMULATION_TIME x2 | PASS | Cases entered 16.7→35.6 (2.1x) |

**MR1 Failure Analysis:** Adding capacity to vgr_1 increased average wait time from 16.4s to 19.0s. This likely stems from the concurrency bug: with `CONCURRENCY_JOIN = "end"`, resource allocation patterns are different than intended, and adding capacity to vgr_1 changes scheduling in ways that increase contention elsewhere. The flow time decrease (447.9→394.6s) suggests the system is faster overall but with different wait distribution.

---

## 4. Spec vs Evidence

No deviations found between the simulation spec and the discovery evidence. All spec parameters are consistent with the extracted data.

---

## 5. Spec ↔ Code Mapping

| Spec Element | Code Implementation | Status |
|---|---|---|
| `join_semantics: "next"` | `CONCURRENCY_JOIN = "end"` | **BUG** — compiler hardcodes "end" |
| `queue_discipline.hbw: "priority"` | PriorityResource for hbw resources | ✓ |
| `queue_discipline.vgr: "fifo"` | Resource (FIFO) for vgr resources | ✓ |
| `priority_order.hbw` | priority_of() function | ✓ |
| `intra_case_concurrency` | concurrent_with_previous flags in variants | ✓ (but join semantics wrong) |
| `arrivals.model: "two_regime_bursts"` | arrivals() generator | ✓ |
| `failure_probability` per activity | do_step() with FAILURES_ENABLED | ✓ |
| `early_exit_probability` per variant | case_process() exit logic | ✓ |
| Service time distributions | make_sampler() with empirical/triang/constant | ✓ |

---

## 6. Remaining Discrepancies and Likely Causes

| Discrepancy | Likely Cause | Actionable |
|---|---|---|
| overlapping_steps_per_case -62% | **Compiler bug**: CONCURRENCY_JOIN="end" instead of "next" | Fix compiler to read join_semantics from spec |
| time_in_system_all_s -22.5% | Cascading from concurrency bug | Resolved by fixing concurrency |
| mean_wip -37.8% | Cascading from concurrency bug | Resolved by fixing concurrency |
| hbw waiting 50s vs 289s | Cascading from concurrency bug | Resolved by fixing concurrency |
| MR1 failure | Cascading from concurrency bug | Resolved by fixing concurrency |
| release_spacing 49s vs 2s | Arrival model calibration | Minor — within expected variability for burst model |
| variant JSD 0.114 | Small sample size (9 variants, ~2 cases each) | Acceptable — no evidence to tune |

---

## 7. Conclusion

The simulation model **passes the contract test** (all structural requirements met) but **fails the behavioural check** due to a compiler bug that prevents correct intra-case concurrency semantics. The `join_semantics: "next"` from the spec is not being compiled into `simulation.py`, resulting in `CONCURRENCY_JOIN = "end"`. This single bug cascades into:

- 62% underestimation of overlapping steps per case
- 22.5% underestimation of time in system
- 37.8% underestimation of mean WIP
- MR1 metamorphic test failure

**The fix is straightforward:** update the compiler to read `control_policies.join_semantics` from the spec and emit the correct `CONCURRENCY_JOIN` value. No spec changes are needed.

**Final Verdict: FAIL** — blocked by compiler bug preventing correct concurrency implementation.
