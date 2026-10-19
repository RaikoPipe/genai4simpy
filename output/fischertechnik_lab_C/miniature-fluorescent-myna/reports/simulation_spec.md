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
| /dm/cylindrical_drill | dm_2 | triang(c=0.5, loc=39.98, scale=8.157) (mean 44.05; n=2; src fit_activity_durations) | 0.000 |
| /dm/drill | dm_2 | triang(c=0.3645, loc=16.61, scale=26.13) (mean 27.91; n=4; src fit_activity_durations) | 0.000 |
| /dm/lower | dm_2 | triang(c=0.3507, loc=14.74, scale=0.469) (mean 14.94; n=4; src fit_activity_durations) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | empirical quantiles [33.8 … 37.9 … 50] (mean 39.72; n=14; src fit_activity_durations) | 0.000 |
| /hbw/store | hbw_1 | empirical quantiles [31.5 … 40.4 … 42.4] (mean 38.61; n=13; src fit_activity_durations) | 0.000 |
| /hbw/store_empty_bucket | hbw_2 | uniform(loc=31.75, scale=13.41) (mean 38.23; n=34; src fit_activity_durations) | 0.000 |
| /hbw/unload | hbw_2 | triang(c=0.2077, loc=30.76, scale=22.92) (mean 39.34; n=35; src fit_activity_durations) | 0.054 |
| /hw/human_review | hw_1 | empirical quantiles [0.834 … 18.9 … 186] (mean 42.53; n=17; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | empirical quantiles [14.8 … 15.4 … 67.4] (mean 18.11; n=19; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_2 | triang(c=0.3546, loc=6.163, scale=27.58) (mean 14.91; n=8; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | empirical quantiles [5.96 … 6.83 … 16.8] (mean 9.86; n=11; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_1, mm_2 | triang(c=0.01899, loc=13.07, scale=3.265) (mean 14.18; n=3; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | uniform(loc=22.32, scale=20.81) (mean 31.52; n=32; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | triang(c=0.01488, loc=52.3, scale=7.36) (mean 53.69; n=8; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | triang(c=0.796, loc=25.1, scale=3.422) (mean 27.32; n=4; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.5, loc=24.62, scale=0.172) (mean 24.7; n=2; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.5, loc=24.21, scale=0.437) (mean 24.43; n=2; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1, sm_2 | empirical quantiles [9.94 … 13.2 … 23.2] (mean 13.25; n=13; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | empirical quantiles [15.5 … 17.4 … 60.3] (mean 20.33; n=19; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | lognorm(s=0.009713, loc=-1330, scale=1369) (mean 38.66; n=101; src fit_activity_durations) | 0.029 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [25.9 … 32.2 … 36] (mean 31.66; n=29; src fit_activity_durations) | 0.000 |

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
5. /wt/pick_up_and_transport [wt_2 100%] (p=0.50)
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
11. /pm/punch_recesses [pm_1 100%] (p=0.50)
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
12. /hbw/get_empty_bucket [hbw_1 100%] (p=0.50)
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
13. /hbw/get_empty_bucket [hbw_1 100%]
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
12. /hbw/get_empty_bucket [hbw_1 100%]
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
- priority order: {'hbw': ['/hbw/store_empty_bucket', '/hbw/store', '/hbw/get_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport

## Assumptions
- Processing durations computed from start-transition rows only: duration = operation_end_time − time:timestamp where lifecycle:transition = 'start'.
- Durations grouped by activity name (concept:name), not by activity × resource. Resources within the same class are identical machines on parallel tracks.
- 5 failure instances (lifecycle:state = 'failure') excluded from duration estimation; failure probabilities recorded separately.
- /hbw/unload 0.03s outlier excluded as known data error (classified as failure).
- WF_104 rework-loop durations included in the same activity pools as first-pass (same physical operations).
- /ov/burn uses actual observed mean (~31.5s), not planned duration (222s). Digital twin models actual behavior.
- Activities with N < 10 use triangular distributions bounded by (min, median, max) due to insufficient data for parametric fitting.
- Activities with 10 ≤ N < 30 use empirical quantile tables to preserve observed distribution shape.
- All duration values in seconds.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-16T13:57:53.532913+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-16T14:09:03.596971+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-16T14:09:03.605426+00:00 |
| variants | topology-analysis-agent | 2026-10-16T14:22:24.862930+00:00 |
| control_policies | topology-analysis-agent | 2026-10-16T14:12:10.462634+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-16T14:09:03.639809+00:00 |
| assumptions | durations-processing-times-agent | 2026-10-16T15:42:28.975243+00:00 |
| arrivals | distribution-fitting-agent | 2026-10-16T16:09:27.381748+00:00 |
| activities | durations-processing-times-agent (draft_activities_spec) | 2026-10-16T15:34:20.460160+00:00 |
