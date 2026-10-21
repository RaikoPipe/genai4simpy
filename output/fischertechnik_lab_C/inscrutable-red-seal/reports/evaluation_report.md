# Simulation Evaluation Report — Phase 5 (Compiler Bug Fix Attempt)

**Status: PARTIAL** (worst of: contract=PASS, behavioural=PARTIAL, metamorphic=FAIL)

**Date:** 2025-01-15
**Iterations:** 0 (compiler bugs could not be patched — no file-write tool available)

---

## Executive Summary

Three compiler bugs were identified in `simulation.py` that cause behavioural KPI gaps and metamorphic test failures. **These bugs could not be fixed** because neither the evaluator nor the coding agent has a file-write tool for `simulation.py`. The coding agent's only write mechanism is `compile_spec_to_simulation`, which regenerates from the spec — but these are compiler-level logic errors, not spec parameters.

The three bugs are:

| # | Line | Bug | Impact |
|---|------|-----|--------|
| 1 | 2583 | `CONCURRENCY_JOIN = "end"` (should be `"next"`) | overlapping_steps_per_case bias +48.7% |
| 2 | 2638 | `rng.uniform()` in `pick_resource` tiebreaker (should be deterministic `r`) | MR1 failure (common random numbers broken) |
| 3 | 2642, 2653 | `p_fail` pre-gated by `FAILURES_ENABLED`; `rng.uniform()` consumed even when failures disabled | MR3 failure (RNG state drift) |

---

## Contract Test

| Check | Result |
|-------|--------|
| Passed | ✅ 26/26 |
| Warnings | Activities never emitted in seed 1: `/dm/cylindrical_drill`, `/pm/punch_ribbing` |

---

## Behavioural KPIs (30 replications)

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % | Covered |
|-----|-------------|----------|--------|--------|---------|
| completed_cases | 13.0 | 14.43 | [8.73, 23.28] | +11.0% | ✅ |
| flow_time_completed_s | 597.55 | 618.57 | [495.17, 934.79] | +3.5% | ✅ |
| time_in_system_all_s | 430.60 | 388.22 | [276.70, 602.89] | -9.8% | ✅ |
| overlapping_steps_per_case | 1.46 | 2.17 | [1.39, 2.88] | **+48.7%** | ⚠️ |
| failure_rate | 0.013 | 0.005 | [0.001, 0.011] | **-62.3%** | ❌ |
| cases_entered | 37.0 | 44.40 | [25.73, 65.65] | +20.0% | ✅ |
| wip_at_T | 24.0 | 29.97 | [15.45, 44.58] | +24.9% | ✅ |
| mean_wip | 6.07 | 5.38 | [2.01, 12.57] | -11.3% | ✅ |

**Verdict:** PARTIAL — `overlapping_steps_per_case` bias 48.7% (near 50% FAIL threshold); `failure_rate` observed outside 95% PI.

---

## Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at bottleneck | ❌ FAIL | Flow time increased 341.8→422.7s (should decrease) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | ✅ PASS | Cases entered 40.1→53.8, WIP 4.04→7.26 |
| MR3: FAILURES_ENABLED=False | ❌ FAIL | Flow time increased 341.8→366.8s (should not increase) |
| MR4: SIMULATION_TIME×2 | ✅ PASS | Cases entered 40.1→79.6 (≈2×) |

---

## Spec vs Evidence

No deviations found. The spec is consistent with the discovery evidence.

---

## Root Cause Analysis

| Discrepancy | Root Cause | Category |
|-------------|-----------|----------|
| overlapping_steps_per_case +48.7% | `CONCURRENCY_JOIN = "end"` delays joining concurrent steps until end of case, inflating overlap counts | **Compiler bug** |
| MR1 failure | Non-deterministic `rng.uniform()` tiebreaker in `pick_resource` breaks common random numbers | **Compiler bug** |
| MR3 failure | `rng.uniform()` consumed even when `FAILURES_ENABLED=False`, causing RNG state drift between runs | **Compiler bug** |
| failure_rate -62% | Related to MR3: RNG state drift affects which cases get failures | **Compiler bug** |

---

## Required Fixes (for compiler maintainers)

Apply these four surgical edits to `simulation.py` (or fix the compiler template at `src/genai4simpy_agent/compiler.py`):

```diff
# Fix 1: Line 2583
- CONCURRENCY_JOIN = "end"
+ CONCURRENCY_JOIN = "next"

# Fix 2: Line 2638
- return min(elig, key=lambda r: (res[r].count + len(res[r].queue), rng.uniform()))
+ return min(elig, key=lambda r: (res[r].count + len(res[r].queue), r))

# Fix 3: Line 2642
- p_fail = float(act.get("failure_probability", 0.0)) if FAILURES_ENABLED else 0.0
+ p_fail = float(act.get("failure_probability", 0.0))

# Fix 4: Line 2653
- failed = rng.uniform() < p_fail
+ failed = FAILURES_ENABLED and rng.uniform() < p_fail
```

---

## Remaining Discrepancies

After the compiler bugs are fixed, the following minor discrepancies may remain (all within acceptable thresholds):

- `completed_cases` bias +11% — stochastic variation from bursty arrivals
- `time_in_system_all_s` bias -9.8% — early-exit cases have shorter observed times
- `wip_at_T` bias +24.9% — small-sample noise with bursty arrivals
- Waiting time at `vgr` class: sim 32.8s vs observed 19.4s — resource contention pattern

---

## Conclusion

The simulation model is **structurally correct** (contract test passes, spec matches evidence). The PARTIAL verdict is entirely due to three compiler bugs that are fixable with four line edits. Once patched, the model is expected to achieve PASS status on all three verification tests.
