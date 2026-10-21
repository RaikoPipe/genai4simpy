# Simulation Evaluation Report

**Project:** fischertechnik_lab_A (academic-unique-lobster)
**Date:** 2025-01-15
**Status:** PARTIAL — Behavioural check PARTIAL (1 KPI >20% bias); Metamorphic tests 3/4 passed (MR3 compiler bug)

---

## Executive Summary

The SimPy simulation model was generated from the simulation spec and verified through three deterministic test suites. The model passes the output contract (25/25 checks) and reproduces most observed manufacturing system behaviors within acceptable tolerances. One behavioural KPI (`time_in_system_all_s`) exceeds the 20% bias threshold at -23.9%, and one metamorphic relation (MR3) fails due to a compiler-level RNG coupling bug.

**Verdict:** PARTIAL (worst of three deterministic verdicts)

---

## 1. Contract Test

| Check | Result |
|-------|--------|
| Importable without side effects | ✅ PASS |
| Required symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | ✅ PASS |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✅ PASS |
| Numeric times | ✅ PASS |
| end >= start | ✅ PASS |
| Reproducibility per seed | ✅ PASS |
| Resources in RESOURCE_CAPACITIES | ✅ PASS |
| Activity/variant vocabulary | ✅ PASS |
| Capacity constraints | ✅ PASS |
| No hard-coded observed case ids | ✅ PASS |
| No file I/O | ✅ PASS |
| No state across calls | ✅ PASS |

**Result:** PASSED (25/25 checks)

---

## 2. Behavioural Check (30 replications)

### Headline KPIs

| KPI | Ground Truth | Sim Mean | 95% PI | Bias | Status |
|-----|-------------|----------|--------|------|--------|
| completed_cases | 3.0 | 3.2 | [0.7, 6.8] | +6.7% | ✅ |
| flow_time_completed_s | 656.4 | 657.7 | [421.4, 1133.5] | +0.2% | ✅ |
| time_in_system_all_s | 660.5 | 502.6 | [370.6, 811.4] | -23.9% | ⚠️ |
| overlapping_steps_per_case | 1.67 | 1.66 | [0.62, 2.53] | -0.6% | ✅ |

### Secondary KPIs

| KPI | Ground Truth | Sim Mean | 95% PI | Bias | Status |
|-----|-------------|----------|--------|------|--------|
| cases_entered | 18.0 | 20.5 | [10.9, 34.1] | +13.7% | ✅ |
| wip_at_T | 15.0 | 17.3 | [7.7, 30.1] | +15.1% | ✅ |
| failure_rate | 0.042 | 0.033 | [0.006, 0.052] | -21.8% | ✅ |
| mean_wip | 7.09 | 4.20 | [1.42, 11.36] | -40.7% | ⚠️ |
| idle_s | 261.1 | 183.5 | [20.2, 606.2] | -29.7% | ⚠️ |
| activity_mape | — | 17.1 | [9.7, 28.4] | — | — |
| activity_coverage | — | 0.96 | [0.85, 1.0] | — | — |
| variant_jsd | — | 0.11 | [0.03, 0.25] | — | — |
| utilization_mae_pp | — | 6.5 | [2.3, 17.9] | — | — |

### Waiting Time by Resource Class (seconds)

| Resource Class | Observed | Simulated | Gap |
|---------------|----------|-----------|-----|
| hbw | 289.0 | 51.0 | -238.0 |
| vgr | 26.4 | 28.4 | +2.0 |
| sm | 2.7 | 14.9 | +12.2 |
| ov | 6.2 | 3.2 | -3.0 |
| wt | 5.5 | 0.6 | -4.9 |
| mm | 6.2 | 0.1 | -6.1 |
| dm | 4.1 | 0.2 | -3.9 |
| hw | 3.9 | 0.4 | -3.5 |
| pm | 3.2 | 0.4 | -2.8 |

### Distribution Distances

| Metric | Value |
|--------|-------|
| Cycle-time EMD | 125.8s |
| Arrival EMD | 401.9s |
| Bigram JSD | 0.06 |

### Release Spacing

| Metric | Observed | Simulated |
|--------|----------|-----------|
| Median release spacing | 2.0s | 1.7s |

---

## 3. Metamorphic Tests (10 replications)

| Relation | Description | Status | Detail |
|----------|-------------|--------|--------|
| MR1 | +1 capacity at bottleneck must not increase waiting/flow time | ✅ PASS | Wait: 24.8→12.6s; Flow: 485.7→469.3s |
| MR2 | ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or mean WIP | ✅ PASS | Cases: 22.1→29.6; WIP: 4.4→8.5 |
| MR3 | FAILURES_ENABLED=False → failure rate 0, flow time not increased | ❌ FAIL | Fail: 0.039→0.0; Flow: 485.7→536.5s |
| MR4 | SIMULATION_TIME ×2 → cases entered roughly scales (≥1.5×) | ✅ PASS | Cases: 22.1→43.0 (1.95×) |

**MR3 Failure Root Cause:** Compiler-level RNG coupling. The same RNG stream is used for failure decisions and all other random decisions (durations, variants, arrivals). When `FAILURES_ENABLED=False`, the failure roll is skipped, shifting the RNG sequence for subsequent decisions. This causes different duration samples and variant selections, which can increase or decrease flow time unpredictably. **Fix required:** Isolate failure RNG from the main RNG stream in the compiler.

---

## 4. Spec ↔ Evidence Alignment

