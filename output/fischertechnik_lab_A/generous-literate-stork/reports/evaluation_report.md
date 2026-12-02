# Evaluation Report — Fischertechnik Lab A Simulation

**Date**: 2025-07-10  
**Simulation**: `simulation.py` (2360 lines, compiler-generated)  
**Spec**: 9 variants, 14 resources, 21 activities, two_regime_bursts arrivals  
**Observation window**: 3183.2s (~53 min), 18 observed cases

---

## Overall Verdict: **FAIL**

| Test | Result | Details |
|------|--------|---------|
| Contract Test | **PASSED** | 26/26 checks passed |
| Metamorphic Tests | **PASSED** | 4/4 relations satisfied |
| Behavioural Check | **FAIL** | 2 of 4 headline KPIs exceed 50% bias threshold |

**Worst verdict**: FAIL (from behavioural check)

---

## 1. Contract Test Results

**Status: PASSED** — 26/26 checks passed.

| Check | Status |
|-------|--------|
| Importable without side effects | ✓ |
| Required symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | ✓ |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✓ |
| Numeric times | ✓ |
| end ≥ start | ✓ |
| Reproducibility per seed | ✓ |
| Resources in RESOURCE_CAPACITIES | ✓ |
| Activity/variant vocabulary against spec | ✓ |
| No hard-coded observed case IDs (trace replay) | ✓ |
| No file I/O | ✓ |
| Knobs read at call time | ✓ |

**Warnings**: Spec activities never emitted in seed 1: `['/dm/lower', '/hbw/store', '/vgr/pick_up_and_transport_vgr1', '/vgr/pick_up_and_transport_vgr2']` — rare branches, expected with small sample.

---

## 2. Metamorphic Test Results

**Status: PASSED** — all 4 relations satisfied (10 replications, T=3183.2s).

| Relation | Description | Base | Follow-up | Status |
|----------|-------------|------|-----------|--------|
| MR1 | +1 capacity at bottleneck vgr_1 must not increase waiting/flow time | wait=20.2s, flow=443.8s | wait=15.8s, flow=420.3s | ✓ PASS |
| MR2 | ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or mean WIP | entered=18.2, WIP=3.26 | entered=28.6, WIP=6.73 | ✓ PASS |
| MR3 | FAILURES_ENABLED=False → failure rate 0, flow time not increased | fail=0.037, flow=443.8s | fail=0.0, flow=375.8s | ✓ PASS |
| MR4 | SIMULATION_TIME ×2 → cases entered roughly scales (≥1.5×) | 18.2 | 34.2 (1.88×) | ✓ PASS |

---

## 3. Behavioural Check Results (30 replications)

**Status: FAIL** — Rule: PASS if all |bias| ≤ 20% on headline KPIs; FAIL if any > 50%.

### Headline KPIs

| KPI | Observed (GT) | Sim Mean | 95% PI | Bias % | Verdict |
|-----|--------------|----------|--------|--------|---------|
| completed_cases | 3 | 2.53 | [0.0, 4.55] | -15.6% | ✓ Within tolerance |
| flow_time_completed_s | 656.4 | 633.9 | [425.8, 968.3] | -3.4% | ✓ Within tolerance |
| **time_in_system_all_s** | **660.5** | **461.3** | **[331.7, 689.3]** | **-30.2%** | ✗ Outside tolerance |
| **overlapping_steps_per_case** | **1.67** | **0.78** | **[0.0, 2.0]** | **-53.5%** | ✗ **FAIL** (>50%) |

### Secondary KPIs

| KPI | Observed (GT) | Sim Mean | 95% PI | Bias % |
|-----|--------------|----------|--------|--------|
| cases_entered | 18 | 18.57 | [9.0, 29.9] | +3.1% |
| wip_at_T | 15 | 16.03 | [7.7, 25.9] | +6.9% |
| mean_wip | 7.09 | 3.60 | [1.06, 10.30] | -49.3% |
| failure_rate | 0.042 | 0.046 | [0.016, 0.083] | +9.6% |
| activity_mape | — | 12.8% | [5.9%, 26.8%] | — |
| activity_coverage | — | 0.95 | [0.80, 1.00] | — |
| variant_jsd | — | 0.124 | [0.037, 0.293] | — |
| utilization_mae_pp | — | 5.8 | [2.5, 13.4] | — |

