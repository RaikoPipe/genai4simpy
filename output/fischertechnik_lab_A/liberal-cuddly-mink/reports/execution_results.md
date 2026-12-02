# Execution Results — fischertechnik_lab_A / liberal-cuddly-mink

## 1. Contract test (OUTPUT CONTRACT v2)
- **Result: PASS** — 25/25 checks passed, 0 failed, 0 warnings.
- Evidence: `reports/evidence/contract_test.json`
- `run_single_replication` importable without side effects; seeds 1,1,2 reproducible; all required symbols present (`RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`); event-log columns complete; resources within capacities; activity/variant vocabulary matches spec; no hard-coded observed case ids, no file I/O.

## 2. Simulation execution
- `execute_simulation` ran cleanly (default seed): 24 cases, 310 event rows.
- Activity counts (rows): /vgr/pick_up_and_transport 97, /hbw/store_empty_bucket 24, /hbw/unload 22, /hbw/get_empty_bucket 20, /hw/human_review 19, /ov/burn 18, /sm/transport 15, /hbw/store 12, /mm/deburr 12, /sm/sort 10, /mm/drill 8, /mm/mill 7, /wt/pick_up_and_transport 24, /dm/lower 4, /ov/temper 4, /dm/cylindrical_drill 3, /mm/transport_from_to 3, /pm/punch_gill 3, /pm/punch_ribbing 3, /pm/punch_recesses 2.

## 3. Behavioural check (30 replications vs observed log, 3183.2 s window)
- **Verdict: FAIL** — rule: PASS if all |bias| ≤ 20% on headline KPIs, FAIL if any > 50%.
- Headline KPIs (observed vs sim mean, bias %):
  | KPI | observed | sim mean | 95% PI | bias % |
  |---|---|---|---|---|
  | completed_cases | 3 | 14.23 | [10.45, 17.28] | **+374.4** |
  | flow_time_completed_s | 656.4 | 1502.4 | [1129.6, 1730.2] | **+128.9** |
  | time_in_system_all_s | 660.5 | 1276.8 | [1046.7, 1478.0] | **+93.3** |
  | overlapping_steps_per_case | 1.667 | 0.312 | [0, 1.025] | **−81.3** |
  | cases_entered | 18 | 22.63 | [17.45, 28.28] | +25.7 (PI covers) |
  | wip_at_T | 15 | 8.40 | [1.45, 18.0] | −44.0 (PI covers) |
  | mean_wip | 7.09 | 10.26 | [6.75, 13.06] | +44.6 (PI covers) |
  | failure_rate | 0.042 | 0.047 | [0.029, 0.063] | +12.3 (PI covers) |
- Waiting by resource class (observed vs sim, s): hbw **289.0 vs 54.6**, vgr **26.4 vs 184.6**, wt 5.5 vs 0.6, mm 6.2 vs 0.1, ov 6.2 vs 1.5, dm 4.1 vs 0.1, hw 3.9 vs 0.4, pm 3.2 vs 0.1, sm 2.7 vs 3.0.
- Other: idle_s 261.1 vs 996.2 (+281%); activity MAPE 8.1%; activity coverage 0.97; variant JSD 0.113; utilization MAE 8.9 pp; release spacing median 2.0 vs 1.7 s; cycle-time EMD 834.8 s; arrival EMD 270.5 s; bigram JSD 0.063.
- Evidence: `reports/evidence/behavioural_check.json`

## 4. Metamorphic tests (10 replications, common random numbers)
- **Result: PASS** — all 4 relations hold:
  - MR1: +1 capacity at vgr_1 (util 0.89) → wait 74.5→22.7 s, flow 1269.8→661.0 s (decreased, as required).
  - MR2: ARRIVAL_RATE_SCALE=1.5 → cases entered 22.4→29.4, mean WIP 10.32→13.63 (increased).
  - MR3: FAILURES_ENABLED=False → failure rate 0.041→0.0, flow 1269.8→1158.6 s (not increased).
  - MR4: SIMULATION_TIME×2 → cases entered 22.4→35.1 (≥1.5×).
- Evidence: `reports/evidence/metamorphic_tests.json`

## 5. Diagnosis of headline gaps (spec-level, not code errors)
The compiler implements the spec exactly; the four failing KPIs trace to these spec decisions:

1. **completed_cases (obs 3 vs sim 14.2)** — `window.horizon_s = 3183.2` with `arrivals.model = two_regime_bursts` (initial burst of 8 + 6 further bursts, mean gap 377.5 s) releases 18–23 cases into a line whose per-case route is 13–18 steps of ~30–50 s each. The observed log is a **truncated window**: only 3 of 18 entered cases reach the terminal activity `/hbw/store` inside the window; the other 15 are right-censored mid-process (spec `assumptions`: "all 12 interior-incomplete cases stop mid-process ... consistent with truncation"). The spec models every case as running its full route to completion, so the sim completes ~14 cases in the same horizon. The spec has no mechanism to reproduce the observed low completion count (no WIP cap, `release_rule: open`, `early_exit_probability: 0.0` for all variants).
2. **flow_time_completed_s (obs 656 vs sim 1502)** — the 3 observed completions are the *fast* cases that happened to finish inside the window (survivorship bias); the sim's completed-case flow time includes full queueing at the congested vgr/hbw resources under 18+ concurrent cases. Driven by the same truncation + open-release spec decisions above, plus `control_policies.queue_discipline` (hbw priority, vgr FIFO) and per-activity duration fits.
3. **time_in_system_all_s (obs 660 vs sim 1277)** — same root cause: observed "all cases" includes 15 censored cases whose in-system time is cut off at the window end; the sim counts full lifetimes.
4. **overlapping_steps_per_case (obs 1.67 vs sim 0.31)** — `control_policies.intra_case_concurrency` models only `/hbw/store_empty_bucket || /ov/burn` (WF_104/WF_108, `concurrent_with_previous: true` on `/ov/burn` in those two variants). The observed 1.67 overlaps/case implies additional intra-case parallelism not present in the spec (e.g., VGR transport overlapping other steps, or the burn/store_empty_bucket overlap being more frequent/longer than the 4 observed cases suggest).
5. **Waiting inversion (hbw obs 289 s vs sim 55 s; vgr obs 26 s vs sim 185 s)** — in the sim, vgr_1 is the bottleneck (util 0.89 per MR1; 5–7 vgr steps per case, all on vgr_1 after the first). In the observed data the long waits sit at hbw, consistent with the spec's `priority_order` for hbw (store > store_empty_bucket > get_empty_bucket > unload) starving lower-priority hbw activities while the line is congested — but the sim's arrival/concurrency structure does not reproduce that congestion pattern.

## 6. Verdict
- Contract: **PASS (25/25)**.
- Metamorphic: **PASS (4/4)**.
- Behavioural: **FAIL** — 4 headline KPIs outside tolerance (completed_cases +374%, flow_time +129%, time_in_system +93%, overlapping_steps −81%). Root causes are spec-level: truncated-window completions not modelled (open release, no WIP cap, no early exit, full routes to terminal activity) and insufficient intra-case concurrency (only store_empty_bucket||burn).
