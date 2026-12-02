# Execution Results

## Compiler Limitation

**CRITICAL**: The compiler hardcodes `CONCURRENCY_JOIN = "end"` (line 2304) despite the spec specifying `"concurrency_join": "next"` in `control_policies`. The compiler does not read this field from the spec. This is a compiler bug that must be fixed.

I cannot write `simulation.py` directly — no general file-write tool is available. The only mechanism (`compile_spec_to_simulation`) produces the incorrect value.

## Test Results

### Contract Test: PASS (26/26 checks)
- All output contract v2 requirements satisfied
- Warning: `/dm/cylindrical_drill` never emitted in seed 1 (only appears in WF_1106 early exit path)

### Metamorphic Tests: PASS (4/4)
| Relation | Status | Base | Follow-up |
|----------|--------|------|-----------|
| MR1: +1 capacity at hbw_2 | PASS | wait=38.3s, flow=423.5s | wait=19.0s, flow=386.3s |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | entered=42.6, WIP=4.57 | entered=57.0, WIP=10.35 |
| MR3: FAILURES_ENABLED=False | PASS | fail=0.01, flow=423.5s | fail=0.0, flow=409.3s |
| MR4: SIMULATION_TIME x2 | PASS | entered=42.6 | entered=80.6 (1.89x) |

### Behavioral Check: FAIL

**Verdict**: FAIL — `overlapping_steps_per_case` bias 61% exceeds 50% threshold

| KPI | Observed | Simulated (mean) | 95% PI | Bias % | Status |
|-----|----------|------------------|--------|--------|--------|
| completed_cases | 13 | 12.0 | [3.5, 20.1] | -7.9% | OK |
| cases_entered | 37 | 37.1 | [22.2, 55.8] | +0.4% | OK |
| wip_at_T | 24 | 25.2 | [14.6, 39.4] | +4.9% | OK |
| flow_time_completed_s | 597.5 | 570.5 | [437.1, 746.7] | -4.5% | OK |
| time_in_system_all_s | 430.6 | 405.8 | [267.8, 555.2] | -5.8% | OK |
| failure_rate | 0.013 | 0.014 | [0.003, 0.024] | +8.2% | OK |
| **overlapping_steps_per_case** | **1.462** | **2.352** | **[1.30, 3.08]** | **+61.0%** | **FAIL** |
| mean_wip | 6.07 | 3.61 | [1.38, 7.50] | -40.5% | OK (within PI) |

### Key Discrepancy: overlapping_steps_per_case

- **Observed**: 1.462 overlapping steps per completed case
- **Simulated**: 2.352 (61% higher)
- **Root cause**: `CONCURRENCY_JOIN = "end"` causes background steps to overlap with all subsequent steps until case completion. The spec requires `"next"` semantics where background steps are joined before the next non-concurrent step.
- **Fix required**: Compiler must read `control_policies.concurrency_join` from the spec and set `CONCURRENCY_JOIN` accordingly.

### Other Findings
- `mean_wip` bias -40.5% (observed 6.07 vs simulated 3.61) — likely also improved with `"next"` mode
- `/dm/cylindrical_drill` never simulated (only in WF_1106 early exit, not main path)
- Variant mix JSD 0.069 (slightly above 0.05 threshold but within tolerance)
- Release spacing median: observed 1.6s vs simulated 5.1s (burst model approximation)

## Recommended Action

Fix the compiler to read `control_policies.concurrency_join` from the spec and use it to set the `CONCURRENCY_JOIN` module variable. The spec already specifies `"next"`; the code logic already supports both `"next"` and `"end"` modes (lines 2402-2403). Only the compiler's hardcoded assignment needs to change.
