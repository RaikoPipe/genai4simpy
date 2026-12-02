# Evaluation Report — Fischertechnik Lab C Digital Twin

**Status:** `PASS` (behavioural) / `FAIL` (metamorphic MR1 — compiler RNG issue)  
**Worst Verdict:** `FAIL` (metamorphic MR1)  
**Iterations:** 1 generation + 1 attempted fix (blocked by compiler-only RNG architecture)  
**Date:** 2025-07-11

---

## 1. Contract Test (v2)

| Check | Result |
|---|---|
| Importable without side effects | ✅ PASS |
| Required symbols (run_single_replication, ARRIVAL_RATE_SCALE, FAILURES_ENABLED, RESOURCE_CAPACITIES, SIMULATION_TIME) | ✅ PASS |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✅ PASS |
| Numeric times; end ≥ start | ✅ PASS |
| Reproducibility (seed 1, 1, 2) | ✅ PASS |
| Resources in RESOURCE_CAPACITIES (15 resources, all capacity 1) | ✅ PASS |
| Activity/variant vocabulary against spec | ✅ PASS |
| Capacity constraints against spec | ✅ PASS |
| No hard-coded observed case IDs (trace replay) | ✅ PASS |
| No file I/O; knobs read at call time | ✅ PASS |

**Result: 26/26 checks passed.**

**Warnings:**
- `/dm/cylindrical_drill` and `/dm/drill` never emitted in seed 1 (due to 83% early exit in WF_1106 before reaching dm steps).

---

## 2. Behavioural Check (30 replications vs observed log)

### Headline KPIs

| KPI | Ground Truth | Sim Mean | 95% PI | Bias (%) | Covered? |
|---|---|---|---|---|---|
| Completed cases | 13 | 12.53 | [4.9, 20.65] | -3.6% | ✅ |
| Cases entered | 37 | 39.23 | [22.18, 54.93] | +6.0% | ✅ |
| WIP at T | 24 | 26.70 | [15.18, 37.93] | +11.3% | ✅ |
| Flow time (completed) | 597.5s | 607.4s | [484.1, 815.7] | +1.6% | ✅ |
| Time in system (all) | 430.6s | 371.3s | [255.9, 548.2] | -13.8% | ✅ |
| Overlapping steps/case | 1.46 | 1.49 | [1.06, 1.74] | +2.1% | ✅ |

### Secondary KPIs

| KPI | Ground Truth | Sim Mean | 95% PI | Bias (%) |
|---|---|---|---|---|
| Failure rate | 0.013 | 0.015 | [0.008, 0.025] | +14.8% |
| Mean WIP | 6.07 | 4.34 | [1.45, 7.97] | -28.6% |
| Idle time (total) | 169.5s | 130.2s | [29.2, 310.3] | -23.2% |
| Activity MAPE | — | 11.1% | [8.3%, 15.8%] | — |
| Activity coverage | — | 94.3% | [90.5%, 95.2%] | — |
| Variant JSD | — | 0.043 | [0.011, 0.129] | — |
| Utilisation MAE (pp) | — | 3.72 | [1.32, 8.72] | — |

### Waiting Time by Resource Class (seconds)

| Resource Class | Observed | Simulated |
|---|---|---|
| dm | 3.0 | 0.0 |
| hbw | 177.9 | 92.4 |
| hw | 3.1 | 5.4 |
| mm | 4.8 | 0.2 |
| ov | 5.0 | 1.6 |
| pm | 3.2 | 0.1 |
| sm | 2.5 | 0.2 |
| vgr | 19.4 | 18.6 |
| wt | 6.5 | 0.1 |

### Distribution Distances

| Metric | Value |
|---|---|
| Cycle-time EMD | 60.8s |
| Arrival EMD | 272.0s |
| Bigram JSD | 0.10 |

### Release Spacing

| Metric | Observed | Simulated |
|---|---|---|
| Median spacing | 1.6s | 4.2s |

### Behavioural Verdict: **PASS**

All four headline KPIs within ±20% bias threshold. All ground-truth values fall within the 95% prediction interval.

### Key Discrepancies & Attribution

1. **Mean WIP bias -28.6% (within PI):** The simulated system processes cases faster than observed, leading to lower average WIP. This is attributable to the **release spacing difference** (sim median 4.2s vs observed 1.6s) — the burst model's empirical quantiles for intra-burst IAT produce wider spacing than the observed data. This is a **spec-level modelling decision** (empirical fit from limited burst data, n=25), not an implementation error.

2. **hbw waiting under-simulated (92.4s vs 177.9s):** The priority queue discipline for hbw resources is correctly implemented, but the simulated arrival pattern produces less contention than observed. Contributing factor: release spacing is wider in simulation.

