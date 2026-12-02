# Execution Results — fischertechnik_lab_C (diamond-beluga-of-holiness)

Model: `reports/simulation/simulation.py` (compiled deterministically from the typed simulation spec; 2475 lines).
Window: 5461.506544 s. Resources: 15 single-server machines (dm_2, hbw_1, hbw_2, hw_1, mm_1, mm_2, ov_1, ov_2, pm_1, sm_1, sm_2, vgr_1, vgr_2, wt_1, wt_2).

## 1. Execution (python simulation.py, seed 1)

Ran cleanly, no errors. Output: **38 cases, 389 event-log rows**.

Activity row counts (seed 1):
```
/dm/drill                       2
/dm/lower                       5
/hbw/get_empty_bucket          13
/hbw/store                     11
/hbw/store_empty_bucket        38
/hbw/unload                    40
/hw/human_review               16
/mm/deburr                     16
/mm/drill                      10
/mm/mill                        6
/mm/transport_from_to           9
/ov/burn                       33
/ov/temper                      5
/pm/punch_gill                  8
/pm/punch_recesses              2
/pm/punch_ribbing               1
/sm/sort                       14
/sm/transport                  21
/vgr/pick_up_and_transport    111
/wt/pick_up_and_transport      28
```

## 2. Output Contract v2 test

**PASS — 26/26 checks, 0 failures.**
Warnings: `spec activities never emitted in seed 1: ['/dm/cylindrical_drill']` (see finding F1).
Evidence: `reports/evidence/contract_test.json`.

## 3. Behavioural check vs observed log (30 replications)

**Verdict: PASS** (rule: PASS if all |bias| ≤ 20% on headline KPIs; FAIL if any > 50%).

Headline KPIs (observed ground truth vs simulated mean, bias %):
| KPI | observed | sim mean | 95% PI | bias % |
|---|---|---|---|---|
| completed_cases | 13 | 12.833 | [4.9, 21.55] | −1.3 |
| flow_time_completed_s | 597.549 | 601.256 | [474.5, 804.1] | +0.6 |
| time_in_system_all_s | 430.603 | 363.725 | [262.9, 498.0] | −15.5 |
| overlapping_steps_per_case | 1.462 | 1.474 | [0.835, 1.892] | +0.8 |

Supporting KPIs:
| KPI | observed | sim mean | bias % |
|---|---|---|---|
| cases_entered | 37 | 40.567 | +9.6 |
| wip_at_T | 24 | 27.733 | +15.6 |
| failure_rate | 0.013 | 0.015 | +12.6 |
| mean_wip | 6.068 | 4.627 | −23.7 |
| idle_s | 169.538 | 125.093 | −26.2 |
| activity_duration MAPE | — | 11.601 | — |
| activity coverage | — | 0.933 | — |
| variant JSD | — | 0.048 | — |
| utilization MAE (pp) | — | 4.642 | — |

Waiting time by resource class (observed vs sim, s): dm 3.0/0.2, hbw 177.9/92.3, hw 3.1/6.2, mm 4.8/0.2, ov 5.0/2.0, pm 3.2/0.2, sm 2.5/0.2, vgr 19.4/18.7, wt 6.5/0.1.
Release spacing median: observed 1.6 s vs sim 8.1 s.
BPS distances: cycle-time EMD 58.2 s, arrival EMD 342.2 s, 2-gram JSD 0.095.

### Findings (discrepancies → spec elements most likely responsible)

No headline KPI is outside the 20% tolerance. Remaining gaps are spec decisions, not code errors:

- **F1 — `/dm/cylindrical_drill` never simulated.** `variants.WF_1106.early_exit_after` lists `"/dm/cylindrical_drill": 0.4`, but no variant step sequence contains that activity (WF_1106 routes `/dm/drill` at step index 7). The early-exit reference is dangling; the compiler can only exit early after activities that actually occur. Spec fix: either add `/dm/cylindrical_drill` to WF_1106's steps or correct the early-exit reference to `/dm/drill`.
- **F2 — wt waiting: sim 0.1 s vs observed 6.5 s.** wt is never a bottleneck in the sim (FIFO, low arrival pressure on wt_1/wt_2). Driven by `activities./wt/pick_up_and_transport.duration` (pooled empirical distribution, mean 27.7 s) and the variant routing that sends wt work to wt_1/wt_2; the observed 6.5 s is a small residual, so impact is negligible.
- **F3 — release spacing median: sim 8.1 s vs observed 1.6 s.** The `arrivals.two_regime_bursts` mixture (burst_size categorical + intra_burst_iat/inter_burst_gap quantile tables) yields a median inter-release of ~8 s because inter-burst gaps (median ~419 s) dominate the pooled spacing distribution, while the observed log's median spacing (1.6 s) is dominated by intra-burst releases. Spec element: `arrivals.intra_burst_iat` / `arrivals.inter_burst_gap` / `arrivals.burst_size`.
- **F4 — hbw waiting: sim 92.3 s vs observed 177.9 s.** hbw is the dominant bottleneck in both; the sim under-waits, consistent with the pooled per-activity service-time approximation (spec assumption: pooled distributions on both hbw machines) and the priority queue (`control_policies.queue_discipline.hbw = priority`, order [store_empty_bucket, unload]).
- **F5 — mean_wip −23.7% / idle_s −26.2%.** Secondary to F3/F4: fewer in-flight cases on average and more idle time at non-bottleneck machines.

## Verdict summary

- File written: `reports/simulation/simulation.py` (compiled from spec, no manual edits).
- Runs cleanly: yes (seed 1: 38 cases, 389 rows; time ordering valid).
- Contract: PASS 26/26 (1 warning: F1).
- Behavioural: **PASS** — all headline KPIs within 20% bias (worst: time_in_system_all_s −15.5%).
- Deviations made: none.