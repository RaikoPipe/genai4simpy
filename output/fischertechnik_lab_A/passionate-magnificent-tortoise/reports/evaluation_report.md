# Evaluation Report — Fischertechnik Lab A Simulation

**Status**: FAIL (behavioural check)  
**Iterations**: 3 rounds of spec refinement + recompilation  
**Date**: 2024

---

## 1. Contract Test: PASSED (26/26)

| Check | Result |
|---|---|
| Importable without side effects | ✅ |
| Required symbols (run_single_replication, ARRIVAL_RATE_SCALE, FAILURES_ENABLED, RESOURCE_CAPACITIES, SIMULATION_TIME) | ✅ |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✅ |
| Numeric times, end ≥ start | ✅ |
| Reproducibility (seeds 1, 1, 2) | ✅ |
| Resources in RESOURCE_CAPACITIES | ✅ |
| Activity/variant vocabulary against spec | ✅ |
| No hard-coded observed case IDs | ✅ |
| No file I/O | ✅ |
| Knobs read at call time | ✅ |

**Warning**: `/dm/lower` activity never emitted in seed 1 (rare variant branch).

---

## 2. Behavioural Check: FAIL

**Verdict Rule**: PASS if all |bias| ≤ 20% on headline KPIs; FAIL if any > 50%

| KPI | Observed (GT) | Sim Mean | 95% PI | Bias | Covered |
|---|---|---|---|---|---|
| **completed_cases** | 3 | 12.9 | [8.45, 17.0] | **+330%** | ❌ |
| **flow_time_completed_s** | 657 | 1,430 | [1,135, 1,705] | **+118%** | ❌ |
| **time_in_system_all_s** | 662 | 1,235 | [974, 1,523] | **+86%** | ❌ |
| **overlapping_steps_per_case** | 1.67 | 0.87 | [0.60, 1.49] | **-48%** | ❌ |
| cases_entered | 18 | 25.6 | [17.7, 36.8] | +42% | ✅ |
| wip_at_T | 15 | 12.7 | [2.5, 27.0] | -15% | ✅ |
| failure_rate | 0.042 | 0.043 | [0.025, 0.065] | +3.9% | ✅ |
| mean_wip | 7.1 | 12.5 | [7.2, 19.2] | +76% | ❌ |
| idle_s | 243 | 883 | [591, 1,151] | +264% | ❌ |
| activity_mape | — | 13.5% | [8.9%, 20.7%] | — | — |
| variant_jsd | — | 0.077 | [0.022, 0.169] | — | — |
| utilization_mae_pp | — | 11.3 | [6.9, 16.3] | — | — |

### Waiting Time by Resource Class

| Resource | Observed (s) | Sim (s) |
|---|---|---|
| dm | 4.1 | 0.0 |
| hbw | 289.0 | 108.8 |
| hw | 3.9 | 0.3 |
| mm | 6.2 | 0.2 |
| ov | 6.2 | 2.8 |
| pm | 3.2 | 0.5 |
| sm | 2.7 | 8.9 |
| vgr | 26.4 | 202.4 |
| wt | 5.5 | 0.6 |

### Distribution Distances

| Metric | Value |
|---|---|
| Cycle-time EMD | 766.2 s |
| Arrival EMD | 294.1 s |
| Bigram JSD | 0.569 |

### Release Spacing

| Metric | Observed | Sim |
|---|---|---|
| Median spacing (s) | 2.0 | 1.5 |

---

## 3. Metamorphic Tests: PASSED (4/4)

| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity at vgr_1 | ✅ PASS | Wait 92.6→29.8s, flow 1,115→660.5s |
| MR2: ARRIVAL_RATE_SCALE=1.5 | ✅ PASS | Cases 30.5→31.2, WIP 13.85→15.18 |
| MR3: FAILURES_ENABLED=False | ✅ PASS | Failure rate 0.038→0.0, flow 1,115→985s |
| MR4: 2× SIMULATION_TIME | ✅ PASS | Cases 30.5→46.8 (1.53×) |

---

