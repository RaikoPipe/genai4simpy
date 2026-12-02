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
| /dm/cylindrical_drill | dm_2 | triang(c=0.5, loc=39.98, scale=8.157) (mean 44.05; n=2; src fit_activity_durations) | 0.000 |
| /dm/drill | dm_2 | triang(c=0.3645, loc=16.61, scale=26.13) (mean 27.91; n=4; src fit_activity_durations) | 0.000 |
| /dm/lower | dm_2 | triang(c=0.3507, loc=14.74, scale=0.469) (mean 14.94; n=4; src fit_activity_durations) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | empirical quantiles [33.8 … 37.9 … 50] (mean 39.72; n=14; src fit_activity_durations) | 0.000 |
| /hbw/store | hbw_1 | empirical quantiles [31.5 … 40.4 … 42.4] (mean 38.61; n=13; src fit_activity_durations) | 0.000 |
| /hbw/store_empty_bucket | hbw_2 | uniform(loc=31.75, scale=13.41) (mean 38.23; n=34; src fit_activity_durations) | 0.000 |
| /hbw/unload | hbw_2 | triang(c=0.2077, loc=30.76, scale=22.92) (mean 39.34; n=35; src fit_activity_durations) | 0.054 |
| /hw/human_review | hw_1 | empirical quantiles [0.834 … 18.9 … 186] (mean 42.53; n=17; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | empirical quantiles [14.8 … 15.4 … 67.4] (mean 18.11; n=19; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_2 | triang(c=0.3546, loc=6.163, scale=27.58) (mean 14.91; n=8; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | empirical quantiles [5.96 … 6.83 … 16.8] (mean 9.86; n=11; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_1, mm_2 | triang(c=0.01899, loc=13.07, scale=3.265) (mean 14.18; n=3; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | uniform(loc=22.32, scale=20.81) (mean 31.52; n=32; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | triang(c=0.01488, loc=52.3, scale=7.36) (mean 53.69; n=8; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | triang(c=0.796, loc=25.1, scale=3.422) (mean 27.32; n=4; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.5, loc=24.62, scale=0.172) (mean 24.7; n=2; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.5, loc=24.21, scale=0.437) (mean 24.43; n=2; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1, sm_2 | empirical quantiles [9.94 … 13.2 … 23.2] (mean 13.25; n=13; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | empirical quantiles [15.5 … 17.4 … 60.3] (mean 20.33; n=19; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | lognorm(s=0.009713, loc=-1330, scale=1369) (mean 38.66; n=101; src fit_activity_durations) | 0.029 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [25.9 … 32.2 … 36] (mean 31.66; n=29; src fit_activity_durations) | 0.000 |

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
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /vgr/pick_up_and_transport [vgr_1 100%]
16. /hbw/store [hbw_1 100%]

### WF_102 — p=0.135, early exit p=0.00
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
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

### WF_103 — p=0.135, early exit p=0.20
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
15. /vgr/pick_up_and_transport [vgr_1 100%]
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

### WF_104 — p=0.081, early exit p=0.33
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

### WF_105 — p=0.108, early exit p=0.00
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

### WF_108 — p=0.081, early exit p=0.00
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

### WF_109 — p=0.081, early exit p=0.00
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
15. /vgr/pick_up_and_transport [vgr_1 100%]
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

### WF_1106 — p=0.162, early exit p=0.00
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
12. /hbw/get_empty_bucket [hbw_1 100%]
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

### WF_1107 — p=0.108, early exit p=0.25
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
12. /vgr/pick_up_and_transport [vgr_1 100%]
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
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport

## Assumptions
- Early exits modelled as failures-only scrap: of the 24 interior-incomplete cases, 19 end on lifecycle:state=success at a non-terminal activity and are treated as missing data (log truncation) per the context file; only the 5 failure-terminated cases (2x /hbw/unload, 3x /vgr/pick_up_and_transport) are real scrap. Early-exit probabilities: WF_101 0.5 (step 0), WF_103 0.2 (step 3), WF_104 0.333 (step 15), WF_1107 0.25 (step 3); all other variants 0.0. This overrides the tool's early_exit_probability, which counted success-terminated cases as early exits.
- The 19 success-terminated interior-incomplete cases are excluded from routing/step-presence estimation (missing data); routing and variant mix are estimated from the 13 complete cases only. Variant probabilities use the share of all 37 released cases (WF_1106 0.1622, WF_102 0.1351, WF_103 0.1351, WF_101 0.1081, WF_105 0.1081, WF_1107 0.1081, WF_104 0.0811, WF_108 0.0811, WF_109 0.0811).
- No window-edge censoring: 0 right-censored, 0 left-censored, 0 initial WIP at window start; all 37 cases were released inside the window.
- hbw queue discipline is activity priority (simpy.PriorityResource), order [/hbw/store_empty_bucket, /hbw/unload]: FIFO rejected (50.8% agreement vs 100% for case_age/activity_priority over 65 decision points; 122 overtakes of /hbw/unload by /hbw/store_empty_bucket). Physically: empty-bucket handling is prioritised over workpiece unloading at the HBW.
- vgr queue discipline is FIFO (100% agreement over 15 decision points). All other resource classes (ov, mm, wt, sm, pm, dm, hw) show no contention (100% extraneous waiting) and are modelled FIFO.
- Releases are open (no WIP cap, no completion trigger: within-5s lift 2.501 is not significant, within-30s lift 0.753 < 1) but bursty: 12 bursts (mean size 3.08, values up to 9) separated by gaps (mean 418.8 s) with intra-burst spacing (mean 1.97 s). Arrival modelling must use the burst/gap process, not the mixed mean IAT (129.3 s).
- Intra-case concurrency: /ov/burn and the follow-up /vgr/pick_up_and_transport start while /hbw/store_empty_bucket is still running (17 and 13 overlapping cases, mean overlap 36.9 s / 30.0 s) - the next resource is requested before the previous one releases. Modelled via concurrent_with_previous on the step after /hbw/store_empty_bucket.
- hbw_1 and hbw_2 are functionally split (hbw_2: /hbw/unload + /hbw/store_empty_bucket inbound; hbw_1: /hbw/get_empty_bucket + /hbw/store outbound) but share one queue discipline (priority) as one resource class; vgr_1/vgr_2 are a shared pool (vgr_2 serves the first pick-up, vgr_1 the rest, with a 0.6/0.4 split on WF_102 step 2).
- Two parallel production lines confirmed: track 1 (ov_1/mm_1/wt_1/sm_1) and track 2 (ov_2/mm_2/wt_2/sm_2) are separate capacity pools; pm_1 and hw_1 are single-instance (shop-floor-1 only), dm_2 single-instance (shop-floor-2 only). hbw and vgr are shared at the exchange point (verified: hbw_1/hbw_2 and vgr_1/vgr_2 each serve both tracks).
- WF_104 has no complete case; its 23-step sequence is the longest observed partial sequence and includes a rework loop (second /ov/burn + /wt + /mm/mill + /sm/sort cycle after /hw/human_review), consistent with the context's quality-rework-loop interpretation. WF_104's terminal step is /vgr/pick_up_and_transport (partial), not /hbw/store.
- WF_1106 is a single process model with conditional routing: the complete case shows /dm/drill, while 5 success-terminated cases show /dm/drill (3) or /dm/cylindrical_drill (2) at the same position; the conditional branch (drill vs cylindrical_drill) is not resolvable from complete cases and is left to Phase 3/4.
- Per-activity failure probabilities (scrap) to be fitted in Phase 3/4 from the 5 failed instances: /hbw/unload 2/37, /vgr/pick_up_and_transport 3/104. Failed instances are excluded from success-duration statistics.
- The 0.03 s /hbw/unload outlier is a data error, noted for Phase 4 (duration fitting), not a topology concern.
- All resources have capacity 1 (single-instance machines); no resource is observed to serve two concurrent steps.
- Service times fitted from the 374 successful activity instances (start -> complete); the 5 failed instances are excluded from duration fitting and used only for failure probabilities. The 0.03 s /hbw/unload instance flagged in the extraction plan (event 2322, WF_101_28) is one of the 2 failed /hbw/unload attempts (HTTP error: workpiece not found, duration 0.031 s; the other failed attempt is 0.047 s, event 2164) and is therefore already excluded from the success-duration fit (n=35) - no additional removal was needed.
- /vgr/pick_up_and_transport is modelled per resource per the extraction plan: vgr_2 (first pick-up, n=36) triang(c=0.768757, loc=29.080455, scale=20.167035), mean 41.12 s, CV 0.11; vgr_1 (subsequent pick-ups, n=65) lognorm(s=0.141795, loc=-76.212534, scale=112.374844), mean 37.29 s, CV 0.43. The two roles differ clearly in spread (CV 0.11 vs 0.43), so per-resource durations are stored in duration.resource_durations; the pooled lognorm (n=101, mean 38.66 s) is kept as the top-level fallback.
- /ov/burn is fitted to observed durations (n=32, mean 31.52 s, uniform(22.318, 43.131)), NOT to planned_operation_time (222 s) - the twin models actual behaviour per the extraction plan.
- Failure probabilities (scrap, case ends): /hbw/unload 2/37 = 0.0541 (95% CI 0.0066-0.1819); /vgr/pick_up_and_transport 3/104 = 0.0288 (95% CI 0.0060-0.0820), modelled per activity (not resource-specific) per the context decision, although all 3 vgr failures occurred on vgr_1 (3/68 = 0.0441, 95% CI 0.0092-0.1236). Both use on_failure='scrap'; all other activities have failure_probability 0 and on_failure='retry'.
- Waiting times (e.g. /hbw/unload mean 465 s) are queueing effects of the priority/FIFO disciplines already in control_policies - no separate extraction performed.
- Activities with n < 10 (/dm/cylindrical_drill 2, /dm/drill 4, /dm/lower 4, /mm/drill 8, /mm/transport_from_to 3, /ov/temper 8, /pm/punch_gill 4, /pm/punch_recesses 2, /pm/punch_ribbing 2) use the bounded triangular(min, median, max) fallback; treat their parameters as low-confidence point estimates.
- Small-count branch probabilities validated in Phase 4 (Clopper-Pearson 95% CI): WF_104 rework-loop entry after /hw/human_review = 1/3 = 0.333 (CI [0.0084, 0.9057]; only WF_104_18 of the 3 partial cases entered the second /ov/burn + /wt + /mm/mill + /sm/sort cycle; 0 complete cases - low confidence, kept as observed rate per binding decision). WF_1106 drill branch p(/dm/drill) = 4/6 = 0.667 (CI [0.2228, 0.9567]; 4 cases show /dm/drill, 2 show /dm/cylindrical_drill at the same position - low confidence). Failure probabilities: /hbw/unload 2/37 = 0.0541 (CI [0.0066, 0.1819]), /vgr/pick_up_and_transport 3/104 = 0.0288 (CI [0.0060, 0.0820]), both on_failure='scrap'.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-21T08:52:20.692445+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-21T09:26:50.558680+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-21T09:26:50.575503+00:00 |
| variants | topology-analysis-agent | 2026-10-21T09:55:28.884619+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-21T09:26:50.608084+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-21T09:26:50.627340+00:00 |
| assumptions | distribution-fitting-agent | 2026-10-21T12:58:47.769127+00:00 |
| arrivals | inter-arrival-times-agent (draft_arrivals_spec) | 2026-10-21T10:48:42.978034+00:00 |
| activities | durations-processing-times-agent | 2026-10-21T11:43:29.834397+00:00 |
