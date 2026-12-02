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
| /mm/deburr | mm_1, mm_2 | triang(c=0.3596, loc=14.05, scale=1.001) (mean 14.46; n=9; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_1, mm_2 | triang(c=0.6725, loc=5.281, scale=15.62) (mean 14.44; n=4; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | empirical quantiles [5.05 … 5.1 … 14.4] (mean 6.672; n=6; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_2 | triang(c=0.5, loc=12.59, scale=0.547) (mean 12.87; n=2; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | empirical quantiles [21.4 … 31.6 … 41.8] (mean 30.14; n=13; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | triang(c=0.5924, loc=51.45, scale=0.157) (mean 51.54; n=5; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | constant(value=27.48) (mean 27.48; n=1; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.5, loc=23.45, scale=0.375) (mean 23.64; n=2; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.5, loc=23.56, scale=7.657) (mean 27.39; n=2; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1, sm_2 | empirical quantiles [8.36 … 12.1 … 246] (mean 50.15; n=6; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | triang(c=0.537, loc=14.39, scale=7.188) (mean 17.52; n=9; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | empirical quantiles [13.1 … 42.8 … 88.4] (mean 41.97; n=50; src fit_activity_durations) | 0.091 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [25.9 … 26.4 … 29.2] (mean 27.38; n=14; src fit_activity_durations) | 0.000 |

## Variants
### WF_101 — p=0.133, early exit p=0.00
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

### WF_102 — p=0.133, early exit p=0.00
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

### WF_103 — p=0.133, early exit p=0.00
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
15. /vgr/pick_up_and_transport [vgr_1 100%]
16. /hbw/store [hbw_1 100%]

### WF_104 — p=0.067, early exit p=0.00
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
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

### WF_105 — p=0.133, early exit p=0.00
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
13. /hbw/store [hbw_1 100%]

### WF_108 — p=0.067, early exit p=0.00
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

### WF_109 — p=0.067, early exit p=0.00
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
15. /vgr/pick_up_and_transport [vgr_1 100%]
16. /hbw/store [hbw_1 100%]

### WF_1106 — p=0.133, early exit p=0.00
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

### WF_1107 — p=0.133, early exit p=0.00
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
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/store [hbw_1 100%]

## Arrivals
model: **two_regime_bursts**
- burst_size: categorical 1:0.57, 2:0.29, 3:0.14 (mean 1.571; n=7; src extract_inter_arrival_times)
- intra_burst_iat: empirical quantiles [0.51 … 0.906 … 5.53] (mean 1.589; n=11; src extract_inter_arrival_times)
- inter_burst_gap: triang(c=0.2915, loc=93.41, scale=706.6) (mean 377.5; n=6; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/store_empty_bucket', '/hbw/get_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn

## Assumptions
- Service duration = operation_end_time - time:timestamp on the START row only; complete_service_time (includes queueing) never used.
- The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are RETAINED for duration statistics per binding rules (all their lifecycle rows are complete); this overrides the default exclusion of initial_state.excluded_from_estimation for this extraction only.
- Service-time fits use successful attempts only (184 of 192). The 8 failed attempts (7x HTTP 418, 1x HTTP 401) are excluded from fits; their spans are time-to-failure diagnostics, not service times.
- Per-activity failure rate p_fail = failed attempts / total attempts, with 418 and 401 unified as one retryable failure class: /hbw/store_empty_bucket 2/15=0.1333, /hbw/unload 1/17=0.0588, /vgr/pick_up_and_transport 5/55=0.0909; all other activities 0.
- 3 of the 8 failures (2x /hbw/store_empty_bucket, 1x /hbw/unload) have no observed retry event in the log window; on_failure='retry' is retained for them as a modeling assumption (the 5 /vgr failures do show observed successful retries as new event_ids).
- Single pooled /vgr/pick_up_and_transport distribution (vgr_1+vgr_2) per binding context. Diagnostic split: vgr_1 n=32 mean 42.64s std 15.81s vs vgr_2 n=18 mean 40.76s std 3.73s; first transports (all vgr_2) n=16 mean 40.42s std 3.83s vs subsequent n=34 mean 42.69s std 15.32s. Flagged for revisit at the modeling stage.
- Outliers flagged by Tukey far fences (k=3) are KEPT (no documented data-quality defect): /sm/sort 245.700s, /vgr 88.375s, /mm/mill 14.437s, /hw/human_review 62.250s, /hbw/get_empty_bucket 48.594s/43.624s/30.797s, /ov/temper 51.610s/51.453s.
- Small-n activities (n<10) use low-parameter fallbacks from the fitting gate: triangular(min, median, max) for n>=2, constant for n=1; empirical quantile tables for n>=10 where no parametric fit passed the moment/tail/bootstrap-KS gate.
- Per-resource diagnostics for pooled pairs: /ov/burn ov_1 n=8 mean 27.20s vs ov_2 n=5 mean 34.85s (likely workpiece-size driven, not resource-driven); /sm/transport sm_1 n=5 mean 19.92s vs sm_2 n=4 mean 14.53s; /wt wt_1 n=8 mean 26.09s vs wt_2 n=6 mean 29.09s; /mm/mill mm_1 n=5 mean 5.12s vs mm_2 n=1 14.437s. Pooled fits retained per plan; noted for the modeling stage.
- Quantities are deterministic variant-level constants (no distribution): /mm/drill quantity WF_102=6, WF_108=4, WF_1107=6; /dm/cylindrical_drill quantity WF_1106=4; /pm/punch_recesses quantity WF_103=6; /pm/punch_ribbing quantity WF_109=6, WF_1107=10; /pm/punch_gill quantity WF_104=8. burn_workpiece_size at /ov/burn is a per-variant constant: WF_101=regular, WF_105=regular, WF_109=regular, WF_102=middle, WF_1106=middle, WF_103=large, WF_1107=large, WF_104=maxi, WF_108=maxi. Drill size (mm) at /mm/drill: WF_102=30, WF_108=30, WF_1107=40. At /dm/cylindrical_drill WF_1106 shows within-variant variability (60 vs 50, n=2) -> modeled as uniform {50, 60}.
- Arrivals finalised as two-phase two_regime_bursts: Phase 1 = one initial burst of exactly 8 cases (initial_burst categorical [8]); Phase 2 steady state = bursts of size categorical {1:0.5714, 2:0.2857, 3:0.1429} (n=7 steady-state bursts), intra-burst IAT empirical quantiles (n=11 pooled, mean 1.5894 s), inter-burst gap triangular (n=6, mean 377.458 s). The mixed overall mean IAT 134.249 s is diagnostic only and is NOT used as a parameter. The 633.497 s Phase1->Phase2 transition gap is included in the 6-gap pool.
- Distribution review corrections: /mm/mill and /sm/sort switched from the triangular(min,median,max) fallback to the empirical quantile table because the single high outlier (14.437 s / 245.7 s) made the triangular mean deviate +22.8% / +77% from the empirical mean; the quantile table is the sample's own bounded CDF and preserves the observed mean and spread. All other activity distributions kept verbatim from fit_activity_durations.
- Failure rates finalised as per-activity Bernoulli retry with eventual success (unified 418/401 retryable class): /hbw/store_empty_bucket 2/15=0.1333 (Wilson95 [0.037,0.379]), /vgr/pick_up_and_transport 5/55=0.0909 (Wilson95 [0.040,0.196]), /hbw/unload 1/17=0.0588 (Wilson95 [0.011,0.270]); all other activities 0. 3 of 8 failures have no observed retry in the window; on_failure='retry' retained as a modeling assumption.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-22T05:07:46.612987+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-22T05:26:47.761940+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-22T05:26:47.781778+00:00 |
| variants | topology-analysis-agent | 2026-10-22T05:39:49.627306+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-22T05:26:47.841674+00:00 |
| initial_state | topology-analysis-agent | 2026-10-22T05:40:39.701814+00:00 |
| assumptions | distribution-fitting-agent | 2026-10-22T07:12:02.867373+00:00 |
| activities | distribution-fitting-agent | 2026-10-22T07:09:16.649510+00:00 |
| arrivals | distribution-fitting-agent | 2026-10-22T07:11:17.991518+00:00 |
