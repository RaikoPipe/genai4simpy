# Evaluation Report — Fischertechnik Lab Simulation

**Status: FAIL** (worst of three deterministic verdicts: metamorphic tests failed)

**Iterations:** 2 (initial generation + 1 spec-level fix attempt)

---

## 1. Contract Test

| Check | Result |
|---|---|
| Importable without side effects | PASS |
| Required symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | PASS |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | PASS |
| Numeric times | PASS |
| end >= start | PASS |
| Reproducibility per seed | PASS |
| Resources in RESOURCE_CAPACITIES | PASS |
| Activity/variant vocabulary against spec | PASS |
| Capacity checks | PASS |
| No hard-coded observed case ids | PASS |
| No file I/O | PASS |
| Knobs read at call time | PASS |
| **Overall** | **PASS (26/26)** |

**Warnings:** `/dm/cylindrical_drill` never emitted in seed 1 (low-probability variant WF_1106 activity with n=2 observations).

---

## 2. Behavioural Check (30 replications)

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % | Covered |
|---|---|---|---|---|---|
| completed_cases | 13 | 13.6 | [8.5, 17.6] | +4.4% | ✓ |
| cases_entered | 37 | 41.3 | [23.0, 58.6] | +11.7% | ✓ |
| wip_at_T | 24 | 27.8 | [11.9, 42.3] | +15.7% | ✓ |
| flow_time_completed_s | 597.5 | 615.4 | [487.7, 980.2] | +3.0% | ✓ |
| time_in_system_all_s | 430.6 | 390.6 | [286.5, 645.1] | −9.3% | ✓ |
| failure_rate | 0.013 | 0.006 | [0.0, 0.013] | −55.7% | ✓ |
| overlapping_steps_per_case | 1.46 | 2.16 | [0.97, 2.87] | **+47.9%** | ✓ |
| mean_wip | 6.07 | 4.45 | [1.82, 9.63] | −26.7% | ✓ |
| idle_s | 169.5 | 148.7 | [44.3, 473.2] | −12.3% | ✓ |
| activity_mape | — | 12.9 | [9.5, 21.4] | — | — |
| variant_jsd | — | 0.047 | [0.018, 0.121] | — | — |
| utilization_mae_pp | — | 4.3 | [1.4, 8.8] | — | — |

**Waiting time by resource class (observed vs sim):**

| Class | Observed (s) | Sim (s) |
|---|---|---|
| dm | 3.0 | 0.0 |
| hbw | **177.9** | **75.4** |
| hw | 3.1 | 6.7 |
| mm | 4.8 | 0.2 |
| ov | 5.0 | 2.0 |
| pm | 3.2 | 0.3 |
| sm | 2.5 | 0.3 |
| vgr | 19.4 | 33.5 |
| wt | 6.5 | 0.2 |

**Distances:**
- Cycle-time EMD: 75.8 s
- Arrival EMD: 293.1 s
- Bigram JSD: 0.094

**Behavioural Verdict: PARTIAL** — `overlapping_steps_per_case` bias is +47.9% (threshold: 20% for PASS, 50% for FAIL).

---

## 3. Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity at hbw_2 must not increase waiting/flow time | **FAIL** | Wait decreased (26.3→21.9s) but flow time increased (364.0→479.4s) |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered/WIP | PASS | Cases: 38.8→45.9; WIP: 4.01→4.23 |
| MR3: FAILURES_ENABLED=False → failure rate 0, flow time not increased | PASS | Failure: 0.008→0.0; Flow: 364.0→337.1 |
| MR4: 2× SIMULATION_TIME → ≥1.5× cases entered | PASS | 38.8→74.9 (1.93×) |

**Metamorphic Verdict: FAIL** (MR1 failed)

---

## 4. Spec vs Evidence

No deviations found — the simulation spec faithfully represents the discovery evidence.

---

## 5. Spec ↔ Code Findings

### 5.1 Concurrency Semantics (Root Cause of overlapping_steps Bias + MR1 Failure)

The compiler hardcodes `CONCURRENCY_JOIN = "end"` at line 2197, meaning background (concurrent) steps are only joined at the very last step of each case. The correct semantics per the spec's `concurrent_with_previous` flags is `"next"` — background steps should be joined before the next non-concurrent step.

The code at lines 2295–2296 already supports both modes:
```python
if background and ((CONCURRENCY_JOIN == "next" and not step.get("concurrent_with_previous", False))
                   or i == len(steps) - 1):
    yield simpy.AllOf(env, background)
    background = []
```

**Impact:** With `"end"`, consecutive concurrent steps accumulate in the background list and only resolve at the final step, creating far more parallelism than observed (2.16 vs 1.46 overlapping steps). This also causes MR1 to fail: with excessive background concurrency, adding capacity at hbw_2 changes the scheduling order of background processes, sometimes delaying the final join point and increasing flow time.

**Attempted fix:** Added `concurrency_join: "next"` to `control_policies` in the spec. The compiler does not yet support this field and continues to emit `"end"`.

### 5.2 hbw Waiting Time Underestimation

Observed hbw waiting: 177.9s vs simulated 75.4s. The evidence suggests `case_age` scheduling at hbw (not simple priority), but the spec encodes a simple priority queue (`/hbw/store_empty_bucket` > `/hbw/unload`). This is a spec-level modelling decision, not an implementation error.

### 5.3 Failure Rate Underestimation

Observed: 1.3% vs simulated: 0.6%. With only 5 observed failures across the entire window, this is dominated by stochastic variation. The PI [0.0, 0.013] covers the ground truth.

### 5.4 /dm/cylindrical_drill Never Emitted

This activity belongs to variant WF_1106 (probability 16.2%) and has only 2 observed instances. It may not appear in every seed due to early exits and low sample size.

---

## 6. Remaining Discrepancies and Likely Causes

| Discrepancy | Likely Cause | Category |
|---|---|---|
| overlapping_steps +47.9% | Compiler hardcodes `CONCURRENCY_JOIN = "end"` instead of `"next"` | Implementation (compiler limitation) |
| MR1 failure | Same root cause as above — broken concurrency semantics | Implementation (compiler limitation) |
| hbw waiting 75s vs 178s | Spec uses simple priority queue; evidence suggests case_age scheduling | Spec modelling decision |
| failure_rate −55.7% | Low absolute count (5 failures); stochastic variation | Small-sample noise |
| mean_wip −26.7% | Excessive concurrency inflates throughput, reducing steady-state WIP | Cascading from concurrency bug |
| /dm/cylindrical_drill never simulated | Low-probability variant activity (n=2); may not appear in all seeds | Small-sample noise |

---

## 7. Conclusion

The simulation passes the output contract (26/26 checks) and produces reasonable throughput (13.6 vs 13 completed cases, +4.4%) and flow time (615s vs 598s, +3.0%). However, the **concurrency semantics are incorrect** due to a compiler limitation: `CONCURRENCY_JOIN` is hardcoded to `"end"` instead of `"next"`, causing excessive parallelism (2.16 vs 1.46 overlapping steps) and an MR1 metamorphic failure. Fixing this requires updating the compiler to read `concurrency_join` from the spec, or manually editing line 2197 of simulation.py.

The hbw waiting time gap (75s vs 178s) reflects a spec-level modelling decision to use simple priority queues rather than the observed case_age scheduling policy.
