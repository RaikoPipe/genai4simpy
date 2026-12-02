# Simulation specification (generated from simulation_spec.json — do not edit)

## Window
t0 2021-07-01T18:48:23.227456+00:00 · horizon 5462 s · first /hbw/unload · terminal /hbw/store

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
| /dm/cylindrical_drill | dm_2 | triang(c=0.5, loc=39.08, scale=7.75) (mean 42.95; n=2; src fit_activity_durations) | 0.000 |
| /dm/drill | dm_2 | triang(c=0.3658, loc=15.81, scale=26.14) (mean 27.13; n=4; src fit_activity_durations) | 0.000 |
| /dm/lower | dm_2 | triang(c=0.9688, loc=13.83, scale=0.016) (mean 13.84; n=4; src fit_activity_durations) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | empirical quantiles [33 … 36.7 … 48.1] (mean 38.38; n=14; src fit_activity_durations) | 0.000 |
| /hbw/store | hbw_1 | empirical quantiles [30.7 … 39.3 … 40.2] (mean 37.2; n=13; src fit_activity_durations) | 0.000 |
| /hbw/store_empty_bucket | hbw_2 | uniform(loc=31.73, scale=12.3) (mean 37.01; n=34; src fit_activity_durations) | 0.000 |
| /hbw/unload | hbw_2 | empirical quantiles [0.0312 … 36 … 51.2] (mean 36.18; n=37; src fit_activity_durations) | 0.054 |
| /hw/human_review | hw_1 | empirical quantiles [0.328 … 27.1 … 185] (mean 46.81; n=15; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | empirical quantiles [13.8 … 14.2 … 66.6] (mean 18.08; n=14; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_2 | triang(c=0.3566, loc=5.078, scale=27.12) (mean 13.71; n=8; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | triang(c=0.1645, loc=5.078, scale=1.234) (mean 5.518; n=7; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_1, mm_2 | triang(c=0.5, loc=12.2, scale=0.25) (mean 12.33; n=2; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | empirical quantiles [26.4 … 31.5 … 41.5] (mean 32.92; n=18; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | triang(c=0.07038, loc=51.44, scale=1.563) (mean 51.72; n=8; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | triang(c=0.9102, loc=23.86, scale=3.829) (mean 26.56; n=4; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.5, loc=23.67, scale=0.157) (mean 23.75; n=2; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.5, loc=23.34, scale=0.453) (mean 23.57; n=2; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1, sm_2 | triang(c=0.1244, loc=8.578, scale=12.69) (mean 11.14; n=7; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | empirical quantiles [14.2 … 14.7 … 15] (mean 14.69; n=10; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | empirical quantiles [10.8 … 41.8 … 52.2] (mean 34.47; n=68; src fit_activity_durations) | 0.044 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [29.1 … 29.3 … 29.5] (mean 29.32; n=15; src fit_activity_durations) | 0.000 |

## Variants
### WF_101 — p=0.108, early exit p=0.50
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

### WF_102 — p=0.135, early exit p=0.60
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 60%, vgr_1 40%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous
5. /wt/pick_up_and_transport [wt_2 100%]
6. /mm/drill [mm_2 100%]
7. /sm/transport [sm_2 100%]
8. /dm/lower [dm_2 100%]
9. /vgr/pick_up_and_transport [vgr_1 100%]
10. /hw/human_review [hw_1 100%]
11. /hbw/get_empty_bucket [hbw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

### WF_103 — p=0.135, early exit p=0.60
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
15. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

### WF_104 — p=0.081, early exit p=1.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous
5. /wt/pick_up_and_transport [wt_2 100%]
6. /sm/sort [sm_2 100%]
7. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
8. /vgr/pick_up_and_transport [vgr_1 100%]
9. /wt/pick_up_and_transport [wt_1 100%]
10. /mm/deburr [mm_1 100%]
11. /sm/transport [sm_1 100%]
12. /pm/punch_gill [pm_1 100%]
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hw/human_review [hw_1 100%]
15. /vgr/pick_up_and_transport [vgr_2 100%]
16. /hbw/store_empty_bucket [hbw_2 100%]
17. /ov/burn [ov_2 100%] ∥ concurrent with previous
18. /wt/pick_up_and_transport [wt_2 100%]
19. /mm/mill [mm_2 100%]
20. /sm/sort [sm_2 100%]
21. /vgr/pick_up_and_transport [vgr_2 100%]
22. /vgr/pick_up_and_transport [vgr_1 100%]
23. /vgr/pick_up_and_transport [vgr_1 100%]

### WF_105 — p=0.108, early exit p=0.50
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

### WF_108 — p=0.081, early exit p=0.67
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
14. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
15. /hbw/store [hbw_1 100%]

### WF_109 — p=0.081, early exit p=0.33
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
15. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

### WF_1106 — p=0.162, early exit p=0.83
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous
5. /wt/pick_up_and_transport [wt_2 100%]
6. /mm/transport_from_to [mm_2 100%]
7. /sm/transport [sm_2 100%]
8. /dm/drill [dm_2 100%]
9. /vgr/pick_up_and_transport [vgr_1 100%]
10. /hw/human_review [hw_1 100%]
11. /vgr/pick_up_and_transport [vgr_1 100%]
12. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
13. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
14. /hbw/store [hbw_1 100%]

### WF_1107 — p=0.108, early exit p=0.75
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /mm/transport_from_to [mm_1 100%]
7. /sm/transport [sm_1 100%]
8. /pm/punch_gill [pm_1 100%]
9. /vgr/pick_up_and_transport [vgr_1 100%]
10. /hw/human_review [hw_1 100%]
11. /hbw/get_empty_bucket [hbw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

## Arrivals
model: **two_regime_bursts**
- burst_size: categorical 1:0.33, 2:0.25, 3:0.08, 5:0.25, 9:0.08 (mean 3.083; n=12; src extract_inter_arrival_times)
- intra_burst_iat: empirical quantiles [0.51 … 1.08 … 16.2] (mean 1.974; n=25; src extract_inter_arrival_times)
- inter_burst_gap: empirical quantiles [33.3 … 417 … 989] (mean 418.8; n=11; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/get_empty_bucket || /vgr/pick_up_and_transport; /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket

## Assumptions
- Early exits are real process terminations, not window truncation: 24/37 cases (65%) end without the terminal activity /hbw/store, but every one of them has its last row as 'complete' with no pending 'scheduled' row, and a median gap of 2564 s (max 4839 s) to the window end, versus a typical within-case next-step scheduling latency of 0.02 s (p90 6.1 s). They are modelled as variant-specific early exits (scrap/abandonment) with the per-variant probabilities from discover_variant_routings.
- No retries are observed in the data, contradicting the context statement 'a retry of a failed operation appears as a new activity instance': all 5 failed instances (3x 418 on /vgr/pick_up_and_transport at vgr_1, 2x 401 on /hbw/unload at hbw_2) are the LAST activity of their case, and no case has a later instance of the same activity. The 12 consecutive same-activity pairs in the log are all /vgr/pick_up_and_transport and are the normal multi-leg transport pattern present in the variant routings, not retries. Failures are therefore modelled as case termination (early exit at the failed step).
- Queue discipline: hbw uses activity priority with /hbw/store_empty_bucket ahead of /hbw/unload (FIFO agreement 50.8% vs case_age/activity_priority 100% over 65 decision points; 122 overtakes of unload by store_empty_bucket). vgr is FIFO (100% agreement over 15 decision points). All other resource classes (dm, hw, mm, ov, pm, sm, wt) show 100% extraneous waiting and no overtaking, so FIFO is the default there.
- Release control is open with bursty arrivals: 37 releases in 12 bursts (burst sizes 9,1,5,5,2,2,2,1,1,5,1,3; mean 3.08), burst IAT mean 1.97 s (n=25), gap IAT mean 418.8 s (n=11). No WIP cap detected (WIP at release 0-8, max WIP 9) and completion-triggered release is not supported (within-30 s lift 0.75 < 1).
- Intra-case concurrency is modelled for 4 (previous, next) pairs that overlap in a material share of cases: /hbw/store_empty_bucket -> /ov/burn (17 cases, mean overlap 35.5 s), /hbw/store_empty_bucket -> /vgr/pick_up_and_transport (13, 28.8 s), /vgr/pick_up_and_transport -> /hbw/get_empty_bucket (5, 17.2 s), /hbw/get_empty_bucket -> /vgr/pick_up_and_transport (4, 22.3 s). 81% of cases have at least one overlapping step pair (1.05 overlapping steps per case).
- All 15 resources have capacity 1 (verified: max concurrent service on any resource = 1).
- WF_104 has no complete case in the window; its main_sequence is the longest observed partial sequence (23 steps) and its early_exit_probability is 1.0. The true full route of WF_104 is unknown.
- Resource selection is deterministic per variant/step except two steps with observed probabilistic choice: WF_102 step 2 /vgr/pick_up_and_transport (vgr_2 0.6 / vgr_1 0.4) and WF_104 step 7 /vgr/pick_up_and_transport (vgr_1 0.5 / vgr_2 0.5).
- About 52% of all waiting time (50.5% at hbw) occurs while the resource is idle (extraneous: hand-off/transport/release delay); this is not modelled as resource queueing and will be captured by the waiting-time distributions fitted in a later phase.
- Initial WIP at window start is 0 (no left-censored cases); the simulation starts empty.
- dm_1 does not appear in the data; the drilling machine is dm_2 only (the column-mapping report's 'dm_1/2' is corrected to dm_2).
- Service-time definition: per-instance service time = end - start of the activity instance (queueing excluded by design), computed by fit_activity_durations from the confirmed log schema. The fitter yields 377 usable duration samples (372 excluding the 5 failed attempts); the task's nominal 379 activity instances implies 2 instances were dropped by the fitter (non-positive or missing duration) and are not represented in any fitted distribution.
- Position covariate for /vgr/pick_up_and_transport: route identity (start/end position pair) drives duration (one-way ANOVA by start position p<1e-12; 10 distinct routes with per-route means spanning 10.8-52.2 s), but the positions are symbolic (no physical layout, so no continuous travel-distance law) and vgr_1 vs vgr_2 are statistically indistinguishable (Mann-Whitney p=0.99). Per the confirmed decision this is REPORTED only: the model keeps ONE service-time distribution per activity/resource (no parameterised duration).
- Waiting time (ts(start) - ts(scheduled)) is extracted as a secondary series per activity x resource (n=379, overall mean 53.3 s, max 1042 s) and stored in work_files/waiting_per_group.parquet; it is NOT part of the service-time distributions and is reserved for the queueing/waiting phase.
- Failure probabilities are per-activity (failed instances / all instances of that activity): /vgr/pick_up_and_transport p=0.0288 (3/104, all on vgr_1, HTTP 418) and /hbw/unload p=0.0541 (2/37, all on hbw_2, HTTP 401); all other activities p=0. Failed attempts are INCLUDED in the service-time samples (their durations are real). on_failure='scrap' encodes case termination (no retry).
- Spec 'activities' keying: entries are keyed by bare activity name (21 entries) so every variant step resolves; the 8 multi-resource activities (/vgr/pick_up_and_transport, /ov/burn, /wt/pick_up_and_transport, /mm/deburr, /mm/mill, /mm/transport_from_to, /sm/sort, /sm/transport) carry per-resource distributions in 'per_resource' (one per eligible resource, all 29 activity×resource fits from fit_activity_durations preserved verbatim). The top-level 'duration' of a multi-resource entry is the largest-n per-resource distribution of that activity (fallback only; no new numbers). Failure probabilities and on_failure are unchanged from the per-activity×resource fits.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-21T13:46:33.757859+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-21T14:27:29.854790+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-21T14:27:29.899428+00:00 |
| variants | topology-analysis-agent (draft_topology_spec) | 2026-10-21T14:27:29.934645+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-21T14:27:29.955617+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-21T14:27:29.976517+00:00 |
| assumptions | durations-processing-times-agent | 2026-10-23T10:15:00.338688+00:00 |
| activities | durations-processing-times-agent | 2026-10-23T10:13:52.864932+00:00 |
| arrivals | inter-arrival-times-agent | 2026-10-21T16:22:18.224727+00:00 |
