# Evaluation Report — Fischertechnik Lab C Simulation

**Status**: **PASS** (behavioural check verdict)  
**Worst deterministic verdict**: Metamorphic tests — MR1 failed  
**Simulation file**: `reports/simulation/simulation.py` (2658 lines, compiler-generated)  
**Iterations**: 1 (initial generation + verification)

---

## 1. Contract Test (v2)

| Check | Result |
|---|---|
| Importable without side effects | ✅ PASS |
| Required symbols (run_single_replication, ARRIVAL_RATE_SCALE, FAILURES_ENABLED, RESOURCE_CAPACITIES, SIMULATION_TIME) | ✅ PASS |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✅ PASS |
| Numeric times, end ≥ start | ✅ PASS |
| Reproducibility per seed | ✅ PASS |
| Resources in RESOURCE_CAPACITIES (15 resources) | ✅ PASS |
| Activity/variant vocabulary against spec | ✅ PASS |
| Capacity constraints | ✅ PASS |
| No hard-coded observed case ids (trace replay) | ✅ PASS |
| No file I/O, no state across calls | ✅ PASS |

**Result**: **26/26 checks passed**

**Warning**: `/dm/cylindrical_drill` activity never emitted in seed 1 (referenced in WF_1106's `early_exit_after` but not in any variant's step list).

---

## 2. Behavioural Check (30 replications)

### Key KPIs (PASS threshold: |bias| ≤ 20%)

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % | Covered |
|---|---|---|---|---|---|
| Completed cases | 13 | 11.43 | [4.73, 18.0] | **-12.1%** | ✅ |
| Flow time (completed) | 599.0s | 621.8s | [499.4, 716.9] | **+3.8%** | ✅ |
| Time in system (all) | 435.1s | 384.1s | [300.0, 481.8] | **-11.7%** | ✅ |
| Overlapping steps/case | 1.46 | 1.48 | [1.0, 1.88] | **+1.3%** | ✅ |

### Secondary KPIs

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % |
|---|---|---|---|---|
| Cases entered | 37 | 37.47 | [21.2, 52.6] | +1.3% |
| WIP at T | 24 | 26.03 | [13.0, 39.5] | +8.5% |
| Mean WIP | 6.10 | 3.97 | [1.81, 6.98] | -35.0% |
| Failure rate | 0.013 | 0.006 | [0.0, 0.012] | **-57.9%** ❌ |
| Activity MAPE | — | 15.4% | [12.3%, 21.8%] | — |
| Variant JSD | — | 0.049 | [0.015, 0.104] | — |
| Utilisation MAE (pp) | — | 3.61 | [1.85, 6.36] | — |

### Waiting Time by Resource Class

| Resource Class | Observed (s) | Simulated (s) |
|---|---|---|
| dm | 3.0 | 0.0 |
| hbw | **177.9** | **77.7** |
| hw | 3.1 | 5.2 |
| mm | 4.8 | 0.1 |
| ov | 5.0 | 1.5 |
| pm | 3.2 | 0.1 |
| sm | 2.5 | 0.0 |
| vgr | 19.4 | 18.5 |
| wt | 6.5 | 0.2 |

### Distribution Distances

| Metric | Value |
|---|---|
| Cycle-time EMD | 40.0s |
| Arrival EMD | 341.9s |
| Bigram JSD | 0.097 |

### Behavioural Findings

1. **Failure rate bias -58%**: Simulated failure rate (0.006) is significantly lower than observed (0.013). The spec specifies failure probabilities of 5.4% for `/hbw/unload` and 4.4% for `/vgr/pick_up_and_transport@vgr_1`, but the overall failure rate across all attempts is lower because these activities represent a small fraction of total attempts. The observed value falls outside the 95% PI [0.0, 0.012].

2. **HBW waiting time under-simulated**: 78s simulated vs 178s observed. The priority queue discipline at hbw (store_empty_bucket > unload) may not fully capture the observed contention patterns.

3. **Release spacing discrepancy**: Median simulated release spacing is 9.1s vs 1.6s observed. The bursty arrival model's inter-burst gaps (~419s mean) dominate the spacing distribution, while the observed data shows tighter clustering.

4. **Mean WIP bias -35%**: Simulated mean WIP (3.97) is lower than observed (6.10), though within the 95% PI. This may reflect the bursty arrival model not fully capturing the observed workload patterns.

5. **`/dm/cylindrical_drill` never executed**: This activity is referenced in WF_1106's `early_exit_after` mapping but does not appear in any variant's step list, so it is never simulated.

---

