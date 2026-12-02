# Evaluation Report — Fischertechnik Lab Simulation

## Verdict: **FAIL** (Compiler Bug Blocks Concurrency Fix)

**Worst deterministic verdict:** FAIL (behavioural check — 4 KPIs exceed 50% bias threshold)

---

## Executive Summary

The simulation model has a **compiler bug** that prevents intra-case parallelism from working correctly. The spec specifies `"concurrency_join": "next"` in `control_policies`, but the compiler hardcodes `CONCURRENCY_JOIN = "end"` on line 2035 of `simulation.py`. This causes all concurrent step pairs to be serialized, inflating flow times and eliminating overlapping steps.

The coding agent (`simpy-deep-coding-agent`) **cannot fix this bug** because it lacks a file-write tool for `simulation.py` — it can only regenerate via the broken compiler.

---

## Contract Test: **PASSED** (25/25)

| Check | Status |
|-------|--------|
| Importable without side effects | ✅ |
| Required symbols (ARRIVAL_RATE_SCALE, FAILURES_ENABLED, etc.) | ✅ |
| Event-log columns (case_arrival, queue_enter, etc.) | ✅ |
| Numeric times, end ≥ start | ✅ |
| Reproducibility per seed | ✅ |
| Resources in RESOURCE_CAPACITIES | ✅ |
| Activity/variant vocabulary | ✅ |
| No trace replay, no file I/O | ✅ |

---

## Behavioural Check: **FAIL**

| KPI | Observed | Sim Mean | 95% PI | Bias % | Covered |
|-----|----------|----------|--------|--------|---------|
| completed_cases | 3 | 12.7 | [11.0, 15.3] | +324% | ❌ |
| flow_time_completed_s | 657 | 1,380 | [1,102, 1,686] | +110% | ❌ |
| time_in_system_all_s | 662 | 1,113 | [925, 1,329] | +68% | ❌ |
| overlapping_steps_per_case | 1.67 | 0.76 | [0.35, 1.25] | -54% | ❌ |
| cases_entered | 18 | 28.9 | [16.5, 40.0] | +60% | ✅ |
| wip_at_T | 15 | 16.1 | [3.2, 29.0] | +8% | ✅ |
| failure_rate | 0.042 | 0.040 | [0.026, 0.054] | -4% | ✅ |
| mean_wip | 7.1 | 13.1 | [7.14, 19.7] | +84% | ❌ |
| idle_s | 243 | 843 | [601, 1,124] | +247% | ❌ |

### Waiting Time by Resource Class

| Resource | Observed (s) | Sim (s) |
|----------|-------------|---------|
| vgr | 26.4 | 255.9 |
| hbw | 289.0 | 110.1 |
| mm | 6.2 | 0.2 |
| ov | 6.2 | 1.9 |
| wt | 5.5 | 0.7 |
| dm | 4.1 | 0.0 |
| hw | 3.9 | 0.3 |
| pm | 3.2 | 0.5 |
| sm | 2.7 | 5.0 |

### Distances

| Metric | Value |
|--------|-------|
| Cycle-time EMD | 725.7s |
| Arrival EMD | 224.1s |
| Bigram JSD | 0.101 |

---

## Metamorphic Tests: **PASSED** (4/4)

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at bottleneck | ✅ | Wait 113.7→41.6s, Flow 1148.7→643.0s |
| MR2: ARRIVAL_RATE_SCALE=1.5 | ✅ | Cases 27.8→33.2, WIP 13.8→14.7 |
| MR3: FAILURES_ENABLED=False | ✅ | Failure 0.039→0.0, Flow 1148.7→1025.2s |
| MR4: SIMULATION_TIME×2 | ✅ | Cases 27.8→49.6 (1.78×) |

---

## Spec vs Evidence Deviations

| Deviation | Type | Impact |
|-----------|------|--------|
| All variants: early_exit_probability=0.00 vs observed 0.50-1.00 | Modelling decision (user constraint: window truncation) | Explains completed_cases gap (+324%) — spec models full workflows, observed window captures only partial cases |
| Arrivals: spec implies ~28 cases vs observed 18 | Spec decision | Explains cases_entered gap (+60%) |
| 12 of 18 cases end without terminal activity | Modelling decision | Consistent with window truncation interpretation |

---

## Root Cause Analysis

### Compiler Bug: CONCURRENCY_JOIN Hardcoded

**Location:** `simulation.py` line 2035
```python
# BUG: Hardcoded to "end"
CONCURRENCY_JOIN = "end"   # compiler semantics version, see case_process

# FIX: Should read from spec
CONCURRENCY_JOIN = (SPEC.get("control_policies", {}) or {}).get("concurrency_join", "end")
```

**Spec value:** `"concurrency_join": "next"` (line 1334 of embedded SPEC JSON)

**Impact:** With `"end"`, concurrent steps are joined only at the last step of each case, effectively serializing all activities. With `"next"`, concurrent steps are joined before the next non-concurrent step, enabling the 3 concurrent step pairs:
1. `/hbw/store_empty_bucket` || `/ov/burn`
2. `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`
3. `/vgr/pick_up_and_transport` || `/hbw/get_empty_bucket`

**Cascading effects:**
- flow_time: +110% (serializing concurrent steps doubles processing time)
- time_in_system: +68% (cascading from flow time)
- overlapping_steps: -54% (no parallelism = fewer overlaps)
- vgr waiting: 256s vs 26s (VGRs idle waiting for serialized steps)
- mean_wip: +84% (cases take longer, more accumulate)

### Modelling Decisions (Not Bugs)

1. **completed_cases (+324%):** Spec models complete workflows; observed window captures only cases that finished within the 3,183s window. This is a deliberate modelling decision per user constraint: "All mid-process case stops are window truncation, NOT early exits."

2. **cases_entered (+60%):** Two-phase arrival model (initial burst of 8 + steady-state) produces ~28 cases vs observed 18. The initial burst is a user constraint.

---

## Fix Required

**Compiler fix** (outside coding agent's capability):
- Edit `src/genai4simpy_agent/compiler.py` to emit:
  ```python
  CONCURRENCY_JOIN = (SPEC.get("control_policies", {}) or {}).get("concurrency_join", "end")
  ```
- Then recompile: `compile_spec_to_simulation`

**Expected impact after fix:**
- flow_time: should decrease significantly (concurrent steps run in parallel)
- overlapping_steps: should increase toward observed 1.67
- vgr waiting: should decrease toward observed 26s
- mean_wip: should decrease toward observed 7.1

---

## Iterations

| Round | Action | Result |
|-------|--------|--------|
| 1 | Attempted fix via coding agent | Agent lacks file-write tool; compiler bug persists |
| 2 | Attempted recompile from spec | Compiler reproduces same bug |
| 3 | Attempted workaround (Python patch script) | Agent cannot execute arbitrary scripts |
| 4 | Final verification run | Contract ✅, Behavioural ❌, Metamorphic ✅ |

---

## Conclusion

The simulation model is **structurally correct** (contract test passes, metamorphic tests pass) but has a **compiler bug** preventing intra-case parallelism. The behavioural KPI gaps are primarily caused by this bug, not by spec errors or implementation mistakes.

**Status: FAIL** — blocked by compiler bug. Fix requires editing `src/genai4simpy_agent/compiler.py` directly.
