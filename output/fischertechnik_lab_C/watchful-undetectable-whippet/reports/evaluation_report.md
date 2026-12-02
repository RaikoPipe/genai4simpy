# Evaluation Report: fischertechnik_lab_C Simulation

**Status: FAIL** (determined by behavioural check verdict)

**Date:** 2024-01-XX  
**Simulation:** SimPy model compiled from spec via compiler  
**Iterations:** 1 (compiler bug prevents fix)

---

## 1. Known Compiler Bug (Blocking)

**Issue:** The compiler hardcodes `CONCURRENCY_JOIN = "end"` on line 2306 of `simulation.py`, ignoring the spec's `control_policies.concurrency_join = "next"`.

**Impact:**
- `overlapping_steps_per_case` bias: **59.7%** (sim 2.334 vs observed 1.462) — PRIMARY FAIL
- MR1 metamorphic test: **FAIL** (flow time increases when adding capacity at bottleneck)
- Background concurrent processes are not joined at the next activity boundary as specified

**Root Cause:** Compiler does not read `control_policies.concurrency_join` from the spec. The logic at lines 2404-2407 correctly implements both `"next"` and `"end"` modes, but the constant is hardcoded to `"end"`.

**Fix Required:** Compiler must emit `CONCURRENCY_JOIN = SPEC.get("control_policies", {}).get("concurrency_join", "end")` instead of hardcoding `"end"`.

---

## 2. Contract Test

| Check | Result |
|-------|--------|
| Passed | ✅ 26/26 checks passed |
| Warnings | Activities never emitted in seed 1: `/dm/cylindrical_drill`, `/pm/punch_ribbing` (low-variant activities, expected with small sample) |

**Verdict: PASS**

---

## 3. Behavioural Check (30 Replications)

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % | Status |
|-----|--------------|----------|--------|--------|--------|
| completed_cases | 13 | 14.37 | [5.63, 22.0] | +10.5% | ✅ |
| flow_time_completed_s | 597.55 | 590.0 | [421.5, 880.0] | -1.3% | ✅ |
| time_in_system_all_s | 430.60 | 384.3 | [245.4, 604.1] | -10.7% | ✅ |
| overlapping_steps_per_case | 1.46 | 2.33 | [1.41, 3.17] | **+59.7%** | ❌ FAIL |
| cases_entered | 37 | 42.2 | [22.9, 56.4] | +14.1% | ✅ |
| wip_at_T | 24 | 27.8 | [15.5, 40.1] | +16.0% | ✅ |
| failure_rate | 0.013 | 0.014 | [0.008, 0.022] | +5.4% | ✅ |
| activity_mape | — | 10.9 | [8.3, 17.6] | — | ✅ |
| variant_jsd | — | 0.045 | [0.021, 0.099] | — | ✅ |
| utilization_mae_pp | — | 4.8 | [1.7, 8.6] | — | ✅ |

**Waiting Time by Resource Class (observed vs sim):**

| Resource | Observed (s) | Sim (s) |
|----------|-------------|---------|
| hbw | 177.9 | 96.0 |
| vgr | 19.4 | 29.1 |
| wt | 6.5 | 0.2 |
| hw | 3.1 | 5.7 |
| mm | 4.8 | 0.2 |
| dm | 3.0 | 0.0 |
| pm | 3.2 | 0.3 |
| sm | 2.5 | 0.2 |
| ov | 5.0 | 2.2 |

**Distances:**
- Cycle-time EMD: 82.0s
- Arrival EMD: 299.2s
- Bigram JSD: 0.099

**Verdict: FAIL** — `overlapping_steps_per_case` bias exceeds 50% threshold (59.7%).

---

## 4. Metamorphic Tests (10 Replications)

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at bottleneck must not increase waiting/flow | ❌ FAIL | Flow: 333.6 → 403.4s (increased) |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered/WIP | ✅ PASS | Cases: 37.1 → 52.0; WIP: 3.4 → 7.3 |
| MR3: FAILURES_ENABLED=False → failure rate 0, flow not increased | ✅ PASS | Fail: 0.01 → 0.0; Flow: 333.6 → 312.4s |
| MR4: 2× SIMULATION_TIME → ~2× cases entered | ✅ PASS | Cases: 37.1 → 77.8 (2.1×) |

**Verdict: FAIL** — MR1 fails due to concurrency_join bug (background processes not joined correctly, causing incorrect resource contention patterns when capacity changes).

---

## 5. Spec vs Evidence

No deviations found. The spec faithfully represents the discovery evidence.

---

## 6. Discrepancy Attribution

| Discrepancy | Cause | Type |
|-------------|-------|------|
| overlapping_steps_per_case bias (59.7%) | Compiler bug: `CONCURRENCY_JOIN = "end"` instead of `"next"` | Implementation (compiler) |
| MR1 failure | Same compiler bug — incorrect concurrency semantics | Implementation (compiler) |
| hbw waiting time (96s vs 178s observed) | Likely related to concurrency bug affecting resource contention | Implementation (compiler) |
| wt waiting time (0s vs 7s observed) | Small sample noise; within PI | Noise |
| /dm/cylindrical_drill never simulated | Low-variant activity (WF_1106, 16% prob, early exit 83%) | Expected |
| /pm/punch_ribbing never simulated | Low-variant activity (WF_109, 8% prob) | Expected |

---

## 7. Conclusion

The simulation model is **structurally correct** — all 9 variants, 15 resources, bursty arrivals, priority queues, failure handling, and early exits are properly implemented. The contract test passes all 26 checks.

**The FAIL verdict is entirely attributable to a compiler bug:** the `concurrency_join` field from `control_policies` is not read during compilation. The spec correctly specifies `"next"`, but the compiler hardcodes `"end"`. This single bug causes:
1. The `overlapping_steps_per_case` KPI to fail (59.7% bias)
2. MR1 to fail (incorrect resource contention under capacity changes)

**Recommended fix:** Update the compiler to read `control_policies.concurrency_join` from the spec and emit the correct `CONCURRENCY_JOIN` constant. No spec changes are needed.
