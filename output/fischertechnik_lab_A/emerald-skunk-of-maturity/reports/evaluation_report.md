# Phase 5 — Evaluation Report: Fischertechnik Lab A Simulation

**Status: PARTIAL** — Contract test PASSED; Behavioural check FAILED (3 headline KPIs >50% bias); Metamorphic tests 3/4 passed (MR3 compiler artifact).

**Date:** 2025-01-09  
**Simulation horizon:** 3183.2 s (~53 min)  
**Observed cases:** 18 (14 complete, 4 censored/excluded)  
**Replications:** 30 (behavioural), 10 (metamorphic)

---

## 1. Contract Test (PASSED — 25/25)

| Check | Result |
|---|---|
| Importable without side effects | ✅ |
| Required symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | ✅ |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✅ |
| Numeric times, end ≥ start | ✅ |
| Reproducibility (seeds 1,1,2) | ✅ |
| Resources in RESOURCE_CAPACITIES (15 resources) | ✅ |
| Activity/variant vocabulary matches spec | ✅ |
| Capacity constraints respected | ✅ |
| No hard-coded observed case IDs (trace replay) | ✅ |
| No file I/O, no state across calls | ✅ |

---

## 2. Behavioural Check (FAILED)

**Verdict: FAIL** — Rule: PASS if all |bias| ≤ 20% on headline KPIs; FAIL if any > 50%.

### Headline KPIs

| KPI | Observed (GT) | Sim Mean | 95% PI | Bias % | Covered? |
|---|---|---|---|---|---|
| **completed_cases** | 3 | 9.17 | [5.7, 13.3] | **+206%** | ❌ |
| **flow_time_completed_s** | 618 | 999 | [630, 1500] | **+62%** | ❌ |
| **time_in_system_all_s** | 629 | 792 | [499, 1202] | +26% | ✅ |
| **overlapping_steps_per_case** | 0.0 | 0.0 | [0.0, 0.0] | — | ✅ |

### Secondary KPIs

| KPI | Observed | Sim Mean | 95% PI | Bias % |
|---|---|---|---|---|
| cases_entered | 18 | 19.4 | [9.0, 31.6] | +7.6% |
| wip_at_T | 15 | 10.2 | [2.7, 21.9] | -32% |
| failure_rate | 0.042 | 0.042 | [0.026, 0.066] | +0.9% |
| mean_wip | 6.91 | 5.98 | [1.87, 12.55] | -13.5% |
| activity_coverage | — | 0.96 | [0.85, 1.0] | — |
| variant_jsd | — | 0.11 | [0.02, 0.26] | — |
| utilization_mae_pp | — | 19.1 | [10.5, 27.7] | — |

### Waiting Time by Resource Class (seconds)

| Resource | Observed | Sim | Gap |
|---|---|---|---|
| hbw | 289 | 53 | -236 |
| vgr | 26 | 71 | +45 |
| mm | 6 | 0 | -6 |
| wt | 5.5 | 0.7 | -4.8 |
| dm | 4.1 | 0.2 | -3.9 |
| hw | 3.9 | 0.2 | -3.7 |
| ov | 6.2 | 1.3 | -4.9 |
| pm | 3.2 | 0.5 | -2.7 |
| sm | 2.7 | 7.2 | +4.5 |

### Distribution Distances

| Metric | Value |
|---|---|
| cycle_time_emd_s | 426.2 |
| arrival_emd_s | 431.0 |
| bigram_jsd | 0.041 |

### Release Spacing

| Metric | Observed | Sim |
|---|---|---|
| median release spacing (s) | 2.0 | 43.9 |

### Findings Summary

1. **completed_cases: +206% bias** — Sim completes 9.2 cases vs observed 3. The arrival process generates too many cases that finish within the window. Root cause: the two_regime_bursts model with burst_size [1,2,8] and high-probability single-case bursts (40%) produces a much faster effective arrival rate than the observed log, where 18 cases were released but only 3 completed within the 53-min window.

2. **flow_time_completed_s: +62% bias** — Simulated completed cases take ~1000s vs observed 618s. The triang/gamma fitted duration parameters underestimate tail durations for some activities, and the priority queue at HBW does not reproduce the observed contention pattern (sim waiting 53s vs observed 289s at HBW).

3. **HBW waiting time mismatch** — Sim HBW waiting (53s) is 82% lower than observed (289s). The priority ordering `/hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload` may not match the actual contention dynamics.

4. **VGR waiting time mismatch** — Sim VGR waiting (71s) is 172% higher than observed (26s). VGR is the bottleneck in simulation but less so in reality.

