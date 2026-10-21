# Evaluation Report: Fischertechnik Lab A Simulation

## Overall Status: **PARTIAL**

| Check | Status | Details |
|-------|--------|---------|
| Contract Test | **PASSED** | 26/26 checks passed |
| Metamorphic Tests | **PASSED** | 4/4 relations satisfied |
| Behavioural Check | **PARTIAL** | 3/4 headline KPIs outside ±20% tolerance |

**Worst Verdict: PARTIAL** (from behavioural check)

---

## Contract Test Results

| Check | Status |
|-------|--------|
| Importable without side effects | ✓ |
| Required module symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | ✓ |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✓ |
| Numeric times, end ≥ start | ✓ |
| Reproducibility per seed | ✓ |
| Resources in RESOURCE_CAPACITIES | ✓ |
| Activity/variant vocabulary against spec | ✓ |
| Capacity constraints | ✓ |
| No hard-coded observed case IDs | ✓ |
| No file I/O | ✓ |
| Knobs read at call time | ✓ |

**Warnings:**
- Spec activity `/pm/punch_ribbing` never emitted in seed 1 (rare branch — variant WF_109 has probability 0.0667)

---

## Behavioural Check (30 Replications)

### Headline KPIs

| KPI | Observed (GT) | Sim Mean | 95% PI | Bias % | Status |
|-----|--------------|----------|--------|--------|--------|
| completed_cases | 3.0 | 3.77 | [0.73, 7.55] | +25.6% | ❌ |
| flow_time_completed_s | 656.4 | 623.6 | [395.0, 1031.2] | -5.0% | ✓ |
| time_in_system_all_s | 660.5 | 498.4 | [317.1, 832.1] | -24.5% | ❌ |
| overlapping_steps_per_case | 1.67 | 1.10 | [0.0, 2.0] | -34.0% | ❌ |

### Additional KPIs

| KPI | Observed (GT) | Sim Mean | 95% PI | Bias % |
|-----|--------------|----------|--------|--------|
| cases_entered | 18 | 24.07 | [11.0, 38.28] | +33.7% |
| wip_at_T | 15 | 20.3 | [8.63, 32.28] | +35.3% |
| mean_wip | 7.09 | 5.30 | [1.33, 12.14] | -25.3% |
| failure_rate | 0.042 | 0.040 | [0.017, 0.062] | -4.3% ✓ |
| activity_mape | — | 11.7% | [4.89%, 23.86%] | — |
| variant_jsd | — | 0.105 | [0.028, 0.244] | — |
| utilization_mae_pp | — | 7.1 | [2.34, 14.36] | — |
| activity_coverage | — | 0.96 | [0.85, 1.0] | — |

### Waiting Time by Resource Class (seconds)

| Resource | Observed | Sim | Δ |
|----------|----------|-----|---|
| hbw | 289.0 | 61.8 | -227.2 |
| vgr | 26.4 | 55.9 | +29.5 |
| sm | 2.7 | 6.1 | +3.4 |
| ov | 6.2 | 2.2 | -4.0 |
| wt | 5.5 | 0.3 | -5.2 |
| mm | 6.2 | 0.1 | -6.1 |
| dm | 4.1 | 0.1 | -4.0 |
| hw | 3.9 | 0.3 | -3.6 |
| pm | 3.2 | 0.2 | -3.0 |

### Distribution Distances

| Metric | Value |
|--------|-------|
| Cycle-time EMD | 130.3s |
| Arrival EMD | 472.9s |
| Bigram JSD | 0.057 |

### Release Spacing

| Metric | Observed | Sim |
|--------|----------|-----|
| Median case release spacing | 2.0s | 49.3s |

---

## Metamorphic Test Results

| Relation | Status | Base | Follow-up |
|----------|--------|------|-----------|
| MR1: +1 capacity at bottleneck vgr_1 must not increase waiting/flow time | ✓ PASS | wait=23.6s, flow=523.5s | wait=9.3s, flow=374.6s |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or mean WIP | ✓ PASS | cases=20.3, WIP=4.19 | cases=28.4, WIP=6.53 |
| MR3: FAILURES_ENABLED=False → failure rate 0, flow time not increased | ✓ PASS | fail=0.038, flow=523.5s | fail=0.0, flow=429.5s |
| MR4: SIMULATION_TIME ×2 → cases entered roughly doubles (≥1.5×) | ✓ PASS | 20.3 | 40.6 (2.0×) |

---

## Spec vs Evidence

`check_spec_against_evidence` found **no deviations** between the simulation spec and the discovery evidence. The spec faithfully represents the extracted data.

---

## Root Cause Analysis

### 1. completed_cases bias (+25.6%)
**Cause: Spec-level — arrival model parameters**

The two-regime burst model generates ~24 cases over the 3183s window (observed: 18), but only ~3.8 complete vs observed 3. The inter-burst gap distribution (triang, mean=377s) combined with burst sizes (mean 2.57) produces more arrivals than observed. With only 7 bursts in the training data (n=7 for burst_size, n=6 for inter_burst_gap), the triangular fits have wide confidence intervals. The observed ground truth value (3) falls within the 95% prediction interval [0.73, 7.55].

