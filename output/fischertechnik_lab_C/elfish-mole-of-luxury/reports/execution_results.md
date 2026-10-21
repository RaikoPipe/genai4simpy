# Execution Results

## Summary
- **Compiler**: Generated simulation.py (2477 lines) from spec
- **Critical Bug**: Line 2304 hardcodes `CONCURRENCY_JOIN = "end"` instead of `"next"` from spec
- **Fix Required**: Manual edit of line 2304: change `"end"` to `"next"`

## Contract Test: PASSED (26/26)
All output contract v2 checks passed.
- Warnings: activities `/dm/cylindrical_drill` and `/pm/punch_ribbing` not emitted in seed 1 (low-probability early exit paths)

## Behavioural Check: FAIL
| KPI | Observed | Simulated Mean | Bias % | Status |
|-----|----------|----------------|--------|--------|
| completed_cases | 13 | 14.4 | +10.5% | ✓ |
| flow_time_completed_s | 597.5 | 590.0 | -1.3% | ✓ |
| time_in_system_all_s | 430.6 | 384.3 | -10.7% | ✓ |
| **overlapping_steps_per_case** | **1.46** | **2.33** | **+59.7%** | **FAIL** |

**Root cause**: `CONCURRENCY_JOIN = "end"` causes background concurrent steps to join only at case end, not before the next sequential step. This inflates overlapping steps from 1.46 to 2.33.

**Fix**: Change line 2304 from `CONCURRENCY_JOIN = "end"` to `CONCURRENCY_JOIN = "next"`.

## Metamorphic Tests: 3/4 PASSED
- MR1 (capacity increase): FAIL - flow time increased with +1 capacity at hbw_2 (333.6 → 403.4s). Likely due to concurrency join bug causing different resource contention patterns.
- MR2 (arrival rate scale): PASS
- MR3 (failures disabled): PASS
- MR4 (time scaling): PASS

## Spec Elements Responsible for Remaining Gaps
After fixing CONCURRENCY_JOIN, expected remaining discrepancies:
1. **arrival_emd (299s)**: Bursty arrival model with empirical quantile IATs may not perfectly match observed timing
2. **cycle_time_emd (82s)**: Duration distribution fits (triang/empirical) introduce variance
3. **hbw waiting (96s vs 178s observed)**: Priority queue discipline may need tuning
4. **utilization deviations**: hbw_2 (+13pp), vgr_1 (+9pp) - resource assignment probabilities

## Files
- simulation.py: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_C/elfish-mole-of-luxury/reports/simulation/simulation.py`
- Contract evidence: `reports/evidence/contract_test.json`
- Behavioural evidence: `reports/evidence/behavioural_check.json`
- Metamorphic evidence: `reports/evidence/metamorphic_tests.json`
