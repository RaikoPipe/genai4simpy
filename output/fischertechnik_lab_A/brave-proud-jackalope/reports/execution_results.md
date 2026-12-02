# Execution Results — Fischertechnik Lab A (brave-proud-jackalope)

Model: `simulation.py` (2566 lines) compiled deterministically from the finalised typed simulation spec.
Window: 2021-07-06 15:08:27.914 → 16:01:31.117 UTC (T = 3183.202249 s). 15 single-capacity machines in 9 classes, 9 variants (uniform 2/18), 20 activities, two-regime burst arrivals, per-activity failures with retry-as-new-instance, hbw_2 activity-priority / hbw_1 FIFO / vgr FIFO.

## 1. Simulation execution (`execute_simulation`)

Executes cleanly; demo run (seed 1) returns a well-formed event log:

```
activity
/dm/cylindrical_drill          3
/dm/lower                      1
/hbw/get_empty_bucket         15
/hbw/store                     6
/hbw/store_empty_bucket       18
/hbw/unload                   14
/hw/human_review              12
/mm/deburr                     8
/mm/drill                      3
/mm/mill                      10
/mm/transport_from_to          3
/ov/burn                      15
/ov/temper                     6
/pm/punch_gill                 1
/pm/punch_recesses             1
/pm/punch_ribbing              3
/sm/sort                       7
/sm/transport                  9
/vgr/pick_up_and_transport    58
/wt/pick_up_and_transport     14
cases: 17 rows: 207
```

- Seed 1: **17 cases, 207 event-log rows** (one row per executed attempt; failed attempts logged as their own `lifecycle:state='failure'` row, retry as a new row).
- No runtime errors, no file I/O, no hard-coded observed case ids.

## 2. Output Contract v2 test (`run_contract_test`)

**PASSED — 25/25 checks, 0 failed, 0 warnings.**
Evidence: `output/fischertechnik_lab_A/brave-proud-jackalope/reports/evidence/contract_test.json`

Verified: importable without side effects; required symbols (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`); event-log columns incl. `case_arrival`, `queue_enter`; numeric times with `operation_end_time ≥ time:timestamp ≥ queue_enter`; reproducibility per seed (seeds 1,1,2); all 15 resources in `RESOURCE_CAPACITIES` at capacity 1; activity/variant vocabulary and capacities match the spec; no trace replay, no file I/O, no knobs copied at import.

## 3. Behavioural check vs observed event log (`run_behavioural_check`, 30 replications)

**Verdict: FAIL** — rule: PASS if all |bias| ≤ 20% on [completed_cases, flow_time_completed_s, time_in_system_all_s, overlapping_steps_per_case]; FAIL if any > 50%. `completed_cases` bias = **+63.3%** (> 50%).

| KPI | observed | sim mean | 95% PI | bias % |
|---|---|---|---|---|
| completed_cases | 3 | 4.9 | [1.7, 8.0] | **+63.3** |
| cases_entered | 18 | 21.1 | [10.5, 34.1] | +17.0 |
| wip_at_T | 15 | 16.2 | [6.5, 31.3] | +7.8 |
| flow_time_completed_s | 656.4 | 701.8 | [426.3, 1169.6] | +6.9 |
| time_in_system_all_s | 660.5 | 617.1 | [371.7, 1053.9] | −6.6 |
| failure_rate | 0.0417 | 0.114 | [0.078, 0.147] | **+173.3** (obs outside PI) |
| overlapping_steps_per_case | 1.667 | 1.773 | [0.29, 3.09] | +6.4 |
| mean_wip | 7.09 | 5.23 | [1.48, 12.97] | −26.2 |
| idle_s | 261.1 | 235.9 | [12.8, 694.5] | −9.7 |
| activity_duration MAPE | — | 13.35 | [6.3, 25.0] | — |
| activity coverage | — | 0.967 | [0.85, 1.0] | — |
| variant JSD | — | 0.084 | [0.027, 0.205] | — |
| utilisation MAE (pp) | — | 7.32 | [1.7, 15.6] | — |

Waiting by resource class (s): hbw obs 289 vs sim 42.4; vgr obs 26.4 vs sim 62.9; dm 4.1/0.3; hw 3.9/0.5; mm 6.2/0.0; ov 6.2/3.1; pm 3.2/0.5; sm 2.7/3.1; wt 5.5/0.5.
Release spacing median: obs 2.0 s vs sim 51.9 s.
BPS distances: cycle-time EMD 163.1 s, arrival EMD 409.5 s, 2-gram JSD 0.104.

Findings (plain language):
1. failure_rate: sim 0.114 vs observed 0.0417 (+173%); observed value outside the 95% PI.
2. completed_cases: sim 4.9 vs observed 3 (+63.3%) — the only headline KPI outside tolerance.
3. Activity coverage 0.97: rare branches (e.g. /pm/punch_gill, /dm/lower) missing in some replications.
4. Mean waiting at hbw: sim 42 s vs observed 289 s.
5. Mean waiting at vgr: sim 63 s vs observed 26 s.
6. Median case release spacing: sim 52 s vs observed 2 s.
7. Largest utilisation deviations: vgr_1 +21 pp, vgr_2 +14 pp, hbw_2 +14 pp.
8. Variant mix JSD 0.084 > 0.05 (small-sample noise on 9 near-uniform variants).

Evidence: `output/fischertechnik_lab_A/brave-proud-jackalope/reports/evidence/behavioural_check.json`

## 4. Attribution of out-of-tolerance KPIs to spec elements

The compiler implements the spec exactly; the remaining gaps are **spec decisions, not code errors**.

- **completed_cases (+63.3%, the FAIL driver)** → `arrivals` (model `two_regime_bursts`, flagged provisional): the sim enters 21.1 cases vs 18 observed, and the burst-size categorical (mean 2.57) + inter-burst-gap triang (mean 377 s) release cases earlier/more evenly across the window, so more cases reach the terminal activity `/hbw/store` within T. Secondary contributor: `activities[].duration` (empirical-quantile sampling is marginally faster than the realised observed instances).
- **failure_rate (+173%)** → `activities[].failure_probability`: Laplace-smoothed (f+1)/(n+2) values inflate zero-failure activities (e.g. /pm/punch_gill 0.3333, /dm/* 0.25, /mm/transport_from_to 0.25, /hbw/store 0.20) versus the observed raw 8/192 = 0.0417.
- **release spacing median (52 s vs 2 s)** → `arrivals`: the inter-burst-gap triang (mean 377 s) dominates the median spacing, while the observed median (2 s) is intra-burst; a direct consequence of the provisional two-regime burst model.
- **hbw waiting (42 s vs 289 s)** → `arrivals` (burst structure) + `control_policies.queue_discipline` (hbw activity-priority dispatch smooths the queue vs the observed pattern).
- **vgr waiting (63 s vs 26 s)** → `arrivals` (higher case volume) + `activities[].duration` for /vgr/pick_up_and_transport (pooled vgr_1+vgr_2 quantile table).
- **mean_wip (−26%)** → `arrivals` (case volume and release timing).
- **variant JSD (0.084)** → `variants[].probability` (uniform 2/18 mix; small-sample noise at ~21 cases per replication).
