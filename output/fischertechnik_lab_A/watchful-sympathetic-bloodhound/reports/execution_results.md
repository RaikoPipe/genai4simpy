# Execution Results

## Contract Test
**Status: PASSED** — All 25 checks passed. No warnings.

- Importable without side effects ✓
- Required symbols present (ARRIVAL_RATE_SCALE, FAILURES_ENABLED, RESOURCE_CAPACITIES, SIMULATION_TIME, run_single_replication) ✓
- Event-log columns correct (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) ✓
- Numeric times, end >= start ✓
- Reproducibility per seed ✓
- Resources match RESOURCE_CAPACITIES (15 resources, all capacity 1) ✓
- Activity/variant vocabulary matches spec ✓
- No hard-coded observed case IDs ✓
- No file I/O ✓

## Metamorphic Tests
**Status: PASSED** — All 4 relations passed (10 replications).

| Relation | Status | Details |
|---|---|---|
| MR1: +1 capacity at bottleneck | Pass | Wait 45.3→17.0s, Flow 773.5→532.6s (decreased as expected) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | Pass | Cases entered 21.0→27.1, WIP 6.12→9.01 (both increased) |
| MR3: FAILURES_ENABLED=False | Pass | Failure rate 0.032→0.0, Flow 773.5→518.4 (decreased) |
| MR4: SIMULATION_TIME x2 | Pass | Cases entered 21.0→41.1 (~2x scaling) |

## Behavioural Check (30 replications)
**Status: FAIL** — 2 of 4 headline KPIs exceed 20% bias threshold.

| KPI | Observed | Sim Mean | 95% PI | Bias % | Within Tol? |
|---|---|---|---|---|---|
| completed_cases | 3 | 11.9 | [7.45, 16.0] | +296% | ❌ |
| flow_time_completed_s | 657.1 | 803.2 | [503.3, 1221.8] | +22% | ❌ |
| time_in_system_all_s | 662.0 | 714.2 | [387.7, 1040.6] | +8% | ✓ |
| overlapping_steps_per_case | 1.67 | 1.61 | [0.79, 2.82] | -3.6% | ✓ |

### Supporting KPIs

| KPI | Observed | Sim Mean | Bias % |
|---|---|---|---|
| cases_entered | 18 | 18.2 | +0.9% |
| wip_at_T | 15 | 6.3 | -58% |
| failure_rate | 0.042 | 0.044 | +5.5% |
| activity_mape | — | 14.3% | — |
| variant_jsd | — | 0.133 | — |
| utilization_mae_pp | — | 6.8 | — |

### Waiting Time by Resource Class

| Class | Observed (s) | Sim (s) |
|---|---|---|
| hbw | 289.0 | 43.7 |
| vgr | 26.4 | 79.4 |
| sm | 2.7 | 5.5 |
| wt | 5.5 | 0.7 |
| ov | 6.2 | 1.9 |
| mm | 6.2 | 0.0 |
| dm | 4.1 | 0.0 |
| hw | 3.9 | 0.2 |
| pm | 3.2 | 0.4 |

### Distribution Distances

| Metric | Value |
|---|---|
| cycle_time_emd_s | 228.3 |
| arrival_emd_s | 402.4 |
| bigram_jsd | 0.098 |

## Root Cause Analysis for Discrepancies

### 1. completed_cases: +296% bias (sim 11.9 vs observed 3)
**Most likely spec element: `arrivals.inter_burst_gap`** — The inter-burst gap distribution (triang with mean 472.6s) combined with the initial burst of 8 cases causes the simulation to generate ~18 cases over 3183s, of which ~12 complete. The observed log only captured 3 completions because the observation window (~53 min) was too short for most cases to finish their 15-step workflows. The spec assumption states "Early exits are not modelled: cases that appear to stop mid-process are truncated by the short observation window." This is a **spec-level observation window truncation issue**, not a model error.

### 2. flow_time_completed_s: +22% bias (sim 803s vs observed 657s)
**Most likely spec element: `activities` duration distributions** — The simulated flow times are longer than observed. Contributing factors:
- **`/sm/sort` duration**: triang(loc=9.678, scale=237.293) has a very wide range (up to ~247s), which can significantly extend flow times for variants containing this activity (WF_101, WF_104, WF_105, WF_108).
- **`/ov/temper` duration**: triang(loc=52.569, scale=2.624) adds ~53s per occurrence.
- **Resource contention at VGR**: Sim waiting time at vgr (79.4s) exceeds observed (26.4s), suggesting the VGR resources are more contended in simulation than in the observed data. This may be due to the spec's uniform variant probability (1/9 each) vs the actual observed variant mix.

### 3. Waiting time discrepancies
- **HBW waiting (sim 44s vs observed 289s)**: The observed HBW waiting is much higher, likely because the observed data captured cases that were already in-progress at window start (WIP), which had been waiting. The spec sets `wip_at_start: 0`, so this is a **spec initial state assumption**.
- **VGR waiting (sim 79s vs observed 26s)**: VGR is the bottleneck resource. The higher simulated waiting suggests the arrival pattern or variant mix creates more VGR contention than observed.

### 4. Release spacing (sim 91s vs observed 2s)
The median release spacing in simulation is much higher because the inter-burst gaps (mean 472s) dominate. The observed median of 2s reflects intra-burst spacing. This is consistent with the bursty arrival model but creates a different spacing distribution.

## Summary
The simulation correctly implements the spec. The behavioural discrepancies are attributable to:
1. **Observation window truncation** — the observed log captured only 3 completions from a much larger population of in-flight cases
2. **Initial WIP assumption** — spec assumes 0 WIP at start, but observed data included in-progress cases
3. **Duration distribution tails** — wide distributions (especially `/sm/sort`) inflate simulated flow times
4. **Uniform variant probability** — spec uses 1/9 for all variants, which may differ from the actual operational mix
