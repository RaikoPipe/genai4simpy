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
| /dm/cylindrical_drill | dm_2 | empirical quantiles [26.9 … 31.8 … 32.8] (mean 30.82; n=4; src fit_activity_durations) | 0.000 |
| /dm/lower | dm_2 | empirical quantiles [13.8 … 13.9 … 14] (mean 13.93; n=4; src fit_activity_durations) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | empirical quantiles [33.6 … 37.2 … 51.7] (mean 39.4; n=15; src fit_activity_durations) | 0.000 |
| /hbw/store | hbw_1 | empirical quantiles [33.8 … 37.2 … 42.2] (mean 37.73; n=14; src fit_activity_durations) | 0.000 |
| /hbw/store_empty_bucket | hbw_1, hbw_2 | empirical quantiles [9.3 … 37.3 … 44.3] (mean 36.82; n=35; src fit_activity_durations) | 0.054 |
| /hbw/unload | hbw_2 | triang(c=1e-06, loc=32.53, scale=22.09) (mean 39.87; n=36; src fit_activity_durations) | 0.053 |
| /hw/human_review | hw_1 | empirical quantiles [0.109 … 5.63 … 98.1] (mean 20.92; n=24; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | empirical quantiles [13.8 … 14.2 … 16.4] (mean 14.39; n=25; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_2 | empirical quantiles [5.28 … 15.4 … 15.7] (mean 11.13; n=7; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | empirical quantiles [4.91 … 5.28 … 14.7] (mean 7.611; n=19; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_1, mm_2 | empirical quantiles [11.8 … 12.2 … 23] (mean 15.67; n=3; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | weibull_min(c=0.5546, loc=20.78, scale=9.529) (mean 34.15; n=33; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | empirical quantiles [50.9 … 52.4 … 54.4] (mean 52.69; n=14; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | empirical quantiles [27.5 … 27.5 … 28.3] (mean 27.75; n=3; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | empirical quantiles [23.2 … 23.4 … 23.6] (mean 23.35; n=5; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | empirical quantiles [22.8 … 23.2 … 31.4] (mean 24.75; n=5; src fit_activity_durations) | 0.000 |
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
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous
5. /wt/pick_up_and_transport [wt_2 100%]
6. /mm/drill [mm_2 100%]
7. /sm/transport [sm_2 100%]
8. /dm/lower [dm_2 100%]
9. /vgr/pick_up_and_transport [vgr_1 100%]
10. /hw/human_review [hw_1 100%]
11. /vgr/pick_up_and_transport [vgr_1 100%]
12. /hbw/get_empty_bucket [hbw_1 100%]
13. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
14. /hbw/store [hbw_1 100%]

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
17. /hbw/get_empty_bucket [hbw_1 100%]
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
12. /hbw/get_empty_bucket [hbw_1 100%]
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
- Service time = operation_end_time - time:timestamp on the 'start' row; 461 instances, 38 cases, window 2021-06-30 15:24:34-17:03:37 UTC. No negative durations; 6 zero durations all belong to /hw/human_review.
- Excluded from duration fitting: the 9 failed instances (state 'failure', HTTP 418/401 - censored at failure; they feed failure probabilities) and the 6 zero-time /hw/human_review instances (event-driven green-button step). All 452 successful instances of the 19 duration-bearing activities are fitted, including retry instances (up to 6 for /vgr/pick_up_and_transport on WF_101_13) and instances from early-exit cases.
- /hw/human_review is kept in the spec with its empirical quantile table (n=24 nonzero, mean 20.92 s, max 98.14 s) as a diagnostic/event-driven step; 6 of 30 instances (20%) have zero observed service time. hw_1 waiting times (start - scheduled) are tight: mean 2.95 s, std 1.03 s, range 1.46-5.08 s (n=30).
- PHASE 5 CALIBRATION (orchestrator-confirmed, CHANGE 1): failure probabilities are now RAW POINT ESTIMATES p=k/n (no Laplace smoothing), so the simulated attempt-level failure rate matches the observed 9/461 = 1.95% instance-level rate. Per-activity k (failures) and n (total attempts = successful + failed): /hbw/store_empty_bucket 2/37=0.0541, /hbw/unload 2/38=0.0526, /vgr/pick_up_and_transport 1/127=0.0079, /wt/pick_up_and_transport 4/41=0.0976; the other 16 activities have k=0 -> p=0.0. These reconcile exactly to 461 attempts / 9 failures (back-derived from the prior Laplace values p=(k+1)/(n+2)). on_failure='retry' semantics unchanged. Abandonment probability on /hbw/unload, /vgr/pick_up_and_transport, /wt/pick_up_and_transport is now the raw point estimate 3/7 = 0.4286 (was Laplace 4/8 = 0.5): 3 abandoned cases (WF_102_16 after /vgr 418; WF_102_17 and WF_104_9 after /hbw/unload 401) out of 7 cases with >=1 failed attempt.
- Retry/abandonment: on_failure='retry' for all activities. Abandonment probability 0.4286 (raw 3/7) is the case-level probability that a failed attempt is not retried, from 3 abandoned cases (WF_102_16 after /vgr/pick_up_and_transport 418; WF_102_17 and WF_104_9 after /hbw/unload 401) out of 7 cases with >=1 failed attempt. WF_109_6 (wt 418) is NOT an abandonment: it completed /hw/human_review, its normal exit point. The 4 recovered cases retried to success (WF_104_8 retried /wt/pick_up_and_transport twice after two 418s).
- Resource-specific behaviour (activity x resource, cells with n>=10): /vgr/pick_up_and_transport vgr_1 n=84 mean 36.50 s (bimodal: short ~11-21 s bucket moves + long ~38-55 s) vs vgr_2 n=42 mean 40.83 s (tight 31.3-46.2 s); /wt/pick_up_and_transport wt_1 n=27 mean 26.20 s vs wt_2 n=14 mean 29.50 s; /ov/burn ov_1 n=21 mean 26.79 s vs ov_2 n=12 mean 47.03 s (dominated by one 218.69 s outlier, WF_108_9); /mm/mill mm_1 n=15 mean 5.80 s vs mm_2 n=4 mean 14.40 s (mm_2 below n>=10 gate); /sm/sort sm_1 n=10 mean 16.92 s vs sm_2 n=6 mean 9.43 s (sm_2 below gate); /sm/transport sm_1 n=13 mean 23.20 s vs sm_2 n=8 mean 14.46 s (sm_2 below gate); /mm/deburr mm_1 n=21 mean 14.41 s vs mm_2 n=4 mean 14.32 s (no difference). Per plan, the pooled per-activity distribution is the deliverable; resource splits are diagnostics only.
- Flagged outliers (Tukey far fences k=3, KEPT - real variability): /ov/burn 218.69 s (WF_108_9, ov_2); /hbw/store_empty_bucket 9.30 s (WF_104_7, low side); /sm/sort 47.39 s (WF_101_15); /sm/transport 44.47 s (WF_1107_7); /mm/deburr 16.06/16.45 s; /hbw/get_empty_bucket 51.72 s; /pm/punch_ribbing 31.36 s. No data-defect removals were performed.
- The two 0.016 s /hbw/unload durations (WF_102_17, WF_104_9) are the failed 401 attempts and are excluded with the other 9 failed instances; the fitted /hbw/unload sample (n=36) ranges 32.53-52.36 s.
- Planned vs observed sanity check: observed means are close to planned_operation_time for most activities (e.g. /hbw/unload 39.87 vs 52 s planned, /ov/temper 52.69 vs 56 s, /mm/deburr 14.39 vs 14 s, /wt 27.45 vs 22 s). Largest deviations: /ov/burn 34.15 vs 222 s planned (planned is a nominal worst-case; observed burn is much shorter), /mm/mill 7.61 vs 5 s, /mm/drill 11.13 vs 22 s, /pm/* ~23-28 vs 35-39 s, /dm/cylindrical_drill 30.82 vs 47 s. The observed distributions are the deliverable.
- Small-sample activities (n<10: /mm/drill 7, /pm/punch_ribbing 5, /pm/punch_recesses 5, /dm/cylindrical_drill 4, /dm/lower 4, /mm/transport_from_to 3, /pm/punch_gill 3) originally used the triangular (min, median, max) fallback from the fitting gate; 10<=n<30 use empirical quantile tables; only /hbw/unload (n=36) and /ov/burn (n=33) passed the parametric gate (triang, weibull_min).
- Activity x variant splits were not fitted: with 38 cases over 9 variants, no activity x variant cell reaches n>=10 (largest variant WF_101 has 6 cases); per-activity pooling is the deliverable per plan section 2.2.
- Arrivals: two_regime_bursts with empirical quantile tables as primary (burst size categorical n=14, intra-burst IAT n=24, inter-burst gap n=13); segmentation threshold 17.849 s = geometric midpoint of the empty IAT window (9.873, 32.267) - any threshold in that window gives the identical 14-burst segmentation. Exponential fallbacks: intra-burst Exp(lambda=0.4092/s, KS p=0.228), gap Exp(lambda=0.002534/s, KS p=0.445); Poisson(lambda=2.714) for burst size (KS p=0.081) - documented as fallbacks only. The observed process starts with a burst at t0 (no leading gap), so initial_burst uses the same categorical as burst_size; the simulator should release the initial burst at t0 and then alternate gap -> burst.
- Distribution review (Extraction 4): all 20 activity distributions and 3 arrival distributions re-verified by re-running fit_activity_durations (group_by=activity and activity_resource) - spec values match the fitting gate output verbatim; no corrections to activities were needed. Only /hbw/unload (triang, bootstrap KS p=0.48) and /ov/burn (weibull_min, bootstrap KS p=0.48) passed the parametric gate; all other activities use empirical quantile tables (10<=n<30) or triangular min/median/max (n<10). Triangular fallbacks understate std (e.g. /mm/drill fit std 2.42 vs empirical 5.46) - accepted as the gate's conservative small-sample choice.
- Near-zero duration clusters: the only sub-second successful durations are /hw/human_review (6 zero + 0.109/0.55/0.986 s, event-driven, handled) and the two 0.016 s /hbw/unload rows which are the failed 401 attempts (excluded with the 9 failed instances). No other near-zero clusters exist; no data-defect removals.
- Planned vs observed sanity check: observed means within ~25% of planned_operation_time for 12 of 19 activities; larger deviations are documented (e.g. /ov/burn 34.15 vs 222 s planned worst-case, /mm/mill 7.61 vs 5 s bimodal by resource, /wt 27.45 vs 22 s). The observed distributions are the deliverable; planned times are nominal only.
- Phase 4 correction (quantities-quality report D2/D3): added /hbw/store_empty_bucket (hbw_2, probability 1.0) to the WF_102 routing after the vgr_2 transport, with /ov/burn marked concurrent_with_previous=true, mirroring WF_104 — raw log shows the step in 100% of complete WF_102 cases (WF_102_15, WF_102_18; the two absent cases failed at the first /hbw/unload and never reached it); all other WF_102 fields re-verified against the raw log and unchanged.
- Phase 4 follow-up (orchestrator-confirmed): /vgr/pick_up_and_transport now uses PER-RESOURCE empirical quantile tables in the new resource_durations field - vgr_1 (n=84, mean 36.50 s, std 13.82 s, bimodal: ~11-21 s bucket moves + ~38-55 s transports) and vgr_2 (n=42, mean 40.83 s, std 4.23 s, tight 31.3-46.2 s) - because the variant step lists pin every /vgr occurrence to a specific resource; the pooled table (n=126) is retained as the fallback for any unpinned dispatch. /wt stays pooled (wt_1/wt_2 offset ~3.3 s accepted), /ov/burn keeps its pooled weibull_min fit with the 218.69 s outlier, /hbw/unload keeps triang.
- Phase 4 follow-up (orchestrator-confirmed): the 7 triangular-fallback activities (n<10) - /mm/drill (n=7), /pm/punch_ribbing (n=5), /pm/punch_recesses (n=5), /dm/cylindrical_drill (n=4), /dm/lower (n=4), /mm/transport_from_to (n=3), /pm/punch_gill (n=3) - are replaced by empirical quantile tables (ECDF, 21-point grid) despite n<10, to preserve the observed spread that the triangle understates (e.g. /mm/drill std 5.46 s empirical vs 2.42 s under the triangle; /mm/transport_from_to 6.39 vs 2.61 s). ECDF tables verified against the fitting tool's empirical stats (mean/std/min/max match exactly); means unchanged. This is a deliberate, user-confirmed override of the gate's N<10 triangular default.
- PHASE 5 CALIBRATION (orchestrator-confirmed, CHANGE 2): concurrent_with_previous flags relaxed so ONLY step pairs actually observed overlapping in the raw log are marked concurrent, targeting observed overlapping_steps_per_case = 1.571. The compiler (CONCURRENCY_JOIN='next') runs a cwp=true step's PREDECESSOR in the background while the flagged step runs in the foreground; background steps accumulate and are joined before the next non-concurrent step. Consequence: two CONSECUTIVE cwp=true flags chain, so the earlier background step overlaps BOTH the first flagged step and the second flagged step, creating an UNOBSERVED overlap pair. Observed overlapping unordered pairs (from control_policies.intra_case_concurrency, the calibrated raw-log concurrency structure): {/hbw/get_empty_bucket, /vgr/pick_up_and_transport}, {/hbw/store_empty_bucket, /ov/burn}, {/hbw/store_empty_bucket, /vgr/pick_up_and_transport}, {/hbw/store_empty_bucket, /wt/pick_up_and_transport}. KEPT (non-consecutive cwp flags, each yields exactly one observed pair): WF_101 (store_empty_bucket->vgr; get_empty_bucket->vgr), WF_103 (store_empty_bucket->vgr), WF_108 (ov/burn->store_empty_bucket; get_empty_bucket->vgr), WF_109 (store_empty_bucket->vgr), WF_1106 (ov/burn->store_empty_bucket; get_empty_bucket->vgr), WF_1107 (store_empty_bucket->vgr; get_empty_bucket->vgr). DROPPED (consecutive cwp flags that chained and produced the unobserved {/vgr, /vgr} pair): in WF_102, WF_104, WF_105 the /hbw/get_empty_bucket step's cwp flag was set true AND the following /vgr step's cwp flag was true; the get_empty_bucket flag is now set FALSE (the following /vgr flag stays true), matching the exact pattern already used in WF_108/1106/1107 (get_empty_bucket cwp=false, following vgr cwp=true). This removes the {vgr, vgr} chain overlap while preserving the observed {get_empty_bucket, vgr} pair. Net effect: every remaining cwp=true flag is non-consecutive and maps 1:1 onto an observed overlap pair, so the simulated overlapping_steps_per_case should fall from 2.329 toward the observed 1.571.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-22T08:14:46.706074+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-22T08:20:22.539487+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-22T08:20:22.552663+00:00 |
| variants | simulation-evaluator-agent | 2026-10-22T12:48:40.129976+00:00 |
| control_policies | simulation-evaluator-agent | 2026-10-23T09:15:26.542112+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-22T08:20:22.597414+00:00 |
| assumptions | simulation-evaluator-agent | 2026-10-22T12:50:35.739759+00:00 |
| activities | simulation-evaluator-agent | 2026-10-22T12:29:15.117694+00:00 |
| arrivals | distribution-fitting-agent | 2026-10-22T10:16:54.192496+00:00 |
