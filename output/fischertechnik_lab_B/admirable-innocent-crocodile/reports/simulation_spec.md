# Simulation specification (generated from simulation_spec.json — do not edit)

## Window
t0 2021-06-30T15:24:34.013477+00:00 · horizon 5944 s · first /hbw/unload · terminal /hw/human_review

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
| /dm/lower | dm_2 | triang(c=0.2837, loc=13.81, scale=0.215) (mean 13.91; n=3; src fit_activity_durations) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | empirical quantiles [33.6 … 37.2 … 51.7] (mean 39.4; n=15; src fit_activity_durations) | 0.000 |
| /hbw/store | hbw_1 | empirical quantiles [33.8 … 37.2 … 42.2] (mean 37.73; n=14; src fit_activity_durations) | 0.000 |
| /hbw/store_empty_bucket | hbw_1, hbw_2 | empirical quantiles [9.3 … 37.6 … 44.3] (mean 36.84; n=34; src fit_activity_durations) | 0.054 |
| /hbw/unload | hbw_2 | gamma(a=0.8537, loc=32.53, scale=7.073) (mean 39.76; n=35; src fit_activity_durations) | 0.053 |
| /hw/human_review | hw_1 | empirical quantiles [0.109 … 5.63 … 98.1] (mean 20.92; n=24; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | empirical quantiles [13.8 … 14.2 … 16.4] (mean 14.39; n=25; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_2 | triang(c=0.4899, loc=5.281, scale=10.38) (mean 10.4; n=6; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | empirical quantiles [4.91 … 5.28 … 14.7] (mean 7.611; n=19; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_1, mm_2 | triang(c=0.04135, loc=11.75, scale=11.29) (mean 15.67; n=3; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | empirical quantiles [9.25 … 28.7 … 219] (mean 34.39; n=32; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | empirical quantiles [50.9 … 52.4 … 54.4] (mean 52.69; n=14; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | triang(c=0.07341, loc=27.45, scale=0.831) (mean 27.75; n=3; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.4823, loc=23.16, scale=0.452) (mean 23.35; n=5; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.04196, loc=22.83, scale=8.532) (mean 24.75; n=5; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1, sm_2 | empirical quantiles [8.73 … 10.8 … 47.4] (mean 14.11; n=16; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | empirical quantiles [14.1 … 19 … 44.5] (mean 20.14; n=20; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | empirical quantiles [11 … 43.1 … 55.3] (mean 37.95; n=125; src fit_activity_durations) | 0.008 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [25.9 … 26.1 … 29.9] (mean 27.39; n=36; src fit_activity_durations) | 0.098 |

## Variants
### WF_101 — p=0.158, early exit p=0.00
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
13. /hbw/get_empty_bucket [hbw_1 100%] (p=0.50)
14. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous (p=0.50)
15. /vgr/pick_up_and_transport [vgr_1 100%] (p=0.50)
16. /hbw/store [hbw_1 100%] (p=0.33)

### WF_102 — p=0.132, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous (p=0.67)
5. /wt/pick_up_and_transport [wt_2 100%]
6. /mm/drill [mm_2 100%]
7. /sm/transport [sm_2 100%]
8. /dm/lower [dm_2 100%]
9. /hbw/store_empty_bucket [hbw_1 100%] (p=0.33)
10. /vgr/pick_up_and_transport [vgr_1 100%]
11. /hw/human_review [hw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%] (p=0.67)
13. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous (p=0.67)
14. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous (p=0.67)
15. /hbw/store [hbw_1 100%] (p=0.67)

### WF_103 — p=0.132, early exit p=0.20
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

### WF_104 — p=0.132, early exit p=0.25
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous (p=0.67)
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
16. /vgr/pick_up_and_transport [vgr_1 100%] (p=0.67)
17. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous (p=0.67)
18. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous (p=0.67)
19. /hbw/store [hbw_1 100%] (p=0.67)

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

### WF_108 — p=0.079, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous (p=0.67)
5. /wt/pick_up_and_transport [wt_2 100%]
6. /mm/drill [mm_2 100%]
7. /mm/deburr [mm_2 100%]
8. /sm/sort [sm_2 100%]
9. /vgr/pick_up_and_transport [vgr_2 100%]
10. /vgr/pick_up_and_transport [vgr_1 100%]
11. /hw/human_review [hw_1 100%]
12. /hbw/get_empty_bucket [hbw_1 100%] (p=0.67)
13. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous (p=0.67)
14. /vgr/pick_up_and_transport [vgr_1 100%] (p=0.67)
15. /hbw/store [hbw_1 100%] (p=0.67)

### WF_109 — p=0.105, early exit p=0.00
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

### WF_1106 — p=0.105, early exit p=0.25
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous
5. /wt/pick_up_and_transport [wt_2 100%]
6. /mm/deburr [mm_2 100%] (p=0.33)
7. /mm/mill [mm_2 100%] (p=0.33)
8. /mm/transport_from_to [mm_2 100%] (p=0.33)
9. /sm/transport [sm_2 100%]
10. /dm/cylindrical_drill [dm_2 100%]
11. /vgr/pick_up_and_transport [vgr_1 100%]
12. /hw/human_review [hw_1 100%]
13. /hbw/get_empty_bucket [hbw_1 100%] (p=0.67)
14. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous (p=0.67)
15. /vgr/pick_up_and_transport [vgr_1 100%] (p=0.67)
16. /hbw/store [hbw_1 100%] (p=0.67)

### WF_1107 — p=0.053, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /wt/pick_up_and_transport [wt_1 100%]
7. /mm/transport_from_to [mm_1 100%] (p=0.50)
8. /mm/mill [mm_1 100%] (p=0.50)
9. /sm/transport [sm_1 100%]
10. /pm/punch_ribbing [pm_1 100%] (p=0.50)
11. /pm/punch_recesses [pm_1 100%] (p=0.50)
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hw/human_review [hw_1 100%]
14. /hbw/get_empty_bucket [hbw_1 100%]
15. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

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
- Service time = operation_end_time - time:timestamp on the START row only (seconds); complete_service_time is not a service time.
- Success-duration base excludes the 3 failure-terminated cases (WF_102_16, WF_102_17, WF_104_9) and all 9 failed instances; failed attempts feed the failure model only.
- Failure probabilities use the FULL 461-instance base (including the 3 excluded cases' instances): /wt/pick_up_and_transport wt_1=0.1481 (4/27), wt_2=0.0 (0/14), pooled=0.0976; /hbw/store_empty_bucket=0.0541 (2/37); /hbw/unload hbw_2=0.0526 (2/38); /vgr/pick_up_and_transport=0.0079 (1/127); all others 0.0.
- Resource splits applied where statistically significant AND practically meaningful: /wt/pick_up_and_transport (wt_1 26.2s vs wt_2 29.5s), /mm/mill (mm_1 5.8s vs mm_2 14.4s), /sm/sort (sm_1 16.9s vs sm_2 9.4s), /sm/transport (sm_1 23.2s vs sm_2 14.5s). Pooled (no significant difference): /vgr/pick_up_and_transport, /hbw/store_empty_bucket, /ov/burn (Welch p=0.228), /mm/deburr.
- Planned times (planned_operation_time, seconds) stored per activity as planned_time_s for validation only; never used as service time. Notable gaps: /ov/burn planned 222s vs actual mean 34.4s; /hw/human_review planned 102s vs actual mean 16.7s.
- /hw/human_review is gated by human_workstation_green_button_pressed (flag on 29/30 instances); 6 of 30 instances have ~0s service time (button already pressed). Extracted as a normal activity (empirical quantiles) but the effective service time is gated by the human action.
- Retry delay for /wt/pick_up_and_transport on wt_1: 4 same-resource retries observed (WF_104_8 x2, WF_1107_7 x1, WF_109_6 x1), all <1s, mean ~0.5s. Low sample (n=4) - model as a small fixed/short delay with caveat. The 2 hbw_2 failures were in failure-terminated cases, so no hbw_2 retry-delay sample exists.
- Outliers kept as real variability (no removals): /ov/burn ov_2 218.7s burn, /hbw/store_empty_bucket 9.3s low, /sm/sort sm_1 47.4s, /sm/transport sm_1 44.5s, /hw/human_review ~0s gated instances.
- Low-sample activities (n<10) use triangular fits; n 10-29 use empirical quantile tables; parametric (gamma) only for n>=30 passing the moments/tail/bootstrap-KS gate (/hbw/unload).

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-21T13:49:30.709315+00:00 |
| window | topology-analysis-agent | 2026-10-21T14:50:02.098306+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-21T14:16:10.072103+00:00 |
| variants | topology-analysis-agent | 2026-10-21T15:07:01.298659+00:00 |
| control_policies | simulation-evaluator-agent | 2026-10-23T02:56:12.883553+00:00 |
| initial_state | topology-analysis-agent | 2026-10-21T15:19:23.279296+00:00 |
| assumptions | simulation-evaluator-agent | 2026-10-23T02:08:36.486674+00:00 |
| arrivals | inter-arrival-times-agent | 2026-10-21T16:50:38.925121+00:00 |
| activities | durations-processing-times-agent | 2026-10-21T18:10:05.622953+00:00 |
