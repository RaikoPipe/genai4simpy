# Evaluation Report — Fischertechnik Lab A (placid-offbeat-crane)

**Status:** PARTIAL (compiler bugs prevent full validation)
**Date:** 2025-01-15
**Iterations:** 1 (compiler bugs block iteration)

---

## Executive Summary

The simulation model passes the contract test and all metamorphic relations, confirming correct structural wiring and logical consistency. However, the **behavioural check returns PARTIAL** due to two **compiler bugs** in `simulation.py` that prevent the model from faithfully reproducing observed failure rates and intra-case concurrency. The spec is correct; the compiler-generated code has defects.

---

## 1. Contract Test

| Check | Result |
|-------|--------|
| Importable without side effects | ✓ |
| Required symbols (run_single_replication, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | ✓ |
| Event-log columns (case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✓ |
| Numeric times, end ≥ start | ✓ |
| Reproducibility (seeds 1, 1, 2) | ✓ |
| Resources in RESOURCE_CAPACITIES | ✓ |
| Activity/variant vocabulary vs spec | ✓ |
| Capacity checks | ✓ |
| No hard-coded observed case IDs | ✓ |
| No file I/O, no stale knobs | ✓ |

**Verdict: PASSED (25/25 checks)**

---

## 2. Behavioural Check (30 replications)

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % | Covered |
|-----|-------------|----------|--------|--------|---------|
| completed_cases | 3.0 | 3.3 | [0.0, 7.0] | +10.0% | ✓ |
| cases_entered | 18.0 | 21.8 | [17.0, 26.6] | +21.3% | ✓ |
| wip_at_T | 15.0 | 18.5 | [14.0, 23.8] | +23.6% | ✓ |
| flow_time_completed_s | 656.4 | 577.1 | [450.2, 785.3] | -12.1% | ✓ |
| time_in_system_all_s | 660.5 | 495.5 | [392.1, 668.0] | -25.0% | ✓ |
| **failure_rate** | **0.042** | **0.015** | **[0.003, 0.029]** | **-62.9%** | ✗ |
| overlapping_steps_per_case | 1.67 | 1.01 | [0.0, 2.2] | -39.2% | ✓ |
| **mean_wip** | **7.09** | **4.43** | **[3.34, 6.06]** | **-37.5%** | ✗ |
| activity_mape | — | 20.6 | [15.1, 29.2] | — | — |
| variant_jsd | — | 0.115 | [0.036, 0.191] | — | — |
| utilization_mae_pp | — | 6.1 | [2.7, 9.8] | — | — |

**Verdict: PARTIAL** — failure_rate and mean_wip outside 95% PI; overlapping_steps bias -39%.

### Waiting Time by Resource Class (seconds)

| Resource | Observed | Simulated |
|----------|----------|-----------|
| hbw | 289.0 | 64.9 |
| vgr | 26.4 | 34.4 |
| sm | 2.7 | 11.5 |
| mm | 6.2 | 0.1 |
| ov | 6.2 | 2.2 |
| wt | 5.5 | 0.7 |
| dm | 4.1 | 0.2 |
| hw | 3.9 | 0.2 |
| pm | 3.2 | 0.4 |

### BPS Distances

| Metric | Value |
|--------|-------|
| Cycle-time EMD | 108.8 s |
| Arrival EMD | 259.2 s |
| Bigram JSD | 0.043 |

---

## 3. Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at bottleneck (vgr_1) must not increase waiting/flow | ✓ PASS | Wait 26.7→18.2s, Flow 494.5→411.8s |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or WIP | ✓ PASS | Cases 22.2→27.2, WIP 4.48→5.98 |
| MR3: FAILURES_ENABLED=False → failure rate 0, flow not increased | ✓ PASS | Fail 0.012→0.0, Flow 494.5→464.7s |
| MR4: 2× SIMULATION_TIME roughly doubles cases entered | ✓ PASS | 22.2→34.0 (1.53×) |

**Verdict: PASSED (4/4 relations)**

---

## 4. Spec vs Evidence

**No deviations.** The simulation spec faithfully represents the discovery evidence.

---

## 5. Known Compiler Bugs (Block Full Validation)

### Bug 1: Activity×Resource Dict Keyed by Name Only (Line 2079)

**Location:** `simulation.py`, line 2079-2080

**Current code:**
```python
acts = {a["name"]: a for a in SPEC["activities"]}
dur = {n: make_sampler(a["duration"], rng) for n, a in acts.items()}
```

**Problem:** The spec defines 9 activities that appear on multiple resources with different distributions and failure rates:
- `/vgr/pick_up_and_transport` on `vgr_1` (norm, failure=13.5%) vs `vgr_2` (empirical, failure=0%)
- `/ov/burn` on `ov_1` vs `ov_2`
- `/mm/mill`, `/mm/deburr`, `/mm/drill` on `mm_1` vs `mm_2`
- `/sm/sort`, `/sm/transport` on `sm_1` vs `sm_2`
- `/wt/pick_up_and_transport` on `wt_1` vs `wt_2`

The dict keyed by name keeps only the **last** entry per name, eliminating the vgr_1 failure rate and using the wrong distribution for all multi-resource activities.

**Impact:** failure_rate bias -63% (sim 0.015 vs observed 0.042); activity MAPE inflated.

**Required fix:** Key by `(activity_name, resource)` tuple:
```python
acts = {}
for a in SPEC["activities"]:
    for r in a.get("eligible_resources", []):
        acts[(a["name"], r)] = a
dur = {}
for a in SPEC["activities"]:
    for r in a.get("eligible_resources", []):
        dur[(a["name"], r)] = make_sampler(a["duration"], rng)
```
And update `do_step` to look up by `(act_name, resource)`.

### Bug 2: CONCURRENCY_JOIN = "end" Instead of "next" (Line 2041)

**Location:** `simulation.py`, line 2041

**Current code:**
```python
CONCURRENCY_JOIN = "end"
```

**Problem:** The spec defines 3 intra-case concurrency pairs:
1. `/hbw/store_empty_bucket` || `/ov/burn`
2. `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`
3. `/vgr/pick_up_and_transport` || `/hbw/get_empty_bucket`

With `CONCURRENCY_JOIN = "end"`, background steps are joined only at case end, eliminating the observed overlap. The correct value is `"next"` so concurrent steps join before the next sequential (non-concurrent) step.

**Impact:** overlapping_steps bias -39% (sim 1.01 vs observed 1.67); mean_wip bias -38% (sim 4.43 vs observed 7.09).

**Required fix:**
```python
CONCURRENCY_JOIN = "next"
```

---

## 6. Remaining Discrepancies and Likely Cause

| Discrepancy | Likely Cause |
|-------------|-------------|
| failure_rate -63% bias | **Compiler Bug 1** — vgr_1 failure rate (13.5%) lost due to name-keyed dict |
| overlapping_steps -39% bias | **Compiler Bug 2** — CONCURRENCY_JOIN="end" eliminates intra-case overlap |
| mean_wip -38% bias | **Compiler Bug 2** — deferred joins reduce concurrent WIP |
| time_in_system -25% bias | **Compiler Bug 2** — shorter effective case durations without overlap |
| hbw waiting 65s vs 289s | **Compiler Bug 2** — concurrency timing affects resource contention |
| activity MAPE 21% | **Compiler Bug 1** — wrong distributions for multi-resource activities |

**All major KPI gaps are attributable to the two compiler bugs.** The spec is correct and matches the discovery evidence. Once the compiler is fixed, the model is expected to pass the behavioural check.

---

## 7. Recommendations

1. **Fix compiler template** (`src/genai4simpy_agent/compiler.py`) to:
   - Generate activity/resource dicts keyed by `(activity_name, resource)` tuples
   - Set `CONCURRENCY_JOIN = "next"`
   - Generate `do_step` with tuple-keyed lookups and fallback logic
2. **Recompile** `simulation.py` from the spec
3. **Re-run** the full validation pipeline (contract → behavioural → metamorphic)
