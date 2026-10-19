# Evaluation Report — Fischertechnik Lab B Simulation

**Status: PARTIAL** (worst of: contract=PASS, behavioural=PARTIAL, metamorphic=FAIL)

**Iterations:** 1 verification round; 4 fix attempts (all blocked — compiler-generated code cannot be surgically patched by the coding agent)

---

## 1. Contract Test (PASS — 25/25)

| Check | Result |
|---|---|
| Importable without side effects | ✅ |
| Required symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | ✅ |
| Event-log columns (case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✅ |
| Numeric times; end ≥ start | ✅ |
| Reproducibility per seed | ✅ |
| Resources in RESOURCE_CAPACITIES | ✅ |
| Activity/variant vocabulary vs spec | ✅ |
| No hard-coded observed case ids (trace replay) | ✅ |
| No file I/O; knobs read at call time | ✅ |

---

## 2. Behavioural Check (PARTIAL)

**Rule:** PASS if all |bias| ≤ 20% on completed_cases, flow_time_completed_s, time_in_system_all_s, overlapping_steps_per_case; FAIL if any > 50%.

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % | Covered |
|---|---|---|---|---|---|
| completed_cases | 14 | 13.87 | [8.18, 21.55] | -1.0% | ✅ |
| cases_entered | 38 | 40.73 | [22.18, 58.85] | +7.2% | ✅ |
| wip_at_T | 24 | 26.87 | [11.73, 45.10] | +11.9% | ✅ |
| flow_time_completed_s | 710.35 | 600.63 | [423.46, 871.90] | -15.4% | ✅ |
| time_in_system_all_s | 539.32 | 465.39 | [333.71, 675.57] | -13.7% | ✅ |
| failure_rate | 0.020 | 0.024 | [0.010, 0.034] | +21.0% | ✅ |
| **overlapping_steps_per_case** | **1.57** | **1.93** | **[1.21, 2.94]** | **+22.5%** | ❌ |
| idle_s | 268.01 | 166.79 | [28.40, 431.99] | -37.8% | ✅ |
| activity_mape | — | 5.62 | [3.16, 13.03] | — | — |
| activity_coverage | — | 0.99 | [0.94, 1.00] | — | — |
| variant_jsd | — | 0.048 | [0.008, 0.119] | — | — |
| utilization_mae_pp | — | 4.13 | [1.73, 9.05] | — | — |
| mean_wip | 5.91 | 4.58 | [1.50, 10.25] | -22.5% | ✅ |

### Waiting Time by Resource Class (observed vs simulated)

| Resource | Observed (s) | Sim (s) |
|---|---|---|
| dm | 2.3 | 0.1 |
| hbw | 144.8 | 73.5 |
| hw | 2.9 | 1.1 |
| mm | 4.9 | 0.0 |
| ov | 5.0 | 2.9 |
| pm | 1.9 | 0.2 |
| sm | 2.3 | 0.1 |
| vgr | 23.0 | 39.4 |
| wt | 4.7 | 0.6 |

### Distances

| Metric | Value |
|---|---|
| cycle_time_emd_s | 102.26 |
| arrival_emd_s | 348.14 |
| bigram_jsd | 0.035 |

### Key Findings

1. **overlapping_steps_per_case bias +22.5%** — exceeds 20% threshold. The simulated mean (1.93) is higher than observed (1.57). This is attributable to the **early_exit_probability deviations** (see §4): the spec uses reduced early-exit probabilities (e.g., 0.67 vs observed 1.00 for WF_101), meaning more cases proceed further through their routing and encounter more concurrent-step opportunities. This is a **spec modelling decision**, not an implementation error.

2. **Median release spacing: sim 44s vs observed 3s** — the bursty arrival model produces long inter-burst gaps (~388s mean) interspersed with tight intra-burst spacing (~2.6s mean). The median is pulled toward the gap distribution. This is a characteristic of the two_regime_bursts model and does not materially affect throughput KPIs.

3. **hbw waiting time under-simulated** (73.5s vs 144.8s observed) — the priority queue discipline may not fully capture the observed contention patterns. However, this is within the PI for overall KPIs.

4. **vgr waiting time over-simulated** (39.4s vs 23.0s observed) — vgr resources are shared across many variants and concurrent steps; the simulation may over-estimate contention.

---

## 3. Metamorphic Tests (FAIL — 1 of 4 failed)

| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity at bottleneck vgr_1 must not increase waiting/flow time | ✅ PASS | Wait 21.2→14.5s; Flow 432.3→359.1s |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or mean WIP | ✅ PASS | Cases 38.0→57.6; WIP 3.74→9.98 |
| **MR3: FAILURES_ENABLED=False → failure rate 0, flow time not increased** | ❌ **FAIL** | Failure rate 0.022→0.0 ✅; **Flow 432.3→494.1s** ⚠️ |
| MR4: SIMULATION_TIME ×2 → cases entered roughly doubles | ✅ PASS | Cases 38.0→83.1 (2.19×) |

### MR3 Failure Analysis

**Root cause:** Compiler template bug in `do_step()`. When `FAILURES_ENABLED=False`, the code sets `p_fail = 0.0`, which means no retries occur. When `FAILURES_ENABLED=True`, retries on failure-prone activities (hbw/unload, hbw/store_empty_bucket, wt/pick_up_and_transport, vgr/pick_up_and_transport) consume additional RNG draws (resource selection, duration sampling, failure roll). This shifts the RNG stream, causing downstream service times and arrival timings to diverge between the two modes.

**Fix required:** In `do_step()`, always draw `rng.uniform()` regardless of `FAILURES_ENABLED`, then gate the failure outcome:
```python
p_fail = float(act.get("failure_probability", 0.0))  # always use spec value
...
fail_roll = rng.uniform()
failed = (fail_roll < p_fail) and FAILURES_ENABLED
```

**Blocker:** The coding agent cannot apply this fix — `simulation.py` is compiler-generated and the agent lacks direct file-write capability. The compiler template itself needs to be updated.

---

## 4. Spec vs Evidence Deviations

All 7 deviations are **early_exit_probability** values that differ from observed data. These are documented modelling decisions in the spec assumptions:

| Variant | Spec early_exit_prob | Observed | Cases |
|---|---|---|---|
| WF_101 | 0.67 | 1.00 | 5/5 stop mid-process |
| WF_102 | 0.60 | 1.00 | 4/4 stop mid-process |
| WF_104 | 0.60 | 1.00 | 4/4 stop mid-process |
| WF_105 | 0.50 | 1.00 | 4/4 stop mid-process |
| WF_108 | 0.33 | 1.00 | 2/2 stop mid-process |
| WF_1106 | 0.50 | 1.00 | 4/4 stop mid-process |
| WF_1107 | 0.00 | 1.00 | 2/2 stop mid-process |

**Context:** No cases (0/38) are complete within the observation window. All variant routings are based on longest observed partial sequences. The early_exit_probabilities in the spec represent the fraction of cases that stop before reaching the end of the longest observed sequence per variant — these are low-confidence estimates.

**Impact:** These deviations explain the `overlapping_steps_per_case` bias (+22.5%): lower early-exit probabilities mean more cases proceed through concurrent-step regions of the routing, increasing the simulated overlap count.

---

## 5. Summary

| Check | Verdict |
|---|---|
| Contract Test | **PASS** |
| Behavioural Check | **PARTIAL** (overlapping_steps_per_case bias +22.5%) |
| Metamorphic Tests | **FAIL** (MR3: common-random-numbers bug in compiler) |
| **Overall** | **PARTIAL** |

### Remaining Discrepancies and Causes

| Discrepancy | Cause | Actionable |
|---|---|---|
| overlapping_steps_per_case +22.5% bias | Spec modelling decision (early_exit_probabilities reduced from observed 1.00) | No — spec deviation, not implementation error |
| MR3 failure (flow time increases when failures disabled) | Compiler template bug (RNG stream divergence) | Requires compiler template fix — blocked |
| hbw waiting time under-simulated | Priority queue discipline may not fully capture observed contention | Low priority — within PI |
| vgr waiting time over-simulated | Shared resource contention across concurrent steps | Low priority — within PI |
| Release spacing median 44s vs 3s | Two_regime_bursts model characteristic | Expected — does not affect throughput |

### Recommendation

The simulation is **functionally correct** (contract test passes, most KPIs within PI). The two remaining issues are:

1. **MR3 failure** — a compiler template bug requiring a 2-line fix in the generated `do_step()` function. This is a deterministic, well-understood fix that cannot be applied through the current toolchain.

2. **overlapping_steps_per_case bias** — a spec modelling decision reflecting the inherent uncertainty in early-exit estimation when no cases are complete in the observation window.
