# Simulation specification (generated from simulation_spec.json — do not edit)

## Window
t0 2021-07-06T15:08:27.914751+00:00 · horizon 3183 s · first /hbw/unload · terminal /hbw/store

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
| /dm/cylindrical_drill | dm_2 | triang(c=0.5, loc=21.97, scale=4.046) (mean 23.99; n=2; src fit_activity_durations) | 0.000 |
| /dm/lower | dm_2 | triang(c=0.5, loc=13.88, scale=0.266) (mean 14.01; n=2; src fit_activity_durations) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | empirical quantiles [30.8 … 36.2 … 48.6] (mean 37.06; n=11; src fit_activity_durations) | 0.000 |
| /hbw/store | hbw_1 | triang(c=0.3022, loc=34.64, scale=7.703) (mean 37.98; n=3; src fit_activity_durations) | 0.000 |
| /hbw/store_empty_bucket | hbw_2 | empirical quantiles [32.6 … 40.7 … 44.9] (mean 39.43; n=13; src fit_activity_durations) | 0.133 |
| /hbw/unload | hbw_2 | empirical quantiles [32.7 … 38.4 … 52.2] (mean 39.29; n=16; src fit_activity_durations) | 0.059 |
| /hw/human_review | hw_1 | empirical quantiles [0.438 … 3.75 … 62.2] (mean 14; n=14; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_2 | triang(c=0.5, loc=12.59, scale=0.547) (mean 12.87; n=2; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | triang(c=0.5924, loc=51.45, scale=0.157) (mean 51.54; n=5; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | constant(value=27.48) (mean 27.48; n=1; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.5, loc=23.45, scale=0.375) (mean 23.64; n=2; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.5, loc=23.56, scale=7.657) (mean 27.39; n=2; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1 | norm(loc=42.64, scale=15.56) (mean 42.64; n=32; src fit_activity_durations) | 0.135 |
| /vgr/pick_up_and_transport | vgr_2 | empirical quantiles [35.7 … 43.4 … 45.3] (mean 40.76; n=18; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1 | triang(c=0.334, loc=21.42, scale=15.25) (mean 27.2; n=8; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_2 | triang(c=0.6693, loc=26.89, scale=14.89) (mean 34.85; n=5; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1 | triang(c=0.1319, loc=5.047, scale=0.235) (mean 5.119; n=5; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_2 | constant(value=14.44) (mean 14.44; n=1; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1 | triang(c=0.3756, loc=14.05, scale=1.001) (mean 14.49; n=8; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_2 | constant(value=14.23) (mean 14.23; n=1; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_1 | constant(value=20.91) (mean 20.91; n=1; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_2 | triang(c=0.9492, loc=5.281, scale=10.78) (mean 12.29; n=3; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1 | triang(c=0.6627, loc=8.579, scale=5.374) (mean 11.7; n=4; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_2 | triang(c=0.5, loc=8.36, scale=237.3) (mean 127; n=2; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1 | triang(c=0.3498, loc=18.25, scale=3.328) (mean 19.92; n=5; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_2 | triang(c=0.5602, loc=14.39, scale=0.266) (mean 14.53; n=4; src fit_activity_durations) | 0.000 |
| /wt/pick_up_and_transport | wt_1 | triang(c=0.3072, loc=25.91, scale=0.459) (mean 26.09; n=8; src fit_activity_durations) | 0.000 |
| /wt/pick_up_and_transport | wt_2 | triang(c=0.7667, loc=28.88, scale=0.36) (mean 29.09; n=6; src fit_activity_durations) | 0.000 |

## Variants
### WF_101 — p=0.133, early exit p=0.50
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /ov/temper [ov_1 100%]
7. /mm/mill [mm_1 100%]
8. /mm/deburr [mm_1 100%]
9. /sm/sort [sm_1 100%]
10. /vgr/pick_up_and_transport [vgr_1 100%]
11. /hw/human_review [hw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/store [hbw_1 100%]

### WF_102 — p=0.133, early exit p=0.50
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /wt/pick_up_and_transport [wt_2 100%]
4. /mm/drill [mm_2 100%]
5. /sm/transport [sm_2 100%]
6. /dm/lower [dm_2 100%]
7. /hbw/store_empty_bucket [hbw_2 100%]
8. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
9. /hw/human_review [hw_1 100%]
10. /vgr/pick_up_and_transport [vgr_1 100%]
11. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hbw/store [hbw_1 100%]

### WF_103 — p=0.133, early exit p=1.00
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

### WF_104 — p=0.067, early exit p=1.00
1. /vgr/pick_up_and_transport [vgr_2 100%]
2. /hbw/store_empty_bucket [hbw_2 100%]
3. /ov/burn [ov_2 100%] ∥ concurrent with previous
4. /wt/pick_up_and_transport [wt_2 100%]
5. /mm/mill [mm_2 100%]
6. /sm/sort [sm_2 100%]
7. /vgr/pick_up_and_transport [vgr_2 100%]
8. /vgr/pick_up_and_transport [vgr_1 100%]
9. /wt/pick_up_and_transport [wt_1 100%]
10. /mm/deburr [mm_1 100%]
11. /sm/transport [sm_1 100%]
12. /pm/punch_gill [pm_1 100%]
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hw/human_review [hw_1 100%]
15. /hbw/get_empty_bucket [hbw_1 100%]

### WF_105 — p=0.133, early exit p=1.00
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
11. /hbw/get_empty_bucket [hbw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%]

### WF_108 — p=0.067, early exit p=1.00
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

### WF_109 — p=0.067, early exit p=1.00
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

### WF_1106 — p=0.133, early exit p=0.50
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /ov/burn [ov_2 100%]
4. /wt/pick_up_and_transport [wt_2 100%]
5. /hbw/get_empty_bucket [hbw_1 100%]
6. /mm/transport_from_to [mm_2 100%]
7. /sm/transport [sm_2 100%]
8. /dm/cylindrical_drill [dm_2 100%]
9. /vgr/pick_up_and_transport [vgr_1 100%]
10. /hw/human_review [hw_1 100%]
11. /vgr/pick_up_and_transport [vgr_1 100%]
12. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

### WF_1107 — p=0.133, early exit p=1.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /wt/pick_up_and_transport [wt_1 100%]
7. /mm/drill [mm_1 100%]
8. /sm/transport [sm_1 100%]
9. /pm/punch_ribbing [pm_1 100%]
10. /vgr/pick_up_and_transport [vgr_1 100%]
11. /hw/human_review [hw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous

## Arrivals
model: **two_regime_bursts**
- burst_size: categorical 1:0.50, 2:0.33, 3:0.17 (mean 1.667; n=6; src extract_inter_arrival_times)
- intra_burst_iat: triang(c=0.2091, loc=0.5096, scale=1.849) (mean 1.106; n=9; src extract_inter_arrival_times)
- inter_burst_gap: triang(c=0.3177, loc=93.41, scale=706.6) (mean 396.8; n=5; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/store_empty_bucket', '/hbw/get_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket

## Assumptions
- Service times computed as operation_end_time minus time:timestamp on the 'start' lifecycle row of each activity instance.
- Failed activity instances (lifecycle:state='failure') excluded from service time estimation; only success rows used.
- Right-censored cases WF_104_21, WF_108_18, WF_109_16 excluded from all duration estimation.
- Early-exit cases included — their completed activities have valid service times.
- Activities split by resource where machines differ by shop floor: /vgr/pick_up_and_transport (vgr_1 vs vgr_2), /ov/burn (ov_1 vs ov_2), /mm/mill (mm_1 vs mm_2), /mm/deburr (mm_1 vs mm_2), /mm/drill (mm_1 vs mm_2), /sm/sort (sm_1 vs sm_2), /sm/transport (sm_1 vs sm_2), /wt/pick_up_and_transport (wt_1 vs wt_2).
- Activities NOT split (single resource): /hbw/unload (hbw_2), /hbw/store (hbw_1), /hbw/store_empty_bucket (hbw_2), /hbw/get_empty_bucket (hbw_1), /ov/temper (ov_1), /pm/punch_* (pm_1), /dm/lower (dm_2), /dm/cylindrical_drill (dm_2), /hw/human_review (hw_1), /mm/transport_from_to (mm_2).
- Small sample sizes (1-32 per group) prevent parametric fits for most activities; empirical quantiles or triangular fallbacks used where N < 30.
- /sm/sort on sm_2 has extreme variability (N=2: 8.36s and 245.7s); kept as observed data without outlier removal.
- /mm/mill on mm_2 has only 1 observation (14.437s); modeled as constant due to insufficient data.
- /mm/drill on mm_1 has only 1 observation (20.906s); modeled as constant due to insufficient data.
- /mm/deburr on mm_2 has only 1 observation (14.235s); modeled as constant due to insufficient data.
- /pm/punch_gill has only 1 observation (27.484s); modeled as constant due to insufficient data.
- /vgr/pick_up_and_transport on vgr_1 is the only activity with N>=30 (N=32); fitted as normal distribution (passed bootstrap KS test, p=0.17).
- Failure probabilities estimated from total attempts (including failures) per activity×resource group: /hbw/store_empty_bucket=14.29%, /vgr/pick_up_and_transport on vgr_1=13.51%.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-11-06T09:44:45.768964+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-11-06T09:48:16.140805+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-11-06T09:48:16.184607+00:00 |
| variants | topology-analysis-agent (draft_topology_spec) | 2026-11-06T09:48:16.219134+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-11-06T09:48:16.234684+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-11-06T09:48:16.249392+00:00 |
| assumptions | durations-processing-times-agent | 2026-11-06T10:17:35.700242+00:00 |
| activities | distribution-fitting-agent | 2026-11-06T11:04:53.259997+00:00 |
| arrivals | distribution-fitting-agent | 2026-11-06T12:02:19.312237+00:00 |
