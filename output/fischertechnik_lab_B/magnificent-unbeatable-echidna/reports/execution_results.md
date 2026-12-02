# Execution Results — fischertechnik_lab_B / magnificent-unbeatable-echidna

Model: `simulation.py` compiled deterministically from the typed simulation spec (3069 lines).
Window: 0 → 5943.712523 s (spec `window.horizon_s`). 15 concrete resources, each capacity 1.

## 1. Execution (execute_simulation)

`python simulation.py` runs without error. Demo output for the default seed:

```
activity
/dm/cylindrical_drill           4
/dm/lower                       7
/hbw/get_empty_bucket          13
/hbw/store                     13
/hbw/store_empty_bucket        31
/hbw/unload                    40
/hw/human_review               28
/mm/deburr                     26
/mm/drill                      13
/mm/mill                       21
/mm/transport_from_to           1
/ov/burn                       38
/ov/temper                     16
/pm/punch_gill                  1
/pm/punch_recesses              5
/pm/punch_ribbing               5
/sm/sort                       17
/sm/transport                  22
/vgr/pick_up_and_transport    129
/wt/pick_up_and_transport      41
cases: 38 rows: 471
```

- Event log for seed 1: **38 cases, 471 rows** (one row per executed attempt; failed attempts that are retried produce two rows).
- Reproducibility: `run_single_replication(1)` called twice yields identical DataFrames (verified by the contract test, seeds 1, 1, 2).
- Output contract v2: all module-level symbols present (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`); knobs read at call time; no file I/O; import does no simulation work.

## 2. Contract test (run_contract_test)

**PASS — 25/25 checks, 0 failures, 0 warnings.**
Evidence: `output/fischertechnik_lab_B/magnificent-unbeatable-echidna/reports/evidence/contract_test.json`

Checks covered: importable without side effects; required symbols incl. `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`; event-log columns incl. `case_arrival` and `queue_enter`; numeric times; `end >= start`; per-seed reproducibility; resources in `RESOURCE_CAPACITIES`; activity/variant vocabulary and capacities against the spec; static scans for hard-coded observed case ids (trace replay), file I/O, and knobs not read at run time.

## 3. Behavioural check (run_behavioural_check, 30 replications)

**Verdict: PASS** (rule: PASS if all |bias| ≤ 20% on headline KPIs; FAIL if any > 50%).

| KPI | observed | sim mean | 95% PI | bias % |
|---|---|---|---|---|
| completed_cases | 14 | 13.7 | [6.7, 23.1] | −2.1% |
| cases_entered | 38 | 40.1 | [20.1, 61.6] | +5.5% |
| wip_at_T | 24 | 26.4 | [10.9, 42.6] | +10.0% |
| flow_time_completed_s | 710.3 | 694.8 | [500.5, 1223.9] | −2.2% |
| time_in_system_all_s | 539.3 | 495.8 | [388.0, 771.1] | −8.1% |
| failure_rate | 0.020 | 0.020 | [0.012, 0.029] | +1.9% |
| overlapping_steps_per_case | 1.571 | 1.343 | [0.856, 1.796] | −14.5% |
| mean_wip | 5.913 | 4.76 | [1.48, 9.79] | −19.5% |

Supporting KPIs: activity-duration MAPE 6.3% (PI [2.8, 15.1]); activity coverage 0.987; variant JSD 0.047; utilisation MAE 4.2 pp; cycle-time EMD 59.9 s; arrival EMD 343.2 s; 2-gram JSD 0.036.

Waiting by resource class (observed vs sim, s): dm 2.3/0.1, hbw 144.8/74.8, hw 2.9/2.1, mm 4.9/0.0, ov 5.0/4.7, pm 1.9/0.2, sm 2.3/0.1, vgr 23.0/38.7, wt 4.7/0.7.

Findings (plain language):
1. **Activity coverage 0.99** — rare branches (e.g. `/mm/transport_from_to`, `/pm/punch_gill`, each appearing in only 1–2 of 38 cases) are occasionally absent in a replication. Stochastic sampling of low-frequency steps, not a wiring error.
2. **Median case release spacing: sim 23 s vs observed 3 s** — the two_regime_bursts arrival model (spec `arrivals`) produces long inter-burst gaps (mean 395 s, max 1337 s) that dominate the median of all release spacings; the observed 3.2 s median reflects within-burst spacing. This is a property of the spec's arrival model, not a code defect.

Evidence: `output/fischertechnik_lab_B/magnificent-unbeatable-echidna/reports/evidence/behavioural_check.json`

## 4. Spec ambiguities resolved (decisions)

1. **First burst start time** — spec says "first burst starts at t=0 (or a small offset consistent with the spec)". Decision: first burst released at t=0 (no offset), consistent with `initial_state.wip_at_start = 0` and the open release rule.
2. **Early-exit step selection** — spec gives both `early_exit_after_n_steps` (step index → probability) and `early_exit_after` (activity name → probability) with matching probabilities. Decision: the exit point is chosen by the given probabilities; the named activity and the step index refer to the same step in each variant (verified consistent across all 9 variants), so either key yields the same step. The step is executed, then the case leaves.
3. **Early-exit probability semantics** — `early_exit_probability` is the probability that the case exits early at all; conditional on exiting, the exit step is drawn from the given distribution. A case that does not exit early runs its full step sequence.
4. **Concurrent steps** — steps with `concurrent_with_previous: true` are started as separate SimPy processes; the next step's resource is requested before the previous step releases, so both run simultaneously (matches spec `control_policies.intra_case_concurrency`).
5. **hbw priority queue** — hbw_1 and hbw_2 are separate concrete resources with separate queues, but both use the 'hbw' class priority discipline with `priority_order ["/hbw/store", "/hbw/get_empty_bucket", "/hbw/store_empty_bucket", "/hbw/unload"]` (lower index = higher priority); ties broken by queue_enter time (case age), per `control_policies.evidence.hbw_best_rule = "case_age"`.
6. **Duration selection** — where `duration_by_resource` exists (6 multi-machine activities), the per-resource table matching the concrete resource is used; otherwise the activity-level `duration` is used. Empirical quantile tables are sampled by inverse-CDF interpolation; triang distributions use (loc, loc+scale, c) as (min, mode, max).
7. **Failure probabilities** — per-resource `failure_probability_by_resource` used where present (/vgr, /wt); activity-level `failure_probability` otherwise (/hbw/store_empty_bucket 0.0541, /hbw/unload 0.0526, /vgr 0.0079 fallback, /wt 0.0976 fallback). All failure sampling gated on `FAILURES_ENABLED`; on failure the same step is retried as a new attempt (new row), per `on_failure = "retry"`.
8. **ARRIVAL_RATE_SCALE** — every sampled intra-burst IAT and inter-burst gap is divided by `ARRIVAL_RATE_SCALE` at run time.

## 5. Deviations from the spec

None. The compiler implements the spec exactly; all parameters are taken verbatim from the spec sections (window, resources, activities, variants, arrivals, control_policies, initial_state).
