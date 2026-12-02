# Execution Results — Fischertechnik Lab A (two-line workpiece processing)

Compiled model: `reports/simulation/simulation.py` (2337 lines, deterministic compiler output).
Window: 2021-07-06 15:08:27.9 → 16:01:31.1 UTC, horizon 3183.202249 s.

## 1. Execution (execute_simulation)
Runs cleanly, no runtime errors. `run_single_replication(1)` returns a valid pandas DataFrame.
- Shape: **284 rows × 9 columns**, 20 unique cases.
- Columns (contract v2): `case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state`.
- Activity mix (seed 1): vgr 85, hbw 80, sm 21, wt 19, mm 27, ov 20, hw 19, pm 5, dm 8.

## 2. Contract test (OUTPUT CONTRACT v2)
**PASS — 25/25 checks, 0 failed, 0 warnings.**
Evidence: `reports/evidence/contract_test.json`.
- Importable without side effects; `run_single_replication` seeds `random`/`np.random`/`default_rng`, builds env+resources from `RESOURCE_CAPACITIES` inside the call, runs `env.run(until=SIMULATION_TIME)`, returns one log.
- All 15 resources present at capacity 1; activity/variant vocabulary matches spec; knobs (`ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`) read at call time; no hard-coded observed case ids, no file I/O.

## 3. Metamorphic tests (oracle-free, common random numbers)
**PASS — 4/4 relations.**
Evidence: `reports/evidence/metamorphic_tests.json`.
- MR1 (+1 capacity at bottleneck vgr_1): wait 54.0→20.5 s, flow 1074→603 s (decreased, as required).
- MR2 (ARRIVAL_RATE_SCALE=1.5): cases entered 20.4→28.7, mean WIP 7.96→13.06 (increased, as required).
- MR3 (FAILURES_ENABLED=False): failure rate 0.038→0.0, flow 1074→901 s (not increased).
- MR4 (SIMULATION_TIME×2): cases entered 20.4→33.5 (≈1.6×, ≥1.5×).

Conclusion: the compiled code is logically sound — knobs are honored, resources are wired to the correct concrete names, arrivals are generated (not replayed), and the WF_104/WF_108 `/hbw/store_empty_bucket || /ov/burn` concurrency join is correct. **Remaining gaps are spec decisions, not code errors.**

## 4. Behavioural check vs observed log (30 replications)
**VERDICT: FAIL** (rule: PASS if all |bias| ≤ 20% on the four headline KPIs; FAIL if any > 50%).
Evidence: `reports/evidence/behavioural_check.json`.

| KPI | observed | sim mean | 95% PI | bias % | PI covered |
|---|---|---|---|---|---|
| completed_cases | 3 | 17.0 | [15, 19] | **+466.7** | no |
| flow_time_completed_s | 656.4 | 1227.5 | [935.5, 1549.8] | **+87.0** | no |
| time_in_system_all_s | 660.5 | 1115.0 | [832.0, 1395.2] | **+68.8** | no |
| overlapping_steps_per_case | 1.667 | 0.256 | [0.0, 0.67] | **−84.7** | no |
| cases_entered | 18 | 20.7 | [17.2, 24.3] | +15.2 | yes |
| wip_at_T | 15 | 3.7 | [0, 9] | −75.1 | no |
| failure_rate | 0.042 | 0.042 | [0.024, 0.063] | +1.8 | yes |
| mean_wip | 7.09 | 8.36 | [5.5, 11.4] | +17.8 | yes |
| activity_mape | — | 10.7 | [4.1, 20.0] | — | — |
| variant_jsd | — | 0.149 | [0.079, 0.261] | — | — |
| utilization_mae_pp | — | 8.1 | [5.6, 10.5] | — | — |

Waiting by resource class (observed vs sim, s): hbw 289 vs 51, vgr 26 vs 139, sm 2.7 vs 3.7, ov 6.2 vs 1.9, mm 6.2 vs 0.1, wt 5.5 vs 0.5, hw 3.9 vs 0.3, dm 4.1 vs 0.1.
Distances: cycle_time EMD 578.2 s, arrival EMD 294.6 s, bigram JSD 0.056.

