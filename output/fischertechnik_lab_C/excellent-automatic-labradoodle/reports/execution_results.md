# Execution Results

## 1. Contract Test: **PASSED** (26/26 checks)

- All required symbols present: `run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`
- Event-log columns correct including `case_arrival` and `queue_enter`
- Numeric times validated, `end >= start`
- Reproducibility confirmed per seed
- Resources match `RESOURCE_CAPACITIES`
- Activity/variant vocabulary and capacities match spec
- No hard-coded observed case ids, no file I/O, knobs read at call time

**Warning**: Spec activity `/dm/cylindrical_drill` never emitted in seed 1 (may be rare variant activity).

---

## 2. Behavioural Check: **FAIL** (30 replications)

### KPI Summary

| KPI | Observed | Sim Mean | 95% PI | Bias % | Status |
|---|---|---|---|---|---|
| completed_cases | 13 | 12.23 | [7.0, 18.0] | -5.9% | ✓ |
| cases_entered | 37 | 36.5 | [23.35, 59.28] | -1.4% | ✓ |
| wip_at_T | 24 | 24.27 | [11.45, 43.55] | +1.1% | ✓ |
| flow_time_completed_s | 598.96 | 587.19 | [457.24, 776.45] | -2.0% | ✓ |
| time_in_system_all_s | 435.11 | 377.76 | [296.54, 495.72] | **-13.2%** | ⚠ |
| failure_rate | 0.013 | 0.013 | [0.004, 0.024] | -2.2% | ✓ |
| **overlapping_steps_per_case** | **1.46** | **2.22** | **[1.60, 2.67]** | **+52.2%** | **✗ FAIL** |
| idle_s | 149.29 | 112.28 | [23.67, 273.34] | -24.8% | ⚠ |
| mean_wip | 6.10 | 4.20 | [1.64, 9.81] | -31.1% | ⚠ |

### Other Metrics
- **activity_mape**: 11.17% (PI: [8.39, 18.11])
- **activity_coverage**: 0.943 (PI: [0.892, 0.952])
- **variant_jsd**: 0.055 (PI: [0.018, 0.128]) — slightly > 0.05 threshold
- **utilization_mae_pp**: 3.64 (PI: [1.15, 8.40])

### Waiting Time by Resource Class
| Resource | Observed | Sim |
|---|---|---|
| dm | 3.0s | 0.0s |
| hbw | 177.9s | 90.7s |
| hw | 3.1s | 3.5s |
| mm | 4.8s | 0.1s |
| ov | 5.0s | 2.6s |
| pm | 3.2s | 0.1s |
| sm | 2.5s | 0.1s |
| vgr | 19.4s | 20.9s |
| wt | 6.5s | 0.3s |

### Distances
- **cycle_time_emd**: 54.85s
- **arrival_emd**: 242.98s
- **bigram_jsd**: 0.099

### Key Findings
1. **overlapping_steps_per_case: +52% bias** — Sim produces 2.22 overlapping steps/case vs observed 1.46. Observed value falls outside the 95% PI [1.60, 2.67]. **Most likely cause**: `concurrent_with_previous=True` steps in the spec still generate more parallelism than observed. Even after fixing 3-way concurrency in WF_105, WF_108, WF_1106, WF_1107, the remaining concurrent steps may over-count parallelism.
2. **time_in_system_all_s: -13.2% bias** — Cases complete faster in simulation than observed. Related to excessive concurrency reducing effective processing time.
3. **mean_wip: -31% bias** — Lower work-in-progress than observed, consistent with faster throughput.
4. **variant_jsd: 0.055** — Slightly above 0.05 threshold, indicating minor variant mix mismatch.
5. **Activities never simulated**: `/dm/cylindrical_drill` — rare activity not triggered in 30 replications.

---

## 3. Metamorphic Tests: **FAIL** (10 replications)

| Relation | Status | Details |
|---|---|---|
| **MR1**: +1 capacity at bottleneck must not increase waiting/flow time | **✗ FAIL** | Wait: 18.8→16.8s (✓), but flow: 333.1→433.0s (✗). Adding capacity to `hbw_2` increased flow time by ~100s. |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered/WIP | ✓ PASS | Cases: 33.9→53.2, WIP: 2.94→7.99 |
| MR3: FAILURES_ENABLED=False → failure rate 0, no flow increase | ✓ PASS | Failure: 0.013→0.0, Flow: 333.1→343.3 |
| MR4: SIMULATION_TIME×2 → cases entered ≥1.5× | ✓ PASS | Cases: 33.9→73.5 (2.17×) |

### MR1 Failure Analysis
Adding capacity to `hbw_2` decreased waiting time (correct) but increased flow time by ~30%. This is counterintuitive and suggests:
- With reduced bottleneck congestion, more cases complete within the horizon, changing the composition of completed cases toward longer variants
- Or the flow time calculation includes cases that would not have completed otherwise, skewing the mean

---

## Summary

| Test | Result |
|---|---|
| Contract Test | **PASSED** (26/26) |
| Behavioural Check | **FAIL** — `overlapping_steps_per_case` bias +52% |
| Metamorphic Tests | **FAIL** — MR1 violated |

### Primary Issues & Likely Spec Causes

1. **overlapping_steps_per_case (+52%)**: The `concurrent_with_previous=True` flag in the spec creates parallel steps that exceed observed concurrency. **Spec element**: review all `concurrent_with_previous` flags across variants — the fix eliminated 3-way concurrency but 2-way concurrency may still be over-specified.

2. **MR1 failure**: Adding resource capacity increases flow time. This may be a statistical artifact (only 10 replications) or indicate that the resource bottleneck model doesn't match reality. **Spec element**: `resources` section — `hbw_2` capacity and its relationship to activities.

3. **time_in_system_all_s (-13.2%)** and **mean_wip (-31%)**: Both consistent with excessive concurrency accelerating case completion.
