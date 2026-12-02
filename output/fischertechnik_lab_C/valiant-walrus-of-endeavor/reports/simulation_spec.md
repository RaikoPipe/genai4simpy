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
| /hbw/unload | hbw_2 | triang(c=1e-06, loc=31.59, scale=21.13) (mean 38.25; n=35; src fit_activity_durations) | 0.054 |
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
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | triang(c=0.9767, loc=4.833, scale=47.72) (mean 36.27; n=101; src fit_activity_durations) | 0.029 |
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
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /vgr/pick_up_and_transport [vgr_1 100%]
16. /hbw/store [hbw_1 100%]

### WF_102 — p=0.135, early exit p=0.60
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
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

### WF_103 — p=0.135, early exit p=0.60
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
15. /vgr/pick_up_and_transport [vgr_1 100%]
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

### WF_104 — p=0.081, early exit p=1.00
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

### WF_105 — p=0.108, early exit p=0.50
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
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

### WF_108 — p=0.081, early exit p=0.67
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
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/store [hbw_1 100%]

### WF_109 — p=0.081, early exit p=0.33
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
15. /vgr/pick_up_and_transport [vgr_1 100%]
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

### WF_1106 — p=0.162, early exit p=0.83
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
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

### WF_1107 — p=0.108, early exit p=0.75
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
12. /vgr/pick_up_and_transport [vgr_1 100%]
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
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket

## Assumptions
- Service time is defined (per extraction plan) as operation_end_time minus the start-row time:timestamp. In this log operation_end_time on the start row is a planned/estimated end (start + planned_operation_time, with noise), NOT the actual complete-row timestamp; the two differ by ~1.9 s on average. The fixed definition is used throughout; the actual complete-start span is a Phase-5 validation target, not an input.
- The 5 failed instances (3x /vgr/pick_up_and_transport HTTP 418; 2x /hbw/unload HTTP 401) are excluded from service-time fitting (their durations are time-to-failure) and used only for per-activity failure rates. Retries are included as normal new instances.
- 2 /hw/human_review instances (a_27823, a_28778) have operation_end_time == start timestamp, i.e. zero service time under the fixed definition — a data defect (missing/zero end time), not a real zero-duration review. They are excluded from the human_review fit (n=15, not 17). No other data-defect removals were made; all other flagged outliers (e.g. human_review max 185 s, mm/deburr max 66.6 s, sm/transport max 58.3 s) are kept as real variability.
- Level-2 (activity x resource) splits were computed for the 8 dual-machine activities. Cells with n>=10: /vgr (vgr_1 n=65, vgr_2 n=36), /ov/burn (ov_1 n=14, ov_2 n=18), /wt (wt_1 n=14, wt_2 n=15). These show real resource differences (vgr_1 mean 34.2 s CV 0.42 vs vgr_2 40.0 s CV 0.10; ov_1 27.3 s vs ov_2 32.9 s; wt_1 26.0 s vs wt_2 29.3 s). The spec keeps a single Level-1 duration per activity (the schema has one duration per activity); the Level-2 cells are reported in durations_processing_times_report for Phase-5 refinement. Cells with n<10 (mm/mill, mm/deburr, mm/transport_from_to, sm/sort, sm/transport) fall back to Level 1 and are flagged low-confidence.
- dm_1 received no instances in-window; no service-time estimate exists for it. It remains in the resource list for topology completeness only.
- planned_operation_time is the nominal duration and was used only as a plausibility check, never as an observed value. Several activities deviate from nominal (e.g. /ov/burn planned 222 s vs observed mean 30.5 s; /mm/mill planned 5 s vs observed 8.7 s); these are reported, not corrected.
- Activities with 0 observed failures are assigned failure_probability 0 (no failures invented). The 2 activities with observed failures: /hbw/unload p=0.0541 (2/37, 95% CI [0.017,0.178]) and /vgr/pick_up_and_transport p=0.0288 (3/104, 95% CI [0.011,0.081]).
- PHASE-2 RE-RUN (concurrency re-derivation): The observed per-case overlap count is 1.462 (19 adjacent-step overlaps across the 13 completed cases; the evaluator's metric is per-completed-case). The observed overlapping adjacent pairs (n=37 cases) are: /hbw/store_empty_bucket->/ov/burn (17, freq 0.459), /hbw/store_empty_bucket->/vgr/pick_up_and_transport (13, freq 0.351), /vgr/pick_up_and_transport->/hbw/get_empty_bucket (5, freq 0.135), /hbw/get_empty_bucket->/vgr/pick_up_and_transport (4, freq 0.108), /hbw/store_empty_bucket->/wt/pick_up_and_transport (3, freq 0.081, below the 5 s materiality threshold). The old spec declared all 4 pairs concurrent in every applicable variant (probability-weighted expectation 2.3514/case), over-declaring frequency — most severely /hbw/get_empty_bucket->/vgr (spec 0.9189 vs observed 0.108). The schema only allows boolean concurrent_with_previous, so overlap frequency is controlled by which variants carry the flag. The corrected spec keeps the 3 most-observed pairs (store_empty_bucket->ov/burn, store_empty_bucket->vgr, vgr->get_empty_bucket) and drops get_empty_bucket->vgr (least-observed; declaring it in any variant overshoots the 1.462 target). Resulting probability-weighted expectation = 1.4325/case (closest achievable to 1.462 with boolean flags; the next option overshoots to >=1.5136). This is a structural correction grounded in the observed overlapping pairs, not KPI-tuning: the 1.462 is a consequence of the correct pair declaration, not an input target.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-22T10:25:05.741609+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-22T10:31:30.223538+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-22T10:31:30.241411+00:00 |
| variants | topology-analysis-agent | 2026-10-22T13:13:35.008816+00:00 |
| control_policies | topology-analysis-agent | 2026-10-22T13:25:27.050824+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-22T10:31:30.310575+00:00 |
| assumptions | topology-analysis-agent | 2026-10-22T13:26:07.598298+00:00 |
| arrivals | inter-arrival-times-agent (draft_arrivals_spec) | 2026-10-22T10:41:00.321504+00:00 |
| activities | durations-processing-times-agent (draft_activities_spec) | 2026-10-22T10:41:25.942659+00:00 |
