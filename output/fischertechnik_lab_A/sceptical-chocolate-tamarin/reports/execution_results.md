# Execution Results

## Compilation
- **Status**: Success
- **Lines**: 2205
- **Spec**: Compiled with `initial_burst` parameter in arrivals

## Execution (seed 1)
- **Status**: Success
- **Cases**: 28
- **Event log rows**: 319

## Contract Test
- **Status**: PASSED (25/25 checks)
- **Evidence**: `reports/evidence/contract_test.json`

## Metamorphic Tests
- **Status**: ALL PASSED (10 replications)
  - MR1 (+1 capacity): pass
  - MR2 (arrival rate scale): pass
  - MR3 (failures disabled): pass
  - MR4 (simulation time x2): pass
- **Evidence**: `reports/evidence/metamorphic_tests.json`

## Behavioural Check (30 replications)
- **Verdict**: FAIL
- **Critical biases**:
  - `overlapping_steps_per_case`: -56.3% (observed 1.7, sim 0.7) — **concurrency bug**
  - `time_in_system_all_s`: -22.6% (observed 660.5s, sim 511.0s)
  - `mean_wip`: -43.1% (observed 7.09, sim 4.03)
  - `completed_cases`: +2.2% (within tolerance)
  - `flow_time_completed_s`: +11.9% (within tolerance)
- **Evidence**: `reports/evidence/behavioural_check.json`

## Concurrency Bug (Unresolved)
The behavioural check confirms the concurrency synchronization bug:
- **Symptom**: `overlapping_steps_per_case` bias of -56.3% — the model produces far fewer parallel steps than observed.
- **Root cause**: In `case_process()`, background processes from concurrent steps are only waited on at the very last step. When step i goes to background (because step i+1 has `concurrent_with_previous=True`), step i+2 starts without waiting for step i to finish.
- **Fix required**: The fix must be applied to the **compiler source** (not the simulation spec). The for loop in `case_process()` (lines 2126–2142) needs to:
  1. Wait for background processes before starting a non-concurrent step
  2. Wait for background processes before early exit via `exit_after`
- **Impact**: This compiler-level fix will likely resolve the `overlapping_steps_per_case`, `time_in_system_all_s`, and `mean_wip` biases simultaneously.
