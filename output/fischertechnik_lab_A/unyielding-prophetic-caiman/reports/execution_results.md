# Execution Results (Post early_exit_after_n_steps Adjustment)

## Contract Test
- **Status**: PASSED (26/26 checks)
- **Warnings**: Activities `/dm/cylindrical_drill`, `/mm/transport_from_to`, `/pm/punch_recesses` never emitted in seed 1 (rare branches, expected)

## Behavioural Check (30 replications)
- **Verdict**: **FAIL** — 2 of 4 headline KPIs exceed 20% bias; 1 exceeds 50%

| KPI | Observed | Simulated (mean) | Bias % | Tolerance |
|---|---|---|---|---|
| completed_cases | 3 | 2.8 | **-6.7%** | ≤20% ✓ |
| flow_time_completed_s | 656.4 | 669.0 | **1.9%** | ≤20% ✓ |
| time_in_system_all_s | 660.5 | 470.3 | **-28.8%** | ≤20% ✗ |
| overlapping_steps_per_case | 1.7 | 0.5 | **-70.5%** | ≤20% ✗ |

### Other KPIs
| KPI | Observed | Simulated (mean) | Bias % |
|---|---|---|---|
| cases_entered | 18 | 20.5 | +14.1% |
| wip_at_T | 15 | 17.7 | +18.2% |
| failure_rate | 0.042 | 0.042 | +0.7% |
| mean_wip | 7.1 | 4.2 | -40.6% |
| activity_mape | — | 12.2% | — |
| variant_jsd | — | 0.099 | — |
| utilization_mae_pp | — | 6.6 | — |

### Key Findings
1. **completed_cases improved**: -6.7% bias (within tolerance) — the early_exit_after_n_steps adjustment successfully increased completions from the previous run.
2. **overlapping_steps_per_case**: -70.5% bias — model lacks intra-case parallelism (sequential resource requests). This is a structural spec limitation.
3. **time_in_system_all_s**: -28.8% bias — cases that exit early finish too quickly, pulling down the average.
4. **mean_wip**: -40.6% bias — related to early exits and lack of parallelism.
5. **Waiting times**: hbw waiting is 64s vs observed 289s; mm and wt show near-zero waiting vs observed 5-6s.
6. **Release spacing**: median 61s simulated vs 2s observed — arrival process is too sparse.

## Metamorphic Tests (10 replications)
| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity at bottleneck | **FAIL** | Flow time increased from 410s to 523s when adding capacity to hbw_2 |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | Cases entered increased 17.9→28.0; WIP 3.4→6.8 |
| MR3: FAILURES_ENABLED=False | PASS | Failure rate 0.0; flow time decreased 410→397s |
| MR4: SIMULATION_TIME×2 | PASS | Cases entered scaled 17.9→38.0 (2.1×) |

### MR1 Failure Analysis
Adding capacity to hbw_2 increased flow time. This may indicate that the bottleneck identification is incorrect or that the common-random-numbers comparison is noisy due to low case counts (only ~2-3 completions per replication).

## Summary
The early_exit_after_n_steps adjustment **improved completed_cases** (now within tolerance). However, the model still fails on:
- **overlapping_steps_per_case** (-70.5%): requires intra-case parallelism in the spec
- **time_in_system_all_s** (-28.8%): early-exiting cases complete too quickly

These are spec-level issues — the compiler faithfully implements the spec. To fix them, the spec would need:
1. Parallel activity groups (for overlapping steps)
2. Adjusted early exit timing or additional delay activities for mid-process completions
