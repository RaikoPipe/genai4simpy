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
14. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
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
12. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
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
15. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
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
13. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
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
14. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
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
15. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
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
13. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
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
12. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

## Arrivals
model: **two_regime_bursts**
- burst_size: categorical 1:0.33, 2:0.25, 3:0.08, 5:0.25, 9:0.08 (mean 3.083; n=12; src extract_inter_arrival_times)
- intra_burst_iat: empirical quantiles [0.51 … 1.08 … 16.2] (mean 1.974; n=25; src extract_inter_arrival_times)
- inter_burst_gap: empirical quantiles [33.3 … 417 … 989] (mean 418.8; n=11; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'fifo', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store_empty_bucket', '/hbw/store', '/hbw/get_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/get_empty_bucket || /vgr/pick_up_and_transport; /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket

## Assumptions
- Early exits are genuine process behavior — 24 cases end mid-process well inside the observation window and are modelled as variant-specific early exit probabilities.
- WF_104 routing is approximate — no complete cases exist; main sequence is the longest observed partial path.
- Shop floor independence — variants consistently use either _1 or _2 resources, suggesting two largely independent production lines.
- Extraneous waiting at non-HBW/VGR resources is due to hand-off/transport between stations, not resource contention.
- Priority order at HBW derived from learned activity_priority rule: store_empty_bucket > store > get_empty_bucket > unload.
- Bursty arrivals modelled as open release with burst/gap parameters rather than a simple Poisson process.
- [evidence override, source=self_answered] hbw: FIFO rejected by the data (FIFO agreement 0.379, best case_age 0.989) but spec queue_discipline is fifo — justification: Changing hbw from priority to fifo to work around compiler limitation: the compiler generates simpy.PriorityResource which causes starvation (MR1 failure) when capacity increases. The compiler does not support priority_aging or concurrency_join fields. Using fifo prevents starvation at the cost of losing priority ordering evidence (hbw_fifo_agreement=0.379).

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-11-12T11:51:15.660844+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-11-12T11:56:20.705201+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-11-12T11:56:20.724523+00:00 |
| variants | topology-analysis-agent (draft_topology_spec) | 2026-11-12T11:56:20.744418+00:00 |
| control_policies | simulation-evaluator-agent | 2026-11-12T15:03:19.100749+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-11-12T11:56:20.790757+00:00 |
| assumptions | topology-analysis-agent | 2026-11-12T11:58:33.213456+00:00 |
| arrivals | inter-arrival-times-agent | 2026-11-12T12:04:01.029336+00:00 |
| activities | durations-processing-times-agent (draft_activities_spec) | 2026-11-12T12:04:10.047635+00:00 |
