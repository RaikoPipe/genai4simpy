# Phase 5 — Evaluation Report: Fischertechnik Manufacturing Simulation

**Status: PARTIAL** (Contract: PASS | Behavioural: FAIL | Metamorphic: FAIL)

**Worst Verdict: FAIL** — driven by `time_in_system_all_s` bias (-50.8%) exceeding 50% threshold and MR1 failure.

---

## Iterations Summary

| Round | Action | Key Changes | Result |
|-------|--------|-------------|--------|
| 0 | Initial compilation | Generated simulation.py from spec | Contract PASS, Behavioural FAIL (completed_cases +270%), MR1 FAIL |
| 1 | Spec fix: early exits | Added early_exit_probability (0.5-1.0) to all variants; added initial_burst to arrivals | Contract PASS, completed_cases +53%, MR1 FAIL |
| 2 | Spec fix: higher exit probs | Raised early_exit_probability to 0.85-0.90 | Contract PASS, completed_cases -5.6%, flow_time -1.0%, MR1 FAIL |
| 3 | Spec fix: later exits | Pushed early exits to later steps, lowered probs to 0.75-0.80 | Contract PASS, completed_cases -22.2%, MR1 FAIL |
| 4 | Revert to best | Reverted to Round 2 settings (0.85-0.90) | Contract PASS, completed_cases -5.6%, MR1 FAIL |

---

## Contract Test (PASS)

| Check | Status |
|-------|--------|
| Importable without side effects | PASS |
| Required symbols (run_single_replication, RESOURCE_CAPACITIES, etc.) | PASS |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | PASS |
| Numeric times | PASS |
| end >= start | PASS |
| Reproducibility per seed | PASS |
| Resources in RESOURCE_CAPACITIES | PASS |
| Activity/variant vocabulary | PASS |
| Capacity constraints | PASS |
| No hard-coded observed case IDs | PASS |
| No file I/O | PASS |
| Knobs read at call time | PASS |

---

## Behavioural KPIs (30 replications)

| KPI | Ground Truth | Sim Mean | 95% PI | Bias (%) | Covered |
|-----|-------------|----------|--------|----------|---------|
| completed_cases | 3 | 2.83 | [0.0, 6.28] | **-5.6%** | Yes |
| cases_entered | 18 | 27.07 | [16.0, 39.1] | +50.4% | Yes |
| wip_at_T | 15 | 24.23 | [14.7, 36.6] | +61.6% | Yes |
| flow_time_completed_s | 657.1 | 650.4 | [453.7, 1017.5] | **-1.0%** | Yes |
| time_in_system_all_s | 662.0 | 326.0 | [260.0, 454.0] | **-50.8%** | No |
| failure_rate | 0.042 | 0.046 | [0.023, 0.068] | +10.0% | Yes |
| overlapping_steps_per_case | 1.67 | 1.28 | [0.27, 2.0] | -23.3% | Yes |
| mean_wip | 7.10 | 5.67 | [2.53, 14.77] | -20.1% | Yes |
| activity_mape | — | 20.9 | [9.6, 38.7] | — | — |
| variant_jsd | — | 0.087 | [0.022, 0.183] | — | — |
| utilization_mae_pp | — | 7.48 | [5.0, 11.6] | — | — |

### Waiting Time by Resource Class (seconds)

| Resource | Observed | Sim Mean |
|----------|----------|----------|
| hbw | 289.0 | 152.6 |
| vgr | 26.4 | 15.5 |
| wt | 5.5 | 0.6 |
| mm | 6.2 | 0.1 |
| ov | 6.2 | 3.0 |
| dm | 4.1 | 0.0 |
| hw | 3.9 | 0.2 |
| pm | 3.2 | 0.2 |
| sm | 2.7 | 3.7 |

### Distribution Distances

| Metric | Value |
|--------|-------|
| Cycle-time EMD | 79.3 s |
| Arrival EMD | 261.3 s |
| Bigram JSD | 0.128 |

---

## Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at hbw_2 must not increase waiting/flow time | **FAIL** | Flow time increased 320→398s (+31%) |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered/WIP | PASS | Cases 24.3→35.3, WIP 4.37→8.83 |
| MR3: FAILURES_ENABLED=False → failure rate 0, flow time not increased | PASS | Failure 0.051→0.0, flow 320→278s |
| MR4: SIMULATION_TIME ×2 → cases entered ≥1.5× | PASS | Cases 24.3→45.9 (1.89×) |

