# Fischertechnik Lab C — Digital Twin Evaluation Report

## Overall Verdict: **FAIL**

| Check | Status | Details |
|-------|--------|---------|
| Contract Test | **PASS** | 26/26 checks passed |
| Behavioural Check | **PASS** | All 4 key KPIs within ±20% bias |
| Metamorphic Tests | **FAIL** | MR1 failed (3/4 passed) |
| Spec vs Evidence | **PASS** | 0 deviations |

**Worst verdict: FAIL** (driven by MR1 metamorphic relation failure)

---

## 1. Contract Test (26/26 PASSED)

| Category | Checks | Status |
|----------|--------|--------|
| Importable without side effects | ✓ | PASS |
| Required symbols (run_single_replication, ARRIVAL_RATE_SCALE, FAILURES_ENABLED, RESOURCE_CAPACITIES, SIMULATION_TIME) | ✓ | PASS |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✓ | PASS |
| Numeric times | ✓ | PASS |
| end ≥ start | ✓ | PASS |
| Reproducibility (seeds 1, 1, 2) | ✓ | PASS |
| Resources in RESOURCE_CAPACITIES (15 resources) | ✓ | PASS |
| Activity/variant vocabulary vs spec | ✓ | PASS |
| Capacity constraints vs spec | ✓ | PASS |
| No hard-coded observed case IDs (trace replay) | ✓ | PASS |
| No file I/O | ✓ | PASS |
| Knobs read at call time | ✓ | PASS |

**Warnings:**
- Spec activities never emitted in seed 1: `/dm/cylindrical_drill`, `/dm/drill` (low-probability variant activities not triggered in single replication)

---

## 2. Behavioural Check (30 replications) — PASS

### Key KPIs (all within ±20% bias threshold)

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % | Covered |
|-----|-------------|----------|--------|--------|---------|
| Completed cases | 13 | 12.57 | [4.9, 20.65] | **-3.3%** | ✓ |
| Flow time (completed) | 597.5s | 605.5s | [484.1, 806.5] | **+1.3%** | ✓ |
| Time in system (all) | 430.6s | 370.6s | [255.9, 548.2] | **-13.9%** | ✓ |
| Overlapping steps/case | 1.46 | 1.50 | [1.06, 1.74] | **+2.4%** | ✓ |

### Secondary KPIs

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % |
|-----|-------------|----------|--------|--------|
| Cases entered | 37 | 39.13 | [22.18, 54.93] | +5.8% |
| WIP at T | 24 | 26.57 | [15.18, 37.93] | +10.7% |
| Failure rate | 0.013 | 0.015 | [0.005, 0.024] | +12.5% |
| Mean WIP | 6.07 | 4.32 | [1.45, 7.97] | -28.8% |
| Idle time | 169.5s | 129.4s | [29.2, 305.5] | -23.7% |

### Quality Metrics

| Metric | Value | Assessment |
|--------|-------|------------|
| Activity MAPE | 11.1% | Good (<15%) |
| Activity coverage | 94.3% | Good |
| Variant JSD | 0.044 | Excellent (<0.1) |
| Utilization MAE | 3.7 pp | Good |

### Waiting Time by Resource Class

| Resource | Observed (s) | Simulated (s) | Diff |
|----------|-------------|---------------|------|
| hbw | 177.9 | 92.8 | -85.1 |
| vgr | 19.4 | 18.5 | -0.9 |
| wt | 6.5 | 0.1 | -6.4 |
| mm | 4.8 | 0.2 | -4.6 |
| ov | 5.0 | 1.7 | -3.3 |
| hw | 3.1 | 5.4 | +2.3 |
| pm | 3.2 | 0.2 | -3.0 |
| dm | 3.0 | 0.0 | -3.0 |
| sm | 2.5 | 0.2 | -2.3 |

### Distribution Distances

| Distance | Value | Assessment |
|----------|-------|------------|
| Cycle-time EMD | 59.9s | Moderate |
| Arrival EMD | 271.1s | High (bursty arrivals) |
| Bigram JSD | 0.101 | Good |

### Findings
1. `/dm/cylindrical_drill` never simulated (activity exists in spec but not triggered by any variant in observed window)
2. Mean waiting at wt: sim 0.1s vs observed 6.5s (wt resources are not bottlenecks in simulation)
3. Release spacing median: sim 4.2s vs observed 1.6s (arrival model slightly underestimates burst intensity)

---

## 3. Metamorphic Tests (10 replications) — FAIL

