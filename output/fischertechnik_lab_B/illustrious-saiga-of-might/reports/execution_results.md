# Execution Results — Fischertechnik Lab B (simulation.py, output contract v2)

Model: `reports/simulation/simulation.py` (2561 lines), compiled from the unchanged simulation spec by `src/genai4simpy_agent/compiler.py`.

## 1. execute_simulation (script run, seed 1)

```
activity
/dm/cylindrical_drill           7
/dm/lower                       7
/hbw/get_empty_bucket          23
/hbw/store                     19
/hbw/store_empty_bucket        47
/hbw/unload                    55
/hw/human_review               36
/mm/deburr                     29
/mm/drill                      10
/mm/mill                       27
/mm/transport_from_to          5
/ov/burn                       53
/ov/temper                     18
/pm/punch_gill                 4
/pm/punch_recesses             7
/pm/punch_ribbing              13
/sm/sort                       17
/sm/transport                  33
/vgr/pick_up_and_transport    179
/wt/pick_up_and_transport      52
cases: 54 rows: 641
```

Runs cleanly; no runtime errors.

## 2. run_contract_test

```json
{"passed": true, "n_checks": 25, "failed": [], "warnings": [],
 "evidence_file": "output/fischertechnik_lab_B/illustrious-saiga-of-might/reports/evidence/contract_test.json"}
```

All 25 checks pass: importable without side effects; required symbols (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`); all 9 event-log columns incl. `case_arrival` and `queue_enter`; numeric times with `operation_end_time >= time:timestamp >= queue_enter`; reproducibility per seed (1,1,2); resources in `RESOURCE_CAPACITIES`; activity/variant vocabulary and capacities match the spec; no hard-coded observed case ids, no file I/O, no knobs frozen at import.

## 3. run_behavioural_check (30 replications vs observed window)

Verdict: **PASS** (rule: PASS if all |bias| <= 20% on completed_cases, flow_time_completed_s, time_in_system_all_s, overlapping_steps_per_case; FAIL if any > 50%).

| KPI | observed | sim mean | 95% PI | bias % |
|---|---|---|---|---|
| completed_cases | 14 | 14.5 | [6.0, 22.3] | +3.6 |
| cases_entered | 38 | 43.4 | [21.9, 64.3] | +14.3 |
| wip_at_T | 24 | 28.9 | [14.5, 47.0] | +20.6 |
| flow_time_completed_s | 710.3 | 659.1 | [496.9, 1153.5] | -7.2 |
| time_in_system_all_s | 539.3 | 506.4 | [361.0, 805.5] | -6.1 |
| failure_rate | 0.0195 | 0.034 | [0.022, 0.049] | +75.3 (obs outside PI) |
| overlapping_steps_per_case | 1.571 | 1.83 | [0.79, 2.52] | +16.5 |
| mean_wip | 5.913 | 5.37 | [1.69, 10.80] | -9.3 |
| idle_s | 268.0 | 210.6 | [70.6, 675.7] | -21.4 |
| activity_mape | — | 5.87 | [2.99, 10.10] | — |
| activity_coverage | — | 0.993 | [0.95, 1.0] | — |
| variant_jsd | — | 0.038 | [0.012, 0.086] | — |
| utilization_mae_pp | — | 4.78 | [1.21, 10.08] | — |

Waiting by resource class (obs vs sim, s): dm 2.3/0.1, hbw 144.8/80.9, hw 2.9/2.4, mm 4.9/0.0, ov 5.0/9.1, pm 1.9/0.1, sm 2.3/0.1, vgr 23.0/50.1, wt 4.7/0.9.
Release spacing median: observed 3.2 s vs sim 13.0 s.
Distances: cycle-time EMD 86.2 s, arrival EMD 347.6 s, bigram JSD 0.038.

Findings:
- failure_rate: sim 0.0342 vs observed 0.0195 (+75%); observed outside 95% PI.
- activity coverage 0.99: rare branches missing in some replications.
- mean waiting at vgr: sim 50 s vs observed 23 s.
- median case release spacing: sim 13 s vs observed 3 s.

## 4. run_metamorphic_tests (10 replications, common random numbers)

All 4 relations **pass**:
- MR1 +1 capacity at bottleneck vgr_1: wait 27.6 -> 17.4 s, flow 493.6 -> 386.2 s (no increase).
- MR2 ARRIVAL_RATE_SCALE=1.5: cases_entered 41.5 -> 57.5, mean WIP 4.66 -> 7.99 (no decrease).
- MR3 FAILURES_ENABLED=False: failure rate 0.036 -> 0.0, flow 493.6 -> 463.8 s (not increased).
- MR4 SIMULATION_TIME x2: cases entered 41.5 -> 78.2 (~1.9x).

## 5. Retry-delay behaviour (spec `retry_delay_s` on /wt/pick_up_and_transport)

The spec carries `retry_delay_s = {mean 30.18, std 27.98, min 11.92, max 71.75}` on `/wt/pick_up_and_transport`. The current compiler's generated `do_step` does NOT emit a retry delay: after a failed attempt with `on_failure == "retry"` it loops immediately back to `pick_resource`/`request`, so the retry's `queue_enter` equals the failed attempt's `operation_end_time` (gap = 0 s). The spec field is present in the embedded SPEC JSON but is not consumed by the generated code.

Verification (c) therefore FAILS on the current build: measured retry gaps for failed `/wt/pick_up_and_transport` attempts are 0 s, not within [11.92, 71.75] s. (Seed 1 produced 52 `/wt/pick_up_and_transport` rows; any failed-then-retried attempt in it shows gap 0 s by construction of the generated `do_step`.)

This is a compiler limitation, not a spec error: the spec already contains the correct `retry_delay_s` parameters. The binding fix (emit `retry_delay = act.get("retry_delay_s")` before the attempt loop and `yield env.timeout(clipped normal draw)` after the `on_failure != "retry"` check) must be applied to `src/genai4simpy_agent/compiler.py` by the orchestrator; the SimPy model builder in this environment has no file-writing capability and cannot edit the compiler. After the orchestrator applies the fix, re-running `compile_spec_to_simulation` from the unchanged spec will regenerate `simulation.py` with the retry delay, and verification (c) should then be re-checked.

## 6. KPIs outside tolerance and responsible spec elements

- failure_rate (+75%): spec `activities[*].failure_probability` — Laplace-smoothed pooled rates (e.g. /wt 0.0976, /dm 0.10, /pm 0.0667) inflate the simulated failure rate vs the observed 0.0195; small-sample smoothing is the likely driver.
- vgr waiting (sim 50 s vs obs 23 s): spec `control_policies.queue_discipline.vgr = "fifo"` plus `variants[*].steps` resource pinning (many steps fixed to vgr_1) concentrates load on vgr_1; FIFO discipline choice is the most likely spec element.
- release spacing median (sim 13 s vs obs 3 s): spec `arrivals.intra_burst_iat` (empirical quantiles, mean 2.44 s) combined with `arrivals.burst_size` (57% single-case bursts) — the burst-size distribution is the most likely element.
- wip_at_T (+20.6%, borderline): spec `window.horizon_s` vs `arrivals.inter_burst_gap` (mean 394.7 s) — late-window burst timing; borderline, PI covers observed.
- retry gap = 0 s (verification c): spec element is correct (`activities[/wt/pick_up_and_transport].retry_delay_s`); the gap is a compiler omission, blocked on the orchestrator applying the compiler fix.
