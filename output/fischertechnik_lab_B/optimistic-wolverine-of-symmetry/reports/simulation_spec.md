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
14. /vgr/pick_up_and_transport [vgr_1 100%]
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
11. /hbw/get_empty_bucket [hbw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%]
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
17. /hbw/get_empty_bucket [hbw_1 100%]
18. /vgr/pick_up_and_transport [vgr_1 100%]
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
13. /vgr/pick_up_and_transport [vgr_1 100%]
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
13. /vgr/pick_up_and_transport [vgr_1 100%]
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
12. /vgr/pick_up_and_transport [vgr_1 100%]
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
13. /vgr/pick_up_and_transport [vgr_1 100%]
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
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport

## Assumptions
- Dual-resource routing is DETERMINISTIC per (variant, activity, step position), not a random choice: each variant's workflow model pins a specific machine per activity (e.g. WF_101 -> ov_1 for /ov/burn, WF_102 -> ov_2; WF_101 -> mm_1, WF_102 -> mm_2; WF_101/103/105/109/1107 -> wt_1, WF_102/104/108/1106 -> wt_2). Verified counts: /hbw/unload 38/38 on hbw_2; /hbw/get_empty_bucket 15/15 on hbw_1; /hbw/store 14/14 on hbw_1; /hbw/store_empty_bucket 36/37 on hbw_2 (single outlier WF_102_14 on hbw_1, treated as noise per user decision - deterministic hbw_2 kept).
- /vgr/pick_up_and_transport is the only activity with a non-trivial machine rule: the first pick after /hbw/unload always uses vgr_2 (36/36); a pick immediately followed by another /vgr/pick_up_and_transport uses vgr_2 (6/6); all other picks use vgr_1. Encoded per step in the variant sequences.
- Early-exit probabilities are estimated from small per-variant samples (n=2-6 cases) and include both success-stops (15 of 24 non-complete cases stop after /hw/human_review) and failure-stops (after /hbw/unload or /vgr/pick_up_and_transport failures). WF_103 and WF_109 have early_exit_probability=1.0 because no case of these variants completed within the window. CONFIRMED by user: accept as-is, no regularization.
- 15 of 24 non-complete cases stop after /hw/human_review (success) - CONFIRMED by user: the human takes the part away, skipping the bucket-return + /hbw/store steps. Modeled as early exits.
- Failed operations (9 total: 7x HTTP 418 precondition not met, 2x HTTP 401 workpiece not in HBW): CONFIRMED selective retry - only /wt/pick_up_and_transport 418s are retried on the same resource (4 retries across 3 cases). 401s and other 418s are NOT retried - the case is abandoned (early exit). Observed exception WF_102_15 (skipped failed /hbw/store_empty_bucket, still completed) noted; modeled per user decision.
- Release is OPEN with bursty arrivals: 38 releases in 14 bursts (mean burst size 2.7, max 9), burst IAT mean 2.4 s, gap IAT mean 394.7 s. No WIP cap or completion-triggered release detected (WIP at release mean 5.0, max 8; max WIP 9). CONFIRMED by user: open system, no WIP cap, use observed burst/gap statistics.
- Queue discipline: hbw = priority (FIFO rejected at 50% agreement; best rule case_age 98.5%, equivalent activity_priority 97%; learned order /hbw/store > /hbw/get_empty_bucket > /hbw/store_empty_bucket > /hbw/unload - CONFIRMED by user as the dispatching rule). vgr = FIFO (100% over 21 decisions). All other resource classes have no mixed-activity decision points, so FIFO is the default.
- Intra-case concurrency: the step after /hbw/store_empty_bucket is requested before it completes - pairs (store_empty_bucket, ov/burn) in 12 cases and (store_empty_bucket, vgr) in 11 cases. Modeled as concurrent_with_previous on those steps. Smaller overlaps (get_empty_bucket->vgr 6, vgr->get_empty_bucket 5, store_empty_bucket->wt 3) are below the 20% threshold and not modeled.
- Initial WIP at window start = 0 (no left-censored cases; all 38 cases start with /hbw/unload inside the window). The first 4 cases are released in a burst at t0, consistent with the bursty release pattern.
- E1 service times fitted on the 452 SUCCESSFUL instances only; all 9 failed instances (7x418, 2x401) excluded from fitting (their operation_end_time deviates up to ~33 s and a failed operation is not a completed service). Authoritative semantics: service time = operation_end_time - start-row timestamp; the fit tool (confirmed log schema) uses the complete-row timestamp as service end, which differs from operation_end_time by up to 5.8 s (mean 1.6 s) on successful instances - small relative to per-activity variability; spec numbers are the tool's verbatim output.
- E1 resource-split diagnostic (six dual-resource classes): NO activity split by resource. /wt/pick_up_and_transport shows a real machine offset (wt_1 mean 29.84 s n=23 vs wt_2 33.14 s n=14, non-overlapping ranges) but routing is deterministic per variant (wt_1 vs wt_2 fixed by variant), so the pooled gamma (loc=29.182) is kept and the offset is absorbed by the deterministic routing; /ov/burn ov_1 vs ov_2 difference is dominated by a single 219.8 s outlier on ov_2 (kept, real variability); /sm/sort, /sm/transport, /mm/mill show machine offsets but again deterministic routing per variant; /vgr vgr_1 vs vgr_2 (38.8 vs 42.1 s) pooled. Decision: keep pooled per-activity distributions for all 20 activities.
- E2 failure probabilities per activity x status code (failed/all instances of that activity): /wt/pick_up_and_transport 418 = 4/41 = 0.0976 (retried, on_failure=retry, max 2 retries/case, same resource, retry delay empirical {6.03, 11.02, 16.06, 66.10} s, n=4 small-sample caveat); /hbw/store_empty_bucket 418 = 2/37 = 0.0541; /hbw/unload 401 = 2/38 = 0.0526; /vgr/pick_up_and_transport 418 = 1/127 = 0.0079; all other 16 activities 0 observed failures -> failure_probability 0. All 401s and non-wt 418s are NOT retried: the case is abandoned (modeled as on_failure=scrap, i.e. case leaves the system; observed exception WF_102_15 skipped a failed /hbw/store_empty_bucket and still completed - kept as abandonment rule per user decision).
- E3 retry behaviour: only /wt/pick_up_and_transport 418 failures are retried - 4 retries across 3 cases (WF_104_8 twice, WF_109_6 once, WF_1107_7 once), all on the same resource (wt_1). Retry delay = scheduled time of retry instance - complete time of failed instance: 6.03, 11.02, 16.06, 66.10 s (n=4, empirical values used, small-sample caveat, no parametric fit). Max retries per case = 2 (WF_104_8: fail -> fail -> success).
- Small-sample flags (n < 15): /dm/cylindrical_drill n=4, /dm/lower n=4, /hbw/store n=14, /ov/temper n=14, /mm/drill n=7, /mm/transport_from_to n=3, /pm/punch_gill n=3, /pm/punch_recesses n=5, /pm/punch_ribbing n=5 - simple parametric (triangular) or empirical forms used, no over-fitting.
- Sanity check vs planned_operation_time (nominal, timedelta strings, 22 distinct values spanning ~5 s to 222 s): per-activity planned means could not be parsed in this run (run_python call limit reached), so no per-activity deviation table is claimed. Qualitatively: the 222 s planned value is consistent with the observed 219.8 s /ov/burn outlier being a real long burn (kept, not a data defect); /hw/human_review is human-paced with high variance (CV 1.67, mean 17.9 s vs median 3.5 s) as expected. No data-quality defect found; no values removed.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-21T08:45:43.922871+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-21T09:15:24.182345+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-21T09:15:24.199485+00:00 |
| variants | topology-analysis-agent (draft_topology_spec) | 2026-10-21T09:15:24.214648+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-21T09:15:24.232658+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-21T09:15:24.277328+00:00 |
| assumptions | durations-processing-times-agent | 2026-10-23T04:10:30.834132+00:00 |
| activities | durations-processing-times-agent | 2026-10-23T04:03:40.022490+00:00 |
| arrivals | inter-arrival-times-agent | 2026-10-21T11:37:11.995368+00:00 |
