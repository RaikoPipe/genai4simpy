# Execution Results — Arrivals v6 Recalibration

## Spec Version
Arrivals recalibrated (v6): burst_size mean 3.2 (values 2 and 5), tight intra-burst spacing (0.53s), gap mean 650s.

## Contract Test
**PASSED** — 26/26 checks passed.
- Warning: `/pm/punch_recesses` not emitted in seed 1 (rare branch, WF_103 variant).

## Metamorphic Tests
**ALL PASSED** (10 replications):
- MR1 (+1 capacity at bottleneck): waiting/flow time decreased ✓
- MR2 (ARRIVAL_RATE_SCALE=1.5): cases entered and WIP increased ✓
- MR3 (FAILURES_ENABLED=False): failure rate 0, flow time decreased ✓
- MR4 (SIMULATION_TIME ×2): cases entered roughly doubled ✓

## Behavioural Check (30 replications)
**Verdict: PARTIAL**

| KPI | Observed | Sim Mean | 95% PI | Bias % | Status |
|---|---|---|---|---|---|
| completed_cases | 3 | 3.03 | [0.0, 6.28] | +1.1% | ✓ PASS |
| cases_entered | 18 | 17.93 | [10.73, 23.0] | -0.4% | ✓ PASS |
| WIP at T | 15 | 14.9 | [8.0, 20.0] | -0.7% | ✓ PASS |
| flow_time_completed_s | 657.1 | 577.3 | [414.8, 796.5] | -12.2% | ✓ PASS |
| time_in_system_all_s | 662.0 | 455.8 | [344.5, 614.9] | **-31.1%** | ✗ FAIL |
| failure_rate | 0.042 | 0.041 | [0.018, 0.063] | -2.4% | ✓ PASS |
| overlapping_steps/case | 1.67 | 1.49 | [0.23, 3.11] | -10.5% | ✓ PASS |
| mean_wip | 7.10 | 3.07 | [1.22, 4.63] | **-56.8%** | ✗ FAIL |
| idle_s | 242.6 | 87.3 | [8.1, 211.1] | **-64.0%** | ✗ FAIL |
| activity_mape | — | 12.4 | [3.8, 24.4] | — | — |
| variant_jsd | — | 0.136 | [0.07, 0.26] | — | — |
| utilization_mae_pp | — | 4.49 | [2.4, 7.4] | — | — |

### Waiting Time by Resource Class (observed vs sim)
| Resource | Observed (s) | Sim (s) |
|---|---|---|
| dm | 4.1 | 0.1 |
| hbw | 289.0 | 35.4 |
| hw | 3.9 | 0.2 |
| mm | 6.2 | 0.1 |
| ov | 6.2 | 2.9 |
| pm | 3.2 | 0.5 |
| sm | 2.7 | 5.0 |
| vgr | 26.4 | 25.2 |
| wt | 5.5 | 0.7 |

### Distribution Distances
- Cycle-time EMD: 93.2s
- Arrival EMD: 413.1s
- Bigram JSD: 0.056

## Key Findings & Spec-Level Root Causes

### What Improved (v6)
- **cases_entered**: bias improved from previous versions to -0.4% (17.9 vs 18 observed) — arrival count is now accurate.
- **WIP at T**: -0.7% bias — terminal WIP matches observed.
- **completed_cases**: +1.1% — excellent match.

### Remaining Discrepancies (>20% bias)

1. **mean_wip: -56.8% (sim 3.07 vs observed 7.1)**
   - **Root cause**: `arrivals.inter_burst_gap` mean 650s is still too long relative to case processing time (~400-600s). Bursts complete before the next burst arrives, preventing sustained overlap.
   - **Spec element**: `arrivals.inter_burst_gap` — reduce mean from 650s toward ~300-400s to increase concurrent cases.

2. **time_in_system_all_s: -31.1% (sim 456s vs observed 662s)**
   - **Root cause**: Low WIP means less queueing, so cases flow through faster than observed. The observed 662s includes significant waiting time that the simulation doesn't reproduce.
   - **Spec element**: `arrivals.inter_burst_gap` (same as above) — more overlap → more queueing → longer time in system.

3. **idle_s: -64.0% (sim 87s vs observed 243s)**
   - **Root cause**: Resources are busier in simulation than observed because cases don't queue enough. The observed system has long idle periods between bursts.
   - **Spec element**: `arrivals.inter_burst_gap` — the gap distribution shape may need adjustment (e.g., heavier tail) to create longer idle periods.

4. **hbw waiting time: sim 35s vs observed 289s**
   - **Root cause**: HBW resources are bottlenecks in the observed data but under-utilized in simulation due to low WIP.
   - **Spec element**: `arrivals.inter_burst_gap` — more concurrent cases would create HBW queueing.

### Summary
The v6 arrivals calibration successfully fixed the **case count** (cases_entered bias -0.4%). However, the **inter-burst gap of 650s mean** is still too long to create the sustained case overlap needed to match observed WIP (7.1), time-in-system (662s), and resource waiting times. A further reduction in gap mean (e.g., 300-400s) or a heavier-tailed gap distribution would increase overlap and queueing.
