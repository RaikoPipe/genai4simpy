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
| /hw/human_review | hw_1 | empirical quantiles [0 … 2.3 … 98.1] (mean 16.74; n=30; src run_python (recomputed from eventlog_cleaned.parquet; supersedes fit_activity_durations n=24 which excluded the 6 zero-second instances)) | 0.000 |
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
- intra_burst_iat: expon(scale=2.443) (mean 2.443; n=24; src extract_inter_arrival_times + run_python (scipy MLE; AIC 92.89 vs gamma 92.93, KS p=0.22))
- inter_burst_gap: gamma(a=1.441, scale=273.9) (mean 394.7; n=13; src extract_inter_arrival_times + run_python (scipy MLE; AIC 184.48 vs lognormal 185.16, KS p=0.87))

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/get_empty_bucket', '/hbw/store_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport

## Assumptions
- All 15 machines are single-capacity (capacity=1); no evidence of parallel servers per machine in the log.
- The 24 cases ending without /hbw/store well inside the window (last event 220-5505 s before window end, no instance pending at window end) are genuine early exits (scrap/rework/abandonment), not window truncation; they are modelled via per-variant early_exit_probability.
- Early exits cluster at /hw/human_review (13 of 24 cases): interpreted as a quality gate where rejected workpieces leave the observed process; the remaining exits are at /ov/burn, /sm/sort, /dm/cylindrical_drill, /vgr/pick_up_and_transport and 3 cases abandoned immediately after a 401/418 failure.
- Failed operation instances (9 total, status 418 precondition-not-met or 401 not-authorised) are handled as: 4 retried as a new instance of the same activity (modelled as a retry loop in the service-time/failure phase), 5 leading to case abandonment (captured by the early-exit probabilities).
- hbw queue discipline: FIFO rejected (50% agreement); best rule case_age (98.5%) is equivalent to the learned activity priority ['/hbw/store','/hbw/get_empty_bucket','/hbw/store_empty_bucket','/hbw/unload'] (97%); the spec uses the activity priority order (simpy.PriorityResource) since it is directly implementable and statistically indistinguishable from case_age.
- vgr queue is FIFO (100% agreement over 21 decision points); all other resource classes show no contention (waiting 100% extraneous) so their discipline is unconstrained - FIFO assumed.
- Release control: open (no WIP cap, no completion trigger; lift 0.86 within 5 s, 1.39 within 30 s). Arrivals are bursty: 14 bursts, mean burst size 2.71 (max 9), burst IAT mean 2.44 s, gap IAT mean 394.7 s (median 294.1 s); the arrival phase must use the burst/gap parameters, not the mixed mean IAT of 140.3 s.
- Intra-case concurrency: only the pairs overlapping in >=20% of cases are modelled as concurrent (next step requested before previous step releases): /hbw/store_empty_bucket -> /ov/burn (12 cases, mean overlap 34.5 s) and /hbw/store_empty_bucket -> /vgr/pick_up_and_transport (11 cases, mean overlap 25.3 s). Smaller overlaps (/hbw/get_empty_bucket -> /vgr 6 cases, /vgr -> /hbw/get_empty_bucket 5 cases, /hbw/store_empty_bucket -> /wt 3 cases) are treated as sequential.
- 100% of waiting at dm/hw/mm/ov/pm/sm/wt and ~50% at vgr occurs while the resource is idle (extraneous): interpreted as hand-off/transport/orchestrator latency between steps, to be modelled as inter-step delays in the service-time phase, not as resource queueing.
- Initial WIP at window start is 0 (no case active at t0); the simulation starts empty.
- WF_103 and WF_109 have no complete case in the window (early_exit_probability=1.0 from 5 and 4 cases respectively); their main sequences are the longest observed partial sequences and their terminal steps (/hbw/get_empty_bucket, /hbw/store) are assumed to mirror the other variants' completion pattern.
- Variant shares are estimated from all 38 released cases (no window-edge censoring); per-variant routing and step presence from complete cases only.
- Resource assignment per step is deterministic (100% on one machine) in every observed variant; the _1/_2 shop-floor split is variant-dependent (e.g. WF_102/WF_104/WF_108/WF_1106 use the _2 machines for the front-end, others use _1).
- Service time = operation_end_time - time:timestamp on the start row (authoritative); complete_service_time (includes queueing) and planned_operation_time (nominal) are NOT used as service times.
- The 9 failed instances (response_status_code 418/401) are excluded from service-time fitting; their service times are not observed (operation_end_time absent/meaningless on failure).
- Per-activity x resource service-time distributions are encoded in the per_resource block of each activity (per-step resource assignment is deterministic); the top-level duration is the pooled fallback. Resource-specific times differ significantly for /mm/mill (mm_1 5.80 s vs mm_2 14.40 s), /ov/burn (ov_1 26.79 s vs ov_2 47.03 s), /sm/sort (sm_1 16.92 s vs sm_2 9.43 s), /sm/transport (sm_1 23.20 s vs sm_2 14.46 s); the simulation must use per-resource distributions, not pooled.
- Failure probabilities: raw rate for activities with >=2 failures (/hbw/store_empty_bucket 2/37=0.0541, /hbw/unload 2/38=0.0526, /wt/pick_up_and_transport 4/41=0.0976); add-one smoothing for /vgr/pick_up_and_transport (1/127 raw -> 2/129=0.0155 smoothed). All other activities have 0 observed failures -> failure_probability=0.0.
- on_failure behaviour: /wt/pick_up_and_transport -> retry (all 4 observed failures were retried as new instances); /hbw/unload, /vgr/pick_up_and_transport, /hbw/store_empty_bucket -> scrap (all 5 observed failures led to case abandonment); all other activities -> retry (default, no observed failures).
- 6 near-zero /hw/human_review instances (min 0.109 s) are kept in the sample (no removal); the empirical quantile table captures the point mass near zero. No data-defect removals were performed anywhere: all flagged outliers (e.g. /ov/burn max 218.688 s, /hw/human_review max 98.143 s, /hbw/store_empty_bucket min 9.298 s) are kept as real variability.
- Small-n groups (N<10: /mm/transport_from_to n=3, /pm/punch_gill n=3, /dm/cylindrical_drill n=4, /dm/lower n=4, /pm/punch_recesses n=5, /pm/punch_ribbing n=5, /mm/drill n=7) use the bounded triangular(min, median, max) fallback; 10<=N<30 use the empirical quantile table; N>=30 use a parametric fit only if it passed the moment/tail gate and bootstrap KS test (/hbw/unload triang, /ov/burn weibull_min), else the empirical quantile table.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-21T13:49:07.879106+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-21T13:57:01.469065+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-21T13:57:01.485543+00:00 |
| variants | topology-analysis-agent (draft_topology_spec) | 2026-10-21T13:57:01.782211+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-21T13:57:01.803955+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-21T13:57:01.825945+00:00 |
| assumptions | durations-processing-times-agent | 2026-10-21T18:17:51.659663+00:00 |
| arrivals | inter-arrival-times-agent | 2026-10-21T15:14:02.478515+00:00 |
| activities | distribution-fitting-agent | 2026-10-23T06:46:00.842287+00:00 |
