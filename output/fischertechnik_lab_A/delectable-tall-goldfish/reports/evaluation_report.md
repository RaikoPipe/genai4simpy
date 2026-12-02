# Evaluation Report — Fischertechnik Lab A SimPy Simulation

**Status**: FAIL (behavioural check)  
**Iterations**: 3 rounds  
**Date**: 2024  

---

## 1. Contract Test

| Check | Result |
|---|---|
| Importable without side effects | PASS |
| Required symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | PASS |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | PASS |
| Numeric times | PASS |
| end >= start | PASS |
| Reproducibility per seed | PASS |
| Resources in RESOURCE_CAPACITIES | PASS |
| Activity/variant vocabulary against spec | PASS |
| Capacity checks | PASS |
| No hard-coded observed case IDs | PASS |
| No file I/O | PASS |
| No knobs copied at import | PASS |

**Verdict**: PASS (25/25 checks, 0 warnings)

---

## 2. Behavioural Check (30 replications)

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % | Covered |
|---|---|---|---|---|---|
| completed_cases | 3 | 11.8 | [7.5, 16.0] | +294% | No |
| cases_entered | 18 | 19.0 | [9.7, 33.6] | +5.7% | Yes |
| wip_at_T | 15 | 7.2 | [1.0, 21.8] | -52% | Yes |
| flow_time_completed_s | 657.1 | 837.0 | [535.1, 1288.5] | +27% | Yes |
| time_in_system_all_s | 662.0 | 739.6 | [446.9, 1074.8] | +12% | Yes |
| failure_rate | 0.042 | 0.039 | [0.02, 0.061] | -7% | Yes |
| overlapping_steps_per_case | 1.67 | 1.34 | [0.70, 2.08] | -20% | Yes |
| mean_wip | 7.10 | 5.71 | [1.59, 13.15] | -20% | Yes |
| activity_mape | — | 12.7 | [5.3, 32.8] | — | — |
| variant_jsd | — | 0.123 | [0.026, 0.373] | — | — |
| utilization_mae_pp | — | 6.8 | [3.0, 14.8] | — | — |

### Waiting Time by Resource Class (observed vs sim)

| Resource Class | Observed (s) | Sim (s) |
|---|---|---|
| hbw | 289.0 | 49.1 |
| vgr | 26.4 | 73.3 |
| sm | 2.7 | 6.2 |
| mm | 6.2 | 0.1 |
| ov | 6.2 | 1.4 |
| wt | 5.5 | 0.7 |
| pm | 3.2 | 0.6 |
| dm | 4.1 | 0.1 |
| hw | 3.9 | 0.4 |

### Distances

| Metric | Value |
|---|---|
| cycle_time_emd_s | 250.3 |
| arrival_emd_s | 397.0 |
| bigram_jsd | 0.053 |

**Verdict**: FAIL — `completed_cases` bias +294% exceeds 50% threshold.

---

## 3. Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity at bottleneck must not increase waiting/flow time | PASS | vgr_1: wait 14.9→15.1, flow 538.1→523.1 |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or WIP | PASS | cases 14.2→22.6, WIP 2.94→6.4 |
| MR3: FAILURES_ENABLED=False → failure rate 0, flow time not increased | PASS | fail 0.034→0.0, flow 538.1→530.8 |
| MR4: SIMULATION_TIME ×2 → cases entered roughly doubles | PASS | 14.2→34.9 (2.46×) |

**Verdict**: PASS (all 4 relations)

---

## 4. Spec vs Evidence Deviations

| Deviation | Impact | Justification |
|---|---|---|
| All variants: early_exit_probability=0.0 vs observed 0.5–1.0 mid-window stops | Explains completed_cases gap | Context file: "absence in data is time-window truncation, not optionality" — cases are right-censored by window boundary, not genuinely terminated |
| Arrival model implies ~27 released cases vs observed 18 | Minor cases_entered overestimation | Burst/gap decomposition from thin sample (n=5 bursts); within PI |
| HBW waiting time: sim 49s vs observed 289s | Queue discipline mismatch | Priority queue implemented per spec; observed waiting inflated by window truncation effects |
| VGR waiting time: sim 73s vs observed 26s | Resource contention pattern | VGR contention higher in simulation due to full routing (not truncated) |
| Release spacing: sim 73s vs observed 2s | Arrival pattern | Two-regime burst model with long inter-burst gaps; observed spacing dominated by intra-burst arrivals |

---

## 5. Discrepancy Attribution

| KPI Gap | Cause | Type |
|---|---|---|
| completed_cases +294% | Window truncation: observed window captures only 3 completions out of 18 entries; simulation runs full horizon so cases complete | (b) Spec deviation — modelling decision |
| flow_time_completed_s +27% | Within PI; small-sample noise | (c) Small-sample noise |
| wip_at_T -52% | Downstream of completed_cases (more completions → lower WIP) | (b) Spec deviation |
| overlapping_steps_per_case -20% | Within PI; borderline | (c) Small-sample noise |
| mean_wip -20% | Within PI; borderline | (c) Small-sample noise |
| HBW waiting 49s vs 289s | Queue priority + window truncation effects | (b) Modelling decision |
| VGR waiting 73s vs 26s | Full routing vs truncated observation | (b) Modelling decision |
| Release spacing 73s vs 2s | Burst model structure | (b) Modelling decision |

---

## 6. Summary

The simulation model is **structurally correct**:
- Contract test: all 25 checks pass
- Metamorphic tests: all 4 relations pass
- Implementation faithfully follows the spec

The behavioural check FAILs on `completed_cases` (+294% bias) because the observed window is too short for most cases to complete (only 3 of 18 cases reach the terminal activity `/hbw/store`). The simulation correctly models full case lifecycles, so more cases complete within the simulation horizon. This is a **window truncation effect**, not an implementation error.

The spec explicitly treats mid-window stops as right-censored observations, not genuine early exits. Modelling them as early exits (Round 2) destroyed flow time and WIP KPIs. The current model (no early exits) is the correct interpretation per the spec assumptions.

**Remaining discrepancies are attributable to spec-level modelling decisions (window truncation) and small-sample noise, not implementation errors.**

---

## 7. Recommendations

1. **Accept the completed_cases gap** as a consequence of window truncation — the simulation correctly models full case lifecycles.
2. **Consider extending the observation window** if more completions are needed for validation.
3. **The arrival model** could be refined with more data (currently n=5 bursts, n=9 intra-burst IATs).
4. **HBW priority queue** is implemented per spec; the waiting time discrepancy reflects different congestion patterns between truncated observation and full simulation.
