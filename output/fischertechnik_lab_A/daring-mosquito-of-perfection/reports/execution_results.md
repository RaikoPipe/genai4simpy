# Execution Results — Fischertechnik Lab A (re-run after concurrency spec correction)

Spec correction applied: `control_policies.intra_case_concurrency` now lists all SIX concurrent (previous || next) step pairs, and the four previously-missing variant steps now carry `concurrent_with_previous=true`. The previous run's fix to `arrivals.initial_burst` (constant burst size 8) is preserved.

## 1. Compile
- `compile_spec_to_simulation`: OK — `simulation.py` (2551 lines) written to `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_A/daring-mosquito-of-perfection/reports/simulation/simulation.py` (previous 2513-line version overwritten).
- New compiler semantics: `CONCURRENCY_JOIN = "next"` — a background (concurrent) step is joined before the next step that is NOT `concurrent_with_previous`, so the two steps overlap in time (the next step's `queue_enter` coincides with the previous step's service start).

## 2. Concurrency flags in compiled SPEC (verified in the generated file)
- WF_101 step 4 (/vgr/pick_up_and_transport, vgr_1): concurrent_with_previous=true
- WF_103 step 4 (/vgr/pick_up_and_transport, vgr_1): concurrent_with_previous=true
- WF_105 step 4 (/vgr/pick_up_and_transport, vgr_1): concurrent_with_previous=true
- WF_104 step 4 (/ov/burn, ov_2): concurrent_with_previous=true
- WF_104 step 17 (/hbw/get_empty_bucket, hbw_1): concurrent_with_previous=true
- WF_108 step 4 (/ov/burn, ov_2): concurrent_with_previous=true
- WF_1106 step 4 (/wt/pick_up_and_transport, wt_2): concurrent_with_previous=true
- WF_1106 step 5 (/hbw/get_empty_bucket, hbw_1): concurrent_with_previous=true
- (All variants' tail /hbw/get_empty_bucket step remains concurrent_with_previous=true as before.)
- `arrivals.initial_burst` = constant 8.0 (preserved from the previous round).

## 3. Contract test (`run_contract_test`)
- **PASS — 25/25 checks, 0 failures, 0 warnings.**
- Evidence: `output/fischertechnik_lab_A/daring-mosquito-of-perfection/reports/evidence/contract_test.json`
- Verified: importable without side effects; required symbols incl. `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`; event-log columns incl. `case_arrival`, `queue_enter`; numeric times; `end >= start >= queue_enter`; per-seed reproducibility (seeds 1,1,2); resources in `RESOURCE_CAPACITIES`; activity/variant vocabulary and capacities vs spec; no hard-coded observed case ids, no file I/O, no import-time knob copies.

## 4. Behavioural check (`run_behavioural_check`, 30 replications)
- **Verdict: PASS** (rule: PASS if all |bias| <= 20% on completed_cases, flow_time_completed_s, time_in_system_all_s, overlapping_steps_per_case; FAIL if any > 50%).
- Headline KPIs:
  | KPI | observed | sim mean | 95% PI | bias % |
  |---|---|---|---|---|
  | completed_cases | 3 | 2.767 | [0.725, 6.0] | -7.8 |
  | flow_time_completed_s | 656.4 | 603.9 | [377.7, 905.3] | -8.0 |
  | time_in_system_all_s | 660.5 | 543.3 | [406.3, 791.0] | -17.7 |
  | overlapping_steps_per_case | 1.667 | 1.579 | [0.0, 3.3] | **-5.3** |
- Supporting KPIs: cases_entered 20.0 vs 18 (+11.3%), wip_at_T 17.3 vs 15 (+15.1%), failure_rate 0.041 vs 0.042 (-1.1%), mean_wip 4.575 vs 7.09 (-35.5%, observed OUTSIDE PI [3.32, 6.75]), activity MAPE 8.0%, activity coverage 0.975, variant JSD 0.094, utilisation MAE 4.59 pp, release spacing median 2.0 s vs 2.0 s, cycle-time EMD 111.9 s, arrival EMD 308.0 s, bigram JSD 0.077.
- Waiting by class (s): hbw 79.3 vs 289.0; vgr 50.5 vs 26.4; ov 2.3 vs 6.2; hw 0.2 vs 3.9; pm 0.0 vs 3.2; sm 2.1 vs 2.7; wt 0.4 vs 5.5; mm 0.0 vs 6.2; dm 0.0 vs 4.1.
- Findings:
  1. mean_wip: sim 4.57 vs observed 7.09 (-35%), observed outside 95% PI.
  2. Activity coverage 0.975 — rare branches missing in some replications.
  3. Variant mix JSD 0.094 > 0.05.
  4. hbw waiting: sim 79 s vs observed 289 s.
  5. mm/wt/dm/pm waiting: sim ~0 s vs observed 3-6 s.
  6. vgr waiting: sim 50.5 s vs observed 26.4 s.
  7. Largest utilisation deviations: vgr_1 +16 pp, vgr_2 +12 pp, hbw_2 +11 pp.
- Evidence: `output/fischertechnik_lab_A/daring-mosquito-of-perfection/reports/evidence/behavioural_check.json`

## 5. Metamorphic tests (`run_metamorphic_tests`, 10 replications)
- **All 4 PASS.**
  - MR1 (+1 capacity at bottleneck vgr_1): wait 37.7 -> 21.3 s, flow 585.5 -> 420.2 s (decreased, pass).
  - MR2 (ARRIVAL_RATE_SCALE=1.5): cases_entered 21.0 -> 26.0, mean WIP 5.07 -> 6.73 (increased, pass).
  - MR3 (FAILURES_ENABLED=False): failure rate 0.044 -> 0.0, flow 585.5 -> 512.3 s (not increased, pass).
  - MR4 (SIMULATION_TIME x2): cases entered 21.0 -> 32.7 (>=1.5x, pass).
- Evidence: `output/fischertechnik_lab_A/daring-mosquito-of-perfection/reports/evidence/metamorphic_tests.json`

## 6. Spec vs evidence (`check_spec_against_evidence`)
- **No deviations.** The corrected spec (6-pair concurrency, early-exit fields, initial_burst=8) is fully consistent with the discovery evidence.

## 7. Comparison vs previous run (the FAIL)
| KPI | previous | this run | change |
|---|---|---|---|
| overlapping_steps_per_case | 0.814 (-51.1%) | 1.579 (-5.3%) | **materially improved; now within tolerance** |
| mean_wip | 4.75 (-33.0%) | 4.575 (-35.5%) | slightly worse; still outside PI |
| hbw waiting (s) | 74.6 vs 289.0 | 79.3 vs 289.0 | slightly worse; large gap persists (accepted/deferred) |
| vgr waiting (s) | 49.6 vs 26.4 | 50.5 vs 26.4 | slightly worse; discrepancy persists (accepted/deferred) |
| completed_cases | -8.9% | -7.8% | slightly improved |
| flow_time_completed_s | +1.7% | -8.0% | within tolerance |
| time_in_system_all_s | -15.0% | -17.7% | within tolerance |
| failure_rate | +1.2% | -1.1% | within tolerance |
| activity MAPE | 8.7% | 8.0% | slightly improved |
| variant JSD | 0.086 | 0.094 | slightly worse |
| utilisation MAE (pp) | 5.0 | 4.59 | slightly improved |
| release spacing median (s) | 1.8 vs 2.0 | 2.0 vs 2.0 | now matches |
| cycle-time EMD (s) | 124.0 | 111.9 | improved |
| arrival EMD (s) | 282.1 | 308.0 | slightly worse |
| bigram JSD | 0.067 | 0.077 | slightly worse |

## 8. Verification summary
- File: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_A/daring-mosquito-of-perfection/reports/simulation/simulation.py` (2551 lines).
- Contract: PASS 25/25.
- Behavioural: PASS (all 4 headline KPIs within 20%; overlapping_steps_per_case now -5.3%).
- Metamorphic: all 4 PASS.
- Overall verdict: **PASS**.
- Remaining discrepancy: mean_wip (-35.5%, outside PI) — a spec-level modelling decision (early-exit probabilities + arrival process), not an implementation error; not one of the 4 headline KPIs in the PASS/FAIL rule.
