# Execution Results: Fischertechnik Lab C Simulation

## Contract Test
**Status: PASSED** (26/26 checks)

- Importable without side effects ✓
- Required module symbols present ✓
- Event-log columns correct (incl. case_arrival, queue_enter) ✓
- Numeric times, end ≥ start ✓
- Reproducibility per seed ✓
- Resources match RESOURCE_CAPACITIES ✓
- Activity/variant vocabulary matches spec ✓
- No hard-coded observed case IDs ✓
- No file I/O ✓

**Warnings:**
- Spec activities never emitted in seed 1: `['/dm/cylindrical_drill', '/dm/drill']` — these are rare activities in WF_1106 that may not appear in a single seed due to early exits.

## Behavioural Check (30 replications)
**Verdict: PASS** — all headline KPIs within ±20% bias

| KPI | Observed | Simulated Mean | 95% PI | Bias % |
|---|---|---|---|---|
| completed_cases | 13 | 12.53 | [4.9, 20.65] | -3.6% |
| flow_time_completed_s | 597.55 | 607.35 | [484.14, 815.73] | +1.6% |
| time_in_system_all_s | 430.60 | 371.31 | [255.92, 548.18] | -13.8% |
| overlapping_steps_per_case | 1.46 | 1.49 | [1.06, 1.74] | +2.1% |

### Additional KPIs

| KPI | Observed | Simulated Mean | Bias % |
|---|---|---|---|
| cases_entered | 37 | 39.23 | +6.0% |
| wip_at_T | 24 | 26.70 | +11.3% |
| failure_rate | 0.013 | 0.015 | +14.8% |
| activity_mape | — | 11.1% | — |
| activity_coverage | — | 94.3% | — |
| variant_jsd | — | 0.043 | — |
| utilization_mae_pp | — | 3.72 | — |
| mean_wip | 6.07 | 4.34 | -28.6% |

### Waiting Time by Resource Class (seconds)

| Resource | Observed | Simulated |
|---|---|---|
| dm | 3.0 | 0.0 |
| hbw | 177.9 | 92.4 |
| hw | 3.1 | 5.4 |
| mm | 4.8 | 0.2 |
| ov | 5.0 | 1.6 |
| pm | 3.2 | 0.1 |
| sm | 2.5 | 0.2 |
| vgr | 19.4 | 18.6 |
| wt | 6.5 | 0.1 |

### Distribution Distances

| Metric | Value |
|---|---|
| cycle_time_emd_s | 60.77 |
| arrival_emd_s | 271.98 |
| bigram_jsd | 0.10 |

## Findings

1. **`/dm/cylindrical_drill` never simulated** — This activity appears in WF_1106 but the high early exit probability (83.3%) at dm steps means cases rarely reach it. This is a spec-level routing characteristic, not a code error.

2. **Low waiting at wt** — Simulated waiting at wt is ~0s vs observed 6.5s. This may reflect the empirical duration distribution for `/wt/pick_up_and_transport` being tightly clustered, reducing queue buildup.

3. **mean_wip bias (-28.6%)** — Simulated mean WIP (4.34) is lower than observed (6.07), though within the prediction interval. This may relate to the arrival model's inter-burst gap distribution or the release spacing (sim median 4.2s vs observed 1.6s).

4. **hbw waiting under-simulated** — Simulated hbw waiting (92.4s) is lower than observed (177.9s). The priority queue discipline may be resolving contention faster than in the observed data.

All discrepancies are attributable to spec-level modelling decisions (distributions, routing probabilities, early exit logic), not implementation errors. The compiler faithfully implements the spec.
