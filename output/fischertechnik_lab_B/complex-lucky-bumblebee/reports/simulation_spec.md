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
| /dm/cylindrical_drill | dm_2 | triang(c=0.8239, loc=26.91, scale=5.907) (mean 30.82; n=4; src fit_activity_durations) | 0.000 |
| /dm/lower | dm_2 | triang(c=0.614, loc=13.81, scale=0.215) (mean 13.93; n=4; src fit_activity_durations) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | empirical quantiles [33.6 … 37.2 … 51.7] (mean 39.4; n=15; src fit_activity_durations) | 0.000 |
| /hbw/store | hbw_1 | empirical quantiles [33.8 … 37.2 … 42.2] (mean 37.73; n=14; src fit_activity_durations) | 0.000 |
| /hbw/store_empty_bucket | hbw_1, hbw_2 | empirical quantiles [9.3 … 37.3 … 44.3] (mean 36.82; n=35; src fit_activity_durations) | 0.054 |
| /hbw/unload | hbw_2 | triang(c=1e-06, loc=32.53, scale=22.09) (mean 39.87; n=36; src fit_activity_durations) | 0.053 |
| /hw/human_review | hw_1 | empirical quantiles [0.109 … 5.63 … 98.1] (mean 20.92; n=24; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | empirical quantiles [13.8 … 14.2 … 16.4] (mean 14.39; n=25; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_2 | triang(c=0.9784, loc=5.281, scale=10.38) (mean 11.13; n=7; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | empirical quantiles [4.91 … 5.28 … 14.7] (mean 7.611; n=19; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_1, mm_2 | triang(c=0.04135, loc=11.75, scale=11.29) (mean 15.67; n=3; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | weibull_min(c=0.5546, loc=20.78, scale=9.529) (mean 34.15; n=33; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | empirical quantiles [50.9 … 52.4 … 54.4] (mean 52.69; n=14; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | triang(c=0.07341, loc=27.45, scale=0.831) (mean 27.75; n=3; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.4823, loc=23.16, scale=0.452) (mean 23.35; n=5; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.04196, loc=22.83, scale=8.532) (mean 24.75; n=5; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1, sm_2 | empirical quantiles [8.73 … 10.8 … 47.4] (mean 14.11; n=16; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | empirical quantiles [14.1 … 18.9 … 44.5] (mean 19.87; n=21; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | empirical quantiles [11 … 43 … 55.3] (mean 37.94; n=126; src fit_activity_durations) | 0.008 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [25.9 … 26.1 … 29.9] (mean 27.45; n=37; src fit_activity_durations) | 0.098 |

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
- All 15 resources have capacity 1 (single-unit machines).
- hbw resource class uses priority queue discipline (case_age/activity_priority) with order: /hbw/store > /hbw/get_empty_bucket > /hbw/store_empty_bucket > /hbw/unload.
- vgr resource class uses FIFO queue discipline.
- All other resource classes (dm, hw, mm, ov, pm, sm, wt) have no contention and default to FIFO.
- Release pattern is open with bursty arrivals: bursts of mean size 2.7, burst IAT mean 2.4s, gap IAT mean 394.7s.
- Intra-case concurrency exists for 4 step pairs: /hbw/store_empty_bucket || /ov/burn, /hbw/store_empty_bucket || /vgr/pick_up_and_transport, /hbw/get_empty_bucket || /vgr/pick_up_and_transport, /vgr/pick_up_and_transport || /hbw/get_empty_bucket.
- Early exits (scrap/abandonment after human review or mid-process) are modelled per variant.
- WF_103 and WF_109 have 100% early exit probability (no complete cases observed); their main sequences are the longest observed partial paths.
- 24 of 38 cases are incomplete (interior censoring); routing and variant probabilities are estimated from 14 complete cases only.
- No initial WIP at window start.
- Failure events (9 total) are modelled as early exits or retries depending on context; cases that fail at /hbw/unload or /vgr/pick_up_and_transport and never recover are treated as early exits.
- The /hbw/store_empty_bucket step is conditional (present in ~50% of variants at step position 3); it is included in the main sequence where observed.
- Variant probabilities are based on all 38 released cases (not just complete cases) to avoid truncation bias in the mix.
- Service durations are based on actual processing times (operation_end_time minus start timestamp), not planned durations. Actual times are systematically shorter than planned for most activities.
- Activities with multiple resources use pooled distributions. Notable resource-specific differences: /mm/mill (mm_1 mean=5.80s vs mm_2 mean=14.40s), /ov/burn (ov_1 mean=26.79s vs ov_2 mean=47.03s), /sm/sort (sm_1 mean=16.92s vs sm_2 mean=9.43s), /sm/transport (sm_1 mean=23.20s vs sm_2 mean=14.46s).
- 6 zero-duration /hw/human_review instances represent skipped reviews and are included in the empirical distribution.
- All flagged outliers (e.g., /ov/burn|ov_2 max=218.69s, /hw/human_review max=98.14s) are genuine process variability and are retained.
- No retry delays extracted — no retry-on-same-resource pattern observed. Failures result in case termination.
- Low-sample activities (N<10) use triangular distributions bounded by observed min/median/max.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-11-06T20:55:58.389340+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-11-06T20:59:57.829120+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-11-06T20:59:57.848549+00:00 |
| variants | topology-analysis-agent (draft_topology_spec) | 2026-11-06T20:59:57.867845+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-11-06T20:59:57.888941+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-11-06T20:59:57.908014+00:00 |
| assumptions | durations-processing-times-agent | 2026-11-06T21:53:41.677140+00:00 |
| activities | durations-processing-times-agent (draft_activities_spec) | 2026-11-06T21:08:42.908359+00:00 |
| arrivals | inter-arrival-times-agent | 2026-11-06T21:11:59.926818+00:00 |
