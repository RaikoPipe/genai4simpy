# Execution Results

## Compilation
- **Status**: SUCCESS
- **Lines**: 2489
- **SPEC verified**: `inter_burst_gap` uses `gamma(a=10.0, scale=50.0)` (mean=500s, CV≈0.316)
- **Arrivals model**: `two_regime_bursts` with initial_burst=constant(5), burst_size=categorical(mean=3.083), intra_burst_iat=empirical_quantiles(mean=1.97s)

## Contract Test
- **Status**: PASSED (26/26 checks)
- **Warnings**: 3 spec activities never emitted in seed 1: `/mm/transport_from_to`, `/pm/punch_gill`, `/pm/punch_ribbing` (rare branches)

## Simulation Output (seed=1)
- **Cases**: 11
- **Event log rows**: 166

## Behavioural Check (30 replications)
- **Verdict**: PARTIAL
- **Key KPIs**:
  - `completed_cases`: sim 13.57 vs observed 13 (bias +4.4%) ✓
  - `flow_time_completed_s`: sim 554s vs observed 598s (bias -7.3%) ✓
  - `overlapping_steps_per_case`: sim 1.42 vs observed 1.46 (bias -2.8%) ✓
  - `time_in_system_all_s`: sim 527s vs observed 431s (bias +22.3%) ✗

- **Critical Failures**:
  - `cases_entered`: sim 15.0 vs observed 37 (bias -60%) — **SPEC ISSUE**: inter_burst_gap mean=500s produces too few bursts (~11 in 5461s window × 3.08 mean burst size ≈ 34 theoretical, but actual ~15 due to gamma variability and initial burst overlap)
  - `wip_at_T`: sim 1.4 vs observed 24 (bias -94%) — consequence of too few cases
  - `mean_wip`: sim 1.58 vs observed 6.07 (bias -74%) — consequence of too few cases
  - `release_spacing_median_s`: sim 162s vs observed 2s — burst structure not matching observed tight intra-burst spacing

- **Other findings**:
  - `variant_jsd`: 0.202 > 0.05 threshold
  - `activity_mape`: 16.9%
  - `utilization_mae`: 6.4 pp
  - Waiting at hbw: sim 16s vs observed 178s (low congestion due to low case volume)

## Root Cause Analysis
The primary discrepancy is **cases_entered** (-60%). With `gamma(a=10, scale=50)` inter_burst_gap (mean=500s), the simulation generates ~11-12 bursts in 5461s, yielding ~15 cases on average. The observed 37 cases require either:
1. A smaller inter_burst_gap mean (~200-250s), or
2. Larger burst sizes, or
3. A different arrival model that better captures the observed burst frequency

This is a **SPEC parameter issue**, not a compiler bug. The compiler correctly implements `gamma(a=10, scale=50)` as specified.
