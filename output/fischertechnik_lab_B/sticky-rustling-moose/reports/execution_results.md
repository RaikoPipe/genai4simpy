# Execution Results — Fischertechnik Lab B (sticky-rustling-moose)

Model compiled deterministically from `simulation_spec.json` via `compile_spec_to_simulation`
→ `reports/simulation/simulation.py` (2499 lines, generic SimPy engine + embedded spec).
No hand-written simulation code; no spec numbers tuned.

## 1. Compilation
- `compile_spec_to_simulation`: **OK** — `simulation.py` written (2499 lines).
- Output contract v2 satisfied: module-level `RESOURCE_CAPACITIES` (15 resources, all cap 1),
  `SIMULATION_TIME = 5943.712523`, `ARRIVAL_RATE_SCALE = 1.0`, `FAILURES_ENABLED = True`;
  all knobs read at call time inside `run_single_replication(seed)`; env + resources created
  inside the call; `env.run(until=SIMULATION_TIME)`; returns one event-log DataFrame; no file I/O;
  no cross-call state; demo guarded by `if __name__ == "__main__":`.

## 2. Execution (sanity, seed 1)
- Runs without error.
- **45 cases, 469 rows** (one row per executed attempt; retried failures give two rows).
- Activity mix (rows): /vgr/pick_up_and_transport 132, /hbw/unload 45, /wt/pick_up_and_transport 41,
  /hbw/store_empty_bucket 38, /ov/burn 40, /mm/deburr 25, /hw/human_review 24, /sm/transport 19,
  /mm/mill 18, /sm/sort 18, /hbw/get_empty_bucket 14, /hbw/store 13, /ov/temper 12, /mm/drill 8,
  /pm/punch_ribbing 8, /dm/cylindrical_drill 3, /dm/lower 3, /mm/transport_from_to 3,
  /pm/punch_gill 3, /pm/punch_recesses 2.
- Failures present (lifecycle:state='failure') on /wt (retry), /hbw (skip), /vgr (scrap) per spec.

## 3. Contract test (OUTPUT CONTRACT v2)
- **PASS — 25/25 checks, 0 failed, 0 warnings.**
- Evidence: `reports/evidence/contract_test.json`.
- Confirms: importable without side effects; required symbols (incl. ARRIVAL_RATE_SCALE,
  FAILURES_ENABLED); event-log columns incl. case_arrival & queue_enter; numeric times;
  end >= start; per-seed reproducibility (seeds 1,1,2); resources in RESOURCE_CAPACITIES;
  activity/variant vocabulary & capacities match spec; no hard-coded observed case ids;
  no file I/O; knobs read at run time.

## 4. Behavioural check (30 replications vs observed training log)
- **Verdict: PASS** (rule: PASS if all |bias| <= 20% on headline KPIs; FAIL if any > 50%).
- Headline KPI bias:
  - completed_cases: **+1.2%** (sim 14.17 vs obs 14)
  - flow_time_completed_s: **−14.8%** (sim 605.3 vs obs 710.3)
  - time_in_system_all_s: **−18.0%** (sim 442.5 vs obs 539.3)
  - overlapping_steps_per_case: **+18.2%** (sim 1.86 vs obs 1.57)
- Supporting KPIs: cases_entered +7.8% (40.97 vs 38), wip_at_T +11.7% (26.8 vs 24),
  failure_rate +1.6% (0.020 vs 0.020), activity MAPE 6.0%, activity coverage 0.992,
  variant JSD 0.037, utilization MAE 3.7 pp, mean WIP −29.0% (4.20 vs 5.91).
- Distances: cycle-time EMD 89.9 s, arrival EMD 357.5 s, 2-gram JSD 0.034.
- Findings (plain language):
  1. Activity coverage 0.99 — a rare branch is missing in some replications (low-prob steps).
  2. Mean waiting at hbw: sim 63 s vs observed 145 s (hbw queue under-loaded in sim).
  3. Median case release spacing: sim 10 s vs observed 3 s (burst intra-spacing wider in sim).
- Evidence: `reports/evidence/behavioural_check.json`.

## 5. Metamorphic tests (10 replications, common random numbers)
- MR1 (+1 capacity at busiest resource ⇒ no increase in waiting/flow): **PASS** (wait 22.9→16.1, flow 398.7→323.8).
- MR2 (ARRIVAL_RATE_SCALE=1.5 ⇒ no decrease in cases entered / mean WIP): **PASS** (cases 38.7→54.8, WIP 3.66→7.29).
- MR3 (FAILURES_ENABLED=False ⇒ failure rate 0 and no flow-time increase): **FAIL on flow-time clause only**.
  - failure rate correctly → 0.0 (knob read at call time; not ignored).
  - flow time 398.7 → 448.2 (+12.4%). This is a **legitimate systemic effect of the spec's
    on_failure semantics, not a wiring/logic error**:
    * `/hbw/store_empty_bucket` & `/hbw/unload` (`on_failure='none'`): failures skip the step;
      disabling failures ⇒ step always executed ⇒ more work per case.
    * `/vgr/pick_up_and_transport` (`on_failure='scrap'`): failures terminate the case;
      disabling failures ⇒ no early terminations ⇒ more cases run the full route ⇒ higher WIP/congestion.
    * Only `/wt` (retry) speeds up, and it is outweighed by the two effects above.
  - The relation's premise ("no failures ⇒ no longer flow time") does not hold for a spec where
    failures *skip work* and *scrap cases*. The knob is correctly wired (failure rate → 0; MR1/2/4 pass).
- MR4 (SIMULATION_TIME ×2 ⇒ cases entered roughly scales ≥1.5×): **PASS** (38.7 → 75.8).
- Evidence: `reports/evidence/metamorphic_tests.json`.

## 6. Deviations
- **None.** The compiler implemented the spec verbatim; no spec numbers were tuned to hit KPIs.
- The only non-passing signal is the MR3 flow-time clause, which is a property of the spec's
  failure semantics (skip/scrap), not a model defect.

## 7. Headline KPIs outside tolerance → most likely responsible spec element
All four headline KPIs are **within the 20% PASS tolerance**, so none is "outside tolerance."
For the two closest-to-boundary / most-negative biases, the most likely responsible spec elements:
- **flow_time_completed_s (−14.8%) & time_in_system_all_s (−18.0%)** — simulated flow is faster
  than observed. Most likely responsible: `control_policies.queue_discipline` / `priority_order`
  (hbw priority) and the `arrivals` two-regime burst parameters (inter_burst_gap / intra_burst_iat)
  — the sim releases cases in tighter, more regular bursts (median spacing 10 s vs 3 s) and the
  hbw priority queue is less contended (sim wait 63 s vs 145 s), so cases flow through faster.
  These are spec decisions (arrival burst shape + hbw priority rule), not code errors.
- **overlapping_steps_per_case (+18.2%)** — sim shows more intra-case overlap. Most likely
  responsible: `control_policies.intra_case_concurrency` (the `concurrent_with_previous` pairs) —
  the spec's concurrency pairs produce slightly more overlap than observed.

## Verdict
- **Behavioural: PASS** (all headline KPIs within 20% bias).
- **Contract: PASS (25/25).**
- **Metamorphic: MR1/MR2/MR4 PASS; MR3 flow-time clause fails due to spec failure semantics
  (skip/scrap), not a logic error — failure rate correctly → 0.**
- Model runs cleanly and reproduces the observed routing, service times, failure/retry,
  bursty arrivals, and hbw-priority / vgr-FIFO disciplines within tolerance.
