# Simulation specification (generated from simulation_spec.json — do not edit)

## Window
t0 2021-06-30T15:24:34.013477+00:00 · horizon 5944 s · first /hbw/unload · terminal /hbw/store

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
| /dm/cylindrical_drill | dm_2 | triang(c=0.7612, loc=27.73, scale=6.769) (mean 32; n=4; src fit_activity_durations) | 0.000 |
| /dm/lower | dm_2 | triang(c=0.0929, loc=14.81, scale=4.338) (mean 16.1; n=4; src fit_activity_durations) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | empirical quantiles [34.3 … 38.2 … 52.5] (mean 40.44; n=15; src fit_activity_durations) | 0.000 |
| /hbw/store | hbw_1 | empirical quantiles [35 … 39.1 … 43.4] (mean 38.95; n=14; src fit_activity_durations) | 0.000 |
| /hbw/store_empty_bucket | hbw_1, hbw_2 | empirical quantiles [9.39 … 39.1 … 45.5] (mean 38.06; n=35; src fit_activity_durations) | 0.054 |
| /hbw/unload | hbw_2 | triang(c=0, loc=33.42, scale=23.08) (mean 41.14; n=36; src fit_activity_durations) | 0.053 |
| /hw/human_review | hw_1 | empirical quantiles [0.734 … 3.49 … 98.4] (mean 17.9; n=30; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | empirical quantiles [14.8 … 15.5 … 18.4] (mean 15.68; n=25; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_2 | triang(c=0.8985, loc=6.118, scale=11.3) (mean 12.21; n=7; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | empirical quantiles [5.92 … 6.51 … 16] (mean 8.763; n=19; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_1, mm_2 | triang(c=0.003601, loc=12.99, scale=10.83) (mean 16.62; n=3; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | empirical quantiles [9.53 … 29.3 … 220] (mean 35.28; n=33; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | empirical quantiles [51.3 … 53.5 … 55.8] (mean 53.62; n=14; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | triang(c=0.148, loc=28.28, scale=3.588) (mean 29.65; n=3; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.3489, loc=23.93, scale=1.952) (mean 24.74; n=5; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.01085, loc=23.96, scale=8.574) (mean 25.77; n=5; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1, sm_2 | empirical quantiles [9.96 … 12.6 … 48.5] (mean 15.64; n=16; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | empirical quantiles [15.2 … 19.7 … 45.3] (mean 21.12; n=21; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | empirical quantiles [12.2 … 44.2 … 55.3] (mean 39.92; n=126; src fit_activity_durations) | 0.008 |
| /wt/pick_up_and_transport | wt_1, wt_2 | gamma(a=0.852, loc=29.18, scale=2.229) (mean 31.09; n=37; src fit_activity_durations) | 0.098 |

## Variants
### WF_101 — p=0.158, early exit p=0.67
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

### WF_102 — p=0.132, early exit p=0.60
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /ov/burn [ov_2 100%]
4. /wt/pick_up_and_transport [wt_2 100%]
5. /mm/drill [mm_2 100%]
6. /sm/transport [sm_2 100%]
7. /dm/lower [dm_2 100%]
8. /vgr/pick_up_and_transport [vgr_1 100%]
9. /hw/human_review [hw_1 100%]
10. /vgr/pick_up_and_transport [vgr_1 100%]
11. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
12. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
13. /hbw/store [hbw_1 100%]

### WF_103 — p=0.132, early exit p=1.00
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

### WF_104 — p=0.132, early exit p=0.60
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous
5. /wt/pick_up_and_transport [wt_2 100%]
6. /mm/mill [mm_2 100%]
7. /sm/sort [sm_2 100%]
8. /vgr/pick_up_and_transport [vgr_2 100%]
9. /vgr/pick_up_and_transport [vgr_1 100%]
10. /wt/pick_up_and_transport [wt_1 100%]
11. /mm/deburr [mm_1 100%]
12. /sm/transport [sm_1 100%]
13. /pm/punch_gill [pm_1 100%]
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hw/human_review [hw_1 100%]
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
18. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
19. /hbw/store [hbw_1 100%]

### WF_105 — p=0.105, early exit p=0.50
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

### WF_108 — p=0.079, early exit p=0.33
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
12. /hbw/get_empty_bucket [hbw_1 100%]
13. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/store [hbw_1 100%]

### WF_109 — p=0.105, early exit p=1.00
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

### WF_1106 — p=0.105, early exit p=0.50
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous
5. /wt/pick_up_and_transport [wt_2 100%]
6. /mm/mill [mm_2 100%]
7. /sm/transport [sm_2 100%]
8. /dm/cylindrical_drill [dm_2 100%]
9. /vgr/pick_up_and_transport [vgr_1 100%]
10. /hw/human_review [hw_1 100%]
11. /hbw/get_empty_bucket [hbw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

### WF_1107 — p=0.053, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /wt/pick_up_and_transport [wt_1 100%]
7. /mm/transport_from_to [mm_1 100%]
8. /sm/transport [sm_1 100%]
9. /pm/punch_ribbing [pm_1 100%]
10. /vgr/pick_up_and_transport [vgr_1 100%]
11. /hw/human_review [hw_1 100%]
12. /hbw/get_empty_bucket [hbw_1 100%]
13. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/store [hbw_1 100%]

## Arrivals
model: **two_regime_bursts**
- burst_size: categorical 1:0.57, 2:0.07, 4:0.14, 5:0.07, 6:0.07, 9:0.07 (mean 2.714; n=14; src extract_inter_arrival_times)
- intra_burst_iat: empirical quantiles [0.563 … 1.44 … 9.87] (mean 2.443; n=24; src extract_inter_arrival_times)
- inter_burst_gap: empirical quantiles [32.3 … 294 … 1.34e+03] (mean 394.7; n=13; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/get_empty_bucket', '/hbw/store_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/get_empty_bucket || /vgr/pick_up_and_transport; /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket

## Assumptions
- Quantity and quality: 461 activity instances across 38 cases; 452 success, 9 failure (1.95% overall failure rate).
- Failure probabilities per activity-resource (empirical): /wt/pick_up_and_transport@wt_1=0.148 (n=27), /hbw/store_empty_bucket@hbw_2=0.056 (n=36), /hbw/unload@hbw_2=0.053 (n=38), /vgr/pick_up_and_transport@vgr_1=0.012 (n=85). All other activity-resource combos had 0 observed failures.
- All 9 failures concentrated on 3 resources: wt_1 (4 failures), hbw_2 (2 failures), vgr_1 (1 failure). No failures on wt_2, hbw_1, vgr_2, or any mm/ov/pm/sm/dm/hw resources.
- Retry behavior observed only on /wt/pick_up_and_transport@wt_1: 4 retries across 3 cases (WF_104_8, WF_109_6, WF_1107_7). Retry delays: 45.3s, 50.5s, 69.8s, 101.2s (mean=66.7s). All retries eventually succeeded.
- /hbw/store_empty_bucket failures are non-fatal: process continues after failure (observed in WF_102_15, WF_104_8).
- /hbw/unload failures are fatal: case terminates with no subsequent activities (observed in WF_104_9, WF_102_17).
- /vgr/pick_up_and_transport failures are fatal: case terminates with no subsequent activities (observed in WF_102_16).
- Early exit rates per variant: WF_101=66.7%, WF_102=60.0%, WF_103=100%, WF_104=60.0%, WF_105=50.0%, WF_108=33.3%, WF_109=100%, WF_1106=50.0%, WF_1107=0%. 3 of 20 early exits are failure-induced (not structural).
- Activities with 0 observed failures have small sample sizes (3-16 instances); true failure probability may be non-zero. Upper bound estimate: 3/N rule for 95% confidence.
- No censored cases: all 38 cases fully observed within the data window. 3 cases terminated due to failures.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-11-07T02:00:28.716664+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-11-07T02:07:30.122441+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-11-07T02:07:30.142668+00:00 |
| variants | topology-analysis-agent (draft_topology_spec) | 2026-11-07T02:07:30.162771+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-11-07T02:07:30.183834+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-11-07T02:07:30.204001+00:00 |
| arrivals | inter-arrival-times-agent (draft_arrivals_spec) | 2026-11-07T02:22:38.029645+00:00 |
| activities | durations-processing-times-agent (draft_activities_spec) | 2026-11-07T02:23:03.672128+00:00 |
| assumptions | quantities-quality-agent | 2026-11-07T02:32:38.101984+00:00 |
