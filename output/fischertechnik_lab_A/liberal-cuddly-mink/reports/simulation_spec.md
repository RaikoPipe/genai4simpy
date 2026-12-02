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
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/get_empty_bucket [hbw_1 100%]
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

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
15. /vgr/pick_up_and_transport [vgr_1 100%]
16. /hbw/get_empty_bucket [hbw_1 100%]
17. /vgr/pick_up_and_transport [vgr_1 100%]
18. /hbw/store [hbw_1 100%]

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
11. /vgr/pick_up_and_transport [vgr_1 100%]
12. /hbw/get_empty_bucket [hbw_1 100%]
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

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
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/get_empty_bucket [hbw_1 100%]
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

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
- burst_size: categorical 1:0.50, 2:0.33, 3:0.17 (mean 1.667; n=6; src extract_inter_arrival_times)
- intra_burst_iat: empirical quantiles [0.51 … 0.906 … 5.53] (mean 1.589; n=11; src extract_inter_arrival_times)
- inter_burst_gap: triang(c=0.2915, loc=93.41, scale=706.6) (mean 377.5; n=6; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/store_empty_bucket', '/hbw/get_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn

## Assumptions
- Canonical warehouse-return tail (vgr_1 transport -> hbw_1/get_empty_bucket -> vgr_1 transport -> hbw_1/store) is mandatory for every variant per context file; absence in observed partial sequences is treated as time-window truncation, not optionality (justified override of detect_censoring 'incomplete_interior' early-exit signal).
- The 4 incomplete cases WF_104_21, WF_108_18, WF_109_16, WF_1107_17 are excluded from routing/variant-mix inference only; they are retained for arrival and service-time estimation.
- No early exits (scrap/abandonment) are modelled: all 12 interior-incomplete cases stop mid-process with no scrap activity and no further events until the log ends at 16:01:31, consistent with truncation per the context file.
- Role-based VGR assignment: vgr_2 performs the first transport of each case and vgr_1 performs all subsequent transports (observed in 16/16 cases; the two documented exceptions in WF_104_20 and WF_108_17 where vgr_2 performs a second transport are honored as observed).
- WF_104 cross-line routing (line-2 resources ov_2/wt_2/mm_2/sm_2 in the first stage, line-1 resources mm_1/sm_1 in the second stage) is intentional two-stage design per context file; cross-line routing is allowed for WF_104 only.
- Sorting ejection position is modelled as stochastic, uniform over {1,2,3} per context file (the parameter is not populated in the observed /sm/sort rows).
- The 8 failure events (7x HTTP 418 precondition, 1x HTTP 401 auth) are modelled as retryable: the operation retries and eventually succeeds, and the workpiece continues (no case is lost to failure).
- HBW queue discipline is activity priority (store > store_empty_bucket > get_empty_bucket > unload) per test_dispatching_rules (97.1% agreement vs 55.9% FIFO over 34 decisions); VGR queue is FIFO (100% agreement over 10 decisions).
- Intra-case concurrency: /ov/burn may start while /hbw/store_empty_bucket is still running (observed overlap in 4 cases, mean overlap 38.7 s); all other step pairs are modelled as strictly sequential.
- Release rule is open with bursty arrivals (7 bursts, mean burst size 2.57, burst IAT mean 1.59 s, gap IAT mean 377.5 s); no WIP cap or completion-triggered release detected (0% of releases within 30 s of a completion).
- Initial WIP at window start is 0 (no case overlaps the window start); the simulation starts empty.
- All 15 resources have capacity 1 (single-unit machines/AGVs); no parallel capacity observed.
- quantity is populated only on the 5 hole-making activities (/mm/drill, /dm/cylindrical_drill, /pm/punch_recesses, /pm/punch_ribbing, /pm/punch_gill) — structural, not random missingness; 11 unique instances across 10 cases (33 lifecycle rows). Values are even integers 4-10: {4:3, 6:6, 8:1, 10:1}; overall mean 6.0, std 1.79, median 6. Per-activity: /dm/cylindrical_drill n=2 (4,4), /mm/drill n=4 (4,6,6,6), /pm/punch_gill n=1 (8), /pm/punch_recesses n=2 (6,6), /pm/punch_ribbing n=2 (6,10). IQR flags 8 and 10 as outliers but they are genuine observations, not data defects, so they are kept.
- quantity is constant within each variant x activity cell in the observed data (deterministic per variant for a given activity); /mm/drill varies across variants (WF_102: 6, WF_108: 4, WF_1107: 6).
- workpiece_size (57 non-null) is kept in the data as a potential covariate for burn-related durations; mixed encodings: categorical (regular/large/middle/maxi) at /ov/burn, numeric (30/40) at /mm/drill, numeric (50/60) at /dm/cylindrical_drill; no separate extraction planned.
- No quality/defect/scrap columns exist in the log, so no quality metrics are extracted or modelled.
- Service times are fitted per activity (20 groups) from the 184 successful completions (192 instances minus 8 failed attempts); the 8 failed attempts (7x HTTP 418, 1x HTTP 401) are excluded from service-time fitting and used only for per-activity failure rates, modelled as one unified retryable failure (on_failure='retry').
- The 4 censored cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are INCLUDED in service-time and failure-rate samples per the confirmed extraction plan: every observed instance has a complete start->end pair (censoring affects case-level routing only).
- /vgr/pick_up_and_transport is pooled across vgr_1/vgr_2 (role-based routing, not resource-specific behaviour): vgr_1 n=32 mean 47.80 s vs vgr_2 n=18 mean 43.51 s, and the vgr_2 sample is tightly bounded (38.2-47.0 s) while vgr_1 spans 16.3-92.5 s; the pooled empirical quantile table (n=50) is used.
- Sparse service-time groups (n<5): /pm/punch_gill (n=1, constant 27.484 s), /dm/cylindrical_drill (n=2), /dm/lower (n=2), /mm/transport_from_to (n=2), /pm/punch_recesses (n=2), /pm/punch_ribbing (n=2), /hbw/store (n=3), /mm/drill (n=4) - flagged for the distribution-fitting agent; all use bounded empirical fallbacks (triang/constant) since no parametric fit is trusted at these sample sizes.
- Flagged outliers are KEPT (real variability, no data-defect removals): /sm/sort 245.7 s (WF_108_17, sm_2) and /hw/human_review 62.25 s (WF_101_30) are the longest observations; /vgr/pick_up_and_transport max 88.375 s. No parametric family passed the moment/tail/bootstrap-KS gate for /vgr, /hbw/unload, /hbw/store_empty_bucket, /hbw/get_empty_bucket, /hw/human_review, /ov/burn, /wt/pick_up_and_transport, so empirical quantile tables are used for those.
- workpiece_size is context-dependent and not used as a duration covariate: categorical at /ov/burn (regular/large/middle/maxi), numeric at /mm/drill (30/40) and /dm/cylindrical_drill (50/60); burn durations are fitted pooled across ov_1/ov_2 and variants.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-22T00:07:14.073517+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-22T00:39:51.880214+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-22T00:39:51.901191+00:00 |
| variants | topology-analysis-agent | 2026-10-22T01:25:13.576751+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-22T00:39:51.972110+00:00 |
| initial_state | topology-analysis-agent | 2026-10-22T01:33:18.177617+00:00 |
| assumptions | durations-processing-times-agent | 2026-10-22T02:41:00.454202+00:00 |
| activities | distribution-fitting-agent | 2026-10-22T03:20:53.546307+00:00 |
| arrivals | inter-arrival-times-agent | 2026-10-22T02:59:13.934622+00:00 |