## 4. Spec vs Evidence Deviations

| Deviation | Spec Value | Evidence | Impact |
|---|---|---|---|
| Early exits | 0.0 for all variants | 12/18 cases stop mid-process | User decision: window truncation |
| Variant WF_101 | early_exit=0.0 | observed 0.50 | Modelling decision |
| Variant WF_102 | early_exit=0.0 | observed 0.50 | Modelling decision |
| Variant WF_103 | early_exit=0.0 | observed 1.00 | Modelling decision |
| Variant WF_104 | early_exit=0.0 | observed 1.00 | Modelling decision |
| Variant WF_105 | early_exit=0.0 | observed 1.00 | Modelling decision |
| Variant WF_108 | early_exit=0.0 | observed 1.00 | Modelling decision |
| Variant WF_109 | early_exit=0.0 | observed 1.00 | Modelling decision |
| Variant WF_1106 | early_exit=0.0 | observed 0.50 | Modelling decision |
| Variant WF_1107 | early_exit=0.0 | observed 1.00 | Modelling decision |

All early exit deviations are **user modelling decisions** — mid-process terminations attributed to window truncation, not early exits.

---

## 5. Spec ↔ Code Findings

### Implementation Errors Fixed
1. **Activity name collision**: `/vgr/pick_up_and_transport` had two entries (vgr_1 and vgr_2) in the activities dict; the vgr_2 entry (p_fail=0.0) overwrote vgr_1 (p_fail=0.1351). Fixed by renaming to `_v1` and `_v2` suffixes. **Result**: failure rate improved from 1.8% to 4.3% (3.9% bias).

2. **Arrival timing**: Added `initial_burst: 8` to arrivals spec per user constraint. **Result**: release spacing improved from 92s to 1.5s (vs observed 2.0s).

### Remaining Spec-Level Gaps (Not Code Errors)

| Gap | Root Cause | Type |
|---|---|---|
| completed_cases +330% | Arrival model generates ~26 cases vs 18 observed; initial_burst + inter-burst schedule too aggressive | Spec: arrivals |
| flow_time +118% | `concurrency_join: "end"` causes background processes to run until case end, not joined before next step; cases wait sequentially | Spec: control_policies |
| overlapping_steps -48% | Same concurrency model; vgr_1 contention prevents actual parallelism | Spec: control_policies |
| VGR waiting 202s vs 26s | vgr_1 is bottleneck (92% utilization); arrival rate exceeds processing capacity | Spec: arrivals + resources |
| HBW waiting 109s vs 289s | Priority queue not creating enough contention; observed system had more HBW contention | Spec: control_policies |
| mean_wip +76% | Too many cases in system due to arrival rate | Spec: arrivals |
| idle_s +264% | Resources idle waiting for cases that are stuck in VGR queue | Spec: arrivals |

---

## 6. Summary

The simulation faithfully implements the spec. The contract test passes all 26 checks, and all 4 metamorphic relations hold, confirming correct resource wiring, knob handling, and causal logic.

The behavioural failures are **spec-level decisions**, not implementation errors:

1. **Arrival rate** (completed_cases +330%): The `two_regime_bursts` model with `initial_burst: 8` and inter-burst gap mean 473s generates ~26 cases over 3,183s, exceeding the observed 18. The arrival EMD of 294s confirms the timing distribution differs from observed.

2. **Concurrency model** (flow_time +118%, overlapping_steps -48%): The `concurrency_join: "end"` semantics delay joining background processes until the last step, which suppresses measured parallelism. Neither "end" nor "next" perfectly matches the observed 1.67 overlapping steps per case.

3. **Resource contention** (VGR waiting 202s vs 26s): The arrival rate exceeds vgr_1 processing capacity, creating artificial queueing not seen in the observed data.

**Recommendations for spec refinement**:
- Reduce arrival rate (fewer bursts or longer gaps) to match observed case count
- Consider a renewal arrival model instead of two_regime_bursts
- Revisit concurrency semantics to better capture observed parallelism
- Consider increasing vgr capacity or reducing vgr_1 service times
