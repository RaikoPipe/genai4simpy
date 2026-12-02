# Execution Results

## Contract Test
**PASSED** — 25/25 checks passed. No warnings.

## Simulation Execution
Runs successfully. 28 cases, 356 event-log rows.

## Behavioural Check (30 replications)
**VERDICT: FAIL**

| KPI | Observed | Sim Mean | Bias % | Tolerance |
|---|---|---|---|---|
| completed_cases | 3 | 12.7 | +324% | >20% ❌ |
| flow_time_completed_s | 657 | 1380 | +110% | >20% ❌ |
| time_in_system_all_s | 662 | 1113 | +68% | >20% ❌ |
| overlapping_steps_per_case | 1.67 | 0.76 | -54% | >20% ❌ |
| idle_s | 243 | 843 | +247% | — |
| mean_wip | 7.1 | 13.1 | +84% | — |

## Known Compiler Bug
Line 2035 of `simulation.py` hardcodes:
```python
CONCURRENCY_JOIN = "end"   # compiler semantics version, see case_process
```

The spec specifies `"concurrency_join": "next"` in `control_policies`. The compiler does not read this value from the spec and instead hardcodes `"end"`. This prevents intra-case parallelism from working correctly, contributing to:
- **overlapping_steps_per_case bias of -54%** (model lacks parallelism)
- **elevated flow times** (sequential execution where parallel is intended)
- **elevated WIP and idle time** (bottleneck effects from forced serialization)

**Fix required**: The compiler template must be updated to read `CONCURRENCY_JOIN` from the spec's `control_policies.concurrency_join` field. This is a compiler bug, not a spec issue.

## Root Cause Analysis for KPI Failures

1. **overlapping_steps_per_case (-54%)**: Directly caused by the `CONCURRENCY_JOIN` compiler bug. The spec defines intra-case concurrency (`/hbw/store_empty_bucket || /ov/burn`, etc.) but the model forces sequential execution via `"end"` join semantics.

2. **completed_cases (+324%)**: Sim completes far more cases than observed. Likely due to arrival schedule not matching observed bursty pattern, combined with the concurrency bug altering throughput dynamics.

3. **flow_time_completed_s (+110%) / time_in_system_all_s (+68%)**: Forced sequential execution (concurrency bug) increases flow times. Additionally, the arrival pattern may not match observed bursty releases.

4. **mean_wip (+84%) / idle_s (+247%)**: Higher WIP from cases queuing due to sequential processing. Idle time discrepancy suggests resource utilization patterns differ from observed.

5. **Waiting time discrepancies**: `vgr` waiting is 10x higher in simulation (256s vs 26s observed), while `hbw` waiting is lower (110s vs 289s). This suggests resource bottleneck ordering differs from reality.
