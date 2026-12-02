# Execution Results — Fischertechnik Lab B (paper-swift-of-youth)

Simulation: `reports/simulation/simulation.py` (compiled deterministically from the typed simulation spec, 3080 lines).
Output contract: v2.

## 1. Execution (`execute_simulation`)

Ran cleanly, no errors. Demo run output:

```
activity
/dm/cylindrical_drill           5
/dm/lower                       2
/hbw/get_empty_bucket          17
/hbw/store                     16
/hbw/store_empty_bucket        44
/hbw/unload                    51
/hw/human_review               34
/mm/deburr                     29
/mm/drill                      5
/mm/mill                      21
/mm/transport_from_to          8
/ov/burn                       44
/ov/temper                     18
/pm/punch_gill                 1
/pm/punch_recesses             3
/pm/punch_ribbing             11
/sm/sort                      20
/sm/transport                 22
/vgr/pick_up_and_transport   152
/wt/pick_up_and_transport     45
cases: 51 rows: 548
```

All 20 spec activities appear; 51 cases entered, 548 attempt rows (includes failure rows and retries).

## 2. Contract test (`run_contract_test`)

**PASSED — 25/25 checks, 0 failed, 0 warnings.**
Evidence: `reports/evidence/contract_test.json`

Verified: importable without side effects; required symbols (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`); event-log columns incl. `case_arrival`, `queue_enter`; numeric times with `operation_end_time >= time:timestamp >= queue_enter`; per-seed reproducibility (seeds 1,1,2); resources match `RESOURCE_CAPACITIES` (15 resources, all capacity 1); activity/variant vocabulary and capacities match the spec; no hard-coded observed case ids, no file I/O, no knobs copied at import.

## 3. Behavioural check (`run_behavioural_check`, 30 replications)

**Verdict: PARTIAL** (rule: PASS if all |bias| ≤ 20% on [completed_cases, flow_time_completed_s, time_in_system_all_s, overlapping_steps_per_case]; FAIL if any > 50%).

| KPI | observed | sim mean | 95% PI | bias % | within 20% |
|---|---|---|---|---|---|
| completed_cases | 14 | 14.43 | [7.18, 20.28] | +3.1 | yes |
| cases_entered | 38 | 41.80 | [25.73, 60.38] | +10.0 | yes |
| wip_at_T | 24 | 27.37 | [13.73, 45.75] | +14.0 | yes |
| flow_time_completed_s | 710.35 | 586.98 | [453.51, 840.81] | −17.4 | yes |
| time_in_system_all_s | 539.32 | 431.88 | [320.06, 648.15] | −19.9 | yes |
| failure_rate | 0.02 | 0.020 | [0.012, 0.029] | +2.0 | yes |
| **overlapping_steps_per_case** | **1.571** | **2.104** | [1.16, 2.91] | **+33.9** | **no** |
| mean_wip | 5.91 | 4.44 | [2.00, 9.11] | −25.0 | no (secondary) |
| idle_s | 268.01 | 150.23 | [30.40, 380.64] | −43.9 | no (secondary) |

Secondary metrics: activity-duration MAPE 5.21% (coverage 0.997), variant JSD 0.105, utilisation MAE 4.23 pp, cycle-time EMD 121.0 s, arrival EMD 335.4 s, bigram JSD 0.034.

Waiting time by resource class (observed vs sim, s): dm 2.3/0.0, hbw 144.8/73.4, hw 2.9/1.0, mm 4.9/0.0, ov 5.0/6.0, pm 1.9/0.1, sm 2.3/0.1, vgr 23.0/38.3, wt 4.7/0.7.

Median case release spacing: observed 3.2 s vs sim 12.2 s.

Findings (from checker):
1. Activity coverage 1.00 — some observed activities missing in some replications (rare branches, e.g. /pm/punch_gill n=1).
2. Variant mix JSD 0.105 > 0.05.
3. Median case release spacing: sim 12 s vs observed 3 s.

## 4. Verdict and attribution of out-of-tolerance headline KPIs

The compiler implements the spec exactly; remaining gaps are spec decisions, not code errors.

- **overlapping_steps_per_case (+33.9%)** — most likely spec element: `variants[].steps[].concurrent_with_previous` (driven by `control_policies.intra_case_concurrency`, which lists 5 overlapping activity pairs). The per-variant concurrency flags (e.g. WF_102/WF_104/WF_105 each carry 3 concurrent steps) produce ~2.1 overlaps per case vs 1.57 observed. A change request should reduce the number of `concurrent_with_previous=true` steps (or make concurrency probabilistic) in the `variants` section.
- **release_spacing_median_s (12.2 vs 3.2 s)** — most likely spec element: `arrivals` (two_regime_bursts). The `burst_size` categorical (57.14% singletons) plus the `intra_burst_iat` quantile table (median ≈1.4 s) yield a simulated median release spacing of ~12 s vs 3.2 s observed; the burst-size mix and/or intra-burst IAT table under-represents tightly packed multi-case bursts.
- **variant_jsd (0.105 > 0.05)** — most likely spec element: `variants[].probability`. Per the spec's own assumptions/evidence-override, the variant mix was re-based on the 35 non-failure-terminated cases (denominator 35, not 38), while the observed log contains 38 cases — a documented spec decision that shifts the mix (e.g. WF_102 3/35 vs 3/38).
- Secondary (not headline): **mean_wip (−25.0%)** and **idle_s (−43.9%)** point in the same direction as the arrival-process gap (fewer simultaneous in-system cases than observed), again implicating `arrivals`.

No deviations from the spec were made during compilation; all numbers were copied verbatim.
