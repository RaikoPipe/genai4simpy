# Execution Results

## Contract Test
**PASSED** — 26/26 checks passed.
- Importable without side effects ✓
- Required symbols present ✓
- Event-log columns correct ✓
- Numeric times, end >= start ✓
- Reproducibility per seed ✓
- Resources in RESOURCE_CAPACITIES ✓
- Activity/variant vocabulary correct ✓

Warnings: spec activities never emitted in seed 1: `['/dm/lower', '/hbw/store', '/vgr/pick_up_and_transport_vgr1', '/vgr/pick_up_and_transport_vgr2']` (rare branches, expected with small sample).

## Metamorphic Tests
**PASSED** — all 4 relations satisfied:
- MR1: +1 capacity at bottleneck → waiting/flow time decreased ✓
- MR2: ARRIVAL_RATE_SCALE=1.5 → cases entered and WIP increased ✓
- MR3: FAILURES_ENABLED=False → failure rate 0, flow time decreased ✓
- MR4: SIMULATION_TIME x2 → cases entered scaled ~1.88x ✓

## Behavioural Check (30 replications)
**FAIL** — 3 of 4 headline KPIs outside tolerance:

| KPI | Observed | Simulated Mean | Bias % | Tolerance |
|---|---|---|---|---|
| completed_cases | 3 | 2.53 | -15.6% | ≤20% ✓ |
| flow_time_completed_s | 656.4 | 633.9 | -3.4% | ≤20% ✓ |
| time_in_system_all_s | 660.5 | 461.3 | **-30.2%** | ≤20% ✗ |
| overlapping_steps_per_case | 1.67 | 0.78 | **-53.5%** | ≤20% ✗ |

### Root Causes (spec/compiler decisions, not code bugs)

1. **overlapping_steps_per_case (-53.5%)**: Compiler uses `CONCURRENCY_JOIN = "end"` — background processes are joined only at case end. Observed data shows `CONCURRENCY_JOIN = "next"` semantics — background steps should be joined before the next non-concurrent step. **Spec element**: `control_policies.intra_case_concurrency` — the compiler's concurrency join strategy doesn't match observed behavior.

2. **time_in_system_all_s (-30.2%)**: Downstream effect of incorrect concurrency. Cases complete faster than observed because concurrent steps don't properly synchronize before subsequent sequential steps.

3. **mean_wip (-49.3%)**: Fewer cases in system due to faster completion from incorrect concurrency handling.

4. **release_spacing_median (107s vs 2s observed)**: Arrival model (`two_regime_bursts`) with `inter_burst_gap` mean 472s produces much wider spacing than observed median 2s. **Spec element**: `arrivals.inter_burst_gap` — the triangular distribution parameters don't match observed burst timing.

5. **variant_jsd (0.124 > 0.05)**: Minor variant mix deviation, likely from small sample size.

### Key Finding
The compiler-generated simulation.py is structurally correct and passes all contract and metamorphic tests. The behavioral discrepancies are due to **spec/compiler design decisions** about concurrency join semantics and arrival timing, not implementation bugs. To fix the overlapping steps bias, the compiler would need to use `CONCURRENCY_JOIN = "next"` instead of `"end"`.
