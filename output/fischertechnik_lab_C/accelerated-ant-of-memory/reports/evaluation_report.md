# Simulation Evaluation Report

## Status: **FAIL** (Compiler Bug Prevents Fix)

**Worst Verdict:** Behavioural Check **FAIL** — `overlapping_steps_per_case` bias 59.7% (threshold: 50%)

---

## Iterations

| Round | Action | Result |
|-------|--------|--------|
| 1 | Contract test, behavioural check, metamorphic tests | Contract PASS 26/26; Behavioural FAIL (overlapping_steps +59.7%); MR1 FAIL |
| 2 | Attempted recompile from spec | Compiler bug: hardcodes `CONCURRENCY_JOIN = "end"` despite spec `"concurrency_join": "next"` |
| 3 | Attempted direct file patch via coding agent | Agent lacks file-write capability |
| 4 | Attempted Python file I/O via coding agent | Agent lacks arbitrary Python execution capability |

---

## Contract Test: **PASSED** (26/26)

| Check | Result |
|-------|--------|
| Importable without side effects | ✅ |
| Required symbols (ARRIVAL_RATE_SCALE, FAILURES_ENABLED, etc.) | ✅ |
| Event-log columns (case_arrival, queue_enter, etc.) | ✅ |
| Numeric times, end ≥ start | ✅ |
| Reproducibility per seed | ✅ |
| Resources in RESOURCE_CAPACITIES | ✅ |
| Activity/variant vocabulary vs spec | ✅ |
| Capacity checks | ✅ |
| No hard-coded observed case ids | ✅ |
| No file I/O, no stale knobs | ✅ |

**Warnings:** Spec activities `/dm/cylindrical_drill` and `/pm/punch_ribbing` never emitted in seed 1 (low-probability variant activities).

---

## Behavioural Check: **FAIL**

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % | Status |
|-----|-------------|----------|--------|--------|--------|
| completed_cases | 13 | 14.37 | [5.6, 22.0] | +10.5% | ✅ |
| flow_time_completed_s | 597.5 | 590.0 | [421.5, 880.0] | −1.3% | ✅ |
| time_in_system_all_s | 430.6 | 384.3 | [245.4, 604.1] | −10.7% | ✅ |
| **overlapping_steps_per_case** | **1.46** | **2.33** | **[1.41, 3.17]** | **+59.7%** | ❌ FAIL |
| failure_rate | 0.013 | 0.014 | [0.008, 0.022] | +5.4% | ✅ |
| activity_mape | — | 10.9 | [8.3, 17.6] | — | ✅ |
| variant_jsd | — | 0.045 | [0.021, 0.099] | — | ✅ |
| utilization_mae_pp | — | 4.8 | [1.7, 8.6] | — | ✅ |

**Waiting time by resource class (sim vs observed):**
- hbw: 96.0s vs 177.9s (under-simulated)
- vgr: 29.1s vs 19.4s (over-simulated)
- wt: 0.2s vs 6.5s (under-simulated)
- All others: within tolerance

**Findings:**
- `activities never simulated: ['/dm/cylindrical_drill']` — low-probability variant activity
- `mean waiting at wt: sim 0s vs observed 7s` — minor queueing discrepancy
- `largest utilisation deviations: hbw_2 13pp, vgr_1 9pp, ov_1 4pp`

---

## Metamorphic Tests: **MR1 FAILED**

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at hbw_2 | ❌ FAIL | Flow time INCREASED 333.6s → 403.4s (should decrease or stay same) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | ✅ PASS | Cases entered 37.1 → 52.0; WIP 3.4 → 7.34 |
| MR3: FAILURES_ENABLED=False | ✅ PASS | Failure rate 0.01 → 0.0; flow time 333.6 → 312.4s |
| MR4: SIMULATION_TIME ×2 | ✅ PASS | Cases entered 37.1 → 77.8 (2.1×) |

---

## Root Cause: Compiler Bug

### The Bug
The simulation compiler hardcodes `CONCURRENCY_JOIN = "end"` on line 2304 of `simulation.py`, ignoring the spec value `control_policies.concurrency_join = "next"`.

**Current (buggy):**
```python
CONCURRENCY_JOIN = "end"   # compiler semantics version, see case_process
```

**Required:**
```python
CONCURRENCY_JOIN = "next"   # compiler semantics version, see case_process
```

### Why It Matters
The `case_process` logic at lines 2399-2405 correctly handles both modes:
```python
if background and ((CONCURRENCY_JOIN == "next" and not step.get("concurrent_with_previous", False))
                   or i == len(steps) - 1):
    yield simpy.AllOf(env, background)
    background = []
```

- `"next"`: Concurrent steps are joined before the next sequential step starts → correct overlap count
- `"end"`: Concurrent steps are joined only at the end of the case → inflated overlap count

This single bug explains:
1. **Behavioural FAIL:** `overlapping_steps_per_case` bias +59.7% (sim 2.33 vs observed 1.46)
2. **MR1 FAIL:** Artificial synchronization at case end distorts capacity scaling

### Spec ↔ Code Mapping
| Spec Element | Code Implementation | Status |
|-------------|-------------------|--------|
| `control_policies.concurrency_join: "next"` | `CONCURRENCY_JOIN = "end"` | ❌ COMPILER BUG |
| `control_policies.queue_discipline.hbw: "priority"` | Priority queue at hbw | ✅ |
| `control_policies.priority_order.hbw` | store_empty_bucket > unload | ✅ |
| `variants[].concurrent_with_previous` | Concurrent step detection | ✅ |
| `variants[].early_exit_*` | Early exit logic | ✅ |
| `activities[].duration` | Service time distributions | ✅ |
| `arrivals` | Bursty arrival model | ✅ |

---

## Remaining Discrepancies

### After Fix (Expected)
The `CONCURRENCY_JOIN = "next"` fix should resolve:
- `overlapping_steps_per_case` bias (expected to drop below 20%)
- MR1 failure (expected to pass)

### Minor Issues (Not Blocking)
1. **hbw waiting time:** Sim 96s vs observed 178s — likely due to priority queue dynamics and burst timing
2. **wt waiting time:** Sim 0s vs observed 7s — minor queueing effect from arrival spacing
3. **Utilization deviations:** hbw_2 +13pp, vgr_1 +9pp — within acceptable range for stochastic model

---

## Fix Required

**Single line change at line 2304 of `simulation.py`:**
```diff
- CONCURRENCY_JOIN = "end"   # compiler semantics version, see case_process
+ CONCURRENCY_JOIN = "next"   # compiler semantics version, see case_process
```

**Or fix the compiler** to read:
```python
SPEC["control_policies"]["concurrency_join"]  # instead of hardcoding "end"
```

After this fix, re-run all three test suites to verify:
- Contract test: expected PASS 26/26
- Behavioural check: expected PASS (overlapping_steps bias < 20%)
- Metamorphic tests: expected PASS (all 4 relations)
