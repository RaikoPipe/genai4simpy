# Execution Results — Fischertechnik Lab B (optimistic-wolverine-of-symmetry)

Model compiled deterministically from the typed simulation spec (single source of truth) via `compile_spec_to_simulation`. No hand-written simulation code; no numbers tuned.

## 1. Execution (`execute_simulation`, seed 1 via `__main__`)

Ran without error. `run_single_replication(1)` returned a pandas DataFrame.

- **Shape:** 530 rows × 9 columns
- **Columns:** `case_id`, `variant`, `activity`, `resource`, `case_arrival`, `queue_enter`, `time:timestamp`, `operation_end_time`, `lifecycle:state`
- **Seed-1 run:** 47 cases released, 16 completed (reached terminal activity `/hbw/store`), 530 attempt rows.

Activity row counts (seed 1):

| activity | rows |
|---|---|
| /dm/cylindrical_drill | 5 |
| /dm/lower | 2 |
| /hbw/get_empty_bucket | 16 |
| /hbw/store | 16 |
| /hbw/store_empty_bucket | 41 |
| /hbw/unload | 47 |
| /hw/human_review | 33 |
| /mm/deburr | 28 |
| /mm/drill | 5 |
| /mm/mill | 24 |
| /mm/transport_from_to | 3 |
| /ov/burn | 43 |
| /ov/temper | 16 |
| /pm/punch_gill | 3 |
| /pm/punch_recesses | 5 |
| /pm/punch_ribbing | 7 |
| /sm/sort | 19 |
| /sm/transport | 22 |
| /vgr/pick_up_and_transport | 149 |
| /wt/pick_up_and_transport | 46 |

## 2. Contract test (`run_contract_test`)

**PASSED** — 25/25 checks, 0 failures, 0 warnings.
Evidence: `reports/evidence/contract_test.json`

Verified: importable without side effects; required symbols (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`); event-log columns incl. `case_arrival` and `queue_enter`; numeric times with `operation_end_time >= time:timestamp >= queue_enter`; reproducibility per seed (seeds 1, 1, 2); resources match `RESOURCE_CAPACITIES` (15 resources, all capacity 1); activity/variant vocabulary and capacities match the spec; no hard-coded observed case ids, no file I/O, knobs read at call time.

## 3. Behavioural check (`run_behavioural_check`, 30 replications vs observed log)

**Verdict: PARTIAL** (rule: PASS if all |bias| ≤ 20% on headline KPIs; FAIL if any > 50%).

| KPI | observed | sim mean | 95% PI | bias % |
|---|---|---|---|---|
| completed_cases | 14 | 13.13 | [5.0, 20.1] | −6.2 |
| cases_entered | 38 | 44.47 | [25.6, 66.3] | +17.0 |
| wip_at_T | 24 | 31.33 | [13.0, 44.8] | +30.6 |
| flow_time_completed_s | 711.57 | 706.02 | [527.4, 943.8] | −0.8 |
| time_in_system_all_s | 541.22 | 475.28 | [347.1, 652.5] | −12.2 |
| failure_rate | 0.020 | 0.021 | [0.010, 0.035] | +6.9 |
| overlapping_steps_per_case | 1.571 | 1.226 | [0.864, 1.855] | **−22.0** |
| mean_wip | 5.925 | 5.415 | [2.09, 11.03] | −8.6 |
| idle_s | 240.87 | 226.26 | [54.2, 478.5] | −6.1 |

Secondary: activity-duration MAPE 6.2%, activity coverage 0.985, variant JSD 0.041, utilization MAE 4.6 pp, cycle-time EMD 57.8 s, arrival EMD 313.4 s, bigram JSD 0.027, release-spacing median 5.1 s (obs 3.2 s).

Waiting by class (obs vs sim, s): dm 2.3/0.1, hbw 144.8/96.3, hw 2.9/1.3, mm 4.9/0.0, ov 5.0/6.2, pm 1.9/0.2, sm 2.3/0.1, vgr 23.0/41.7, wt 4.7/1.0.

Findings:
- `overlapping_steps_per_case` bias −22.0% is the only headline KPI outside the 20% tolerance (and < 50%, hence PARTIAL not FAIL). Most likely responsible spec element: `control_policies.intra_case_concurrency` — the spec models only the two concurrent pairs (`/hbw/store_empty_bucket || /ov/burn`, `/hbw/store_empty_bucket || /vgr/pick_up_and_transport`) via per-variant `concurrent_with_previous` flags and explicitly excludes the smaller overlaps (get_empty_bucket→vgr 6, vgr→get_empty_bucket 5, store_empty_bucket→wt 3) as below the 20% threshold. The compiler implements the spec verbatim; closing this gap is a spec decision (add more `concurrent_with_previous` flags).
- `wip_at_T` (+30.6%) and `cases_entered` (+17.0%) are outside 20% but not headline KPIs; they stem from the stochastic `arrivals.two_regime_bursts` process (inter-burst gaps up to 1336.6 s, burst sizes up to 9) — the observed 38 releases in 14 bursts is one sample path of that process.
- Activity coverage 0.985: rare branches (e.g. /dm/*, /pm/*) occasionally absent in a replication — expected given small per-variant samples.

## 4. Spec sections implemented

All sections implemented verbatim: window (horizon 5943.712523 s), resources (15 × capacity 1), activities (20, per-activity triang/gamma/empirical-quantile service times, failure probabilities, on_failure scrap/retry), variants (9, deterministic per-step pinned resources, `concurrent_with_previous` flags, early-exit probabilities), arrivals (two_regime_bursts: initial burst of 4 at t=0, burst-size categorical, intra-burst and inter-burst empirical-quantile IATs, all divided by `ARRIVAL_RATE_SCALE`), control_policies (hbw priority queue with order /hbw/store > /hbw/get_empty_bucket > /hbw/store_empty_bucket > /hbw/unload; vgr FIFO; all others FIFO), initial_state (WIP 0), assumptions (deterministic routing, selective retry of /wt/pick_up_and_transport 418s with max 2 retries and empirical retry delays [6.03, 11.02, 16.06, 66.10] s, abandonment on all other failures).

No spec section was left unimplemented.
