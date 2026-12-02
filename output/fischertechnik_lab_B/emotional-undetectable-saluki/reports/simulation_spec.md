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
- intra-case concurrency: /hbw/get_empty_bucket || /vgr/pick_up_and_transport; /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /hbw/store_empty_bucket || /wt/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket

## Assumptions
- Service times are extracted from operation_end_time - time:timestamp on start rows (planned duration), not from lifecycle start-to-complete intervals.
- Three activities show statistically significant resource-level duration differences and use resource-specific distributions: /mm/mill (mm_1 mean=6.96s vs mm_2 mean=15.54s, p<0.001, Cohen's d=5.27), /wt/pick_up_and_transport (wt_1 mean=29.84s vs wt_2 mean=33.14s, p<0.001, Cohen's d=8.31), /sm/transport (sm_1 mean=24.43s vs sm_2 mean=15.97s, p=0.001, Cohen's d=1.66).
- Activities without significant resource differences are pooled across resources within the same class: /vgr/pick_up_and_transport (p=0.011, d=0.41 - significant p but small effect), /ov/burn (p=0.227), /mm/deburr (p=0.584), /sm/sort (p=0.063).
- Low-sample activity-resource combos (n<10) use triangular fallback distributions bounded by observed min/median/max.
- Medium-sample groups (10<=n<30) use empirical quantile tables for inverse-CDF sampling.
- High-sample groups (n>=30) attempt parametric fits with moment/tail gate and bootstrap KS testing; fall back to empirical quantiles if no fit passes.
- Overall failure rate is 9/461 = 1.95%. Per-activity failure rates: /hbw/unload=5.26%, /hbw/store_empty_bucket=5.41%, /wt/pick_up_and_transport=9.76% (wt_1=14.81%, wt_2=0%), /vgr/pick_up_and_transport=0.79%.
- Failures are modeled as retry-on-same-resource with no separate retry delay distribution extracted (insufficient failure data for delay fitting).
- Planned durations (operation_end_time - time:timestamp) are used as service times; lifecycle durations (start-to-complete) include queueing and are not used for parameter estimation.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-11-06T18:03:04.919655+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-11-06T18:07:43.856872+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-11-06T18:07:43.933204+00:00 |
| variants | topology-analysis-agent (draft_topology_spec) | 2026-11-06T18:07:43.950753+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-11-06T18:07:43.971067+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-11-06T18:07:43.991025+00:00 |
| assumptions | durations-processing-times-agent | 2026-11-06T19:48:55.780600+00:00 |
| activities | distribution-fitting-agent (draft_activities_spec) | 2026-11-06T20:28:45.506047+00:00 |
| arrivals | inter-arrival-times-agent (draft_arrivals_spec) | 2026-11-06T18:36:00.538543+00:00 |
