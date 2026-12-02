# Execution Results — Fischertechnik Lab C (simulation.py)

Compiled deterministically from `reports/simulation_spec.json` (2502 lines) to
`reports/simulation/simulation.py`. All knobs (`SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`,
`FAILURES_ENABLED`, `RESOURCE_CAPACITIES`) are read at call time inside
`run_single_replication(seed)`; single RNG stream per seed; no file I/O; no
hard-coded observed ids.

## 1. Execution (demo run, seed 1)

Runs cleanly. Output:

```
activity
/dm/drill                       4
/dm/lower                       4
/hbw/get_empty_bucket          15
/hbw/store                     14
/hbw/store_empty_bucket        36
/hbw/unload                    39
/hw/human_review               17
/mm/deburr                     15
/mm/drill                       5
/mm/mill                        9
/mm/transport_from_to          10
/ov/burn                       33
/ov/temper                      7
/pm/punch_gill                  5
/pm/punch_recesses              2
/pm/punch_ribbing               3
/sm/sort                       12
/sm/transport                  21
/vgr/pick_up_and_transport    115
/wt/pick_up_and_transport      32
cases: 35 rows: 398
```

Reproducibility: contract test re-ran seed 1 twice and seed 2 — identical
event logs per seed (check passed).

## 2. Contract test (OUTPUT CONTRACT v2)

**PASS — 26/26 checks, 0 failures.**

- Importable without side effects; required symbols present
  (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`,
  `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`).
- Event-log columns complete incl. `case_arrival`, `queue_enter`; numeric
  times; `operation_end_time >= time:timestamp >= queue_enter`.
- Reproducible per seed (1, 1, 2); resources match `RESOURCE_CAPACITIES`
  (15 machines, capacity 1); activity/variant vocabulary matches spec.
- Static scans clean: no hard-coded observed case ids, no file I/O, no
  import-time knob copies.

Warning (not a failure): spec activity `/dm/cylindrical_drill` never emitted
in seed 1 — see finding F2 below (spec-level).

## 3. Behavioural check (30 replications vs observed log)

**Verdict: FAIL** — rule: PASS if all |bias| <= 20% on
[completed_cases, flow_time_completed_s, time_in_system_all_s,
overlapping_steps_per_case]; FAIL if any > 50%.

| KPI | observed | sim mean | 95% PI | bias % | PI covered |
|---|---|---|---|---|---|
| completed_cases | 13 | 12.8 | [6.7, 20.3] | -1.5 | yes |
| cases_entered | 37 | 38.9 | [26.2, 55.0] | +5.0 | yes |
| wip_at_T | 24 | 26.1 | [17.0, 37.8] | +8.6 | yes |
| flow_time_completed_s | 597.5 | 548.5 | [434.8, 738.2] | -8.2 | yes |
| time_in_system_all_s | 430.6 | 348.2 | [271.8, 451.9] | -19.1 | yes |
| failure_rate | 0.013 | 0.014 | [0.005, 0.026] | +7.0 | yes |
| **overlapping_steps_per_case** | **1.462** | **2.558** | [1.63, 3.27] | **+75.0** | **no** |
| mean_wip | 6.068 | 4.076 | [1.86, 7.39] | -32.8 | yes |
| idle_s | 169.5 | 99.3 | [16.3, 261.5] | -41.4 | yes |
| activity_mape | — | 11.7 | [8.0, 16.9] | — | — |
| activity_coverage | — | 0.933 | [0.89, 0.95] | — | — |
| variant_jsd | — | 0.051 | [0.01, 0.12] | — | — |
| utilization_mae_pp | — | 3.8 | [1.7, 7.0] | — | — |

Waiting by class (s): hbw obs 177.9 vs sim 86.2; wt obs 6.5 vs sim 0.2;
vgr obs 19.4 vs sim 19.7; others small. Release spacing median: obs 1.6 s vs
sim 3.0 s. Distances: cycle-time EMD 78.7 s, arrival EMD 253.1 s, 2-gram JSD
0.102.

### Findings (spec-level — the compiler implements the spec exactly)

- **F1 (headline, +75%): `overlapping_steps_per_case` sim 2.56 vs observed
  1.46.** Most likely responsible spec element:
  `variants[].steps[].concurrent_with_previous` (boolean, applied to every
  case) together with `control_policies.intra_case_concurrency`. The spec
  marks the 4 material pairs as concurrent unconditionally, so every case
  overlaps at every flagged step; the observed log shows overlap in only
  81% of cases, averaging 1.46 overlapping steps per completed case
  (pair counts 17/13/5/4 over 37 cases). The spec has no concurrency
  probability to draw from. Suggested spec change: replace the boolean with
  a per-pair (or per-step) concurrency probability calibrated to the
  observed pair counts (e.g. ~0.4–0.5 per flagged step), or a single
  per-case overlap probability ~0.81 with expected 1.46 overlaps.
- **F2: `/dm/cylindrical_drill` never simulated.** Spec element:
  `variants[WF_1106].early_exit_after` references `/dm/cylindrical_drill`
  (prob 0.4) but WF_1106's `steps` list contains only `/dm/drill` — the
  exit key can never fire and the activity is unreachable. Suggested spec
  change: either add a `/dm/cylindrical_drill` step to WF_1106 or point the
  early-exit key at `/dm/drill`.
- **F3: hbw waiting sim 86 s vs observed 178 s.** Spec element:
  `control_policies.queue_discipline.hbw = "priority"` with
  `priority_order ["/hbw/store_empty_bucket", "/hbw/unload"]`. The priority
  rule (plus the over-concurrency of F1 feeding hbw_2) shortens simulated
  hbw waits by ~half. If the observed 178 s wait must be reproduced, the
  spec's hbw priority rule (or the concurrency feeding it) is the lever.
- **F4 (borderline): variant mix JSD 0.051 > 0.05.** Spec element:
  `variants[].probability` (small-sample estimates, 2–6 cases per variant);
  within noise, no action strictly required.
- **F5 (borderline): `time_in_system_all_s` bias -19.1% (just inside 20%)
  and `mean_wip` -32.8%.** Spec elements: per-variant
  `early_exit_probability` / `early_exit_after_n_steps` (early exits remove
  long-tail cases from the system faster than observed) and the arrival
  `inter_burst_gap` quantile table (arrival EMD 253 s). Secondary to F1.
- **F6 (minor): wt waiting sim 0.2 s vs observed 6.5 s** — wt_1/wt_2 rarely
  contend in the sim; spec element: `arrivals` burst structure / F1
  concurrency timing. Minor.

## 4. Resolved spec ambiguities (compiler choices)

- `parameter_quantity` (4/6/8/10) machine setting: NOT applied as extra
  scaling — activity durations are fitted on observed data and already
  absorb it (documented in code comment).
- Early exit: the triggering step is completed and logged; the case then
  terminates with no further steps.
- Retry: failed attempt logged with `lifecycle:state='failure'`; retry is a
  new row (new activity instance, same case, same step position); failures
  gated on `FAILURES_ENABLED`.
- hbw priority implemented via SimPy `PriorityResource` so
  `/hbw/store_empty_bucket` requests are served before `/hbw/unload`;
  vgr and all other classes FIFO.
- Concurrency: per-case process forks the next step in parallel when
  `concurrent_with_previous` is true; case completion waits for all steps.
- Two-machine activities use the per-step `resources` dict (e.g. WF_102
  step 2: vgr_2 0.6 / vgr_1 0.4).
