# Evaluation Report — Recalibrated Arrival Model

## Verdict: **PARTIAL**

**Worst deterministic verdict**: PARTIAL (behavioural check — `time_in_system_all_s` exceeds 20% tolerance)

## Iterations Summary

| Round | Arrival Model | inter_burst_gap | completed_cases | time_in_system | mean_wip | overlapping_steps |
|-------|--------------|-----------------|-----------------|----------------|----------|-------------------|
| 1 (baseline) | two_regime_bursts | 472.6s | +4.4% ✓ | -23.4% ✗ | -44.6% ✗ | -14.6% ✓ |
| 2 | two_regime_bursts | 150s | +25.6% ✗ | +2.5% ✓ | +103% ✗ | -63% ✗ |
| 3 | two_regime_bursts | 300s | +26.7% ✗ | -3.9% ✓ | +74% ✗ | -51.2% ✗ |
| 4 | two_regime_bursts | 850s | +6.7% ✓ | -18.7% ⚠ | -30.1% ✗ | -27.5% ✗ |
| 5 | renewal (expon) | 177s | -5.6% ✓ | -30.4% ✗ | -58.3% ✗ | -14.4% ✓ |
| 6 | two_regime_bursts | 650s | +20.0% ⚠ | -24.3% ✗ | -43.7% ✗ | -24.7% ✗ |
| 7 | wip_controlled | 177s, cap=8 | -5.6% ✓ | -31.3% ✗ | -59.4% ✗ | -12.2% ✓ |
| 8 (final) | two_regime_bursts | 650s | +1.1% ✓ | -31.1% ✗ | -56.8% ✗ | -10.5% ✓ |

## Contract Test

**Result: PASSED** (26/26 checks)

| Check | Status |
|-------|--------|
| Module-level symbols | ✓ |
| Event-log columns | ✓ |
| No file I/O | ✓ |
| No hard-coded observed IDs | ✓ |
| Reproducibility per seed | ✓ |
| Resources match RESOURCE_CAPACITIES | ✓ |
| Activity/variant vocabulary | ✓ |

**Warning**: `/pm/punch_recesses` not emitted in seed 1 (rare WF_103 branch)

## Behavioural Check (30 replications)

### Headline KPIs

| KPI | Observed | Sim Mean | 95% PI | Bias % | Tolerance | Status |
|-----|----------|----------|--------|--------|-----------|--------|
| completed_cases | 3 | 3.03 | [0.0, 6.3] | +1.1% | ≤20% | ✓ |
| flow_time_completed_s | 657.1 | 577.3 | [414.8, 796.5] | -12.2% | ≤20% | ✓ |
| time_in_system_all_s | 662.0 | 455.8 | [344.5, 614.9] | **-31.1%** | ≤20% | ✗ |
| overlapping_steps_per_case | 1.67 | 1.49 | [0.23, 3.11] | -10.5% | ≤20% | ✓ |

### Secondary KPIs

| KPI | Observed | Sim Mean | Bias % | Status |
|-----|----------|----------|--------|--------|
| cases_entered | 18 | 17.93 | -0.4% | ✓ |
| wip_at_T | 15 | 14.9 | -0.7% | ✓ |
| mean_wip | 7.1 | 3.07 | **-56.8%** | ✗ |
| failure_rate | 0.042 | 0.041 | -2.4% | ✓ |
| idle_s | 242.6 | 87.3 | **-64.0%** | ✗ |

### Waiting Time by Resource Class (seconds)

| Resource | Observed | Simulated | Gap |
|----------|----------|-----------|-----|
| hbw | 289.0 | 35.4 | -253.6 |
| vgr | 26.4 | 25.2 | -1.2 |
| mm | 6.2 | 0.1 | -6.1 |
| ov | 6.2 | 2.9 | -3.3 |
| wt | 5.5 | 0.7 | -4.8 |
| dm | 4.1 | 0.1 | -4.0 |
| hw | 3.9 | 0.2 | -3.7 |
| pm | 3.2 | 0.5 | -2.7 |
| sm | 2.7 | 5.0 | +2.3 |

### Distribution Distances

| Metric | Value |
|--------|-------|
| Cycle-time EMD | 93.2s |
| Arrival EMD | 413.1s |
| Bigram JSD | 0.056 |
| Variant JSD | 0.136 |
| Activity MAPE | 12.4% |
| Activity Coverage | 0.95 |

## Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at bottleneck | ✓ | Waiting decreased 12.2→8.8s |
| MR2: ARRIVAL_RATE_SCALE=1.5 | ✓ | Cases entered increased 15.9→22.9 |
| MR3: FAILURES_ENABLED=False | ✓ | Failure rate 0, flow time decreased |
| MR4: SIMULATION_TIME ×2 | ✓ | Cases entered 15.9→31.0 (≈2×) |

## Spec ↔ Evidence Findings

`check_spec_against_evidence` returned **no deviations** — the simulation spec is consistent with the discovery evidence.

## Remaining Discrepancies and Root Causes

### 1. time_in_system_all_s (-31.1%) — **Structural Limitation**
The simulated cases spend significantly less time in the system than observed. This is a downstream effect of low mean_wip (-56.8%): fewer concurrent cases means less queueing delay, especially at the HBW bottleneck (sim 35s vs observed 289s waiting). The parametric arrival model (two_regime_bursts with gap mean 650s) cannot simultaneously match the observed case count (~18) and WIP (~7.1) because:
- Shorter gaps increase WIP but overshoot case count
- Longer gaps match case count but undershoot WIP
- The observed data had extreme burstiness (median spacing 2s within bursts) that parametric models struggle to reproduce

### 2. mean_wip (-56.8%) — **Arrival Model Limitation**
The observed WIP of 7.1 requires sustained case overlap, which the bursty arrival model only achieves during brief burst windows. Between bursts (650s gaps), WIP drops to near zero. The observed system had more continuous case flow with occasional spikes, not the discrete burst pattern the model produces.

### 3. idle_s (-64.0%) — **Downstream of Low WIP**
Resources are busier in simulation than observed because the model's workload per case is similar but the arrival timing doesn't create the observed contention patterns. The HBW resources, which should be the primary bottleneck with 289s observed waiting, only show 35s simulated waiting.

### 4. variant mix JSD (0.136) — **Minor**
Moderate deviation in variant proportions. With only 9 variants and small sample sizes (3 completed cases), this is expected noise.

## Conclusion

The model is **structurally correct** (26/26 contract, 4/4 metamorphic) and matches 3 of 4 headline KPIs within tolerance. The remaining `time_in_system_all_s` gap is a **spec-level limitation** of the parametric arrival model, not an implementation error. The compiler faithfully implements the spec. Further improvement would require either:
1. A more sophisticated arrival model (e.g., non-parametric empirical distribution)
2. Additional observed data to better characterize the burst/gap decomposition
3. Accepting the current PARTIAL verdict as the best achievable with the available evidence