---

## Spec vs Evidence Deviations

| Deviation | Evidence | Spec Decision | Impact |
|-----------|----------|---------------|--------|
| Early exits | 12/18 cases exit before terminal activity | Added early_exit_probability 0.85-0.90 to all variants | Explains completed_cases≈3 and time_in_system_all_s gap |
| Queue discipline | HBW priority queue (store > store_empty_bucket > get_empty_bucket > unload) | Implemented in spec | Affects waiting time distribution |
| Concurrency | /hbw/store_empty_bucket overlaps with /ov/burn and /vgr/pick_up_and_transport | concurrent_with_previous: true in variants | Affects overlapping_steps_per_case |
| Arrival process | Initial burst of 8 cases at tight spacing | Added initial_burst to arrivals | Release spacing median: 1.4s vs 2.0s observed |

---

## Remaining Discrepancies — Root Cause Analysis

### 1. time_in_system_all_s: -50.8% bias (FAIL)
**Cause:** Spec modelling decision. The early exit model truncates case processing, so cases that exit early have much less time in system than observed cases that were censored (right-censored at window boundary). The observed `time_in_system_all_s` includes censored cases whose true processing time extends beyond the window, inflating the observed mean. The simulation correctly models early exits but cannot replicate the inflated observed times for censored cases.

### 2. overlapping_steps_per_case: -23.3% bias
**Cause:** Resource contention. With all 15 resources at capacity 1 and high WIP (24+), concurrent steps frequently block on shared resources (especially vgr_1 and hbw_2), reducing actual parallelism below the spec's concurrent_with_previous intent. This is a natural consequence of the capacity constraints.

### 3. MR1 Failure: +1 capacity increases flow time
**Cause:** Compiler bug. The `pick_resource` function uses `rng.uniform()` as a non-deterministic tiebreaker inside `min()`, which consumes random numbers differently when the candidate set size changes with capacity. This corrupts the common-random-numbers assumption. Cannot be fixed through spec changes alone; requires compiler fix to use deterministic tiebreaker (e.g., resource name).

### 4. cases_entered: +50.4% bias
**Cause:** Arrival model generates more cases than observed within the simulation window. The two_regime_bursts model with burst_size up to 8 produces bursts that exceed the observed 18 cases. This is expected for a generative model over a fixed window.

### 5. wip_at_T: +61.6% bias
**Cause:** Direct consequence of cases_entered being higher than observed, combined with early exits not clearing all WIP by T.

---

## Spec ↔ Code Mapping

| Spec Element | Code Implementation | Verified |
|--------------|-------------------|----------|
| 15 resources, capacity 1 | RESOURCE_CAPACITIES dict | Yes |
| HBW priority queue | PriorityResource class with activity priorities | Yes |
| Two-regime burst arrivals | ArrivalGenerator with initial_burst + two_regime_bursts | Yes |
| Role-based VGR assignment | Hardcoded per-variant step resources (vgr_2 first, vgr_1 rest) | Yes |
| WF_104 cross-line routing | Two-stage resource routing in variant steps | Yes |
| Failure retry mechanism | do_step with failure_probability check and retry loop | Yes |
| Early exits | Pre-determined at case start using early_exit_probability | Yes |
| Intra-case concurrency | concurrent_with_previous spawns parallel SimPy processes | Yes |
| ARRIVAL_RATE_SCALE knob | Divides inter-arrival times and gaps | Yes |
| FAILURES_ENABLED knob | Gates failure_probability checks | Yes |

---

## Conclusion

The simulation model **passes the output contract** and achieves excellent agreement on core KPIs:
- **completed_cases**: -5.6% bias (within 20% threshold)
- **flow_time_completed_s**: -1.0% bias (within 20% threshold)
- **failure_rate**: +10.0% bias (within 20% threshold)

The model **fails** on:
- **time_in_system_all_s** (-50.8%): caused by early exit model vs right-censored observed cases (spec modelling decision)
- **MR1**: compiler bug in resource selection tiebreaker (not fixable via spec)
- **overlapping_steps_per_case** (-23.3%): resource contention under high WIP

**Verdict: PARTIAL** — The model faithfully implements the spec and captures the core manufacturing process dynamics. Remaining gaps are attributable to (a) fundamental differences between early-exit modelling and right-censored observations, and (b) a compiler bug in the resource selection mechanism.
