# Execution Results

## Simulation Run
- **Status**: SUCCESS — simulation.py executes without errors
- **Cases**: 26 released, 332 event-log rows produced
- **Activities**: All 19 activities represented in output

## Contract Test
- **Status**: PASSED (26/26 checks)
- **Warnings**: `/dm/lower` activity not emitted in seed 1 (rare branch, acceptable)

## Behavioural Check (30 replications)
- **Status**: FAILED
- **Rule**: PASS if all |bias| ≤ 20% on key KPIs; FAIL if any > 50%

| KPI | Observed | Sim Mean | Bias | Tolerance |
|---|---|---|---|---|
| completed_cases | 3 | 14.5 | +383% | FAIL (>50%) |
| flow_time_completed_s | 657 | 1249 | +90% | FAIL (>50%) |
| time_in_system_all_s | 662 | 1055 | +59% | FAIL (>50%) |
| overlapping_steps_per_case | 1.67 | 0.94 | -43% | FAIL (>20%) |
| cases_entered | 18 | 26.9 | +49% | FAIL (>20%) |
| failure_rate | 0.042 | 0.044 | +5% | PASS |
| wip_at_T | 15 | 12.4 | -17% | PASS |

### Key Discrepancies & Likely Spec Causes

1. **completed_cases (+383%)**: The observed log has only 3 completed cases (15 still in-progress at horizon). The simulation completes ~14.5 cases because the spec's arrival model (initial burst of 8 + steady-state bursts) generates cases early enough to complete within the 3183s window. **Spec element**: `arrivals.initial_burst` and `arrivals.inter_burst_gap` — the gap distribution (mean 473s) is too short relative to case processing times (~1200s), allowing too many cases to finish.

2. **flow_time_completed_s (+90%)**: Simulated cases take ~1250s vs observed 657s. **Spec element**: Activity durations are fitted from completed cases only; the observed 657s may reflect cases that benefited from concurrent execution or shorter-than-modeled paths. The `CONCURRENCY_JOIN = "end"` in compiled code (should be `"next"` per spec) delays joining concurrent steps, inflating flow times.

3. **overlapping_steps_per_case (-43%)**: Simulated mean 0.94 vs observed 1.67. **Spec element**: `CONCURRENCY_JOIN = "end"` instead of `"next"` reduces concurrency overlap. With `"end"`, concurrent steps are only joined at case end, but the join logic still waits before non-concurrent steps — the issue is that `"end"` semantics may not properly track overlapping steps in the event log.

4. **vgr waiting time (sim 195s vs observed 26s)**: VGR resources are heavily contended. **Spec element**: `/vgr/pick_up_and_transport` appears 6-7 times per case with mean duration ~44s, creating a bottleneck. The spec's resource assignment (vgr_1/vgr_2) may not match observed routing.

5. **hbw waiting time (sim 105s vs observed 289s)**: Under-simulated. **Spec element**: Priority queue discipline for hbw may not be correctly weighted, or the observed log had more contention due to different case mix timing.

## Metamorphic Tests (10 replications)
- **Status**: ALL PASSED
  - MR1 (+1 capacity): ✓ waiting/flow time decreased
  - MR2 (1.5x arrivals): ✓ cases entered and WIP increased
  - MR3 (no failures): ✓ failure rate 0, flow time decreased
  - MR4 (2x time): ✓ cases entered scaled ~1.6x

## Compiler Note
The compiled simulation.py has `CONCURRENCY_JOIN = "end"` (line 2048) despite the spec specifying `"concurrency_join": "next"`. The case_process logic at line 2146 correctly implements both `"next"` and `"end"` semantics, but the default value is wrong. This is a compiler bug — the spec's control_policies.concurrency_join value was not propagated to the module-level constant.

## Summary
- **Contract**: PASS
- **Behavioural**: FAIL (4/4 key KPIs outside tolerance)
- **Metamorphic**: PASS (4/4)
- **Root cause**: Spec/compiler mismatch on CONCURRENCY_JOIN, plus arrival model generates too many early-completing cases relative to observed data
