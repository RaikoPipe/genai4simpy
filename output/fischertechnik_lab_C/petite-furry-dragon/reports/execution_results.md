# Execution Results

## Summary

The simulation was compiled from the spec and executed. **The compiler generates `CONCURRENCY_JOIN = "end"` on line 2308, but the spec explicitly specifies `concurrency_join: "next"`**. This is a compiler bug that causes excessive overlapping steps and cannot be fixed without direct file-editing capability.

## Contract Test

- **Result: PASSED** (26/26 checks)
- **Warnings:** Activity `/dm/cylindrical_drill` never emitted in seed 1 (it appears in variant WF_1106's early exit mapping but not in any step sequence)

## Behavioural Check (30 replications)

- **Verdict: FAIL** — `overlapping_steps_per_case` bias = +63% (exceeds 50% threshold)

### KPI Summary

| KPI | Observed | Sim Mean | Bias % | Status |
|-----|----------|----------|--------|--------|
| completed_cases | 13 | 14.4 | +10.5% | Within tolerance |
| flow_time_completed_s | 597.5 | 579.6 | -3.0% | Within tolerance |
| time_in_system_all_s | 430.6 | 365.4 | -15.1% | Within tolerance |
| overlapping_steps_per_case | 1.46 | 2.39 | **+63.3%** | **FAIL** |
| cases_entered | 37 | 42.7 | +15.3% | Within tolerance |
| wip_at_T | 24 | 28.3 | +17.9% | Within tolerance |
| failure_rate | 0.013 | 0.014 | +9.5% | Within tolerance |
| mean_wip | 6.07 | 5.15 | -15.1% | Within tolerance |

### Key Findings

1. **overlapping_steps_per_case: sim 2.39 vs observed 1.46 (+63%)** — The observed value falls outside the 95% PI [1.52, 3.09]. This is caused by `CONCURRENCY_JOIN = "end"` instead of `"next"`. With "end", background (concurrent) steps are only joined at the very end of the case, creating excessive parallelism. With "next", they are joined before the next non-concurrent step, matching observed behavior.

2. **Activity `/dm/cylindrical_drill` never simulated** — Referenced in WF_1106's `early_exit_after` mapping but not present in any variant's step sequence.

3. **Waiting time at wt: sim 0s vs observed 7s** — Minor discrepancy; wt resources are underutilized.

4. **Utilization deviations:** hbw_2 (+12pp), vgr_1 (+8pp), ov_1 (+5pp).

## Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at bottleneck | **FAIL** | Flow time increased from 323s to 383s (waiting decreased from 23.6s to 15.2s) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | Cases entered: 34.1 → 57.2; WIP: 3.2 → 8.8 |
| MR3: FAILURES_ENABLED=False | PASS | Failure rate: 0.014 → 0.0; Flow time: 323s → 312s |
| MR4: SIMULATION_TIME × 2 | PASS | Cases entered: 34.1 → 67.4 (~2.0×) |

MR1 failure is likely a side effect of the incorrect concurrency join semantics altering resource contention patterns.

## Root Cause Analysis

The single most impactful issue is the **compiler bug on line 2308**:

```python
CONCURRENCY_JOIN = "end"   # Should be "next" per spec control_policies.concurrency_join
```

The spec explicitly states `"concurrency_join": "next"` in `control_policies`. The compiler ignores this and hardcodes `"end"`. This causes:
- Background steps to persist until case completion instead of joining before the next sequential step
- 63% overestimation of overlapping steps per case
- Distorted resource contention patterns (MR1 failure)
- Underestimation of time in system (-15%)

## Recommended Fix

Change line 2308 in simulation.py from:
```python
CONCURRENCY_JOIN = "end"
```
to:
```python
CONCURRENCY_JOIN = "next"
```

This single change should resolve the overlapping_steps_per_case discrepancy and likely improve time_in_system_all_s and MR1.
