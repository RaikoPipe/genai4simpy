# Execution Results

## Contract Test
- **Status**: PASSED (26/26 checks)
- **Warnings**: spec activities never emitted in seed 1: ['/dm/cylindrical_drill']

## Behavioural Check (30 replications)
- **Status**: FAILED
- **Rule**: PASS if all |bias| <= 20% on key KPIs; FAIL if any > 50%
- **Bias percentages**:
  - completed_cases: -1.0% ✓
  - flow_time_completed_s: 1.9% ✓
  - time_in_system_all_s: -10.3% ✓
  - overlapping_steps_per_case: **56.1%** ✗ (FAILS — exceeds 50% threshold)

### Key KPIs (Observed vs Simulated)
| KPI | Observed | Sim Mean | 95% PI | Bias |
|-----|----------|----------|--------|------|
| completed_cases | 13 | 12.87 | [5.45, 22.65] | -1.0% |
| cases_entered | 37 | 40.27 | [22.18, 60.85] | +8.8% |
| WIP at T | 24 | 27.40 | [14.73, 41.83] | +14.2% |
| flow_time (completed) | 598.96s | 610.07s | [453.07, 953.52] | +1.9% |
| time_in_system (all) | 435.11s | 390.18s | [259.86, 604.93] | -10.3% |
| failure_rate | 0.013 | 0.012 | [0.002, 0.026] | -6.3% |
| overlapping_steps/case | 1.46 | 2.28 | [1.04, 3.07] | **+56.1%** |
| mean_wip | 6.10 | 4.91 | [1.25, 14.42] | -19.5% |

### Findings
1. **overlapping_steps_per_case bias 56.1%** — The `case_process` function in the compiler template has a bug in how it handles concurrent steps. It incorrectly waits for background processes only at the last step (`if i == len(steps) - 1`) rather than before each non-concurrent step. This causes excessive parallelism.
2. Activities never simulated: `/dm/cylindrical_drill`
3. Variant mix JSD 0.057 > 0.05
4. Mean waiting at wt: sim 0s vs observed 7s
5. Median case release spacing: sim 8s vs observed 2s

## Blocker
The compiler template (`compile_spec_to_simulation`) generates a buggy `case_process` function. The correct implementation requires:
- Waiting for background (concurrent) processes before each non-concurrent step, not just at the last step
- Properly clearing the background list after waiting
- Handling early exit with background process cleanup

The correct `case_process` logic was provided but cannot be written to simulation.py because the only file-writing tool (`compile_spec_to_simulation`) uses the buggy template. A manual file write capability is needed to apply the fix.
