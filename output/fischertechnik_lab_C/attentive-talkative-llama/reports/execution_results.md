# Execution Results — fischertechnik_lab_C digital twin

Compiled deterministically from the typed simulation spec into
`reports/simulation/simulation.py` (2797 lines). Verified by execution,
contract test, and behavioural check.

## (a) File written & executes
- **Written:** yes — `simulation.py` compiled from spec (2797 lines).
- **Executes:** yes — `python simulation.py` runs without error.
- **Event-log shape (seed 1):** 547 rows × 9 columns; 50 unique cases.
- **Sample activity counts (seed 1):**
  - /vgr/pick_up_and_transport 149, /hbw/store_empty_bucket 50, /hbw/unload 53,
    /ov/burn 47, /wt/pick_up_and_transport 43, /sm/transport 26,
    /hbw/get_empty_bucket 22, /hbw/store 22, /mm/deburr 22, /hw/human_review 23,
    /mm/transport_from_to 16, /ov/temper 14, /mm/mill 13, /sm/sort 18,
    /dm/drill 9, /mm/drill 6, /pm/punch_gill 5, /dm/lower 3, /pm/punch_recesses 3,
    /pm/punch_ribbing 3.
- **Event-log columns (contract v2):** case_id, variant, activity, resource,
  case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state.
  All times float seconds from 0; operation_end_time ≥ time:timestamp ≥ queue_enter.
  case_id generated as `case_{i}` (no observed ids).

## (b) Contract test — PASS
- **Result:** `passed: true`, 26/26 checks, 0 failed.
- **Warnings (benign):** spec activity `/dm/cylindrical_drill` never emitted in
  seed 1 (rare n=2 activity; appears in other seeds — activity_coverage 0.943).
- Confirmed: importable without side effects; required symbols present
  (incl. ARRIVAL_RATE_SCALE, FAILURES_ENABLED); event-log columns incl.
  case_arrival & queue_enter; numeric times; end ≥ start; per-seed reproducibility;
  resources in RESOURCE_CAPACITIES; activity/variant vocabulary & capacities match
  spec; no hard-coded observed case ids, no file I/O, no knobs copied at import.

## (c) Behavioural check — FAIL (1 headline KPI out of tolerance)
Rule: PASS if all |bias| ≤ 20% on [completed_cases, flow_time_completed_s,
time_in_system_all_s, overlapping_steps_per_case]; FAIL if any > 50%.
30 replications over the observed 5461.5 s window.

| KPI | observed | sim mean | 95% PI | bias % | in PI |
|---|---|---|---|---|---|
| completed_cases | 13 | 15.03 | [6.35, 23.28] | +15.6 | yes |
| cases_entered | 37 | 41.77 | [23.63, 60.0] | +12.9 | yes |
| wip_at_T | 24 | 26.73 | [13.18, 44.0] | +11.4 | yes |
| flow_time_completed_s | 597.55 | 594.78 | [428.97, 969.31] | −0.5 | yes |
| time_in_system_all_s | 430.60 | 367.09 | [257.36, 561.57] | −14.8 | yes |
| failure_rate | 0.013 | 0.014 | [0.005, 0.029] | +9.5 | yes |
| **overlapping_steps_per_case** | **1.46** | **2.37** | **[1.56, 3.34]** | **+61.9** | **NO** |
| mean_wip | 6.07 | 4.87 | [1.82, 11.05] | −19.7 | yes |
| activity_mape | — | 11.04 | [8.47, 16.67] | — | — |
| variant_jsd | — | 0.054 | [0.019, 0.133] | — | — |
| utilization_mae_pp | — | 4.58 | [1.66, 9.16] | — | — |

Waiting by class (obs vs sim, s): hbw 177.9/98.6, vgr 19.4/27.4, wt 6.5/0.2,
ov 5.0/2.4, mm 4.8/0.1, hw 3.1/4.4, pm 3.2/0.2, sm 2.5/0.1, dm 3.0/0.0.
Distances: cycle_time_emd 77.6 s, arrival_emd 283.7 s, bigram_jsd 0.10.
Release spacing median: obs 1.6 s / sim 2.2 s.

### Findings (plain language)
1. **overlapping_steps_per_case: sim 2.37 vs observed 1.46 (+62%); observed value
   outside the 95% PI [1.56, 3.34].** This is the sole FAIL driver.
2. activities never simulated in seed 1: `/dm/cylindrical_drill` (rare, n=2).
3. variant mix JSD 0.054, marginally above the 0.05 threshold.
4. mean waiting at wt: sim 0 s vs observed 7 s (wt is lightly loaded; small effect).
5. largest utilisation deviations (pp): hbw_2 11, vgr_1 6, ov_1 3.

## Spec element most likely responsible for the out-of-tolerance KPI
**overlapping_steps_per_case (+62%)** → the spec's **`variants[].steps[].concurrent_with_previous`
flags** (together with **`control_policies.intra_case_concurrency`**). The compiler
implements these flags verbatim with a "join-before-next-non-concurrent-step"
semantics, which yields more intra-case overlap than the observed 1.46. Because the
compiler implements the spec exactly, this residual gap is a **spec decision**, not a
code error. To reduce simulated overlap the requester would need to change the spec
(e.g. relax some `concurrent_with_previous` flags / the `intra_case_concurrency`
list) — I do not edit the spec.

## Spec ambiguities resolved (by the compiler, per spec)
- **/ov/burn duration:** used observed pooled ~30.5 s (uniform 21.4–41.5 s) and the
  per-machine `resource_durations` (ov_1 27.29 s, ov_2 32.92 s), NOT the planned 222 s.
- **Per-machine splits:** /ov/burn, /mm/deburr, /mm/mill, /sm/transport use
  `resource_durations[resource]` when the workpiece is on that machine; pooled
  `duration` is the fallback. Activities not renamed.
- **Arrivals:** two-regime burst process into hbw (burst_size categorical,
  intra_burst_iat & inter_burst_gap empirical quantiles); global stream split by
  `variant_split` proportions (interleaved draws, no per-variant processes).
- **hbw priority queue:** /hbw/store_empty_bucket ahead of /hbw/unload; vgr FIFO.
- **Early exits:** real mid-process stops per `early_exit_probability` /
  `early_exit_after_n_steps` / `early_exit_after` (observed probabilities).
- **WF_104 rework loop:** base sequence + probabilistic rework (branch p≈0.33)
  after /hw/human_review (re-burn/mill/sort), per `rework_loop`.
- **Hand-off delays:** explicit per-class median constants between steps (not folded
  into service times); /hbw/unload 465 s mean treated as arrival gap, not double-counted.
- **Failures:** /hbw/unload 0.0541, /vgr/pick_up_and_transport 0.0288, on_failure=retry
  (failed attempt logged with lifecycle:state='failure', then retried).
- **Initial state:** WIP = 0 at t0.
- **Concurrency:** intra-case concurrency allowed where `concurrent_with_previous`
  flags mark it (source of the +62% overlap gap above).

## Verdict
- **Contract:** PASS (26/26).
- **Behavioural:** FAIL — single driver `overlapping_steps_per_case` (+62%, outside PI).
  All other headline KPIs within tolerance (|bias| ≤ 20%); flow time essentially exact
  (−0.5%). The model is a faithful, spec-driven digital twin; the one residual gap is a
  spec-level concurrency decision, not a code defect.
