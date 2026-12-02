# Execution Results

## Contract Test
**Status: PASSED** — 25/25 checks passed, 0 warnings.
- Importable without side effects ✓
- Required module-level symbols present ✓
- Event-log columns correct (incl. `case_arrival`, `queue_enter`) ✓
- Numeric times, `end >= start` ✓
- Reproducibility per seed ✓
- Resources match `RESOURCE_CAPACITIES` ✓
- Activity/variant vocabulary and capacities match spec ✓
- No hard-coded observed case IDs, no file I/O, knobs read at call time ✓

## Metamorphic Tests
**Status: PASSED** — All 4 relations passed (10 replications).

| Relation | Description | Status |
|---|---|---|
| MR1 | +1 capacity at bottleneck vgr_1 must not increase waiting/flow time | Pass (wait 28→15.5s, flow 501.6→377.3s) |
| MR2 | ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or mean WIP | Pass (cases 38.1→54.4, WIP 4.28→7.95) |
| MR3 | FAILURES_ENABLED=False → failure rate 0, flow time not increased | Pass (fail 0.021→0.0, flow 501.6→492.5s) |
| MR4 | SIMULATION_TIME ×2 → cases entered roughly scales (≥1.5×) | Pass (38.1→81.0, ratio 2.13×) |

## Behavioural Check (30 replications)
**Status: PARTIAL** — 3 of 4 headline KPIs within 20% tolerance; `overlapping_steps_per_case` at 21.1% bias.

### Headline KPIs

| KPI | Observed | Sim Mean | 95% PI | Bias % | Within Tol. |
|---|---|---|---|---|---|
| completed_cases | 14 | 13.13 | [5.0, 21.55] | -6.2% | ✓ |
| flow_time_completed_s | 711.57 | 666.15 | [443.33, 996.27] | -6.4% | ✓ |
| time_in_system_all_s | 541.22 | 507.58 | [342.18, 715.42] | -6.2% | ✓ |
| overlapping_steps_per_case | 1.57 | 1.90 | [1.15, 2.57] | **+21.1%** | ✗ |

### Secondary KPIs

| KPI | Observed | Sim Mean | Bias % |
|---|---|---|---|
| cases_entered | 38 | 38.53 | +1.4% |
| wip_at_T | 24 | 25.4 | +5.8% |
| failure_rate | 0.020 | 0.021 | +6.0% |
| mean_wip | 5.93 | 4.74 | -20.0% |
| idle_s | 240.87 | 204.80 | -15.0% |
| activity_mape | — | 6.48% | — |
| activity_coverage | — | 0.985 | — |
| variant_jsd | — | 0.053 | — |
| utilization_mae_pp | — | 4.23 | — |

### Waiting Time by Resource Class (seconds)

| Class | Observed | Simulated |
|---|---|---|
| dm | 2.3 | 0.0 |
| hbw | 144.8 | 78.3 |
| hw | 2.9 | 1.2 |
| mm | 4.9 | 0.0 |
| ov | 5.0 | 5.3 |
| pm | 1.9 | 0.1 |
| sm | 2.3 | 0.1 |
| vgr | 23.0 | 48.2 |
| wt | 4.7 | 1.1 |

### Distribution Distances

| Metric | Value |
|---|---|
| cycle_time_emd_s | 56.60 |
| arrival_emd_s | 348.42 |
| bigram_jsd | 0.037 |

### Findings & Spec-Level Root Causes

1. **overlapping_steps_per_case bias +21.1%** (sim 1.90 vs observed 1.57): The spec defines 5 concurrent activity pairs via `concurrent_with_previous` flags. The compiler correctly implements these, but the simulated concurrency is slightly higher than observed. This is a **spec decision** — the concurrency flags in the variant definitions may over-count relative to the actual observed overlap pattern.

2. **mean waiting at vgr: sim 48s vs observed 23s**: VGR resources are busier in simulation than observed. This may stem from the pooled duration distribution for `/vgr/pick_up_and_transport` (n=126, mean=39.9s) being slightly longer than what individual resources experienced. **Spec element**: `/vgr/pick_up_and_transport` duration distribution.

3. **median case release spacing: sim 22s vs observed 3s**: The bursty arrival model with inter-burst gaps (mean 394.7s) creates longer spacing between bursts than the observed median. This is inherent to the **two_regime_bursts arrival model** in the spec.

4. **variant mix JSD 0.053 > 0.05**: Minor deviation in variant proportions. **Spec element**: variant probabilities (9 variants).

5. **activity coverage 0.98**: Some rare activities (e.g., `/dm/cylindrical_drill`, `/pm/punch_gill`) are missing in some replications due to their low-frequency variants. **Spec element**: variant probabilities and step definitions.
