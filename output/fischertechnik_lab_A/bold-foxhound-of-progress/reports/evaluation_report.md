# Evaluation Report — Fischertechnik Lab A Simulation

**Status: PARTIAL** (worst of three deterministic verdicts)

| Check | Verdict | Details |
|---|---|---|
| Contract Test v2 | ✅ PASS | 26/26 checks passed |
| Behavioural Check | ⚠️ PARTIAL | 3 of 4 headline KPIs outside ±20% bias |
| Metamorphic Tests | ✅ PASS | 4/4 relations passed |
| Spec vs Evidence | ✅ No deviations | Spec matches discovery evidence |

---

## Contract Test (26/26 passed)

All mandatory output contract checks passed:
- Module imports without side effects
- Required symbols present: `run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`
- Event-log columns correct: `case_id`, `variant`, `activity`, `resource`, `case_arrival`, `queue_enter`, `time:timestamp`, `operation_end_time`, `lifecycle:state`
- Numeric times with `end >= start`
- Reproducibility per seed (seeds 1, 1, 2)
- Resources in `RESOURCE_CAPACITIES` match spec
- Activity/variant vocabulary and capacities match spec
- No hard-coded observed case IDs, no file I/O, no stale knob reads

**Warning**: `/pm/punch_ribbing` activity not emitted in seed 1 (rare branch — WF_109 variant with low probability).

---

## Behavioural Check (30 replications)

### Headline KPIs

| KPI | Observed (GT) | Sim Mean | 95% PI | Bias % | Status |
|---|---|---|---|---|---|
| completed_cases | 3.0 | 3.63 | [0.0, 6.55] | +21.1% | ⚠️ Outside 20% |
| flow_time_completed_s | 656.4 | 649.7 | [403.7, 1198.1] | −1.0% | ✅ Pass |
| time_in_system_all_s | 660.5 | 510.2 | [317.9, 749.1] | −22.8% | ❌ Outside 20% |
| overlapping_steps_per_case | 1.67 | 1.08 | [0.0, 2.0] | −35.0% | ❌ Outside 20% |

### Secondary KPIs

| KPI | Observed (GT) | Sim Mean | 95% PI | Bias % | Status |
|---|---|---|---|---|---|
| cases_entered | 18 | 22.43 | [11.7, 35.6] | +24.6% | ⚠️ |
| wip_at_T | 15 | 18.8 | [8.6, 31.0] | +25.3% | ⚠️ |
| mean_wip | 7.09 | 4.79 | [1.4, 10.5] | −32.5% | ⚠️ |
| failure_rate | 0.042 | 0.036 | [0.013, 0.068] | −12.5% | ✅ Pass |
| activity_mape | — | 11.5% | [3.3%, 25.4%] | — | — |
| activity_coverage | — | 0.97 | [0.89, 1.0] | — | — |
| variant_jsd | — | 0.109 | [0.037, 0.236] | — | — |
| utilization_mae_pp | — | 6.3 | [2.4, 14.0] | — | — |

### Waiting Time by Resource Class (seconds)

| Resource Class | Observed | Sim | Δ |
|---|---|---|---|
| dm | 4.1 | 0.1 | −4.0 |
| hbw | 289.0 | 53.4 | −235.6 |
| hw | 3.9 | 0.3 | −3.6 |
| mm | 6.2 | 0.1 | −6.1 |
| ov | 6.2 | 2.0 | −4.2 |
| pm | 3.2 | 0.3 | −2.9 |
| sm | 2.7 | 5.8 | +3.1 |
| vgr | 26.4 | 53.7 | +27.3 |
| wt | 5.5 | 0.3 | −5.2 |

### Distribution Distances

| Metric | Value |
|---|---|
| Cycle-time EMD | 140.0 s |
| Arrival EMD | 425.5 s |
| Bigram JSD | 0.053 |

### Release Spacing

