# Execution Results

## Contract Test
**Status: PASSED** (26/26 checks)
- All required module-level symbols present
- Event-log columns correct
- Resources match spec (15 resources, all capacity 1)
- Reproducibility confirmed per seed
- No hard-coded observed case IDs, no file I/O

**Warnings:**
- Activities `/dm/cylindrical_drill` and `/pm/punch_ribbing` never emitted in seed 1 (low-confidence activities with n<5 in spec)

## Metamorphic Tests
**Status: 3/4 passed**

| Relation | Status | Details |
|----------|--------|---------|
| MR1: +1 capacity at hbw_2 | **FAIL** | Flow time increased (353→391s) despite waiting decreasing (27→16s). Adding capacity at hbw_2 shifts congestion downstream, increasing overall flow time. |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | Cases entered increased (38→53), WIP increased (4→8) |
| MR3: FAILURES_ENABLED=False | PASS | Failure rate=0, flow time decreased (353→323s) |
| MR4: SIMULATION_TIME×2 | PASS | Cases entered roughly doubled (38→80) |

## Behavioural Check (30 replications)
**Status: FAIL** — `overlapping_steps_per_case` bias exceeds 50% threshold

### KPI Summary

| KPI | Observed | Simulated (mean) | 95% PI | Bias % | Within Tol? |
|-----|----------|-------------------|--------|--------|-------------|
| completed_cases | 13 | 14.4 | [5.6, 22.0] | +10.5% | ✅ |
| cases_entered | 37 | 42.2 | [23.0, 56.4] | +14.1% | ✅ |
| WIP at T | 24 | 27.8 | [15.5, 40.1] | +16.0% | ✅ |
| flow_time_completed_s | 597.5 | 590.0 | [421.5, 880.0] | -1.3% | ✅ |
| time_in_system_all_s | 430.6 | 384.3 | [245.4, 604.1] | -10.7% | ✅ |
| failure_rate | 0.013 | 0.014 | [0.008, 0.022] | +5.4% | ✅ |
| **overlapping_steps_per_case** | **1.46** | **2.33** | **[1.41, 3.17]** | **+59.7%** | **❌ FAIL** |
| activity_mape | — | 10.9 | [8.3, 17.6] | — | — |
| variant_jsd | — | 0.045 | [0.021, 0.099] | — | — |
| utilization_mae_pp | — | 4.8 | [1.7, 8.6] | — | — |

### Waiting Time by Resource Class

| Class | Observed (s) | Simulated (s) |
|-------|-------------|---------------|
| dm | 3.0 | 0.0 |
| hbw | 177.9 | 96.0 |
| hw | 3.1 | 5.7 |
| mm | 4.8 | 0.2 |
| ov | 5.0 | 2.2 |
| pm | 3.2 | 0.3 |
| sm | 2.5 | 0.2 |
| vgr | 19.4 | 29.1 |
| wt | 6.5 | 0.2 |

### Distribution Distances
- Cycle-time EMD: 82.0s
- Arrival EMD: 299.2s
- Bigram JSD: 0.099

## Key Findings & Root Causes

### 1. Overlapping Steps Per Case (59.7% bias — FAIL)
**Simulated: 2.33 vs Observed: 1.46**

The simulation generates significantly more concurrent steps than observed. The compiler uses `CONCURRENCY_JOIN = "end"` semantics, meaning background (concurrent) processes are only joined at the last step of each case. This causes all concurrent steps to overlap with everything that follows, inflating the overlap count.

**Most likely spec element responsible:** The `control_policies.intra_case_concurrency` definition specifies concurrency patterns, but the compiler's `"end"` join semantics may be too permissive. The spec's `concurrent_with_previous` flags in variant steps are being interpreted with a join-at-end strategy rather than join-at-next-sequential-step.

### 2. MR1 Failure (Adding hbw_2 capacity increases flow time)
Adding capacity to hbw_2 reduces local waiting (27→16s) but increases overall flow time (353→391s). This suggests hbw_2 is not the system bottleneck; adding capacity there accelerates cases into downstream bottlenecks (particularly vgr resources), increasing congestion and flow time.

**Most likely spec element responsible:** Resource capacities in `resources` section — hbw_2 capacity=1 may not be the binding constraint. The actual bottleneck appears to be vgr resources (highest utilization deviation: vgr_1 at 9pp).

### 3. Waiting Time Discrepancies
- **hbw**: Simulated waiting (96s) is much lower than observed (178s) — the priority queue at hbw may be too effective, or the observed data had more contention.
- **vgr**: Simulated waiting (29s) exceeds observed (19s) — downstream congestion from accelerated hbw processing.
- **wt**: Simulated waiting (0.2s) is much lower than observed (6.5s) — possible resource selection or timing issue.

### 4. Low-Confidence Activities
Activities `/dm/cylindrical_drill` (n=2), `/pm/punch_ribbing` (n=2), and `/pm/punch_recesses` (n=2) have very small sample sizes and may not appear in short simulation runs.

## Verdict
The model **FAILS** the behavioural check due to excessive overlapping steps per case (59.7% bias). All other KPIs are within tolerance. The primary issue is the concurrency join semantics in the compiler, which is a spec/compiler design decision rather than a code error.
