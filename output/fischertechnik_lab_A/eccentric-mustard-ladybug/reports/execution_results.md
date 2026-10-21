# Execution Results

## Contract Test
**Status: PASSED** (25/25 checks)
- All required symbols present
- Event-log columns correct
- Resources match spec
- No hard-coded observed case IDs
- Reproducible per seed

## Behavioural Check (30 replications)
**Status: FAIL**

| KPI | Observed | Sim Mean | Bias % | Tolerance |
|---|---|---|---|---|
| completed_cases | 3 | 3.5 | +16.7% | ≤20% ✓ |
| flow_time_completed_s | 656.4 | 733.1 | +11.7% | ≤20% ✓ |
| time_in_system_all_s | 660.5 | 511.6 | -22.5% | >20% ✗ |
| overlapping_steps_per_case | 1.667 | 0.631 | **-62.1%** | >50% ✗ |

**Key findings:**
- **overlapping_steps_per_case**: observed 1.7, sim 0.6 — model under-represents intra-case parallelism. The `concurrent_with_previous` flag in variants drives concurrency, but the resulting overlap count is far below observed. This is a **spec decision**: the concurrency patterns (`/hbw/store_empty_bucket || /ov/burn`, `/hbw/store_empty_bucket || /vgr/pick_up_and_transport`) may need more concurrent step pairs or the `concurrent_with_previous` flags may be misaligned with observed behavior.
- **time_in_system_all_s**: -22.5% bias — cases complete faster than observed, consistent with fewer concurrent steps (less resource contention).
- **mean_wip**: -37.8% bias (sim 4.4 vs observed 7.1) — fewer cases in flight due to faster completion.
- **release_spacing_median**: sim 49s vs observed 2s — burst structure produces different spacing.
- **variant JSD**: 0.114 > 0.05 — variant mix slightly off.
- **Waiting at hbw**: sim 50s vs observed 289s — much less queueing at hbw resources.

## Metamorphic Tests (10 replications)
**Status: 3/4 passed**

| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity at vgr_1 | **FAIL** | Wait increased 16.4→19.0s (statistical noise or resource misallocation) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | Cases entered 16.7→25.1, WIP 3.0→5.3 |
| MR3: FAILURES_ENABLED=False | PASS | Failure rate 0.041→0.0, flow time decreased |
| MR4: SIMULATION_TIME x2 | PASS | Cases entered 16.7→35.6 (2.1x) |

## Root Cause Analysis

1. **overlapping_steps_per_case (-62%)**: The primary failure. The spec defines concurrency via `concurrent_with_previous` flags on individual steps. With `CONCURRENCY_JOIN = "next"`, concurrent steps are joined when the next sequential step arrives. The observed data shows ~1.7 overlapping steps per case, but the model produces only ~0.6. This suggests the spec's concurrency annotations are insufficient — either more step pairs should be marked concurrent, or the concurrency model needs adjustment.

2. **MR1 failure**: Adding capacity to vgr_1 slightly increased wait time. This is likely statistical noise given the high variance in bursty arrivals, but could also indicate that vgr_1 is not the true bottleneck or that resource selection logic doesn't optimally distribute load.

3. **time_in_system_all_s (-22.5%)**: Directly caused by fewer concurrent steps → less resource contention → faster completion.

**Spec elements most likely responsible:**
- `variants[].steps[].concurrent_with_previous` — too few steps marked concurrent
- `control_policies.intra_case_concurrency` — defines patterns but may not be fully reflected in variant step flags
- `arrivals` — burst structure produces different release spacing than observed