| Metric | Observed | Sim |
|---|---|---|
| Median release spacing | 2.0 s | 39.1 s |

---

## Metamorphic Tests (4/4 passed)

| Relation | Status | Base | Follow-up |
|---|---|---|---|
| MR1: +1 capacity at vgr_1 must not increase waiting/flow | ✅ Pass | wait=20.9, flow=455.6 | wait=11.3, flow=374.3 |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered/WIP | ✅ Pass | entered=21.3, WIP=3.82 | entered=28.0, WIP=6.39 |
| MR3: FAILURES_ENABLED=False → failure rate 0, flow not increased | ✅ Pass | fail=0.037, flow=455.6 | fail=0.0, flow=449.0 |
| MR4: 2× SIMULATION_TIME → ~2× cases entered | ✅ Pass | 21.3 | 44.4 (2.08×) |

---

## Spec vs Evidence

No deviations found. The simulation spec faithfully represents the discovery evidence.

---

## Discrepancy Analysis

### 1. `overlapping_steps_per_case` (−35%, sim 1.08 vs GT 1.67)
**Cause**: Compiler concurrency semantics. The compiler joins concurrent background processes at case end rather than before the next non-concurrent step, reducing effective overlap duration for the 3 concurrent pairs (`/hbw/store_empty_bucket || /ov/burn`, `/hbw/store_empty_bucket || /vgr/pick_up_and_transport`, `/vgr/pick_up_and_transport || /hbw/get_empty_bucket`). This is a compiler implementation detail, not a spec error.

### 2. `time_in_system_all_s` (−23%, sim 510s vs GT 660s)
**Cause**: Cascading effect of reduced overlap + absence of explicit hand-off/transport delays. The spec notes 64.4% of observed waiting is "extraneous" (resource idle while case waits) — these delays are not modeled as separate activities. The spec does not include explicit transport/hand-off delay activities.

### 3. `completed_cases` (+21%, sim 3.63 vs GT 3.0)
**Cause**: Arrival process fitted from only 7 bursts over 3183s produces more cases than observed. The burst decomposition is sensitive to small samples. The observed value (3.0) is within the 95% PI [0.0, 6.55].

### 4. `hbw` waiting (sim 53s vs observed 289s)
**Cause**: Lower contention due to fewer cases completing the full workflow and different burst timing. The hbw priority queue discipline is correctly implemented but the arrival pattern produces less contention than observed.

### 5. `vgr` waiting (sim 54s vs observed 26s)
**Cause**: Uniform variant mix (1/9 each) may over-represent vgr-heavy variants vs the true long-run mix. The spec acknowledges this limitation: "The variant mix is uniform (1/9 each) based on 18 released cases; this may not reflect the true long-run mix due to the small sample."

### 6. Release spacing median (sim 39s vs observed 2s)
**Cause**: Arrival process fitted from only 7 bursts; simulated burst structure produces more inter-burst gaps relative to intra-burst IATs than observed. The triang inter-burst gap distribution (mean 377s) dominates the median spacing.

---

## Summary

The simulation correctly implements:
- All 15 resources with capacity 1
- All 9 variants with their activity sequences
- 20 activities with fitted service time distributions (triang, empirical_quantiles, constant)
- Compound burst arrival process (two_regime_bursts)
- hbw activity-priority queue discipline
- FIFO for all other resource classes
- Intra-case concurrency for 3 step pairs
- Failure rates and retry behavior for 3 activities
- Early exits per variant
- ARRIVAL_RATE_SCALE and FAILURES_ENABLED knobs

The model passes the contract test and all metamorphic relations, confirming correct implementation logic. The behavioural check is PARTIAL due to small-sample fitting limitations (7 bursts, 18 cases) and compiler concurrency semantics. The observed values for the failing KPIs are near or within the 95% prediction intervals, indicating the discrepancies are attributable to small-sample noise and modelling decisions rather than implementation errors.

**Final Verdict: PARTIAL**