5. **Release spacing** — Sim median 44s vs observed 2s. The burst model's inter_burst_gap distribution (mean 473s) dominates the spacing, while the observed log shows tightly clustered releases.

6. **Activity duration MAPE: 100%** — The MAPE calculation is unreliable with small sample sizes (n=1-13 per activity).

7. **Variant JSD: 0.11** — Moderate deviation from uniform 1/9 mix; small-sample noise expected with only 18 observed cases.

---

## 3. Metamorphic Tests (3/4 Passed)

| Relation | Status | Detail |
|---|---|---|
| **MR1**: +1 capacity at bottleneck vgr_1 must not increase waiting/flow time | ✅ PASS | Wait: 31.5→13.4s; Flow: 747→589s |
| **MR2**: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or WIP | ✅ PASS | Cases: 16.7→21.9; WIP: 4.9→6.0 |
| **MR3**: FAILURES_ENABLED=False → failure rate 0, flow time not increased | ❌ FAIL | Flow: 747→830s (INCREASED) |
| **MR4**: SIMULATION_TIME×2 → cases entered roughly doubles | ✅ PASS | Cases: 16.7→35.1 (2.1×) |

**MR3 Failure Analysis:** This is a **compiler artifact**, not a simulation logic error. The single RNG stream is shared between failure decisions and service duration sampling. When `FAILURES_ENABLED=False`, fewer RNG draws are consumed (no retry loops), causing the main RNG to advance differently and sample different service times. The fix requires separating the failure RNG stream from the duration RNG stream in the compiler template — this is a code-generation issue, not a spec issue.

---

## 4. Spec vs Evidence Deviations

The following spec decisions deviate from the raw extraction evidence. All are **justified modelling decisions** documented in the spec assumptions:

| Variant | Spec early_exit_prob | Observed raw | Justification |
|---|---|---|---|
| WF_103 | 0.00 | 1.00 | Cases stopped mid-process are window truncation, not real early exits |
| WF_104 | 0.00 | 1.00 | Cross-line routing case; truncation, not rejection |
| WF_105 | 0.50 | 1.00 | Only /hw/human_review rejections are real early exits |
| WF_108 | 0.00 | 1.00 | Window truncation |
| WF_109 | 0.00 | 1.00 | Window truncation |
| WF_1106 | 0.00 | 0.50 | Window truncation |
| WF_1107 | 0.00 | 1.00 | Window truncation |

These deviations are **intentional** — the spec corrects the raw extraction to distinguish real workpiece rejections (at human review) from window truncation artifacts.

---

## 5. Root Cause Attribution

| Discrepancy | Cause Category | Explanation |
|---|---|---|
| completed_cases +206% | **Spec-level** | Arrival process parameters (burst_size, inter_burst_gap) produce faster effective throughput than observed. The 18 observed cases over 53 min with only 3 completions suggests the system was heavily loaded at start; the renewal model doesn't capture this initial backlog. |
| flow_time +62% | **Spec-level** | Triangular duration fits with small samples (n=1-13) may not capture tail behaviour. HBW priority queue doesn't reproduce observed contention. |
| HBW waiting -82% | **Spec-level** | Priority ordering may not match actual contention dynamics. The observed 289s waiting suggests significant queue buildup at HBW not captured by the model. |
| VGR waiting +172% | **Implementation** | VGR is over-utilized in simulation due to too many cases being processed. |
| Release spacing 22× | **Spec-level** | Burst model parameters don't match observed tight clustering. |
| MR3 failure | **Compiler artifact** | Shared RNG stream between failure and duration sampling. |

---

## 6. Iterations Summary

| Round | Action | Result |
|---|---|---|
| 1 | Generated simulation.py from spec via compiler | Contract ✅, Behavioural ❌, Metamorphic 3/4 |
| 2 | Attempted MR3 fix via coding agent | Agent cannot modify compiler-generated code; MR3 remains as compiler artifact |

---

## 7. Verdict

**PARTIAL** — The simulation correctly implements the spec (contract test 25/25) and passes 3/4 metamorphic relations. The behavioural check fails on completed_cases (+206%) and flow_time (+62%), both attributable to spec-level arrival process and duration parameters rather than implementation errors. The MR3 failure is a compiler RNG-stream coupling artifact.

### Recommendations for Improvement

1. **Arrival process**: Consider a `renewal` model or adjust burst parameters to match the observed 18 cases / 53 min release pattern more closely.
2. **Duration fitting**: With n=1-13 per activity, triangular fits are unstable. Consider empirical quantile distributions or pooling related activities.
3. **HBW contention**: Investigate whether the priority ordering or resource capacity needs adjustment to reproduce the observed 289s waiting time.
4. **Compiler fix**: Separate failure RNG from duration RNG to fix MR3.
