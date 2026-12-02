# Execution Results — fischertechnik_lab_A / educational-tested-chimpanzee

Model: `reports/simulation/simulation.py` (2411 lines, compiled from the typed spec).
Pipeline run: `compile_spec_to_simulation` → `execute_simulation` → `run_contract_test` → `run_behavioural_check` (30 reps) → `run_metamorphic_tests` (10 reps).

## 1. Simulation execution (`execute_simulation`)
Ran cleanly. 21 cases, 200 event-log rows.

| activity | rows | activity | rows |
|---|---|---|---|
| /dm/cylindrical_drill | 1 | /mm/deburr | 10 |
| /dm/lower | 4 | /mm/drill | 4 |
| /hbw/get_empty_bucket | 8 | /mm/mill | 8 |
| /hbw/store | 2 | /mm/transport_from_to | 1 |
| /hbw/store_empty_bucket | 16 | /ov/burn | 12 |
| /hbw/unload | 21 | /ov/temper | 6 |
| /hw/human_review | 11 | /pm/punch_gill | 2 |
| /pm/punch_recesses | 2 | /pm/punch_ribbing | 2 |
| /sm/sort | 6 | /sm/transport | 11 |
| /vgr/pick_up_and_transport | 57 | /wt/pick_up_and_transport | 16 |

## 2. Contract test (`run_contract_test`)
**PASS — 25/25.** No failures, no warnings.
Evidence: `reports/evidence/contract_test.json`

## 3. Behavioural check (`run_behavioural_check`, 30 replications)
**FAIL** — two headline KPIs outside the 20% tolerance.

| headline KPI | observed | sim mean | bias % | 95% PI covered |
|---|---|---|---|---|
| completed_cases | 3.0 | 3.033 | +1.1% | yes |
| flow_time_completed_s | 656.4 | 705.8 | +7.5% | yes |
| time_in_system_all_s | 660.5 | 520.7 | **−21.2%** | yes |
| overlapping_steps_per_case | 1.667 | 0.0 | **−100.0%** | no |

Supporting KPIs:
- cases_entered: 19.2 (obs 18, +6.7%)
- wip_at_T: 16.17 (obs 15, +7.8%)
- failure_rate: 0.044 (obs 0.042, +6.7%)
- mean_wip: 3.91 (obs 7.09, −44.9%)
- waiting hbw: 41 s (obs 289 s); waiting vgr: 31.9 s (obs 26.4 s)
- release_spacing_median: 78.7 s (obs 2 s)
- variant JSD 0.125; activity coverage 0.948; activity MAPE 13.3%

Findings (from checker):
- overlapping_steps_per_case: sim 0 vs observed 1.67 (−100%) — model lacks intra-case parallelism.
- mean waiting at hbw: sim 41 s vs observed 289 s.
- median case release spacing: sim 79 s vs observed 2 s.
- variant mix JSD 0.125 > 0.05; activity coverage 0.95 (rare branches).
Evidence: `reports/evidence/behavioural_check.json`

## 4. Metamorphic tests (`run_metamorphic_tests`, 10 replications)
**PASS — all 4 relations.**
- MR1 (+1 capacity at bottleneck vgr_1): pass (wait 16.6→12.4, flow 468.9→459.9)
- MR2 (ARRIVAL_RATE_SCALE=1.5): pass (cases 19.6→30.9, wip 3.58→8.14)
- MR3 (FAILURES_ENABLED=False): pass (fail 0.041→0.0, flow 468.9→490.7)
- MR4 (SIMULATION_TIME x2): pass (cases 19.6→37.4)
Evidence: `reports/evidence/metamorphic_tests.json`

## Root-cause analysis — spec elements responsible for out-of-tolerance KPIs

Both failing headline KPIs trace to two **binding spec fields that the deterministic compiler template does not emit code for**. The spec is correct; the compiler template is incomplete.

### GAP 1 — `activities[].pre_service_delay` (drives time_in_system_all_s, hbw waiting, mean_wip)
- Field: `pre_service_delay`, an `empirical_quantiles` distribution (21-point table, mean 143.6 s, p50=46.3 s, p90=823.0 s) present on four activities: `/hbw/get_empty_bucket`, `/hbw/store`, `/hbw/store_empty_bucket`, `/hbw/unload`.
- Spec intent: an extra delay drawn from the quantile table that occurs AFTER the resource request is granted but BEFORE service work begins — it extends the queue_enter → service-start gap (the hbw waiting KPI) without double-counting contention/priority shares.
- Compiler gap: generated `do_step` (simulation.py ~2295–2315) never samples or applies `pre_service_delay`; there is no `psd` sampler dict.
- KPI impact: hbw waiting 41 s vs 289 s; time_in_system_all_s −21.2%; mean_wip −44.9%.

### GAP 2 — `variants[].steps[].concurrent_with_previous` (drives overlapping_steps_per_case)
- Field: `concurrent_with_previous: true` on `/ov/burn` in WF_104 (step index 2) and WF_108 (step index 3); corroborated by `control_policies.intra_case_concurrency` = "/hbw/store_empty_bucket || /ov/burn".
- Spec intent: `/ov/burn` runs IN PARALLEL with the immediately preceding step (`/hbw/store_empty_bucket`).
- Compiler gap: generated `case_process` (simulation.py ~2317–2348) uses a `background` list + `CONCURRENCY_JOIN = "end"`, producing zero measurable overlap.
- KPI impact: overlapping_steps_per_case 0 vs 1.667 (−100%).

## Note on code patching
Per the model-builder role, `simulation.py` is generated deterministically by the compiler from the spec and is not hand-edited. The two gaps above are compiler-template omissions. The fix must be applied to the **compiler template** so it emits code for `pre_service_delay` and `concurrent_with_previous`; a manual patch to the generated file would be discarded on the next compile and would break the spec→code auditability invariant. Once the template is updated, the full pipeline (compile → execute → contract → behavioural → metamorphic) should be re-run.
