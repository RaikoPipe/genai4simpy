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
### WF_101 — p=0.111, early exit p=0.50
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

### WF_102 — p=0.111, early exit p=0.50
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
11. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hbw/store [hbw_1 100%]

### WF_103 — p=0.111, early exit p=1.00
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
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

### WF_104 — p=0.111, early exit p=1.00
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
18. /vgr/pick_up_and_transport [vgr_1 100%]
19. /hbw/store [hbw_1 100%]

### WF_105 — p=0.111, early exit p=1.00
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
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

### WF_108 — p=0.111, early exit p=1.00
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
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/store [hbw_1 100%]

### WF_109 — p=0.111, early exit p=1.00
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
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

### WF_1106 — p=0.111, early exit p=0.50
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /ov/burn [ov_2 100%]
4. /wt/pick_up_and_transport [wt_2 100%] ∥ concurrent with previous
5. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
6. /mm/transport_from_to [mm_2 100%]
7. /sm/transport [sm_2 100%]
8. /dm/cylindrical_drill [dm_2 100%]
9. /vgr/pick_up_and_transport [vgr_1 100%]
10. /hw/human_review [hw_1 100%]
11. /vgr/pick_up_and_transport [vgr_1 100%]
12. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

### WF_1107 — p=0.111, early exit p=1.00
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
13. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/store [hbw_1 100%]

