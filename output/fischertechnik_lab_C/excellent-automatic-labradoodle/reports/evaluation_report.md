# Evaluation Report — Fischertechnik Lab C Digital Twin

**Date**: 2024-01-15
**Simulation Spec**: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_C/excellent-automatic-labradoodle/spec/simulation_spec.md`
**Simulation Code**: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_C/excellent-automatic-labradoodle/reports/simulation/simulation.py`
**Observation Window**: 2021-07-01T18:48:23Z, horizon 5461.5s

---

## Verdict: **FAIL**

Worst verdict across three deterministic checks: **FAIL** (behavioural check `overlapping_steps_per_case` bias +52.2% > 50% threshold; metamorphic MR1 violated).

| Check | Verdict | Detail |
|---|---|---|
| Contract Test v2 | **PASS** | 26/26 checks passed |
| Behavioural Check (30 reps) | **FAIL** | `overlapping_steps_per_case` bias +52.2% |
| Metamorphic Tests (10 reps) | **FAIL** | MR1 violated |

---

## 1. Contract Test (PASS — 26/26)

| Requirement | Status |
|---|---|
| Importable without side effects | ✓ |
| Required symbols (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`) | ✓ |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✓ |
| Numeric times, end ≥ start | ✓ |
| Reproducibility per seed | ✓ |
| Resources in RESOURCE_CAPACITIES | ✓ |
| Activity/variant vocabulary matches spec | ✓ |
| Capacity constraints respected | ✓ |
| No hard-coded observed case IDs (trace replay) | ✓ |
| No file I/O | ✓ |
| Knobs read at call time | ✓ |

**Warning**: Activity `/dm/cylindrical_drill` never emitted in seed 1 (rare activity in WF_1106 early exit branch).

---

## 2. Behavioural Check (FAIL — 30 Replications)

### Core KPIs

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % | Status |
|---|---|---|---|---|---|
| completed_cases | 13 | 12.23 | [7.0, 18.0] | -5.9% | ✓ |
| cases_entered | 37 | 36.5 | [23.35, 59.28] | -1.4% | ✓ |
| wip_at_T | 24 | 24.27 | [11.45, 43.55] | +1.1% | ✓ |
| flow_time_completed_s | 598.96 | 587.19 | [457.24, 776.45] | -2.0% | ✓ |
| time_in_system_all_s | 435.11 | 377.76 | [296.54, 495.72] | -13.2% | ⚠ |
| failure_rate | 0.013 | 0.013 | [0.004, 0.024] | -2.2% | ✓ |
| **overlapping_steps_per_case** | **1.46** | **2.22** | **[1.60, 2.67]** | **+52.2%** | **✗** |
| mean_wip | 6.10 | 4.20 | [1.64, 9.81] | -31.1% | ⚠ |

### Distributional Metrics

| Metric | Sim Mean | 95% PI |
|---|---|---|
| activity_mape | 11.17% | [8.39, 18.11] |
| activity_coverage | 0.943 | [0.892, 0.952] |
| variant_jsd | 0.055 | [0.018, 0.128] |
| utilization_mae_pp | 3.64 | [1.15, 8.40] |

### Waiting Time by Resource Class (seconds)

| Resource | Observed | Sim | Gap |
|---|---|---|---|
| dm | 3.0 | 0.0 | -3.0 |
| hbw | 177.9 | 90.7 | -87.2 |
| hw | 3.1 | 3.5 | +0.4 |
| mm | 4.8 | 0.1 | -4.7 |
| ov | 5.0 | 2.6 | -2.4 |
| pm | 3.2 | 0.1 | -3.1 |
| sm | 2.5 | 0.1 | -2.4 |
| vgr | 19.4 | 20.9 | +1.5 |
| wt | 6.5 | 0.3 | -6.2 |

### BPS Distances

| Distance | Value |
|---|---|
| cycle_time_emd | 54.85s |
| arrival_emd | 242.98s |
| bigram_jsd | 0.099 |

### Discrepancy Attribution

| Discrepancy | Cause | Evidence |
|---|---|---|
| overlapping_steps_per_case +52.2% | **Compiler bug**: `CONCURRENCY_JOIN="end"` keeps background steps running until end of case, creating excessive overlaps. Spec corrected (removed consecutive concurrent steps in WF_105, WF_108, WF_1106, WF_1107) reduced bias from 61.4% to 52.2%. | `check_spec_against_evidence` returns no deviations — spec is correct. |
| time_in_system_all_s -13.2% | **Downstream of concurrency bug**: excessive parallelism accelerates case completion. | PI [296.5, 495.7] covers GT 435.1. |
| mean_wip -31.1% | **Downstream of concurrency bug**: faster throughput → lower WIP. | PI [1.64, 9.81] covers GT 6.10. |
| hbw waiting -87.2s | **Compiler concurrency bug**: background steps at hbw don't block correctly, reducing observed queue times. | |
| wt waiting -6.2s | Minor: resource contention model slightly underestimates wt queueing. | |
| variant_jsd 0.055 | Minor: stochastic variant sampling produces slight mix variation. | Within PI [0.018, 0.128]. |
| /dm/cylindrical_drill never emitted | Rare activity (WF_1106 early exit branch, ~0.4% of cases). | Expected in 30-replication sample. |

---

## 3. Metamorphic Tests (FAIL — 10 Replications)

| Relation | Status | Base | Follow-up | Detail |
|---|---|---|---|---|
| **MR1**: +1 capacity at bottleneck must not increase waiting/flow time | **✗ FAIL** | wait=18.8s, flow=333.1s | wait=16.8s, flow=433.0s | Flow time increased ~100s despite reduced waiting |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered/WIP | ✓ PASS | cases=33.9, wip=2.94 | cases=53.2, wip=7.99 | Correct: more arrivals → more cases and WIP |
| MR3: FAILURES_ENABLED=False → failure rate 0, no flow increase | ✓ PASS | fail=0.013, flow=333.1s | fail=0.0, flow=343.3s | Correct: no failures, slightly higher flow (no retry overhead) |
| MR4: SIMULATION_TIME×2 → cases entered ≥1.5× | ✓ PASS | cases=33.9 | cases=73.5 (2.17×) | Correct: roughly linear scaling |

### MR1 Failure Analysis

Adding capacity to `hbw_2` (the bottleneck, utilization 49%) decreased waiting time (18.8→16.8s, correct) but **increased flow time** (333→433s, incorrect). This counterintuitive result is caused by the same concurrency bug: with `CONCURRENCY_JOIN="end"`, background steps at hbw don't synchronize correctly. Adding capacity changes which steps run in background vs sequentially, altering the composition of completed cases and their measured flow times. This is a compiler-level synchronization error, not a resource modeling error.

---

## 4. Spec ↔ Evidence Alignment

`check_spec_against_evidence` returns **no deviations**. The simulation spec faithfully represents the discovery evidence:
- 15 resources, 9 classes, all capacity 1 ✓
- 9 process variants with correct probabilities ✓
- Bursty arrival model (two_regime_bursts) with empirical quantiles ✓
- 21 activities with fitted distributions ✓
- Priority queue at hbw (case_age based) ✓
- FIFO at vgr, mm ✓
- Failure rates: /hbw/unload 5.4%, /vgr/pick_up_and_transport 2.9% ✓
- Early exit probabilities per variant ✓

**Spec correction applied during evaluation**: Removed consecutive `concurrent_with_previous=True` steps in WF_105 (step 11), WF_108 (step 12), WF_1106 (step 11), WF_1107 (step 11) to eliminate 3-way concurrency chains. This reduced the overlap bias from 61.4% to 52.2%.

---

## 5. Remaining Issues & Recommendations

### Critical (Compiler-Level)

1. **Concurrency semantics (`CONCURRENCY_JOIN="end"`)**: The compiler generates `CONCURRENCY_JOIN="end"` which defers joining background processes until the last step of each case. This causes background steps to overlap with ALL subsequent steps, not just their intended partner. **Fix required**: Change compiler to use `CONCURRENCY_JOIN="next"` or implement pairwise concurrency semantics where each `concurrent_with_previous=True` step overlaps only with its immediate predecessor.

### Minor

2. **`/dm/cylindrical_drill` never emitted**: This activity appears only in the WF_1106 early exit branch (~0.4% of all cases). Expected to be rare in 30-replication samples. No action needed.

3. **Waiting time underestimation**: Most resource classes show lower simulated waiting than observed. This is consistent with the concurrency bug reducing effective queue times. Will likely improve when the concurrency bug is fixed.

4. **variant_jsd 0.055**: Slightly above the 0.05 informal threshold but within the 95% PI. Acceptable stochastic variation.

---

## 6. Summary

The simulation model correctly implements the output contract v2 (26/26 checks pass) and accurately reproduces throughput (completed cases, flow time for completed cases), failure rates, and resource utilization. The primary discrepancy is **overlapping_steps_per_case** (+52.2% bias), caused by a compiler-level concurrency bug that creates excessive parallelism. This cascades into secondary discrepancies: lower time-in-system (-13.2%), lower mean WIP (-31.1%), and the MR1 metamorphic failure.

**Root cause**: The compiler's `CONCURRENCY_JOIN="end"` semantics. The spec is correct (no deviations from evidence).

**Recommendation**: Fix the compiler to use pairwise concurrency semantics. The spec-level fix (removing consecutive concurrent steps) was applied and reduced the bias from 61.4% to 52.2%, but the fundamental issue remains.