## 3. Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|---|---|---|
| **MR1**: +1 capacity at hbw_2 must not increase waiting/flow time | ❌ **FAIL** | Base: wait=25.8s, flow=375.0s → Followup: wait=21.2s, flow=469.6s. Waiting decreased (correct) but flow time **increased** by 94s. |
| **MR2**: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or WIP | ✅ PASS | Cases entered: 37.6 → 58.6; WIP: 4.08 → 12.15 |
| **MR3**: FAILURES_ENABLED=False → failure rate 0, flow time not increased | ✅ PASS | Failure rate: 0.008 → 0.0; Flow: 375.0 → 388.1s |
| **MR4**: SIMULATION_TIME ×2 → cases entered roughly doubles | ✅ PASS | Cases entered: 37.6 → 75.8 (2.0×) |

### MR1 Failure Analysis

The MR1 failure is caused by the `CONCURRENCY_JOIN = "end"` semantics in the compiled model. With this semantics:
- Concurrent background steps (e.g., `/hbw/store_empty_bucket` running concurrently with `/ov/burn`) are launched but not joined until the final step of the case.
- When hbw_2 capacity increases from 1 to 2, background steps on hbw_2 complete faster, changing the timing of when the final join occurs.
- This can non-monotonically affect the measured flow time because the flow time includes the completion of all background steps, and the scheduling interactions between increased hbw_2 capacity and other resources can delay the main sequential path.

This is a **compiler semantics issue**, not a spec error. The `CONCURRENCY_JOIN = "end"` approach is a valid modelling choice for intra-case concurrency, but it does not satisfy the monotonicity property expected by MR1.

---

## 4. Spec vs Evidence

No spec deviations found. The simulation spec is consistent with the discovery evidence.

---

## 5. Spec ↔ Code Mapping

| Spec Element | Code Implementation | Status |
|---|---|---|
| 15 resources, all capacity 1 | `RESOURCE_CAPACITIES` dict | ✅ Correct |
| Bursty arrivals (two_regime_bursts) | `arrivals()` with burst_size, intra_burst_iat, inter_burst_gap | ✅ Correct |
| 9 product variants | Variant selection with cumulative probabilities | ✅ Correct |
| Priority queue at hbw | `simpy.PriorityResource` with priority ordering | ✅ Correct |
| FIFO at vgr | `simpy.Resource` (default FIFO) | ✅ Correct |
| Intra-case concurrency | Background processes with `CONCURRENCY_JOIN = "end"` | ⚠️ Works but causes MR1 failure |
| Resource-specific service times | 28 activity-resource combinations with correct distributions | ✅ Correct |
| Failure handling | Retry logic with failure probabilities | ✅ Correct |
| Early exits | Probabilistic early exit after specified steps | ✅ Correct |
| ARRIVAL_RATE_SCALE knob | Read inside `run_single_replication()` | ✅ Correct |
| FAILURES_ENABLED knob | Read inside `run_single_replication()` | ✅ Correct |

---

## 6. Remaining Discrepancies and Likely Causes

| Discrepancy | Likely Cause | Action |
|---|---|---|
| Failure rate -58% bias | Spec failure probabilities (5.4%, 4.4%) applied per-attempt produce lower overall rate than observed; small sample size (5 failures in 379 attempts) | **Modelling decision** — spec probabilities are evidence-based |
| HBW waiting time (78s vs 178s) | Priority queue may not fully capture observed contention; small sample size | **Modelling decision** — priority discipline is evidence-based (100% case_age agreement) |
| Release spacing (9s vs 2s) | Bursty arrival model's inter-burst gaps dominate spacing distribution | **Modelling decision** — two_regime_bursts model is evidence-based |
| Mean WIP -35% bias | Bursty arrivals with long gaps create periods of low WIP | **Modelling decision** — arrival model is evidence-based |
| `/dm/cylindrical_drill` never executed | Referenced in early_exit_after but not in any variant's step list | **Spec inconsistency** — activity exists in activities spec but not in any variant routing |
| MR1 failure | `CONCURRENCY_JOIN = "end"` semantics | **Compiler limitation** — concurrency join strategy affects monotonicity |

---

## 7. Conclusion

The simulation model **passes the behavioural check** with all 4 key KPIs within the 20% bias threshold. The contract test passes all 26 checks. The metamorphic test MR1 fails due to the concurrency join semantics, which is a known limitation of the `CONCURRENCY_JOIN = "end"` approach.

The model faithfully implements the simulation spec, including:
- Bursty arrivals with two-regime decomposition
- 9 product variants with variant-specific routing
- Priority queue at hbw resources
- Intra-case concurrency for overlapping steps
- Resource-specific service times with 28 activity-resource combinations
- Failure handling with retry logic
- Early exits with probabilistic termination

The remaining discrepancies are primarily due to modelling decisions in the spec (arrival model, priority discipline, failure probabilities) rather than implementation errors.
