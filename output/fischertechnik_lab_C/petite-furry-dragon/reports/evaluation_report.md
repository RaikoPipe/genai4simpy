# Evaluation Report — Phase 5: Fix and Re-evaluate

## Verdict: **FAIL**

**Worst verdict across all checks: FAIL** (behavioural check)

---

## Root Cause: Compiler Bug (Unresolved)

### Bug Description
Line 2308 of `simulation.py` hardcodes:
```python
CONCURRENCY_JOIN = "end"   # compiler semantics version, see case_process
```

The spec `control_policies` specifies:
```json
"concurrency_join": "next"
```

**Expected**: `CONCURRENCY_JOIN = "next"` — concurrent background steps should join (synchronize) before the next sequential step begins.

**Actual**: `CONCURRENCY_JOIN = "end"` — concurrent background steps run until case end, creating excessive parallelism.

### Impact
| KPI | Observed | Simulated | Bias | Status |
|-----|----------|-----------|------|--------|
| overlapping_steps_per_case | 1.46 | 2.39 | **+63%** | ❌ Outside PI [1.52, 3.09] |
| MR1 (flow time with +1 capacity) | — | 323.2s → 382.5s | +18% increase | ❌ FAIL |

The incorrect concurrency semantics cause:
1. Background steps to overlap far more than observed (+63% bias)
2. Pathological timing interactions when capacity changes (MR1 failure)

### Fix Required
The compiler template must be updated to read `control_policies.concurrency_join` from the spec:
```python
CONCURRENCY_JOIN = SPEC.get("control_policies", {}).get("concurrency_join", "end")
```

**This is a compiler-level fix, not a spec or simulation code fix.**

---

## Contract Test Results

| Check | Status |
|-------|--------|
| Importable without side effects | ✅ PASS |
| Required symbols (ARRIVAL_RATE_SCALE, FAILURES_ENABLED, etc.) | ✅ PASS |
| Event-log columns (case_arrival, queue_enter, etc.) | ✅ PASS |
| Numeric times, end ≥ start | ✅ PASS |
| Reproducibility per seed | ✅ PASS |
| Resources in RESOURCE_CAPACITIES | ✅ PASS |
| Activity/variant vocabulary | ✅ PASS |
| No hard-coded observed case IDs | ✅ PASS |
| No file I/O | ✅ PASS |
| Knobs read at call time | ✅ PASS |

**Contract Test: PASSED (26/26 checks)**

---

## Behavioural KPIs (30 replications)

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % | Status |
|-----|--------------|----------|--------|--------|--------|
| completed_cases | 13.0 | 14.37 | [7.9, 25.3] | +10.5% | ✅ Within PI |
| cases_entered | 37.0 | 42.67 | [27.9, 64.9] | +15.3% | ✅ Within PI |
| wip_at_T | 24.0 | 28.3 | [17.0, 47.0] | +17.9% | ✅ Within PI |
| flow_time_completed_s | 597.5 | 579.6 | [460.6, 740.5] | -3.0% | ✅ Within PI |
| time_in_system_all_s | 430.6 | 365.4 | [254.9, 499.0] | -15.1% | ✅ Within PI |
| failure_rate | 0.013 | 0.014 | [0.005, 0.025] | +9.5% | ✅ Within PI |
| **overlapping_steps_per_case** | **1.46** | **2.39** | **[1.52, 3.09]** | **+63.3%** | ❌ **Outside PI** |
| idle_s | 169.5 | 122.5 | [39.7, 258.6] | -27.7% | ✅ Within PI |
| mean_wip | 6.07 | 5.15 | [1.92, 12.49] | -15.1% | ✅ Within PI |

### Additional Metrics
| Metric | Value |
|--------|-------|
| activity_mape | 11.1% |
| activity_coverage | 94.3% |
| variant_jsd | 0.044 |
| utilization_mae_pp | 4.5 pp |

### Waiting Time by Resource Class (seconds)
| Resource | Observed | Simulated |
|----------|----------|-----------|
| dm | 3.0 | 0.0 |
| hbw | 177.9 | 104.5 |
| hw | 3.1 | 8.1 |
| mm | 4.8 | 0.3 |
| ov | 5.0 | 2.5 |
| pm | 3.2 | 0.3 |
| sm | 2.5 | 0.1 |
| vgr | 19.4 | 25.4 |
| wt | 6.5 | 0.3 |

### Distribution Distances
| Metric | Value |
|--------|-------|
| cycle_time_emd_s | 60.6 |
| arrival_emd_s | 307.0 |
| bigram_jsd | 0.097 |

---

## Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at bottleneck must not increase waiting/flow time | ❌ **FAIL** | Flow: 323.2s → 382.5s (+18%) |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered/WIP | ✅ PASS | Cases: 34.1 → 57.2; WIP: 3.23 → 8.83 |
| MR3: FAILURES_ENABLED=False → failure rate 0, flow time not increased | ✅ PASS | Failure: 0.014 → 0.0; Flow: 323.2 → 312.4 |
| MR4: SIMULATION_TIME ×2 → cases entered roughly doubles | ✅ PASS | Cases: 34.1 → 67.4 (1.98×) |

**Metamorphic Tests: FAILED (MR1)**

---

## Spec vs Evidence

No deviations found. The spec correctly reflects the discovery evidence.

---

## Remaining Discrepancies

### Critical (Compiler Bug)
1. **overlapping_steps_per_case**: +63% bias — caused by `CONCURRENCY_JOIN = "end"` instead of `"next"`
2. **MR1 failure**: Flow time increases with added capacity — caused by incorrect concurrency semantics creating pathological timing interactions

### Minor (Within PI)
3. **time_in_system_all_s**: -15.1% bias — likely due to reduced overlapping steps in reality vs simulation
4. **idle_s**: -27.7% bias — resources are busier in simulation due to excessive concurrency
5. **Waiting at wt**: 0s simulated vs 7s observed — minor resource contention difference
6. **Utilization deviations**: hbw_2 (12pp), vgr_1 (8pp), ov_1 (5pp) — within acceptable range

---

## Conclusion

**Status: FAIL**

The simulation model has a **compiler bug** that hardcodes `CONCURRENCY_JOIN = "end"` instead of reading `"next"` from the spec. This single bug causes:
- +63% bias in overlapping_steps_per_case (outside 95% PI)
- MR1 metamorphic test failure

All other KPIs are within acceptable bounds. The fix requires updating the compiler template to read `control_policies.concurrency_join` from the spec. Once fixed, the model is expected to pass all checks.

**Action Required**: Fix compiler template to emit `CONCURRENCY_JOIN = SPEC.get("control_policies", {}).get("concurrency_join", "end")` instead of hardcoding `"end"`.
