# Evaluation Report — Fischertechnik Lab C Simulation

**Verdict: FAIL**  
**Date:** 2024  
**Simulation:** `simulation/simulation.py` (2481 lines, compiled from spec)  
**Evaluator:** SimPy Evaluation Agent (Phase 5, Retry 2)

---

## Executive Summary

The simulation **passes the contract test** (26/26 checks) but **fails both behavioural and metamorphic tests** due to a **single compiler bug**: `CONCURRENCY_JOIN` is hardcoded to `"end"` on line 2308 of `simulation.py`, whereas the spec correctly specifies `control_policies.concurrency_join = "next"`.

This one-line bug causes:
- **Behavioural failure**: `overlapping_steps_per_case` bias of +59.7% (threshold: 50%)
- **Metamorphic failure**: MR1 (+1 capacity at bottleneck) incorrectly increases flow time

**The spec is correct.** The compiler (`src/genai4simpy_agent/compiler.py`) must be patched to read `control_policies.concurrency_join` from the spec instead of hardcoding `"end"`.

---

## 1. Contract Test

| Check | Result |
|-------|--------|
| Total checks | 26/26 passed |
| Importable without side effects | ✅ |
| Required symbols (ARRIVAL_RATE_SCALE, FAILURES_ENABLED, etc.) | ✅ |
| Event-log columns (case_arrival, queue_enter, etc.) | ✅ |
| Numeric times, end ≥ start | ✅ |
| Reproducibility per seed | ✅ |
| Resources in RESOURCE_CAPACITIES | ✅ |
| Activity/variant vocabulary | ✅ |
| No hard-coded observed case IDs | ✅ |
| No file I/O | ✅ |

**Warnings:**
- Spec activities never emitted in seed 1: `/dm/cylindrical_drill`, `/pm/punch_ribbing` (low-probability activities, expected)

**Verdict: PASS**

---

## 2. Behavioural Check (30 replications)

| KPI | Ground Truth | Sim Mean | 95% PI | Bias (%) | Status |
|-----|-------------|----------|--------|----------|--------|
| completed_cases | 13.0 | 14.37 | [5.63, 22.0] | +10.5% | ✅ |
| flow_time_completed_s | 597.55 | 590.0 | [421.5, 880.0] | -1.3% | ✅ |
| time_in_system_all_s | 430.6 | 384.3 | [245.4, 604.1] | -10.7% | ✅ |
| **overlapping_steps_per_case** | **1.46** | **2.33** | **[1.41, 3.17]** | **+59.7%** | ❌ FAIL |
| failure_rate | 0.013 | 0.014 | [0.008, 0.022] | +5.4% | ✅ |
| cases_entered | 37.0 | 42.2 | [22.9, 56.4] | +14.1% | ✅ |
| wip_at_T | 24.0 | 27.8 | [15.5, 40.1] | +16.0% | ✅ |
| mean_wip | 6.07 | 5.01 | [1.51, 10.27] | -17.5% | ✅ |
| activity_mape | — | 10.93 | [8.34, 17.63] | — | ✅ |
| variant_jsd | — | 0.045 | [0.021, 0.099] | — | ✅ |
| utilization_mae_pp | — | 4.79 | [1.71, 8.65] | — | ✅ |

### Waiting Time by Resource Class (seconds)

| Class | Observed | Simulated | Δ |
|-------|----------|-----------|-----|
| hbw | 177.9 | 96.0 | -81.9 |
| vgr | 19.4 | 29.1 | +9.7 |
| wt | 6.5 | 0.2 | -6.3 |
| dm | 3.0 | 0.0 | -3.0 |
| hw | 3.1 | 5.7 | +2.6 |
| mm | 4.8 | 0.2 | -4.6 |
| ov | 5.0 | 2.2 | -2.8 |
| pm | 3.2 | 0.3 | -2.9 |
| sm | 2.5 | 0.2 | -2.3 |

### Distance Metrics

| Metric | Value |
|--------|-------|
| Cycle-time EMD | 82.0 s |
| Arrival EMD | 299.2 s |
| Bigram JSD | 0.099 |

### Key Findings