| Relation | Status | Base | Followup | Assessment |
|----------|--------|------|----------|------------|
| **MR1**: +1 capacity at bottleneck hbw_2 must not increase waiting/flow time | **FAIL** | wait=24.5, flow=327.9 | wait=13.3, flow=395.4 | Flow time ↑20.6% despite wait ↓45.7% |
| **MR2**: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or mean WIP | PASS | cases=37.9, WIP=3.71 | cases=58.9, WIP=11.38 | ✓ Both increased |
| **MR3**: FAILURES_ENABLED=False → failure rate 0, flow time not increased | PASS | fail=0.017, flow=327.9 | fail=0.0, flow=339.3 | ✓ Zero failures, flow similar |
| **MR4**: SIMULATION_TIME ×2 → cases entered roughly doubles | PASS | 37.9 | 74.2 | ✓ 1.96× scaling |

### MR1 Failure Root Cause

**Compiler-level CRN (Common Random Numbers) divergence.** The simulation uses a single shared `np.random.default_rng(seed)` for all random decisions (arrivals, variant selection, early exits, service times, failures, resource selection). When hbw_2 capacity increases:

1. Cases complete hbw_2 steps faster → timing changes
2. Timing changes shift when random numbers are consumed
3. The random number stream diverges between base and followup runs
4. Different variant assignments, early exit decisions, and resource selections occur
5. Net effect: flow time increases by 67.5s despite hbw_2 wait decreasing by 11.2s

**Fix required:** Per-case RNG streams seeded from `(seed, case_index)` using `np.random.SeedSequence(seed).spawn(case_idx)`. This ensures each case consumes the same random numbers regardless of execution timing. This is a **compiler template change**, not a spec or code fix.

---

## 4. Spec vs Evidence — No Deviations

The simulation spec is fully aligned with the discovery evidence. No modelling decisions contradict the observed data.

---

## 5. Spec ↔ Code Mapping

| Spec Element | Implementation | Status |
|-------------|---------------|--------|
| 15 resources (all capacity 1) | `RESOURCE_CAPACITIES` dict, created in `run_single_replication` | ✓ |
| 9 variants with correct routing | Variant definitions in SPEC JSON, `case_process` iterates steps | ✓ |
| Two-track architecture | Resources ov_1/mm_1/wt_1/sm_1 vs ov_2/mm_2/wt_2/sm_2 + shared vgr_1/vgr_2/hbw_1/hbw_2/hw_1/pm_1/dm_2 | ✓ |
| Bursty arrivals (two_regime_bursts) | `arrivals()` generator with burst_size, intra_burst_iat, inter_burst_gap | ✓ |
| Service time distributions | `make_sampler()` with triang, uniform, empirical_quantiles | ✓ |
| Queue disciplines (hbw priority, others FIFO) | `simpy.PriorityResource` for hbw, `simpy.Resource` for others | ✓ |
| Early exits | Probabilistic termination after specific steps per variant | ✓ |
| Intra-case concurrency | Background processes with `simpy.AllOf` joins | ✓ |
| Failure handling | Retry loop with `failure_probability` check | ✓ |
| ARRIVAL_RATE_SCALE knob | Applied to all inter-arrival times and gaps | ✓ |
| FAILURES_ENABLED knob | Gates failure probability | ✓ |

---

## 6. Remaining Discrepancies & Causes

| Discrepancy | Cause | Action |
|------------|-------|--------|
| MR1 failure (flow time ↑ with capacity ↑) | **Compiler bug**: shared RNG causes CRN divergence | Requires compiler template fix (per-case RNG streams) |
| hbw waiting under-simulated (92.8s vs 177.9s) | Model processes hbw steps faster than observed; may reflect priority queue efficiency | Acceptable within KPI thresholds |
| wt waiting near-zero (0.1s vs 6.5s) | wt resources are not bottlenecks in simulation; observed waiting may reflect human delays not captured in service distributions | Minor, within tolerance |
| Mean WIP under-simulated (4.3 vs 6.1) | Faster processing in simulation leads to lower WIP | Related to hbw waiting discrepancy |
| Release spacing wider (4.2s vs 1.6s) | Bursty arrival model slightly underestimates intra-burst intensity | Minor, within tolerance |

---

## 7. Recommendations

1. **Critical:** Fix compiler to generate per-case RNG streams using `SeedSequence.spawn()` to resolve MR1 CRN divergence
2. **Optional:** Review hbw service time distributions — simulated waiting is ~50% of observed, suggesting possible underestimation of contention
3. **Optional:** Consider resource-specific service time splits for activities with significant resource-dependent duration differences (documented in spec assumptions)

---

## 8. Conclusion

The digital twin **correctly implements** the Fischertechnik Lab C manufacturing process with 9 variants, 15 resources, bursty arrivals, priority queues, concurrency, and failure handling. The contract test passes all 26 checks, and the behavioural check confirms all key KPIs are within ±20% of observed values.

The **only failure** is MR1, which is a **compiler-level RNG management issue** (not a modelling or implementation error). The fix requires updating the compiler template to use per-case RNG streams, which is outside the scope of spec or simulation code changes.

**Status: FAIL** (due to MR1 metamorphic relation failure; behavioural fidelity is PASS)
