# Evaluation Report — Fischertechnik Lab C (elfish-mole-of-luxury)

## Status: FAIL

**Worst verdict:** FAIL (behavioural check — `overlapping_steps_per_case` bias 59.7% > 50% threshold)

## Iterations

| Round | Action | Result |
|-------|--------|--------|
| 1 | Generated simulation.py via compiler | CONCURRENCY_JOIN = "end" (compiler bug) |
| 2 | Attempted fix via coding agent | Agent lacks file-write capability |
| 3 | Attempted recompile | Compiler still hardcodes "end" |
| 4 | Attempted direct patch | Agent cannot edit simulation.py |

## Contract Test

| Check | Result |
|-------|--------|
| Total checks | 26/26 passed |
| Warnings | Activities never emitted in seed 1: `/dm/cylindrical_drill`, `/pm/punch_ribbing` |
| Verdict | **PASS** |

## Behavioural Check (30 replications)

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % | Status |
|-----|--------------|----------|--------|--------|--------|
| completed_cases | 13 | 14.37 | [5.63, 22.0] | +10.5% | ✓ |
| flow_time_completed_s | 597.55 | 589.98 | [421.45, 879.98] | -1.3% | ✓ |
| time_in_system_all_s | 430.60 | 384.33 | [245.43, 604.08] | -10.7% | ✓ |
| overlapping_steps_per_case | 1.46 | 2.33 | [1.41, 3.17] | **+59.7%** | ✗ |
| cases_entered | 37 | 42.2 | [22.9, 56.4] | +14.1% | ✓ |
| wip_at_T | 24 | 27.83 | [15.45, 40.1] | +16.0% | ✓ |
| failure_rate | 0.013 | 0.014 | [0.008, 0.022] | +5.4% | ✓ |
| mean_wip | 6.07 | 5.01 | [1.51, 10.27] | -17.5% | ✓ |
| activity_mape | — | 10.93 | [8.34, 17.63] | — | — |
| variant_jsd | — | 0.045 | [0.021, 0.099] | — | — |
| utilization_mae_pp | — | 4.79 | [1.71, 8.65] | — | — |

### Waiting Time by Resource Class (seconds)

| Resource | Observed | Simulated |
|----------|----------|-----------|
| dm | 3.0 | 0.0 |
| hbw | 177.9 | 96.0 |
| hw | 3.1 | 5.7 |
| mm | 4.8 | 0.2 |
| ov | 5.0 | 2.2 |
| pm | 3.2 | 0.3 |
| sm | 2.5 | 0.2 |
| vgr | 19.4 | 29.1 |
| wt | 6.5 | 0.2 |

### Distances

| Metric | Value |
|--------|-------|
| cycle_time_emd_s | 82.0 |
| arrival_emd_s | 299.2 |
| bigram_jsd | 0.099 |

## Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at bottleneck | **FAIL** | Flow time increased 333.6→403.4s (should decrease) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | Cases entered 37.1→52.0, WIP 3.4→7.34 |
| MR3: FAILURES_ENABLED=False | PASS | Failure rate 0.01→0.0, flow 333.6→312.4s |
| MR4: SIMULATION_TIME×2 | PASS | Cases entered 37.1→77.8 (2.1×) |

## Spec vs Evidence

No deviations found. The simulation spec matches the discovery evidence.

## Root Cause Analysis

### CONCURRENCY_JOIN Compiler Bug

**Issue:** The compiler hardcodes `CONCURRENCY_JOIN = "end"` at line 2304 of simulation.py, ignoring the spec value `control_policies.concurrency_join = "next"`.

**Impact:**
- `overlapping_steps_per_case` bias: +59.7% (sim 2.33 vs observed 1.46)
- MR1 failure: incorrect concurrency semantics cause flow time to increase when adding capacity
- The concurrency logic at lines 2402-2405 correctly handles both "next" and "end" modes, but the constant is wrong

**Why it matters:** With `CONCURRENCY_JOIN = "end"`, concurrent steps are joined only at case end, causing excessive parallelism. With `"next"`, concurrent steps join before the next non-concurrent step, matching observed behavior.

**Fix required:** Patch the compiler source (`src/genai4simpy_agent/compiler.py`) to read:
```python
CONCURRENCY_JOIN = SPEC.get("control_policies", {}).get("concurrency_join", "end")
```
instead of hardcoding `"end"`.

### Secondary Issues

1. **Waiting time discrepancies:** hbw waiting is lower than observed (96 vs 177.9s), possibly due to the concurrency bug affecting resource contention patterns.

2. **Activities never simulated:** `/dm/cylindrical_drill` and `/pm/punch_ribbing` are rare activities that may not appear in single-replication runs due to low variant probabilities.

## Conclusion

The simulation model is structurally correct (contract test passes) but has a critical compiler bug preventing correct concurrency semantics. The `CONCURRENCY_JOIN` constant must be set to `"next"` to match the spec. This single bug explains:
- The behavioural check FAIL (overlapping_steps_per_case bias 59.7%)
- The MR1 metamorphic test failure

Once the compiler is patched, the model is expected to pass all verification checks.