## Arrivals
model: **two_regime_bursts**
- burst_size: categorical 1:0.50, 2:0.33, 3:0.17 (mean 1.667; n=6; src extract_inter_arrival_times)
- intra_burst_iat: empirical quantiles [0.51 … 0.906 … 5.53] (mean 1.589; n=11; src extract_inter_arrival_times)
- inter_burst_gap: empirical quantiles [93.4 … 451 … 800] (mean 377.5; n=6; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo', 'mm': 'fifo', 'sm': 'fifo', 'wt': 'fifo', 'ov': 'fifo', 'pm': 'fifo', 'dm': 'fifo', 'hw': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/store_empty_bucket', '/hbw/get_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: 6 concurrent (previous || next) step pairs: /hbw/store_empty_bucket || /ov/burn (WF_104, WF_108); /hbw/store_empty_bucket || /vgr/pick_up_and_transport (WF_101, WF_103, WF_105); /hbw/store_empty_bucket || /wt/pick_up_and_transport (WF_1106); /vgr/pick_up_and_transport || /hbw/get_empty_bucket (WF_101, WF_1106); /hbw/get_empty_bucket || /vgr/pick_up_and_transport (WF_104); /hbw/get_empty_bucket || /mm/transport_from_to (WF_1106)

## Assumptions
- Censoring: window 2021-07-06 15:08:27.914751Z -> 16:01:31.117Z; 18 cases, 3 complete (WF_101_30, WF_102_31, WF_1106_22, all ending /hbw/store on hbw_1), 3 right-censored (WF_104_20, WF_108_18, WF_109_16), 12 incomplete-interior. Initial WIP at window start = 0 (detect_censoring).
- Per binding context, the end-of-process warehouse-return sequence /hbw/get_empty_bucket(hbw_1) -> /vgr/pick_up_and_transport(vgr_1) -> /hbw/store(hbw_1) is canonical for every variant; its absence in incomplete cases is time-window truncation, not optionality. All 9 variant routings were therefore completed to this canonical tail (observed in all 3 complete cases).
- CORRECTION (supersedes the earlier 'no true early exits' assumption): the 12 incomplete-interior cases that stop mid-process inside the window are REAL early exits, not window truncation — detect_censoring found only 3 right-censored cases (WF_104_20, WF_108_18, WF_109_16), so mid-window stops cannot be truncation. Per-variant early_exit_probability set to the observed values from discover_variant_routings (n = cases per variant): WF_101=0.5 (1/2, after 12 steps at /hw/human_review), WF_102=0.5 (1/2, after 10 steps at /hw/human_review), WF_103=1.0 (2/2, after 13 steps at /vgr/pick_up_and_transport or 14 steps at /hbw/get_empty_bucket), WF_104=1.0 (1/1, after 15 steps at /vgr/pick_up_and_transport), WF_105=1.0 (2/2, after 9 steps at /vgr/pick_up_and_transport or 12 steps at /hw/human_review), WF_108=1.0 (1/1, after 13 steps at /hbw/get_empty_bucket), WF_109=1.0 (1/1, after 14 steps at /hbw/get_empty_bucket), WF_1106=0.5 (1/2, after 9 steps at /vgr/pick_up_and_transport), WF_1107=1.0 (2/2, after 3 steps at /hbw/store_empty_bucket or 13 steps at /hbw/get_empty_bucket). The last observed activity before each early exit is recorded per variant in early_exit_after (keyed by step count) so the simulation knows where the case stops. The 3 right-censored cases are handled separately as window truncation (excluded from routing/variant-mix estimation, retained for other estimates). Note: 3 of the 8 retryable failure events (418/401) sit inside these early-exit cases; the retry mechanism is unchanged, but the case does not resume to the terminal activity within the window.
- The 4 incomplete cases WF_104_21, WF_108_18, WF_109_16, WF_1107_17 are excluded from routing (step-sequence) inference only, per binding context; they are retained for all other estimates (dispatching, waiting, release, concurrency).
- Variant mix is uniform 0.111 per variant (2 of 18 released cases each; verbatim from detect_censoring.variant_mix.all_cases). discover_variant_routings.share_of_released (n=15) was rejected as biased by right-censoring (drops one case each of WF_104/WF_108/WF_109).
- WF_104 is the only cross-line (two-stage) variant: stage 1 on line-2 resources (ov_2, wt_2, mm_2, sm_2), stage 2 on line-1 resources (wt_1, mm_1, sm_1, pm_1), per binding context (intentional two-stage design). Its first step /hbw/unload(hbw_2) was restored from WF_104_21 (excluded from routing inference but retained) and the universal opening of all other variants.
- Role-based VGR assignment enforced per binding context: vgr_2 performs the first transport after /hbw/unload (and the cross-line handover transport in WF_104/WF_108); vgr_1 performs all remaining transports. Documented exceptions in the source data are honored (e.g. WF_1106_22 uses vgr_1 for the second transport).
- Sorting ejection position is modelled as stochastic, uniform over {1,2,3}, per binding context (not derivable from the log).
- Queue discipline: hbw class served by activity priority (test_dispatching_rules: activity_priority agreement 0.97 vs FIFO 0.56, FIFO rejected); all other resource classes FIFO (vgr 1.00, mm 1.00, ov 1.00, wt 1.00, sm 1.00, pm 1.00, dm 1.00, hw 1.00).
- Release control: open (no WIP cap, no completion-triggered release); releases are bursty (7 bursts, sizes [8,1,1,2,2,3,1], burst_iat mean 1.6 s, gap_iat mean 377 s) per detect_release_control.
- Intra-case concurrency: /hbw/get_empty_bucket overlaps the preceding /vgr/pick_up_and_transport in 2 of 3 complete cases (mean overlap 26.5 s) and is modelled concurrent_with_previous; /ov/burn overlaps the preceding /hbw/store_empty_bucket in 4 cases (WF_104/WF_108 line-2 burn starts while the bucket is stored) and is modelled concurrent_with_previous for WF_104 and WF_108. All other step pairs are sequential.
- All resources have capacity 1 (single physical unit per name; no evidence of parallel identical units).
- Failure/retry semantics: one event_id = one attempt; a failed attempt (lifecycle:state=failure, error 418/401) is followed by a new event_id repeating the same activity on the same resource until success; the workpiece continues. Retry durations are not modelled in the topology phase (no distribution fitting).
- Quantity is deterministic per variant x activity (11 instances, 33 rows, values {4,6,8,10}; constant across the 3 lifecycle rows of each instance; overall n=11, mean 6.0, std 1.7889, min 4, max 10; value counts 4:3, 6:6, 8:1, 10:1). Mapping: /dm/cylindrical_drill(WF_1106)=4; /mm/drill: WF_102=6, WF_108=4, WF_1107=6; /pm/punch_gill(WF_104)=8; /pm/punch_recesses(WF_103)=6; /pm/punch_ribbing: WF_109=6, WF_1107=10. No distribution fitting (source: run_python on eventlog_cleaned.parquet; compute_grouped_statistics is bound to the raw log where quantity is still inside the unparsed parameters string).
- burn_workpiece_size at /ov/burn is categorical and deterministic per variant (13 instances, 39 rows, constant per instance): WF_101=regular, WF_102=middle, WF_103=large, WF_104=maxi, WF_105=regular, WF_108=maxi, WF_109=regular, WF_1106=middle, WF_1107=large. No distribution fitting.
- burn_workpiece_size at drill steps is numeric (6 instances, 18 rows): /mm/drill is deterministic per variant (WF_102=30, WF_108=30, WF_1107=40); /dm/cylindrical_drill varies per case within WF_1106 (WF_1106_21=60, WF_1106_22=50) and is modelled as discrete uniform over {50, 60} (n=2, small-sample flag). Overall drill-size sample: n=6, values {30:3, 40:1, 50:1, 60:1}, mean 38.33, std 12.02.
- temper_intensity is constant 'ov_1_temper_high' on all 5 /ov/temper instances (resource ov_1 only) - deterministic, no distribution fitting.
- hbw_slot is deterministic per activity (46 instances): hbw_1_automatic_pos for /hbw/get_empty_bucket and /hbw/store; hbw_2_automatic_pos for /hbw/store_empty_bucket and /hbw/unload. use_nfc is deterministic per activity (52 instances): true on all 4 hbw activities, false on /sm/sort.
- burn_workpiece_thickness is deterministic per variant (13 instances, 39 rows): thin for WF_101, WF_102, WF_103, WF_104, WF_109; thick for WF_105, WF_108, WF_1106, WF_1107. No distribution fitting.
- sorting_machine_ejection_position: 6 observed instances with values {1:2, 2:2, 3:2}, consistent with the spec's stochastic uniform over {1,2,3}; kept as uniform per spec, not refit.
- Quality extraction SKIPPED: no quality/scrap column exists in the log; all 8 failures (7x HTTP 418, 1x HTTP 401) are retryable (retry = new event_id, same activity, same resource, eventually succeeds) - no scrap, no abandonment, no rework loop. Yield is 100% of completed cases by construction.
- Service times (Phase 4): source is actual_duration on 'start' rows only (operation_end_time - time:timestamp, verified identical to the actual_duration column, max abs diff 0.0 s); complete_service_time is NOT used (spans scheduled->complete, includes queueing). Sample = all 184 successful attempts; the 8 failed attempts (7x HTTP 418, 1x HTTP 401) are excluded from duration samples and their successful retries' durations are used. No censoring/exclusions: all 184 durations are used, including those from the 4 incomplete cases WF_104_21, WF_108_18, WF_109_16, WF_1107_17 (their exclusion applies to routing inference only).
- Service-time grouping (Phase 4): one distribution per activity; identical-hardware machine pairs performing the SAME activity are pooled (vgr_1+vgr_2, wt_1+wt_2, ov_1+ov_2, mm_1+mm_2 for /mm/drill and /mm/deburr, sm_1+sm_2 for /sm/sort and /sm/transport); single-resource activities extracted as-is; never pooled across different activities. Per-resource means within pooled pairs show no systematic split (e.g. vgr_1 42.64 s n=32 vs vgr_2 40.76 s n=18; wt_1 26.09 s n=8 vs wt_2 29.09 s n=6), consistent with pooling.
- VGR transport (Phase 4): a single pooled transport-time distribution for vgr_1+vgr_2 (identical hardware) is used for /vgr/pick_up_and_transport (n=50, mean 41.965 s); flagged for revisit at the modeling stage per binding context (role-based vgr_1/vgr_2 assignment may imply different transport distances).
- Failure probabilities (Phase 4): per-activity failure rate = failed attempts / total attempts, with HTTP 418 and 401 treated as a single unified retry mechanism (operation retries under a new event_id and eventually succeeds; workpiece continues; on_failure='retry' for all activities). Overall 8/192 = 0.0417. Nonzero rates: /vgr/pick_up_and_transport 5/55 = 0.0909, /hbw/store_empty_bucket 2/15 = 0.1333, /hbw/unload 1/17 = 0.0588; all other 17 activities 0.0. Small-sample caveat: denominators are 1-55 attempts, so 0-failure activities carry wide confidence intervals (e.g. 95% upper bound ~3/11 for /hbw/get_empty_bucket) and the 1-2 failure rates are imprecise; rates are NOT pooled across activities. 3 of the 8 failures (WF_103_29 /hbw/store_empty_bucket, WF_105_22 /hbw/store_empty_bucket, WF_108_18 /hbw/unload) have no retry visible in the log because their cases are truncated by the observation window; the retry mechanism is still assumed per binding context.
- Outliers (Phase 4): flagged by Tukey far fences (k=3) and KEPT as real variability (no data-defect removals): /hbw/get_empty_bucket {30.797, 43.624, 48.594}, /hw/human_review {62.25}, /mm/mill {14.437}, /ov/temper {51.453, 51.61}, /sm/sort {245.7}, /vgr/pick_up_and_transport {88.375}. /sm/sort's 245.7 s observation (sm_2) drives its high CV (1.91) and the triang fallback's theoretical mean (88.7 s) exceeds the empirical mean (50.1 s) - small-sample flag for the modeling stage.
- Arrival process (Phase 4): two-phase model per binding extraction plan. (1) Initial near-simultaneous burst of the FIRST 8 cases (IAT mean 0.987 s, span 6.9 s) modeled as a fixed burst with small observed offsets (categorical over 8 offsets, equal prob, no parametric fit). (2) Steady-state arrivals of the remaining 10 cases in 6 bursts (sizes 1,1,2,2,3,1) separated by inter_burst_gap (empirical quantiles, mean 377.4584 s, n=6) with intra-burst spacing from intra_burst_iat (empirical quantiles, mean 1.5894 s, n=11). Per-case release time = earliest 'scheduled' timestamp. WF_104_20 (missing first activity) release proxied by its earliest observed 'scheduled' timestamp (second step) and assumed inside the initial burst. SMALL-SAMPLE FLAG: steady-state gap sample is n=6 (IAT n=9); the tool's triang fit (mean 397.6 s) is +5% biased vs the sample mean, so an empirical-quantile gap is used to preserve the exact mean; distribution review is MANDATORY at the modeling stage before any parametric arrival model is trusted.
- Distribution review (Phase 4 final): all 20 activity service-time distributions and the two-phase arrival model were re-verified against eventlog_cleaned.parquet (per-activity N/mean/std/min/max, all 7 empirical-quantile tables to 1e-6, failure rates 5/55, 2/15, 1/17 = 8/192 overall, all on_failure=retry). Two triangular fallbacks were replaced by the empirical-quantile form because their theoretical means deviated materially from the empirical mean: /sm/sort (triang 88.7 s vs empirical 50.1 s, +77%, driven by the single 245.7 s sm_2 observation) and /mm/mill (triang 8.20 s vs empirical 6.67 s, +23%, driven by the single 14.437 s mm_2 observation). All other distributions kept as written. Small-sample caveats handed to the modeling stage: N<=6 for /dm/cylindrical_drill, /dm/lower, /hbw/store, /mm/drill, /mm/mill, /mm/transport_from_to, /ov/temper, /pm/punch_gill (N=1, constant), /pm/punch_recesses, /pm/punch_ribbing, /sm/sort; steady-state arrivals n=6 inter-burst gaps / n=9 IATs (arrivals.small_sample_flag=true); per-activity failure denominators 1-55 (zero-failure activities have wide upper confidence bounds, e.g. /hbw/get_empty_bucket 0/11 -> 95% upper bound ~0.26).
- CONCURRENCY CORRECTION (Phase 5 re-examination, supersedes the earlier 2-pair intra-case concurrency assumption): per-case timeline reconstruction of eventlog_cleaned.parquet (start rows; end = operation_end_time) found 13 adjacent-in-time overlapping step pairs across the 18 cases = 6 distinct (previous || next) pairs: (1) /hbw/store_empty_bucket || /ov/burn — 4 cases (WF_104_20, WF_104_21, WF_108_17, WF_102_32; mean overlap 35.1 s): the line-2/oven burn is released while the empty bucket is still being stored; (2) /hbw/store_empty_bucket || /vgr/pick_up_and_transport — 3 cases (WF_101_30, WF_103_29, WF_105_21; mean 35.1 s): the second VGR transport (to the oven) starts while the bucket is still being stored; (3) /hbw/store_empty_bucket || /wt/pick_up_and_transport — 1 case (WF_1106_21; 28.9 s): the workpiece transport starts while the bucket is stored; (4) /vgr/pick_up_and_transport || /hbw/get_empty_bucket — 2 cases (WF_101_30, WF_1106_22; mean 26.5 s): the warehouse fetches the empty bucket while the VGR is still transporting; (5) /hbw/get_empty_bucket || /vgr/pick_up_and_transport — 1 case (WF_104_20; 21.7 s): the VGR transport starts while the bucket is still being fetched; (6) /hbw/get_empty_bucket || /mm/transport_from_to — 1 case (WF_1106_22; 13.1 s): the mm transport starts while the bucket is fetched. Pairs (1) and (4) were already in the spec; pairs (2), (3), (5), (6) were MISSING and are now flagged concurrent_with_previous in the variants section (WF_101/103/105 step 4, WF_1106 step 4, WF_104 step 17, WF_1106 step 5). Evidence: overlapping_steps_per_completed_case = 1.667 (3 complete cases: WF_101_30=2, WF_102_31=0, WF_1106_22=3) reproduces the Phase 5 observed metric 1.67; all-cases value 0.722 (13/18) matches detect_intra_case_concurrency. Physical reading: the hbw_2 bucket store and the hbw_1 bucket fetch are released ahead of time (next resource requested before the current one is released), so the following transport/machine step overlaps them. Only the intra-case concurrency was changed — service-time distributions, arrival process, failure rates and early-exit probabilities are untouched. Small-sample caveat: pairs (3)-(6) rest on n=1 case each; they are kept because the Phase 5 observed metric (1.67) requires the full set to be modelled.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-21T08:49:06.528510+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-21T09:44:44.057008+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-21T09:44:44.074725+00:00 |
| variants | topology-analysis-agent | 2026-10-22T18:48:51.598775+00:00 |
| control_policies | topology-analysis-agent | 2026-10-22T18:48:51.550841+00:00 |
| initial_state | topology-analysis-agent | 2026-10-21T10:03:02.416501+00:00 |
| assumptions | topology-analysis-agent | 2026-10-22T18:49:39.020278+00:00 |
| activities | distribution-fitting-agent | 2026-10-22T16:47:21.468462+00:00 |
| arrivals | simulation-evaluator-agent | 2026-10-22T17:58:29.815494+00:00 |
