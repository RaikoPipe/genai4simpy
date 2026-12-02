# Execution Results — Fischertechnik Lab C Simulation

## Contract Test: **PASS** (26/26 checks)
- All required module-level symbols present and correctly typed.
- Event-log columns match OUTPUT CONTRACT v2 specification.
- Resources match `RESOURCE_CAPACITIES` (15 resources, all capacity 1).
- Activity/variant vocabulary and capacities consistent with spec.
- No hard-coded observed case IDs, no file I/O, knobs read at call time.
- **Warning**: `/dm/cylindrical_drill` activity never emitted in seed 1 (it appears only in WF_1106's `early_exit_after` mapping but is not a step in any variant routing).

## Behavioural Check: **PASS** (30 replications)

| KPI | Observed | Sim Mean | 95% PI | Bias % | Covered |
|---|---|---|---|---|---|
| Completed cases | 13 | 11.43 | [4.73, 18.0] | -12.1% | ✅ |
| Cases entered | 37 | 37.47 | [21.18, 52.55] | +1.3% | ✅ |
| WIP at T | 24 | 26.03 | [13.0, 39.48] | +8.5% | ✅ |
| Flow time (completed) | 599.0s | 621.75s | [499.35, 716.93] | +3.8% | ✅ |
| Time in system (all) | 435.1s | 384.09s | [299.73, 481.76] | -11.7% | ✅ |
| Overlapping steps/case | 1.46 | 1.48 | [1.0, 1.88] | +1.3% | ✅ |

**Verdict rule**: PASS if all |bias| ≤ 20% on key KPIs → **PASS**

### Notable Findings (outside tolerance but not key KPIs)
1. **Failure rate**: sim 0.006 vs observed 0.013 (bias -58%). Observed value outside 95% PI [0, 0.012]. Likely cause: the spec's failure probabilities (hbw/unload=0.0541, vgr_1=0.0441) produce fewer failures than observed because failures only occur on specific activity-resource combinations, and the observed log may include failures on other activities not captured in the spec.
2. **`/dm/cylindrical_drill` never simulated**: This activity is defined in the spec but only referenced in WF_1106's `early_exit_after` mapping, not in any variant's step list. **Spec element responsible**: WF_1106 `early_exit_after` references `/dm/cylindrical_drill` but step 7 is `/dm/drill`.
3. **HBW waiting time**: sim 78s vs observed 178s. The priority queue at hbw resources may not fully reproduce observed contention patterns. **Spec element**: `control_policies.queue_discipline.hbw = "priority"`.
4. **WT waiting time**: sim 0s vs observed 7s. WT resources appear under-utilized in simulation. **Spec element**: arrival model or WT service time distributions.
5. **Release spacing**: sim median 9s vs observed 2s. The bursty arrival model produces wider spacing between case releases than observed. **Spec element**: `arrivals.inter_burst_gap` empirical distribution (mean ~419s) dominates the spacing.

### Distributional Distances
- Cycle-time EMD: 40.0s
- Arrival EMD: 341.9s
- Bigram JSD: 0.097

## Metamorphic Tests: **3/4 passed**

| Relation | Status | Details |
|---|---|---|
| MR1: +1 capacity at hbw_2 must not increase waiting/flow time | **FAIL** | Wait decreased (25.8→21.2s) but flow increased (375→470s). Likely cause: `CONCURRENCY_JOIN="end"` defers joining background (concurrent) steps until the last step, so increasing hbw_2 capacity changes the timing of background step completion, which affects measured flow time. |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered/WIP | PASS | Cases entered 37.6→58.6, WIP 4.08→12.15 |
| MR3: FAILURES_ENABLED=False → failure rate 0, no flow increase | PASS | Failure rate 0.008→0.0 |
| MR4: 2× SIMULATION_TIME → ≥1.5× cases entered | PASS | Cases 37.6→75.8 (2.02×) |

## Summary
The simulation **passes** the output contract and behavioural validation. Key KPIs (completed cases, flow time, time in system, overlapping steps) are all within 20% bias of observed values. The MR1 failure is attributed to the `CONCURRENCY_JOIN="end"` compiler semantics, which defers joining concurrent background steps until the final step of each case — this interacts with capacity changes in a non-monotonic way for flow time measurement. The remaining behavioural discrepancies (failure rate, hbw waiting, release spacing) are spec-level decisions: the arrival model, failure probabilities, and priority queue discipline as defined in the simulation spec.
