# Execution Results

## Contract Test: PASSED (26/26)
All checks passed. Warning: `/dm/cylindrical_drill` never emitted in seed 1.

## Behavioural Check: FAIL
| KPI | Observed | Simulated | Bias % |
|-----|----------|-----------|--------|
| completed_cases | 13 | 13.5 | 4.1% |
| flow_time_completed_s | 599.0 | 591.5 | -1.2% |
| time_in_system_all_s | 435.1 | 381.0 | -12.4% |
| overlapping_steps_per_case | 1.462 | 2.359 | **61.4%** |

## Metamorphic Tests: 1 FAIL
- MR1: FAILED (+1 capacity increased flow time 388→414s)
- MR2: PASSED
- MR3: PASSED  
- MR4: PASSED

## Root Cause Analysis
The 61.4% overlapping steps bias and MR1 failure are caused by `CONCURRENCY_JOIN = "end"` in the compiler. The spec evidence shows `hbw_best_rule: "case_age"` with 98.9% agreement, but the compiler only implements activity-type priority.

## Fixes Required (Not Applied — No File Edit Tool Available)
1. Change `CONCURRENCY_JOIN = "end"` to `"next"` (line 2315)
2. Update `priority_of` to incorporate queue_time for HBW resources
3. Pass `q` (queue enter time) to `priority_of` in the request call

These are compiler-level fixes that must be applied to the generated simulation.py or the compiler source.