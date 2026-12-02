# Execution Results (Post-`concurrency_join: "next"` Spec Update)

## Critical Issue: Compiler Bug

The spec was updated with `"concurrency_join": "next"` in `control_policies`, but the **compiler did not propagate this change** to `simulation.py`. Line 2405 still reads:

```python
CONCURRENCY_JOIN = "end"   # compiler semantics version, see case_process
```

**The compiler is hardcoding `"end"` instead of reading `SPEC.get("control_policies", {}).get("concurrency_join", "end")`.** This is a compiler bug that must be fixed before the `concurrency_join` spec field has any effect.

## Simulation Execution (Seed 1)

- **Status**: Ran successfully
- **Cases**: 43
- **Rows**: 430
- **Activities**: 19 distinct activities logged

## Contract Test

- **Result**: PASSED (26/26 checks)
- **Warnings**: 2 spec activities never emitted in seed 1: `/dm/cylindrical_drill`, `/pm/punch_ribbing`

## Metamorphic Tests (10 replications)

| Relation | Status | Details |
|----------|--------|---------|
| MR1: +1 capacity at bottleneck | **FAIL** | Base flow=371.6s, Followup flow=443.5s (increase of 71.9s) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | Cases entered: 44.1 → 49.7 |
| MR3: FAILURES_ENABLED=False | PASS | Failure rate: 0.007 → 0.0, flow: 371.6 → 362.6 |
| MR4: SIMULATION_TIME ×2 | PASS | Cases: 44.1 → 77.9 (1.77×) |

## Root Cause

MR1 continues to fail because `CONCURRENCY_JOIN` is still `"end"` in the compiled code. The `"next"` join semantics (joining background concurrent steps before the next sequential step) are not active.

## Required Action

**Fix the compiler** to read `concurrency_join` from the spec:
```python
# Instead of hardcoding:
CONCURRENCY_JOIN = "end"

# Emit:
CONCURRENCY_JOIN = SPEC.get("control_policies", {}).get("concurrency_join", "end")
```

After the compiler fix, recompile and re-run all tests.
