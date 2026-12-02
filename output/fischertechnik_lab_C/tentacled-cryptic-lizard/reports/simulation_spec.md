# Simulation specification (generated from simulation_spec.json — do not edit)

## Window
t0 2021-07-01T18:48:23.227456+00:00 · horizon 5462 s · first /hbw/unload · terminal /hbw/store

## Resources
| Resource | Class | Capacity |
|---|---|---|
| dm_2 | dm | 1 |
| hbw_1 | hbw | 1 |
| hbw_2 | hbw | 1 |
| hw_1 | hw | 1 |
| mm_1 | mm | 1 |
| mm_2 | mm | 1 |
| ov_1 | ov | 1 |
| ov_2 | ov | 1 |
| pm_1 | pm | 1 |
| sm_1 | sm | 1 |
| sm_2 | sm | 1 |
| vgr_1 | vgr | 1 |
| vgr_2 | vgr | 1 |
| wt_1 | wt | 1 |
| wt_2 | wt | 1 |

## Activities
| Activity | Resources | Service time | P(failure) |
|---|---|---|---|
| /dm/cylindrical_drill | dm_2 | triang(c=0.5, loc=39.08, scale=7.75) (mean 42.95; n=2; src fit_activity_durations) | 0.000 |
| /dm/drill | dm_2 | triang(c=0.3658, loc=15.81, scale=26.14) (mean 27.13; n=4; src fit_activity_durations) | 0.000 |
| /dm/lower | dm_2 | triang(c=0.9688, loc=13.83, scale=0.016) (mean 13.84; n=4; src fit_activity_durations) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | empirical quantiles [33 … 36.7 … 48.1] (mean 38.38; n=14; src fit_activity_durations) | 0.000 |
| /hbw/store | hbw_1 | empirical quantiles [30.7 … 39.3 … 40.2] (mean 37.2; n=13; src fit_activity_durations) | 0.000 |
| /hbw/store_empty_bucket | hbw_2 | uniform(loc=31.73, scale=12.3) (mean 37.01; n=34; src fit_activity_durations) | 0.000 |
| /hbw/unload | hbw_2 | triang(c=1e-06, loc=31.59, scale=21.13) (mean 38.25; n=35; src fit_activity_durations) | 0.000 |
| /hw/human_review | hw_1 | empirical quantiles [0.328 … 27.1 … 185] (mean 46.81; n=15; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | empirical quantiles [13.8 … 14.2 … 66.6] (mean 17.05; n=19; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_2 | triang(c=0.3566, loc=5.078, scale=27.12) (mean 13.71; n=8; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | empirical quantiles [5.08 … 6.11 … 14.5] (mean 8.713; n=11; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_1, mm_2 | triang(c=0.752, loc=12.2, scale=0.25) (mean 12.35; n=3; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | uniform(loc=21.42, scale=20.11) (mean 30.45; n=32; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | triang(c=0.07038, loc=51.44, scale=1.563) (mean 51.72; n=8; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | triang(c=0.9102, loc=23.86, scale=3.829) (mean 26.56; n=4; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.5, loc=23.67, scale=0.157) (mean 23.75; n=2; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.5, loc=23.34, scale=0.453) (mean 23.57; n=2; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1, sm_2 | empirical quantiles [8.58 … 10.8 … 21.3] (mean 11.78; n=13; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | empirical quantiles [14.2 … 15 … 58.3] (mean 18.92; n=19; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | triang(c=0.9767, loc=4.833, scale=47.72) (mean 36.27; n=101; src fit_activity_durations) | 0.000 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [25.8 … 29.1 … 29.5] (mean 27.71; n=29; src fit_activity_durations) | 0.000 |

## Variants
### WF_101 — p=0.108, early exit p=0.50
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /ov/temper [ov_1 100%]
7. /wt/pick_up_and_transport [wt_1 100%]
8. /mm/mill [mm_1 100%]
9. /mm/deburr [mm_1 100%]
10. /sm/sort [sm_1 100%]
11. /vgr/pick_up_and_transport [vgr_1 100%]
12. /hw/human_review [hw_1 100%]
13. /hbw/get_empty_bucket [hbw_1 100%]
14. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
15. /vgr/pick_up_and_transport [vgr_1 100%]
16. /hbw/store [hbw_1 100%]

### WF_102 — p=0.135, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 60%, vgr_1 40%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous
5. /wt/pick_up_and_transport [wt_2 100%]
6. /mm/drill [mm_2 100%]
7. /sm/transport [sm_2 100%]
8. /dm/lower [dm_2 100%]
9. /vgr/pick_up_and_transport [vgr_1 100%]
10. /hw/human_review [hw_1 100%]
11. /hbw/get_empty_bucket [hbw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

### WF_103 — p=0.135, early exit p=0.33
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /ov/temper [ov_1 100%]
7. /wt/pick_up_and_transport [wt_1 100%]
8. /mm/mill [mm_1 100%]
9. /mm/deburr [mm_1 100%]
10. /sm/transport [sm_1 100%]
11. /pm/punch_recesses [pm_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hw/human_review [hw_1 100%]
14. /hbw/get_empty_bucket [hbw_1 100%]
15. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

### WF_104 — p=0.081, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous
5. /wt/pick_up_and_transport [wt_2 100%]
6. /sm/sort [sm_2 100%]
7. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
8. /vgr/pick_up_and_transport [vgr_1 100%]
9. /wt/pick_up_and_transport [wt_1 100%]
10. /mm/deburr [mm_1 100%]
11. /sm/transport [sm_1 100%]
12. /pm/punch_gill [pm_1 100%]
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hw/human_review [hw_1 100%]
15. /vgr/pick_up_and_transport [vgr_2 100%]
16. /hbw/store_empty_bucket [hbw_2 100%]
17. /ov/burn [ov_2 100%] ∥ concurrent with previous
18. /wt/pick_up_and_transport [wt_2 100%]
19. /mm/mill [mm_2 100%]
20. /sm/sort [sm_2 100%]
21. /vgr/pick_up_and_transport [vgr_2 100%]
22. /vgr/pick_up_and_transport [vgr_1 100%]
23. /vgr/pick_up_and_transport [vgr_1 100%]

### WF_105 — p=0.108, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /wt/pick_up_and_transport [wt_1 100%]
7. /mm/deburr [mm_1 100%]
8. /sm/sort [sm_1 100%]
9. /vgr/pick_up_and_transport [vgr_1 100%]
10. /hw/human_review [hw_1 100%]
11. /vgr/pick_up_and_transport [vgr_1 100%]
12. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
13. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
14. /hbw/store [hbw_1 100%]

### WF_108 — p=0.081, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous
5. /wt/pick_up_and_transport [wt_2 100%]
6. /mm/drill [mm_2 100%]
7. /mm/deburr [mm_2 100%]
8. /sm/sort [sm_2 100%]
9. /vgr/pick_up_and_transport [vgr_2 100%]
10. /vgr/pick_up_and_transport [vgr_1 100%]
11. /hw/human_review [hw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
14. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
15. /hbw/store [hbw_1 100%]

### WF_109 — p=0.081, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /ov/temper [ov_1 100%]
7. /wt/pick_up_and_transport [wt_1 100%]
8. /mm/mill [mm_1 100%]
9. /mm/deburr [mm_1 100%]
10. /sm/transport [sm_1 100%]
11. /pm/punch_ribbing [pm_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hw/human_review [hw_1 100%]
14. /hbw/get_empty_bucket [hbw_1 100%]
15. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

### WF_1106 — p=0.162, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous
5. /wt/pick_up_and_transport [wt_2 100%]
6. /mm/transport_from_to [mm_2 100%]
7. /sm/transport [sm_2 100%]
8. /dm/drill [dm_2 100%]
9. /vgr/pick_up_and_transport [vgr_1 100%]
10. /hw/human_review [hw_1 100%]
11. /vgr/pick_up_and_transport [vgr_1 100%]
12. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
13. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
14. /hbw/store [hbw_1 100%]

### WF_1107 — p=0.108, early exit p=0.33
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /mm/transport_from_to [mm_1 100%]
7. /sm/transport [sm_1 100%]
8. /pm/punch_gill [pm_1 100%]
9. /vgr/pick_up_and_transport [vgr_1 100%]
10. /hw/human_review [hw_1 100%]
11. /hbw/get_empty_bucket [hbw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

## Arrivals
model: **two_regime_bursts**
- burst_size: categorical 1:0.33, 2:0.25, 3:0.08, 5:0.25, 9:0.08 (mean 3.083; n=12; src extract_inter_arrival_times)
- intra_burst_iat: empirical quantiles [0.51 … 1.08 … 16.2] (mean 1.974; n=25; src extract_inter_arrival_times)
- inter_burst_gap: empirical quantiles [33.3 … 417 … 989] (mean 418.8; n=11; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/get_empty_bucket || /vgr/pick_up_and_transport; /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket

## Assumptions
- Two parallel production lines (tracks): line-1 = ov_1/mm_1/wt_1/sm_1, line-2 = ov_2/mm_2/wt_2/sm_2, each a separate capacity-1 pool. A case is assigned to one line for its machining block (WF_101/103/105/109/1107 -> line 1; WF_102/104/108/1106 -> line 2) and the line is consistent within a case's machining steps.
- vgr and hbw are SHARED at the exchange point (not per-track): vgr_2 performs the initial pick-up from hbw_2 (raw-material side) for every case, vgr_1 performs all subsequent transports (line-1 side / finishing); hbw_2 = raw-material warehouse (unload, store_empty_bucket), hbw_1 = finished-goods warehouse (get_empty_bucket, store). Confirmed from data: hbw_1 only ever does get_empty_bucket/store, hbw_2 only ever does unload/store_empty_bucket.
- pm (punch) and hw (human review) are shop-floor-1 only, single instance (pm_1, hw_1); dm (drill-mill) is shop-floor-2 only, single instance (dm_2). All 15 resources have capacity 1.
- hbw queue is NOT FIFO: test_dispatching_rules rejects FIFO (50.8% agreement) and case_age / activity_priority both reach 100%. Modelled as a priority queue with order [/hbw/store_empty_bucket, /hbw/unload] (the short bucket-return step preempts the long unload). vgr queue is FIFO (100% agreement).
- Release control is OPEN with bursty arrivals (no WIP cap, not completion-triggered): 12 bursts of mean size 3.08, burst IAT mean 1.97 s, gap IAT mean 418.8 s; max WIP 9, time-avg WIP 6.07. Burst/gap parameters are arrival-distribution inputs (out of scope for topology).
- Intra-case concurrency is material (1.05 overlapping steps/case, 81% of cases): the next step is requested before the previous releases its resource. Modelled concurrent (previous,next) pairs: (store_empty_bucket, ov/burn), (store_empty_bucket, vgr/pick_up_and_transport), (vgr/pick_up_and_transport, hbw/get_empty_bucket), (hbw/get_empty_bucket, vgr/pick_up_and_transport).
- Early exits (scrap) are modelled ONLY for cases whose last observed activity ends in lifecycle:state=failure, per the context-file decision. Real scrap: WF_101 0.5 (2/4, at /hbw/unload, 'workpiece not in HBW'), WF_103 0.333 (1/3, at /vgr, NFC mismatch), WF_1107 0.333 (1/3, at /vgr, NFC mismatch); all other variants 0. The 19 incomplete cases that end on a SUCCESS state are treated as missing data (dropped from routing/variant-mix estimation), NOT as early exits. This overrides the tool's default early-exit probabilities, which counted all incomplete cases as early exits.
- WF_104 is a quality rework loop: after /hw/human_review the case is reprocessed (re-burn -> mill -> sort) before finishing. Modelled as a genuine rework cycle in the main sequence, not an early exit. WF_104 has no complete case in the window, so its main_sequence is the longest observed (partial) sequence.
- WF_1106 is a single process model with conditional routing (drill vs cylindrical_drill, with/without wt and mm/transport_from_to); the main sequence is the complete-case sequence and the alternatives are captured by the per-step resource/step-presence evidence.
- Initial WIP at window start is 0 (no left-censored cases); the simulation starts empty. No observed case ids or timestamps are used as model inputs.
- Service time = operation_end_time - time:timestamp on `start` rows only (queueing excluded by construction). Fitted on the 374 success-ending instances; the 5 failed instances (3x /vgr NFC mismatch, 2x /hbw/unload missing workpiece, incl. the 0.03 s unload) are excluded from service-time fitting. Completed steps of the 19 success-ending incomplete cases and of the 4 scrap cases (before the failing step) are kept.
- Per-resource service times differ for the 8 multi-resource activities, but the spec keeps the POOLED per-activity distribution (the activities schema has no per-resource duration field). Key per-resource means (s, n): /vgr vgr_1 34.2 (65, bimodal: short ~11-26 s + long ~38-52 s) vs vgr_2 40.0 (36, tight 30-46 s); /ov/burn ov_1 27.3 (14) vs ov_2 32.9 (18); /mm/mill mm_1 5.5 (7) vs mm_2 14.3 (4, COLLAPSED n<5); /mm/deburr mm_1 18.1 (14, incl. 66.6 s outlier) vs mm_2 14.2 (5); /mm/transport_from_to mm_1 12.4 (1, COLLAPSED) vs mm_2 12.3 (2, COLLAPSED); /wt wt_1 26.0 (14) vs wt_2 29.3 (15); /sm/sort sm_1 12.5 (6) vs sm_2 11.1 (7); /sm/transport sm_1 23.6 (9, incl. 58.3 s outlier) vs sm_2 14.7 (10). Cells with n<5 (/mm/mill|mm_2, /mm/transport_from_to|mm_1, /mm/transport_from_to|mm_2) are collapsed into the per-activity estimate and flagged. The pooled /mm/mill table is a ~7:4 mixture of the ~5.5 s (mm_1) and ~14.3 s (mm_2) modes.
- 2 zero-duration /hw/human_review instances (WF_1106_16, WF_102_28; start-row operation_end_time == start timestamp = 0.000 s, while the complete row is ~1.3 s later) are data artifacts and were excluded by the fitter; n=15 used for the human_review fit.
- /ov/burn service time is fitted to OBSERVED durations only (mean 30.45 s, n=32), NOT the planned_operation_time (222 s) - the model is a digital twin of actual behavior.
- Activity-level failure_probability is 0.0 for all activities: the 5 observed failed instances are modeled at the variant level via early_exit_probability (WF_101 0.5, WF_103 0.333, WF_1107 0.333), not as activity-level failures/retries. The single transient /vgr failure (WF_104_17, continues after failure) is not modeled (1/104, negligible).

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-21T18:46:04.543268+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-21T19:55:41.153863+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-21T19:55:41.200567+00:00 |
| variants | topology-analysis-agent | 2026-10-21T20:22:43.842914+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-21T19:55:41.243711+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-21T19:55:41.267392+00:00 |
| assumptions | durations-processing-times-agent | 2026-10-21T22:59:19.609758+00:00 |
| arrivals | inter-arrival-times-agent | 2026-10-21T21:52:15.337127+00:00 |
| activities | durations-processing-times-agent | 2026-10-21T22:59:19.636287+00:00 |
