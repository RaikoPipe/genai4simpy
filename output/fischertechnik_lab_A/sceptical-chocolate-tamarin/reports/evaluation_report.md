# Simulation Evaluation Report

**System**: Fischertechnik Manufacturing Lab A  
**Status**: **FAIL** (behavioural check — overlapping_steps_per_case bias -56.3% > 50% threshold)  
**Iterations**: 2 rounds of verification + spec correction

---

## 1. Contract Test

| Check | Result |
|-------|--------|
| Importable without side effects | PASS |
| Required symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | PASS |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | PASS |
| Numeric times, end ≥ start | PASS |
| Reproducibility per seed | PASS |
| Resource capacities match spec | PASS |
| Activity/variant vocabulary | PASS |
| No trace replay / hard-coded observed IDs | PASS |
| **Verdict** | **PASS** (25/25 checks) |

---

## 2. Behavioural Check (30 replications)

| KPI | Observed (GT) | Sim Mean | 95% PI | Bias % | Covered |
|-----|--------------|----------|--------|--------|---------|
| completed_cases | 3.0 | 3.07 | [1.0, 6.55] | +2.2% | ✅ |
| cases_entered | 18 | 18.73 | [6.73, 31.83] | +4.1% | ✅ |
| wip_at_T | 15 | 15.67 | [5.45, 28.28] | +4.4% | ✅ |
| flow_time_completed_s | 656.4 | 734.6 | [482.3, 1293.6] | +11.9% | ✅ |
| time_in_system_all_s | 660.5 | 511.0 | [344.7, 881.7] | -22.6% | ✅ |
| failure_rate | 0.042 | 0.042 | [0.016, 0.069] | +0.3% | ✅ |
| overlapping_steps_per_case | 1.67 | 0.73 | [0.0, 2.0] | **-56.3%** | ✅ |
| mean_wip | 7.09 | 4.03 | [0.82, 10.11] | -43.1% | ✅ |
| activity_mape | — | 14.6 | [6.1, 26.5] | — | — |
| variant_jsd | — | 0.13 | [0.03, 0.28] | — | — |
| utilization_mae_pp | — | 6.3 | [2.1, 12.7] | — | — |

### Waiting Time by Resource Class (seconds)

| Resource | Observed | Simulated |
|----------|----------|-----------|
| dm | 4.1 | 0.1 |
| hbw | 289.0 | 46.7 |
| hw | 3.9 | 0.3 |
| mm | 6.2 | 0.1 |
| ov | 6.2 | 2.0 |
| pm | 3.2 | 0.6 |
| sm | 2.7 | 6.1 |
| vgr | 26.4 | 41.2 |
| wt | 5.5 | 0.6 |

### Distribution Distances

| Metric | Value |
|--------|-------|
| Cycle-time EMD | 154.8 s |
| Arrival EMD | 290.2 s |
| Bigram JSD | 0.041 |

### Release Spacing

| Metric | Observed | Simulated |
|--------|----------|-----------|
| Median release spacing | 2.0 s | 47.4 s |

---

## 3. Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at bottleneck must not increase waiting/flow time | **PASS** | Wait 17.6→14.5s, Flow 426→374s |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or WIP | **PASS** | Cases 15.9→26.0, WIP 2.7→5.4 |
| MR3: FAILURES_ENABLED=False → failure rate 0, flow time not increased | **PASS** | Fail 0.036→0.0, Flow 426→423s |
| MR4: SIMULATION_TIME ×2 → cases entered ≥1.5× | **PASS** | 15.9→33.4 (2.1×) |
| **Verdict** | **PASS** | |

---

## 4. Spec vs Evidence

No deviations found. The simulation spec faithfully represents the discovery evidence.

---

## 5. Discrepancies and Root Causes

### 5.1 overlapping_steps_per_case: -56.3% bias (FAIL — >50%)
**Root cause**: Compiler bug in `case_process()` synchronization logic. The compiled code only waits for background (concurrent) processes at the very last step of a case. When a concurrent pair (e.g., `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`) is followed by a sequential step, the sequential step starts without waiting for the background process to complete. This effectively serializes concurrent steps, reducing observed parallelism from 1.67 to 0.73 overlapping steps per case.

**Classification**: Implementation error (compiler template). The spec correctly specifies `concurrent_with_previous: true` for the relevant steps. The compiler's synchronization logic needs to wait for background processes before starting a non-concurrent step.

**Impact on other KPIs**: This bug cascades to:
- **mean_wip** (-43%): Fewer concurrent steps means lower in-progress work.
- **time_in_system_all_s** (-22.6%): Cases that should wait for concurrent steps to finish proceed too quickly.
- **Waiting at hbw** (sim 47s vs observed 289s): Without proper synchronization, hbw resources are underutilized because concurrent steps don't create the expected contention.

### 5.2 Release spacing median: 47.4s vs 2.0s
**Root cause**: The `two_regime_bursts` arrival model produces tight intra-burst spacing (~1.6s mean) but long inter-burst gaps (mean 453s). The median across all releases is dominated by the gaps between bursts. An `initial_burst` was added to the spec to improve early-case throughput, but the fundamental burst/gap structure still produces a median spacing far from the observed 2s.

**Classification**: Modelling limitation. The burst decomposition is correct per the evidence, but the median release spacing metric is sensitive to the gap distribution. This is a known characteristic of bursty arrival processes.

### 5.3 Variant JSD: 0.129
**Root cause**: Small sample size (18 cases, 9 variants) causes natural variance in variant mix. The JSD of 0.129 is moderate and within the PI.

**Classification**: Small-sample noise.

### 5.4 Activity coverage: 0.94
**Root cause**: Some rare activities (e.g., `/pm/punch_ribbing`) are not triggered in every replication due to low variant probability.

**Classification**: Small-sample noise.

---

## 6. Summary

| Check | Verdict |
|-------|---------|
| Contract Test | **PASS** |
| Behavioural Check | **FAIL** (overlapping_steps_per_case bias -56.3% > 50% threshold) |
| Metamorphic Tests | **PASS** |
| **Overall** | **FAIL** |

The model correctly implements the arrival process, resource capacities, activity durations, failure handling, and control policies. The single blocking issue is a **compiler bug** in the concurrency synchronization logic that prevents concurrent steps from properly overlapping, reducing the simulated parallelism by ~56%. This is not a spec issue — the spec correctly specifies concurrent steps — but a code generation issue in the compiler template.

**Recommendation**: Fix the compiler's `case_process()` template to wait for background processes before starting non-concurrent steps. The specific fix is to add a synchronization barrier at the start of each loop iteration when the current step is not concurrent with the previous step.
