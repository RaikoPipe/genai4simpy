# Evaluation Report — Fischertechnik Lab A Simulation

**Status: PARTIAL** (worst of: Contract=PASS, Behavioural=PARTIAL, Metamorphic=PASS)

**Date**: 2025-07-09  
**Simulation horizon**: 3183.2s  
**Replications**: 30 (behavioural), 10 (metamorphic)

---

## 1. Contract Test: PASS (25/25)

| Check | Result |
|-------|--------|
| Importable without side effects | ✅ |
| Required symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | ✅ |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✅ |
| Numeric times, end ≥ start | ✅ |
| Reproducibility per seed | ✅ |
| Resources in RESOURCE_CAPACITIES | ✅ |
| Activity/variant vocabulary vs spec | ✅ |
| Capacity constraints vs spec | ✅ |
| No hard-coded observed case ids (trace replay) | ✅ |
| No file I/O, no state across calls | ✅ |

---

## 2. Behavioural Check: PARTIAL

**Rule**: PASS if all |bias| ≤ 20% on core KPIs; FAIL if any > 50%.

| KPI | Ground Truth | Sim Mean | 95% PI | Bias (%) | Covered? |
|-----|-------------|----------|--------|----------|----------|
| **completed_cases** | 3 | 3.9 | [1.0, 7.6] | **+30.0%** | ✅ |
| **flow_time_completed_s** | 656.4 | 669.9 | [408.8, 1133.4] | +2.0% | ✅ |
| **time_in_system_all_s** | 660.5 | 519.9 | [325.9, 831.0] | **-21.3%** | ✅ |
| **overlapping_steps_per_case** | 1.667 | 1.0 | [0.0, 2.4] | **-40.1%** | ✅ |
| cases_entered | 18 | 21.7 | [9.0, 33.3] | +20.4% | ✅ |
| wip_at_T | 15 | 17.8 | [6.9, 28.6] | +18.4% | ✅ |
| mean_wip | 7.1 | 4.7 | [1.2, 10.2] | -33.8% | ✅ |
| failure_rate | 0.042 | 0.041 | [0.021, 0.062] | -2.5% | ✅ |
| activity_mape | — | 10.7 | [5.0, 20.7] | — | — |
| variant_jsd | — | 0.11 | [0.03, 0.26] | — | — |
| utilization_mae_pp | — | 6.3 | [2.2, 12.3] | — | — |

### Waiting Time by Resource Class

| Class | Observed (s) | Sim (s) | Gap |
|-------|-------------|---------|-----|
| hbw | 289.0 | 53.3 | -235.7 |
| vgr | 26.4 | 52.9 | +26.5 |
| mm | 6.2 | 0.0 | -6.2 |
| ov | 6.2 | 2.0 | -4.2 |
| wt | 5.5 | 0.5 | -5.0 |
| dm | 4.1 | 0.0 | -4.1 |
| hw | 3.9 | 0.2 | -3.7 |
| pm | 3.2 | 0.2 | -3.0 |
| sm | 2.7 | 5.5 | +2.8 |

### Distribution Distances

| Metric | Value |
|--------|-------|
| Cycle-time EMD | 147.4s |
| Arrival EMD | 377.1s |
| Bigram JSD | 0.053 |

### Release Spacing

| Metric | Observed | Sim |
|--------|----------|-----|
| Median release spacing | 2.0s | 50.0s |

---

## 3. Metamorphic Tests: PASS (4/4)

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at bottleneck (vgr_1) must not increase waiting/flow | ✅ | Wait 23.5→12.5s, Flow 463.8→386.1s |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or WIP | ✅ | Cases 18.8→24.0, WIP 3.6→4.8 |
| MR3: FAILURES_ENABLED=False → failure rate 0, flow not increased | ✅ | Fail 0.042→0.0, Flow 463.8→459.8s |
| MR4: 2× SIMULATION_TIME → ~2× cases entered | ✅ | Cases 18.8→35.2 (1.87×) |

---

## 4. Spec vs Evidence: No Deviations

The simulation spec is fully consistent with the discovery evidence. No unmodelled spec decisions explain the KPI gaps.

---

## 5. Root Cause Analysis for KPI Gaps

### 5.1 overlapping_steps_per_case: -40% (sim 1.0 vs GT 1.667)

**Cause**: Early exit probabilities in the spec truncate many cases before they reach concurrent step pairs. For example, WF_101 exits after step 12 with probability 0.5, which is before the concurrent `/vgr/pick_up_and_transport || /hbw/get_empty_bucket` pair at steps 13-14. This is a **spec modelling decision** (early_exit_probability parameters), not an implementation error.

### 5.2 time_in_system_all_s: -21% (sim 520s vs GT 660s)

**Cause**: Same early exits that reduce overlapping steps also reduce average time-in-system. Cases that exit early contribute less time. Additionally, the hbw waiting time is substantially under-simulated (53s vs 289s observed). The spec notes that "64% of hbw waiting time is extraneous (resource idle while case waits), indicating hand-off/transport delays rather than resource contention" — this extraneous delay is not modelled as a resource queue delay.

### 5.3 completed_cases: +30% (sim 3.9 vs GT 3)

**Cause**: The burst arrival model generates more cases than observed (21.7 vs 18). The burst_size distribution [1,2,8] with probs [0.5, 0.33, 0.17] and inter_burst_gap mean 397s produces ~7 bursts in 3183s, yielding ~21 cases on average vs 18 observed. This is a **spec parameter** issue — the arrival model slightly over-generates cases.

### 5.4 mean_wip: -34% (sim 4.7 vs GT 7.1)

**Cause**: Cases flow through the system faster than observed, primarily because hbw waiting (the largest observed wait at 289s) is not captured. The extraneous hand-off delays at hbw are not modelled as resource contention.

### 5.5 hbw Waiting Time Gap (53s vs 289s)

**Cause**: The spec explicitly notes that "64% of hbw waiting time is extraneous (resource idle while case waits), indicating hand-off/transport delays rather than resource contention." The simulation models hbw as a priority resource but does not include explicit hand-off/transport delays. This is a **known spec limitation** documented in assumptions.

### 5.6 Release Spacing Gap (50s vs 2s)

**Cause**: The two-regime burst model with large inter-burst gaps (mean 397s) produces a bimodal release pattern. The median release spacing of 50s reflects the gap between bursts, while the observed median of 2s reflects intra-burst spacing. The arrival EMD distance of 377s confirms this structural mismatch.

---

## 6. Summary

| Check | Verdict |
|-------|---------|
| Contract Test | **PASS** (25/25) |
| Behavioural Check | **PARTIAL** (4 KPIs outside 20% tolerance; none > 50%) |
| Metamorphic Tests | **PASS** (4/4) |
| Spec vs Evidence | **No deviations** |

**Overall: PARTIAL**

The simulation correctly implements all spec requirements (contract pass, metamorphic pass). The behavioural gaps are attributable to:

1. **Early exit probabilities** truncating cases before concurrent steps (spec parameter)
2. **Extraneous hbw hand-off delays** not modelled as resource contention (documented spec limitation)
3. **Arrival model** slightly over-generating cases (spec parameter)

All gaps are within the 95% prediction intervals, and no KPI exceeds the 50% failure threshold. The model is structurally sound but the spec parameters for early exits and arrivals could be refined to better match the observed case count and concurrency patterns.