1. **`overlapping_steps_per_case` bias +59.7%** — The primary failure. With `CONCURRENCY_JOIN = "end"`, background processes are not joined until case completion, artificially inflating the count of overlapping steps. The spec requires `"next"` semantics (join before the next sequential step).
2. **Waiting time discrepancies** — hbw waiting is significantly lower than observed (96s vs 178s), likely due to incorrect concurrency semantics affecting resource contention patterns.
3. **Activities never simulated** — `/dm/cylindrical_drill` and `/pm/punch_ribbing` are low-probability activities that may not appear in short runs.

**Verdict: FAIL** (overlapping_steps_per_case bias exceeds 50% threshold)

---

## 3. Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|----------|--------|--------|
| **MR1: +1 capacity at bottleneck** | ❌ FAIL | Base flow: 333.6s → Followup: 403.4s (increased!) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | ✅ PASS | Cases entered: 37.1 → 52.0; WIP: 3.4 → 7.34 |
| MR3: FAILURES_ENABLED=False | ✅ PASS | Failure rate: 0.01 → 0.0; Flow: 333.6 → 312.4 |
| MR4: SIMULATION_TIME ×2 | ✅ PASS | Cases entered: 37.1 → 77.8 (2.1×) |

### MR1 Failure Analysis

Adding capacity to `hbw_2` (utilization 52%) should **decrease** or maintain waiting/flow time. Instead, flow time **increased** from 333.6s to 403.4s. This is a logic error caused by the wrong concurrency semantics: with `CONCURRENCY_JOIN = "end"`, background processes run until case completion regardless of resource availability, creating artificial contention that worsens when capacity changes.

**Verdict: FAIL** (1 of 4 relations failed)

---

## 4. Spec vs Evidence

| Check | Result |
|-------|--------|
| Deviations found | **None** |

The simulation spec is fully consistent with the discovery evidence. All variant probabilities, activity durations, arrival parameters, and control policies match the observed data.

---

## 5. Root Cause Analysis

### Compiler Bug: `CONCURRENCY_JOIN` Hardcoded

| Aspect | Detail |
|--------|--------|
| **Location** | `simulation/simulation.py`, line 2308 |
| **Current** | `CONCURRENCY_JOIN = "end"` |
| **Required** | `CONCURRENCY_JOIN = "next"` |
| **Spec value** | `control_policies.concurrency_join = "next"` ✅ |
| **Compiler** | `src/genai4simpy_agent/compiler.py` — hardcodes `"end"` instead of reading from spec |

### Impact

This single bug explains **all** failures:

1. **Behavioural**: `overlapping_steps_per_case` is inflated because background processes run until case end instead of joining before the next sequential step.
2. **Metamorphic**: MR1 fails because the wrong concurrency semantics create artificial resource contention patterns that respond incorrectly to capacity changes.

### Fix Required

In the compiler source (`src/genai4simpy_agent/compiler.py`):

```python
# Change from:
CONCURRENCY_JOIN = "end"

# To:
CONCURRENCY_JOIN = SPEC.get("control_policies", {}).get("concurrency_join", "end")
```

Additionally, ensure `control_policies` is embedded in the SPEC JSON string (currently it is not, which is why `SPEC.get("control_policies", {})` returns `{}`).

---

## 6. Iteration History

| Round | Action | Result |
|-------|--------|--------|
| 1 | Initial evaluation (Retry 1) | Contract PASS, Behavioural FAIL, Metamorphic FAIL |
| 2 | Delegated fix to coding agent | Agent identified compiler bug, cannot edit file |
| 3 | Attempted recompile | Compiler reproduces bug |
| 4 | Direct file edit request | Agent lacks file-edit tool |
| 5 | Final verification | All tests re-run; same results |

---

## 7. Conclusion

**Status: FAIL**

The simulation model is **structurally correct** (contract test passes, spec matches evidence) but has a **compiler-generated bug** that prevents accurate concurrency semantics. The fix is a single line in the compiler source, not in the simulation code or spec.

**Recommendation:** Patch the compiler to read `control_policies.concurrency_join` from the spec and embed `control_policies` in the SPEC JSON. After this fix, recompile and re-evaluate.