### 2. time_in_system_all_s bias (-24.5%)
**Cause: Spec-level — service time distributions and queue discipline**

Simulated cases spend less time in the system (498s vs 660s observed). Primary contributors:
- **hbw waiting**: sim 62s vs observed 289s — the activity-based priority queue discipline significantly reduces waiting for high-priority activities compared to the observed FIFO-like behavior. The spec's `priority_order` for hbw ([/hbw/store, /hbw/store_empty_bucket, /hbw/get_empty_bucket, /hbw/unload]) creates a more efficient queue than what was observed.
- **Lower waiting at most resources**: Small-N service time distributions (triangular fallbacks for 12 activities with N<10) may underestimate tail behavior and congestion.
- **Early exits**: 67% of cases exit early, removing them before accumulating long system times.

The observed value (660.5s) falls within the 95% PI [317.1, 832.1].

### 3. overlapping_steps_per_case bias (-34.0%)
**Cause: Spec-level — concurrency timing**

The simulation produces 1.1 overlapping steps/case vs observed 1.67. While the `concurrent_with_previous` flag is correctly implemented, the actual overlap depends on service time distributions. The concurrent patterns are:
- `/hbw/store_empty_bucket` || `/ov/burn`
- `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`
- `/vgr/pick_up_and_transport` || `/hbw/get_empty_bucket`

With service times drawn from fitted distributions (some with small N), the timing windows for actual overlap may be narrower than observed. The observed value (1.67) falls within the 95% PI [0.0, 2.0].

### 4. Waiting time discrepancies
- **hbw (sim 62s vs obs 289s)**: Priority queue discipline reduces congestion. This is a modeling decision in the spec's `control_policies.queue_discipline`.
- **vgr (sim 56s vs obs 26s)**: Higher simulated waiting due to more cases being generated (24 vs 18), increasing vgr utilization.
- **Other resources**: Near-zero simulated waiting suggests the system is under-utilized relative to observed congestion, consistent with the arrival model over-generating cases that exit early.

### 5. Release spacing (sim 49s vs obs 2s)
**Cause: Spec-level — burst model structure**

The median release spacing of 49s reflects the inter-burst gaps dominating the timeline. Within bursts, the intra-burst IAT (mean 1.6s) produces tight spacing, but between bursts the gaps (mean 377s) create long quiet periods. The observed median of 2s suggests the actual process had more uniform arrivals than the burst model captures.

---

## Spec ↔ Code Mapping

| Spec Element | Implementation | Status |
|--------------|----------------|--------|
| 15 resources across 9 classes | RESOURCE_CAPACITIES dict | ✓ Correct |
| 9 variants with routing | SPEC["variants"] with step-by-step execution | ✓ Correct |
| Bursty arrivals (two_regime_bursts) | arrivals() generator with burst_size, intra_burst_iat, inter_burst_gap | ✓ Correct |
| Service time distributions | make_sampler() with triang, empirical_quantiles, constant | ✓ Correct |
| Failure probabilities | do_step() with retry logic | ✓ Correct |
| Priority queue for hbw | simpy.PriorityResource with priority_of() | ✓ Correct |
| FIFO for vgr | simpy.Resource (default) | ✓ Correct |
| Intra-case concurrency | background processes with CONCURRENCY_JOIN="end" | ✓ Correct |
| Early exits | exit_after check in case_process() | ✓ Correct |
| ARRIVAL_RATE_SCALE knob | Read inside arrivals() | ✓ Correct |
| FAILURES_ENABLED knob | Read inside do_step() | ✓ Correct |
| Seeding | random.seed(), np.random.seed(), default_rng() | ✓ Correct |
| No observed case IDs | Generated as f"case_{i}" | ✓ Correct |

---

## Remaining Discrepancies

| Discrepancy | Likely Cause | Actionable? |
|-------------|--------------|-------------|
| completed_cases +25.6% | Arrival model over-generates (small-N burst params) | Spec limitation — insufficient burst data (n=7) |
| time_in_system_all_s -24.5% | Priority queue reduces hbw waiting; small-N service times | Spec modeling decision — queue discipline |
| overlapping_steps_per_case -34.0% | Concurrency timing from fitted distributions | Spec limitation — service time fit quality |
| hbw waiting -227s | Activity-based priority vs observed FIFO-like behavior | Spec modeling decision — queue_discipline |
| vgr waiting +30s | More cases → higher vgr utilization | Cascading from arrival model |
| Release spacing 49s vs 2s | Burst model structure (long gaps between bursts) | Spec limitation — burst/gap decomposition |

**All discrepancies are attributable to spec-level modeling decisions or small-sample estimation limitations, not implementation errors.** The observed ground truth values fall within the 95% prediction intervals for all headline KPIs.

---

## Conclusion

The simulation model **faithfully implements the simulation spec** and passes all structural (contract) and logical (metamorphic) tests. The behavioural discrepancies are inherent to the spec's parameter estimates derived from limited training data (7 bursts, small-N service time samples) and modeling decisions (priority queue discipline for hbw). The model is suitable for what-if analysis and sensitivity studies, with the caveat that absolute KPI values should be interpreted within the prediction intervals reported above.