### Findings (plain language)
1. **completed_cases +467% / wip_at_T −75% / flow_time +87% / time_in_system +69% (all headline KPIs outside tolerance).** The model releases ~20.7 cases and finishes ~17 by T, but the observed window has only 18 cases entered, only 3 completed, and 15 still in WIP at T. The system is far more "throughput-y" than observed: cases flow through in ~1115 s vs the observed ~660 s, yet far more of them finish inside the window.
2. **overlapping_steps_per_case −85% (0.256 vs 1.667).** The observed log shows ~1.67 concurrent step-overlaps per case; the model produces only ~0.26. The spec's only intra-case concurrency is the single `/hbw/store_empty_bucket || /ov/burn` pair (WF_104, WF_108, each p=0.0667), which is too rare to explain 1.67 overlaps/case.
3. **Waiting is on the wrong resources.** Observed congestion is at **hbw (289 s)**; the model puts congestion at **vgr (139 s)** and leaves hbw nearly idle (51 s). The hbw priority discipline (`/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`) is implemented, but the observed hbw queue is far deeper than the model reproduces.
4. **variant mix JSD 0.149 > 0.05** and **activity coverage 0.95** (rare branches missing in some replications) — secondary, driven by the small observed sample (n≈18) and the 9-way variant split.

## 5. Attribution of headline KPIs outside tolerance → spec element most likely responsible
The compiler implements the spec exactly, so each gap maps to a spec decision:

- **completed_cases (+467%) & wip_at_T (−75%) & flow_time (+87%) & time_in_system (+69%)** → **`arrivals` (two_regime_bursts) + `window.horizon_s`**. The arrival model (initial burst of 8 + steady-state bursts, mean inter-burst gap 377.5 s, mean burst size 1.57) releases ~20.7 cases over 3183 s, but the observed window contains only 18 cases entered and 15 still in WIP at T (i.e. the observed system was heavily backlogged / slow to drain). The spec's arrival rate is too high relative to the observed in-window throughput, and the spec has **no mechanism to reproduce the observed 15-case WIP backlog at T** (initial_state.wip_at_start=0, cases_in_progress=[]). The observed "3 completed / 15 in WIP" pattern is a window-truncation/backlog effect the spec does not encode.
- **overlapping_steps_per_case (−85%)** → **`variants[].steps[].concurrent_with_previous` + `control_policies.intra_case_concurrency`**. The spec encodes only one concurrent pair (`/hbw/store_empty_bucket || /ov/burn`) on two low-probability variants (WF_104, WF_108, p=0.0667 each). The observed 1.67 overlaps/case implies much broader intra-case parallelism (e.g. VGR transport overlapping the next machine step, or the hbw bucket-return tail running in parallel) that the spec does not model.
- **hbw waiting (obs 289 s vs sim 51 s) / vgr waiting (obs 26 s vs sim 139 s)** → **`control_policies.queue_discipline` + `control_policies.priority_order` (hbw) and the per-step `resources` pinning (vgr_1 vs vgr_2)**. The spec pins the first transport to vgr_2 and all subsequent transports to vgr_1, concentrating load on vgr_1 (util 0.85, the MR1 bottleneck) and creating vgr congestion the observed log does not show; meanwhile the observed hbw backlog (289 s) is not reproduced because the spec's hbw priority order + arrival pattern do not build the observed hbw queue depth.
- **variant_jsd (0.149) / activity_coverage (0.95)** → **`variants[].probability`** (9-way split, several at 0.0667) against a small observed sample (n≈18); rare branches (WF_104/WF_108/WF_109) are under-sampled per replication.

## 6. Deviations from spec
**None.** The model was compiled verbatim from the spec; no parameters, routings, distributions, failure rates, or control policies were altered. All discrepancies above are spec-level decisions (arrival rate / backlog, intra-case concurrency breadth, vgr role-pinning, hbw queue depth), not code errors.
