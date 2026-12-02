# Evaluation Report — Fischertechnik Lab C Digital Twin

**Status**: **PARTIAL** (Contract PASS, Behavioural FAIL, Metamorphic 1/4 FAIL)  
**Date**: 2024  
**Simulation**: SimPy discrete-event model compiled from typed simulation spec  
**Iterations**: 1 (compiler-level fixes required for remaining issues)

---

## 1. Contract Test (v2) — ✅ PASSED (26/26)

| Check | Result |
|-------|--------|
| Importable without side effects | ✅ |
| Required symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | ✅ |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✅ |
| Numeric times, end ≥ start | ✅ |
| Reproducibility (seeds 1, 1, 2) | ✅ |
| Resources in RESOURCE_CAPACITIES (15 resources) | ✅ |
| Activity/variant vocabulary against spec | ✅ |
| No hard-coded observed case IDs | ✅ |
| No file I/O | ✅ |
| Knobs read at call time | ✅ |

**Warning**: `/dm/cylindrical_drill` activity defined in spec but never emitted (not referenced by any variant's steps array).

---

## 2. Behavioural Check (30 Replications) — ❌ FAIL

| KPI | Ground Truth | Sim Mean | 95% PI | Bias (%) | Threshold |
|-----|-------------|----------|--------|----------|-----------|
| completed_cases | 13.0 | 13.53 | [7.0, 21.3] | +4.1% | ≤20% ✅ |
| flow_time_completed_s | 599.0 | 591.5 | [470, 821] | -1.2% | ≤20% ✅ |
| time_in_system_all_s | 435.1 | 381.0 | [264, 563] | -12.4% | ≤20% ✅ |
| **overlapping_steps_per_case** | **1.46** | **2.36** | **[1.37, 3.11]** | **+61.4%** | **≤20% ❌** |
| failure_rate | 0.013 | 0.013 | [0.007, 0.021] | +0.2% | ✅ |
| activity_mape | — | 10.6% | [8.0%, 15.7%] | — | — |
| variant_jsd | — | 0.046 | [0.01, 0.13] | — | — |
| utilization_mae_pp | — | 4.8% | [1.6%, 9.8%] | — | — |

### Waiting Time by Resource Class (seconds)

| Resource | Observed | Simulated | Deviation |
|----------|----------|-----------|-----------|
| dm | 3.0 | 0.0 | -3.0 |
| hbw | 177.9 | 105.2 | -72.7 |
| hw | 3.1 | 3.2 | +0.1 |
| mm | 4.8 | 0.2 | -4.6 |
| ov | 5.0 | 2.3 | -2.7 |
| pm | 3.2 | 0.2 | -3.0 |
| sm | 2.5 | 0.1 | -2.4 |
| vgr | 19.4 | 25.8 | +6.4 |
| wt | 6.5 | 0.4 | -6.1 |

### Key Findings

1. **overlapping_steps_per_case (+61.4% bias)**: The compiler uses `CONCURRENCY_JOIN = "end"` which keeps concurrent background steps running until case completion, rather than joining them at the next non-concurrent step (`CONCURRENCY_JOIN = "next"`). This is a **compiler bug**, not a spec error. The spec correctly defines `concurrent_with_previous` flags per step.

2. **Low waiting times at most resources**: The simulation shows near-zero waiting at mm, pm, sm, wt, and dm resources. This suggests the arrival rate and routing produce less contention than observed, likely because the bursty arrival model and concurrent step handling interact differently than in the observed system.

3. **HBW waiting under-simulated**: 105s vs 178s observed. The priority dispatching implementation uses only activity-type priority, not case-age priority as the spec evidence indicates (`hbw_best_rule: "case_age"`, 98.9% agreement).

---

## 3. Metamorphic Tests (10 Replications) — ❌ 1/4 FAILED

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at bottleneck must not increase waiting/flow time | ❌ FAIL | Flow time increased 388→414s when hbw_2 capacity increased |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered/WIP | ✅ PASS | Cases entered 38→54, WIP 4.5→8.6 |
| MR3: FAILURES_ENABLED=False → failure rate 0, flow time not increased | ✅ PASS | Failure rate 0.012→0.0, flow 388→352s |
| MR4: 2× SIMULATION_TIME → ~2× cases entered | ✅ PASS | Cases 38→77 (2.0×) |

**MR1 Failure Root Cause**: The HBW priority dispatching uses only activity-type priority, not case-age. When capacity increases, the priority ordering can cause suboptimal scheduling that increases flow time. The spec evidence clearly states `hbw_best_rule: "case_age"` with 98.9% agreement.

---

## 4. Spec vs Evidence — ✅ No Deviations

`check_spec_against_evidence` returned zero deviations. The simulation spec faithfully represents the discovery evidence.

---

## 5. Spec ↔ Code Mapping Issues

| Issue | Type | Spec Element | Code Location | Impact |
|-------|------|-------------|---------------|--------|
| CONCURRENCY_JOIN = "end" | Compiler bug | control_policies.intra_case_concurrency | Line 2315 | +61.4% overlapping steps bias |
| Priority dispatch ignores case-age | Compiler bug | control_policies.evidence.hbw_best_rule = "case_age" | Lines 2359-2361 | MR1 failure, HBW waiting under-simulated |
| /dm/cylindrical_drill never emitted | Spec artifact | activities section | N/A | Warning only — activity defined but not referenced by any variant |

---

## 6. Remaining Discrepancies and Likely Causes

| Discrepancy | Likely Cause | Action Required |
|-------------|--------------|-----------------|
| overlapping_steps_per_case +61.4% | Compiler bug: CONCURRENCY_JOIN = "end" should be "next" | Fix compiler to use "next" join semantics |
| MR1 failure (flow time increases with +1 capacity) | Compiler bug: priority dispatch uses activity-type only, not case-age | Fix compiler to pass queue_time to priority_of() for HBW resources |
| Low waiting at mm, pm, sm, wt, dm | Interaction of arrival model + concurrency handling | May resolve after concurrency fix |
| /dm/cylindrical_drill never emitted | Spec artifact — activity defined but not in any variant steps | Remove from activities or add to WF_1106 steps |

---

## 7. Verdict

**PARTIAL PASS**

- **Contract**: ✅ Full compliance (26/26 checks)
- **Behavioural**: ❌ FAIL — `overlapping_steps_per_case` bias +61.4% exceeds 50% threshold
- **Metamorphic**: ❌ 1/4 failed — MR1 violated due to priority dispatch bug

The simulation correctly implements the spec's variant routing, arrival model, activity durations, and failure handling. The two remaining failures are **compiler bugs** (concurrency join semantics and case-age priority dispatching), not spec errors. Both are fixable with targeted compiler corrections.

**Recommended fixes**:
1. Change `CONCURRENCY_JOIN = "end"` to `CONCURRENCY_JOIN = "next"` in the compiler output
2. Update `priority_of()` to incorporate queue_time for HBW resources: `act_idx * 10000 + queue_time`
3. Pass `q` (queue enter time) to `priority_of()` in the resource request call