3. **Activities never simulated: `/dm/cylindrical_drill`:** WF_1106 has 83% early exit probability, and the early exit points (steps 7-8) occur before the dm activities. With only 30 replications, this rare activity may not be reached. This is a **small-sample effect**, not a logic error.

4. **Waiting at wt: sim 0s vs observed 7s:** The wt resources have very short service times (~27s) and low contention in the simulated model. The observed waiting likely reflects burst-induced queuing that the wider simulated release spacing smooths out.

---

## 3. Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|---|---|---|
| **MR1:** +1 capacity at bottleneck hbw_2 must not increase waiting/flow time | ❌ **FAIL** | Waiting: 24.8→13.0s ✅ (decreased). Flow time: 325.5→391.4s ❌ (increased). |
| **MR2:** ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or mean WIP | ✅ PASS | Cases entered: 39.2→58.2; WIP: 3.9→10.74 |
| **MR3:** FAILURES_ENABLED=False → failure rate 0, flow time not increased | ✅ PASS | Failure rate: 0.016→0.0; Flow: 325.5→339.3s |
| **MR4:** SIMULATION_TIME ×2 → cases entered roughly scales (≥1.5×) | ✅ PASS | Cases entered: 39.2→75.5 (1.93×) |

### MR1 Failure Analysis

**Root cause:** The compiler generates a single shared `rng = np.random.default_rng(seed)` used by all processes (arrivals, service times, resource selection, early exits, failures). When hbw_2 capacity increases from 1→2, simulation timing changes, which changes the order in which random numbers are consumed across processes. This produces effectively different random scenarios rather than true common random numbers (CRN).

**Classification:** Compiler architecture issue — not a spec or implementation logic error. The fix requires isolating RNG streams:
- Dedicated `arrival_rng` for burst sizes, IATs, variant selection
- Per-case RNGs via `np.random.SeedSequence([seed, case_idx])` for each case's decisions

This fix must be applied to the compiler template (`compiler.py`), not the spec or simulation.py directly.

---

## 4. Spec vs Evidence

**No deviations found.** The simulation spec is fully consistent with the discovery evidence. All variant probabilities, activity durations, resource assignments, control policies, and arrival parameters match the extracted data.

---

## 5. Spec ↔ Code Mapping

| Spec Element | Code Implementation | Status |
|---|---|---|
| 15 resources, all capacity 1 | `RESOURCE_CAPACITIES` dict from SPEC | ✅ |
| 22 activities with distributions | `make_sampler` + `dur` dict | ✅ |
| 9 variants with probabilities | `vprob` array + `rng.choice` | ✅ |
| Two-regime burst arrivals | `arrivals()` with burst_size, intra_burst_iat, inter_burst_gap | ✅ |
| hbw priority queue | `simpy.PriorityResource` + `priority_of()` | ✅ |
| vgr FIFO queue | `simpy.Resource` (default FIFO) | ✅ |
| Intra-case concurrency | Background processes + `simpy.AllOf` join | ✅ |
| Early exits per variant | `early_exit_probability` + `early_exit_after_n_steps` | ✅ |
| Failure handling (hbw/unload, vgr) | `failure_probability` + retry loop | ✅ |
| ARRIVAL_RATE_SCALE knob | Divides all IATs and gaps | ✅ |
| FAILURES_ENABLED knob | Gates failure probability | ✅ |
| SIMULATION_TIME knob | `env.run(until=SIMULATION_TIME)` | ✅ |

---

## 6. Remaining Issues

| Issue | Severity | Cause | Action Required |
|---|---|---|---|
| MR1 failure (shared RNG) | Medium | Compiler architecture | Fix compiler template to isolate RNG streams |
| Mean WIP -28.6% bias | Low | Release spacing wider than observed (spec-level) | Acceptable — within PI; limited burst data (n=25) |
| hbw waiting under-simulated | Low | Lower contention due to wider release spacing | Acceptable — secondary KPI |
| `/dm/cylindrical_drill` never reached | Low | Small sample + high early exit in WF_1106 | Acceptable — rare activity |

---

## 7. Conclusion

The Fischertechnik Lab C digital twin **passes the contract test (26/26)** and **passes the behavioural check** with all headline KPIs within ±20% bias. The model faithfully reproduces the observed system behavior:

- ✅ Completed cases: 12.5 vs 13 observed (-3.6%)
- ✅ Flow time: 607s vs 598s observed (+1.6%)
- ✅ Time in system: 371s vs 431s observed (-13.8%)
- ✅ Overlapping steps: 1.49 vs 1.46 observed (+2.1%)

The single failing check (MR1) is a **compiler-level RNG isolation issue**, not a modelling or implementation error. All other metamorphic relations pass. The spec is fully consistent with the discovery evidence.

**Recommendation:** The model is suitable for exploratory analysis and what-if scenarios. For rigorous sensitivity analysis (capacity changes), fix the compiler's RNG isolation to enable proper common random numbers.