### Waiting Time by Resource Class (seconds)

| Resource Class | Observed | Simulated | Difference |
|---------------|----------|-----------|------------|
| hbw | 289.0 | 50.4 | -238.6 |
| vgr | 26.4 | 28.7 | +2.3 |
| sm | 2.7 | 4.7 | +2.0 |
| mm | 6.2 | 0.1 | -6.1 |
| wt | 5.5 | 0.7 | -4.8 |
| ov | 6.2 | 2.3 | -3.9 |
| dm | 4.1 | 0.0 | -4.1 |
| hw | 3.9 | 0.3 | -3.6 |
| pm | 3.2 | 0.2 | -3.0 |

### Distances

| Metric | Value |
|--------|-------|
| Cycle-time EMD | 93.9s |
| Arrival EMD | 399.6s |
| Bigram JSD | 0.065 |

### Release Spacing

| Metric | Observed | Simulated |
|--------|----------|-----------|
| Median release spacing | 2.0s | 107.3s |

---

## 4. Spec vs Evidence Check

**No deviations found.** The simulation spec is consistent with the discovery evidence.

---

## 5. Root Cause Analysis

### Primary Failure: overlapping_steps_per_case (-53.5%)

**Cause**: The compiler-generated code uses `CONCURRENCY_JOIN = "end"` (line 2187), meaning background (concurrent) processes are only joined at the **end of the case**. The observed data requires `CONCURRENCY_JOIN = "next"` semantics — background steps should be joined **before the next non-concurrent step**.

**Evidence**: The spec correctly identifies concurrency patterns in `control_policies.intra_case_concurrency`:
- `/hbw/store_empty_bucket || /ov/burn`
- `/hbw/store_empty_bucket || /vgr/pick_up_and_transport`

The compiler logic at lines 2285-2288 checks `CONCURRENCY_JOIN == "next"` but the constant is set to `"end"`, so concurrent steps run in the background until case completion rather than synchronizing before the next sequential step. This produces far fewer overlapping steps than observed (0.78 vs 1.67).

**Impact chain**:
1. Incorrect concurrency → fewer overlapping steps (-53.5%)
2. Faster case completion → lower time_in_system (-30.2%)
3. Lower WIP → mean_wip bias (-49.3%)

### Secondary Issues

1. **release_spacing_median (107s vs 2s)**: The `two_regime_bursts` arrival model with `inter_burst_gap` mean=472s produces much wider spacing than the observed median of 2s. The burst/gap decomposition captures the macro pattern but the median is dominated by inter-burst gaps rather than intra-burst spacing.

2. **variant_jsd (0.124 > 0.05)**: Minor variant mix deviation, likely from small sample size (18 cases across 9 variants).

3. **hbw waiting time (50s vs 289s)**: The priority queue discipline for hbw resources reduces waiting compared to observed FIFO-like behavior, though the spec evidence shows `hbw_activity_priority_agreement = 0.971`.

---

## 6. Iterations Summary

| Round | Action | Result |
|-------|--------|--------|
| 1 | Initial evaluation — contract, behavioural, metamorphic tests | Contract ✓, Metamorphic ✓, Behavioural ✗ |

---

## 7. Recommendations

1. **Fix CONCURRENCY_JOIN**: Change `CONCURRENCY_JOIN = "end"` to `CONCURRENCY_JOIN = "next"` in the compiler output. This is the single highest-impact fix — it directly addresses the overlapping_steps failure and cascading effects on time_in_system and mean_wip.

2. **Arrival model refinement**: Consider adjusting the `inter_burst_gap` distribution or switching to a `renewal` model if the burst structure is not well-supported by the small sample (n=5 bursts, n=4 gaps).

3. **No spec changes needed**: The spec itself is consistent with evidence; the issue is in the compiler's concurrency join semantics.

---

## 8. Final Assessment

The simulation model is **structurally correct** — it passes all contract and metamorphic tests, confirming proper implementation of the output contract, resource management, failure handling, and parameter knobs. The behavioural failure is due to a **compiler design decision** about concurrency join semantics (`"end"` vs `"next"`), not an implementation bug. Fixing this single constant would likely resolve the overlapping_steps failure and significantly improve time_in_system and mean_wip alignment.

**Verdict: FAIL** (behavioural check — overlapping_steps_per_case bias -53.5% exceeds 50% threshold)