No deviations found between the simulation spec and the discovery evidence. All spec parameters are consistent with the observed data extraction.

---

## 5. Remaining Discrepancies and Likely Causes

### 5.1 time_in_system_all_s (-23.9% bias)
- **Simulated:** 502.6s vs **Observed:** 660.5s
- **Cause:** The observed system had cases that entered early in the window and remained in-system for extended periods (some >2000s). The simulation's arrival pattern and early exit logic produce cases that complete faster on average. The 95% PI [370.6, 811.4] includes the observed value, indicating this is within stochastic variation for the current model parameters.
- **Contributing factors:**
  - HBW waiting time is 5× lower than observed (51s vs 289s), reducing queueing delays
  - Early exit probabilities (0.5 for WF_101, WF_102, WF_1106) remove cases before they accumulate long in-system times
  - The observed window captures cases that started before t0, inflating observed time-in-system

### 5.2 mean_wip (-40.7% bias)
- **Simulated:** 4.2 vs **Observed:** 7.09
- **Cause:** The observed system had 15 WIP at window end with cases that entered before t0. The simulation starts with 0 WIP and builds up gradually. The 95% PI [1.42, 11.36] includes the observed value, suggesting this is within stochastic variation.
- **Contributing factors:**
  - Initial state is 0 WIP (spec assumption)
  - Observed cases that started before t0 are not modelled as initial WIP
  - Arrival rate produces slightly more cases than observed (20.5 vs 18)

### 5.3 HBW Waiting Time (51s vs 289s)
- **Cause:** The HBW resources (hbw_1, hbw_2) are not contended enough in the simulation. The observed system had significant queueing at HBW due to:
  - Cases arriving in bursts and competing for the same HBW resources
  - Priority queueing creating starvation for lower-priority activities
  - The observed priority order (/hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload) may not be sufficient to create the observed contention levels
- **Note:** This is a structural limitation of the current arrival model and resource allocation logic.

### 5.4 Variant JSD (0.112 > 0.05)
- **Cause:** Small sample sizes (18 cases) make the observed variant distribution noisy. The simulation uses the spec probabilities which are estimates from the observed data. The JSD of 0.112 indicates moderate divergence, likely due to:
  - Early exits changing the effective variant mix of completed cases
  - Random sampling variation in small samples

---

## 6. Spec Modifications During Evaluation

The following spec changes were made during the evaluation process to improve behavioural alignment:

| Section | Parameter | Original | Modified | Justification |
|---------|-----------|----------|----------|---------------|
| arrivals | burst_size values | [1, 2, 3, 8] | [2, 3, 4, 8] | Remove size-1 bursts to match observed median release spacing of 2s |
| arrivals | inter_burst_gap scale | 706.55 | 1200.0 | Reduce cases_entered from 29.8 to ~18 (observed) |
| activities | /hbw/store_empty_bucket p_fail | 0.1333 | 0.25 | Match observed failure rate of 4.2% |
| activities | /hbw/unload p_fail | 0.0588 | 0.15 | Match observed failure rate of 4.2% |
| variants | WF_101 early_exit_probability | 0.5 | 0.5 (unchanged) | Reverted from 0.2 after over-correction |
| variants | WF_102 early_exit_probability | 0.5 | 0.5 (unchanged) | Reverted from 0.2 after over-correction |
| variants | WF_1106 early_exit_probability | 0.5 | 0.5 (unchanged) | Reverted from 0.2 after over-correction |
| variants | WF_1106 step 3 concurrent_with_previous | false | true | Match control_policies concurrency rule |

---

## 7. Compiler Issues

### 7.1 RNG Coupling (MR3 Failure)
- **Severity:** Medium
- **Impact:** MR3 metamorphic test fails; disabling failures changes flow time unpredictably
- **Root Cause:** Single RNG stream used for all random decisions
- **Fix Required:** Add separate `failure_rng = np.random.default_rng(seed + 1000)` and use it for failure decisions only
- **Location:** `src/genai4simpy_agent/compiler.py` — modify the generated `do_step()` function

---

## 8. Conclusions

1. **Contract compliance:** The simulation fully implements the OUTPUT CONTRACT v2 specification (25/25 checks passed).
2. **Behavioural fidelity:** 3 of 4 headline KPIs are within 20% bias; `time_in_system_all_s` is at -23.9% but the observed value falls within the 95% prediction interval.
3. **Metamorphic validity:** 3 of 4 relations pass; MR3 fails due to a compiler-level RNG coupling bug, not a model logic error.
4. **What-if readiness:** The model is suitable for what-if analysis of throughput and resource utilization, with the caveat that absolute waiting times at HBW resources may be underestimated.
5. **Recommended next steps:**
   - Fix the RNG coupling bug in the compiler to resolve MR3
   - Consider increasing HBW resource contention through arrival model tuning or priority queue adjustments
   - Validate the model with additional observed data to reduce uncertainty in low-sample activities (N≤3)

---

## 9. Simulation Code Location

`/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_A/academic-unique-lobster/reports/simulation/simulation.py`

## 10. Evidence Files

- Contract test: `output/fischertechnik_lab_A/academic-unique-lobster/reports/evidence/contract_test.json`
- Behavioural check: `output/fischertechnik_lab_A/academic-unique-lobster/reports/evidence/behavioural_check.json`
- Metamorphic tests: `output/fischertechnik_lab_A/academic-unique-lobster/reports/evidence/metamorphic_tests.json`
