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
| /dm/cylindrical_drill | dm_2 | triang(c=0.5, loc=23.71, scale=3.358) (mean 25.39; n=2; src fit_activity_durations) | 0.000 |
| /dm/lower | dm_2 | triang(c=0.5, loc=15.16, scale=0.156) (mean 15.24; n=2; src fit_activity_durations) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | triang(c=0.3156, loc=32.04, scale=17.97) (mean 39.92; n=11; src fit_activity_durations) | 0.000 |
| /hbw/store | hbw_1 | triang(c=0.4098, loc=35.44, scale=6.901) (mean 38.69; n=3; src fit_activity_durations) | 0.000 |
| /hbw/store_empty_bucket | hbw_2 | triang(c=0.2451, loc=34.18, scale=30.98) (mean 47.04; n=15; src fit_activity_durations) | 0.133 |
| /hbw/unload | hbw_2 | triang(c=0.7435, loc=0.0157, scale=53.54) (mean 31.13; n=17; src fit_activity_durations) | 0.059 |
| /hw/human_review | hw_1 | triang(c=0.0547, loc=1.288, scale=61.8) (mean 23.01; n=14; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | triang(c=0.1197, loc=14.9, scale=6) (mean 17.14; n=9; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_1, mm_2 | triang(c=0.7115, loc=6.147, scale=15.91) (mean 15.22; n=4; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | triang(c=0.107, loc=6.241, scale=9.358) (mean 9.694; n=6; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_2 | triang(c=0.5, loc=13.47, scale=0.422) (mean 13.69; n=2; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | triang(c=0.516, loc=21.44, scale=21.63) (mean 32.37; n=13; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | triang(c=0.1189, loc=52.57, scale=2.624) (mean 53.55; n=5; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | constant(value=28.27) (mean 28.27; n=1; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.5, loc=24.24, scale=18.81) (mean 33.65; n=2; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.5, loc=32.73, scale=8.188) (mean 36.82; n=2; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1, sm_2 | triang(c=0.0221, loc=9.678, scale=237.3) (mean 90.52; n=6; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | triang(c=0.5565, loc=15.69, scale=9.531) (mean 20.64; n=9; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | gamma(a=12.02, loc=0, scale=3.615) (mean 43.46; n=55; src fit_activity_durations) | 0.091 |
| /wt/pick_up_and_transport | wt_1, wt_2 | triang(c=0.4668, loc=26, scale=9.6) (mean 30.7; n=14; src fit_activity_durations) | 0.000 |

## Variants
### WF_101 — p=0.133, early exit p=0.50
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%]
5. /ov/burn [ov_1 100%]
6. /ov/temper [ov_1 100%]
7. /mm/mill [mm_1 100%]
8. /mm/deburr [mm_1 100%]
9. /sm/sort [sm_1 100%]
10. /vgr/pick_up_and_transport [vgr_1 100%]
11. /hw/human_review [hw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hbw/get_empty_bucket [hbw_1 100%]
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
8. /vgr/pick_up_and_transport [vgr_1 100%]
9. /hw/human_review [hw_1 100%]
10. /vgr/pick_up_and_transport [vgr_1 100%]
11. /hbw/get_empty_bucket [hbw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hbw/store [hbw_1 100%]

### WF_103 — p=0.133, early exit p=1.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%]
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
3. /ov/burn [ov_2 100%]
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
4. /vgr/pick_up_and_transport [vgr_1 100%]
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
4. /ov/burn [ov_2 100%]
5. /wt/pick_up_and_transport [wt_2 100%]
6. /mm/drill [mm_2 100%]
7. /mm/deburr [mm_2 100%]
8. /sm/sort [sm_2 100%]
9. /vgr/pick_up_and_transport [vgr_2 100%]
10. /vgr/pick_up_and_transport [vgr_1 100%]
11. /hw/human_review [hw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hbw/get_empty_bucket [hbw_1 100%]

### WF_109 — p=0.067, early exit p=1.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%]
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
12. /hbw/get_empty_bucket [hbw_1 100%]
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

### WF_1107 — p=0.133, early exit p=1.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%]
5. /ov/burn [ov_1 100%]
6. /wt/pick_up_and_transport [wt_1 100%]
7. /mm/drill [mm_1 100%]
8. /sm/transport [sm_1 100%]
9. /pm/punch_ribbing [pm_1 100%]
10. /vgr/pick_up_and_transport [vgr_1 100%]
11. /hw/human_review [hw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hbw/get_empty_bucket [hbw_1 100%]

## Arrivals
model: **two_regime_bursts**
- burst_size: categorical 1:0.50, 2:0.33, 8:0.17 (mean 2.5; n=6; src extract_inter_arrival_times)
- intra_burst_iat: triang(c=0.2091, loc=0.5096, scale=1.849) (mean 1.106; n=9; src extract_inter_arrival_times)
- inter_burst_gap: triang(c=0.3177, loc=93.41, scale=706.6) (mean 396.8; n=5; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/store_empty_bucket', '/hbw/get_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: none

## Assumptions
- Only 3/18 cases are complete (WF_101, WF_102, WF_1106); routing for 6 variants is based on incomplete interior cases and is low confidence.
- Early exit probabilities are estimated from 1-2 cases per variant and are very noisy; treat as indicative rather than precise.
- WF_104 routing is based on a single incomplete case (WF_104_20) missing its first activity (/hbw/unload); the true first step is unknown.
- Queue discipline tested only for hbw (34 decisions) and vgr (10 decisions); other resource classes (dm, hw, mm, ov, pm, sm, wt) default to FIFO due to insufficient contention points.
- 100% of waiting time is extraneous (resource idle while case waits); system has very low utilization with no resource contention observed.
- Release pattern is bursty: 6 bursts of mean size 2.8 cases, with gap IAT mean 453s and burst IAT mean 1.6s. Not completion-triggered.
- No intra-case concurrency detected; all variants modelled as strictly sequential step chains.
- Resources with suffix _1 operate on shop floor 1; suffix _2 on shop floor 2. Variants tend to use one shop floor for processing steps.
- 8/192 activity instances (4.2%) ended with failure state; failures are not modelled as rework loops in the topology.
- The variant mix (9 variants, near-uniform) is based on 15 non-censored cases; true population mix may differ significantly.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-11-12T11:04:32.793660+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-11-12T11:06:36.862378+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-11-12T11:06:36.885541+00:00 |
| variants | topology-analysis-agent (draft_topology_spec) | 2026-11-12T11:06:36.945084+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-11-12T11:06:36.967825+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-11-12T11:06:36.996260+00:00 |
| assumptions | topology-analysis-agent | 2026-11-12T11:08:45.500516+00:00 |
| arrivals | distribution-fitting-agent | 2026-11-12T11:41:45.147330+00:00 |
| activities | distribution-fitting-agent | 2026-11-12T11:49:09.714605+00:00 |
