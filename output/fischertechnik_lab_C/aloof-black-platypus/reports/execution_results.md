# Execution Results

## Simulation Status

**simulation.py**: Compiled from spec (2474 lines) via `compile_spec_to_simulation`.

## Critical Issue: CONCURRENCY_JOIN Not Propagated from Spec

The spec specifies `"concurrency_join_mode": "next"` in `control_policies`, but the compiler hardcoded `CONCURRENCY_JOIN = "end"` on line 2301. This is a **compiler bug** — the spec value is not being read and embedded.

**Impact**: With `CONCURRENCY_JOIN = "end"`, background (concurrent) steps are only joined at the end of the case, not before the next sequential step. This causes excessive overlapping steps and incorrect timing.

## Contract Test: PASSED (26/26 checks)

- All required symbols present
- Event log columns correct
- Resources match spec
- Reproducibility confirmed
- No hard-coded observed case IDs

**Warnings**: Activities `/dm/cylindrical_drill` and `/pm/punch_ribbing` not emitted in seed 1 (low-probability variant activities).

## Behavioural Check: FAILED

| KPI | Observed | Simulated (mean) | Bias % | Tolerance |
|-----|----------|------------------|--------|-----------|
| completed_cases | 13 | 14.4 | +10.5% | ≤20% ✓ |
| flow_time_completed_s | 597.5 | 590.0 | -1.3% | ≤20% ✓ |
| time_in_system_all_s | 430.6 | 384.3 | -10.7% | ≤20% ✓ |
| **overlapping_steps_per_case** | **1.46** | **2.33** | **+59.7%** | **>50% ✗** |

**Root cause of failure**: `CONCURRENCY_JOIN = "end"` (should be `"next"`). With `"end"`, concurrent steps overlap until case completion rather than joining before the next sequential step, inflating the overlapping steps metric by ~60%.

## Other Discrepancies

- **mean_wip**: sim 5.0 vs observed 6.1 (-17.5%)
- **cases_entered**: sim 42.2 vs observed 37 (+14%)
- **wip_at_T**: sim 27.8 vs observed 24 (+16%)
- **waiting at wt**: sim 0s vs observed 7s
- **utilisation deviations**: hbw_2 +13pp, vgr_1 +9pp
- **arrival_emd**: 299s (burst timing mismatch)
- **cycle_time_emd**: 82s

## Spec Elements Responsible for Remaining Gaps

1. **`control_policies.concurrency_join_mode`**: Compiler must propagate `"next"` to `CONCURRENCY_JOIN` constant. This is the primary fix needed.
2. **`arrivals.inter_burst_gap`**: Large arrival EMD (299s) suggests burst gap distribution may need refinement.
3. **`activities` durations for wt activities**: Zero waiting at wt resources suggests service times may be too short relative to arrival patterns.

## Required Change

**Compiler fix**: Read `control_policies.concurrency_join_mode` from the spec and set `CONCURRENCY_JOIN` accordingly. The spec value is `"next"`; the compiler currently hardcodes `"end"`.
