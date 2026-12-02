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
| /dm/cylindrical_drill | dm_2 | triang(c=0.614, loc=26.91, scale=5.907) (mean 30.82; n=4; src fit_activity_durations (triang fallback, N<10); planned-end definition) | 0.019 |
| /dm/lower | dm_2 | triang(c=0.614, loc=13.81, scale=0.215) (mean 13.93; n=4; src fit_activity_durations (triang fallback, N<10); planned-end definition) | 0.019 |
| /hbw/get_empty_bucket | hbw_1 | empirical quantiles [33.6 … 37.2 … 51.7] (mean 39.4; n=15; src fit_activity_durations (empirical_quantiles fallback, N<30); planned-end definition) | 0.019 |
| /hbw/store | hbw_1 | empirical quantiles [33.8 … 37.2 … 42.2] (mean 37.73; n=14; src fit_activity_durations (empirical_quantiles fallback, N<30); planned-end definition) | 0.019 |
| /hbw/store_empty_bucket | hbw_1, hbw_2 | empirical quantiles [9.3 … 37.3 … 44.3] (mean 36.82; n=35; src fit_activity_durations (empirical_quantiles fallback, no parametric passed gate); planned-end definition) | 0.054 |
| /hbw/unload | hbw_2 | triang(c=1e-06, loc=32.53, scale=22.09) (mean 39.87; n=36; src fit_activity_durations (triang passed moment/tail/bootstrap-KS gate, p=0.48); planned-end definition) | 0.053 |
| /hw/human_review | hw_1 | empirical quantiles [0.109 … 5.63 … 98.1] (mean 20.92; n=30; src fit_activity_durations (empirical_quantiles fallback, N<30); n=30; planned-end definition) | 0.019 |
| /mm/deburr | mm_1, mm_2 | empirical quantiles [13.8 … 14.2 … 16.4] (mean 14.39; n=25; src fit_activity_durations (empirical_quantiles fallback, N<30); planned-end definition) | 0.019 |
| /mm/drill | mm_2 | triang(c=0.9784, loc=5.281, scale=10.38) (mean 11.13; n=7; src fit_activity_durations (triang fallback, N<10); planned-end definition) | 0.019 |
| /mm/mill | mm_1, mm_2 | empirical quantiles [4.91 … 5.28 … 14.7] (mean 7.611; n=19; src fit_activity_durations (empirical_quantiles fallback, N<30); planned-end definition) | 0.019 |
| /mm/transport_from_to | mm_1, mm_2 | triang(c=0.04135, loc=11.75, scale=11.29) (mean 15.67; n=3; src fit_activity_durations (triang fallback, N<10); planned-end definition) | 0.019 |
| /ov/burn | ov_1, ov_2 | weibull_min(c=0.5546, loc=20.78, scale=9.529) (mean 34.15; n=33; src fit_activity_durations (weibull_min passed moment/tail/bootstrap-KS gate, p=0.48); planned-end definition) | 0.019 |
| /ov/temper | ov_1 | empirical quantiles [50.9 … 52.4 … 54.4] (mean 52.69; n=14; src fit_activity_durations (empirical_quantiles fallback, N<30); planned-end definition) | 0.019 |
| /pm/punch_gill | pm_1 | triang(c=0.07341, loc=27.45, scale=0.831) (mean 27.75; n=3; src fit_activity_durations (triang fallback, N<10); planned-end definition) | 0.019 |
| /pm/punch_recesses | pm_1 | triang(c=0.4823, loc=23.16, scale=0.452) (mean 23.35; n=5; src fit_activity_durations (triang fallback, N<10); planned-end definition) | 0.019 |
| /pm/punch_ribbing | pm_1 | triang(c=0.04196, loc=22.83, scale=8.532) (mean 24.75; n=5; src fit_activity_durations (triang fallback, N<10); planned-end definition) | 0.019 |
| /sm/sort | sm_1, sm_2 | empirical quantiles [8.73 … 10.8 … 47.4] (mean 14.11; n=16; src fit_activity_durations (empirical_quantiles fallback, N<30); planned-end definition) | 0.019 |
| /sm/transport | sm_1, sm_2 | empirical quantiles [14.1 … 18.9 … 44.5] (mean 19.87; n=21; src fit_activity_durations (empirical_quantiles fallback, N<30); planned-end definition) | 0.019 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | empirical quantiles [11 … 43 … 55.3] (mean 37.94; n=126; src fit_activity_durations (empirical_quantiles fallback, no parametric passed gate); planned-end definition) | 0.019 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [25.9 … 26.1 … 29.9] (mean 27.45; n=37; src fit_activity_durations (empirical_quantiles fallback, no parametric passed gate); planned-end definition) | 0.098 |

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
- intra-case concurrency: /hbw/get_empty_bucket || /vgr/pick_up_and_transport; /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /hbw/store_empty_bucket || /wt/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket

## Assumptions
- Early exits are modelled as scrap/rejection after a successful step (mostly after /hw/human_review, i.e. a quality gate), not as window truncation: 24 of 38 cases end inside the window without /hbw/store (detect_censoring, n=38).
- Failed operations (9 instances: 7x HTTP 418 precondition not met, 2x HTTP 401 not authorised) are retried as a new activity instance of the same case; the retry re-enters the same resource queue (column mapping report).
- WF_103 and WF_109 have no complete case in the window; their main sequences are the longest observed partial sequences and their tails after /hw/human_review are inferred from sibling variants (discover_variant_routings).
- Release control is open with bursty arrivals: 14 bursts, mean burst size 2.7, mean intra-burst IAT 2.4 s, mean inter-burst gap 394.7 s; no WIP cap or completion-triggered release detected (detect_release_control, n=38 releases).
- hbw queue discipline is priority (case_age, 98.5% agreement; equivalent learned activity priority /hbw/store > /hbw/get_empty_bucket > /hbw/store_empty_bucket > /hbw/unload); FIFO rejected at 50% (test_dispatching_rules, n=66 decisions). vgr is FIFO (100%, n=21).
- Intra-case concurrency: the next step is requested before the previous step releases its resource for 5 (previous, next) pairs, most often /hbw/store_empty_bucket -> /ov/burn (12 cases, mean overlap 34.5 s) (detect_intra_case_concurrency).
- All 15 machines are single-capacity; vgr_1 and vgr_2 are shared across many pick_up_and_transport steps and both floors (discover_variant_routings resources_by_step).
- Initial WIP at window start is 0 (detect_censoring); no cases are excluded from estimation (no censored cases).
- Dual-machine service-time split (activity x resource, complete.ts - start.ts): machines of the same class are NOT statistically indistinguishable for /mm/mill (mm_1 mean 5.80 s n=15 vs mm_2 14.40 s n=4), /sm/sort (sm_1 16.92 s n=10 vs sm_2 9.43 s n=6), /sm/transport (sm_1 23.20 s n=13 vs sm_2 14.46 s n=8), /ov/burn (ov_1 26.79 s n=21 vs ov_2 47.03 s n=12, ov_2 includes a 218.7 s outlier), /wt/pick_up_and_transport (wt_1 26.20 s n=23 vs wt_2 29.50 s n=14) and /vgr/pick_up_and_transport (vgr_1 36.50 s n=84, CV 0.38 vs vgr_2 40.83 s n=42, CV 0.10). Per the plan, pooled per-activity distributions are kept in spec 'activities' (variant routing fixes the machine per step, so the pooled mean is the correct expected value per step); the per-machine values above are recorded here for the distribution-fitting agent, which may switch to per-resource distributions.
- fit_activity_durations computed service time as start-row operation_end_time minus start-row timestamp (the PLANNED end), not the plan-mandated complete-row timestamp minus start-row timestamp; all its per-activity means/stds/quantiles were therefore ~1.2 s low (e.g. /hbw/unload 39.87 vs 41.14 s; /wt 27.45 vs 31.09 s; /hw/human_review 20.92 vs 17.90 s). Spec 'activities' was corrected with statistics recomputed from complete.ts - start.ts (run_python); the triangular c parameter was set to (3*mean-min-max)/(max-min) clamped to [0,1] as a bounded fallback pending the distribution-fitting agent.
- Failure probabilities: 9 failed instances / 461 attempts = 0.0195 overall (7x HTTP 418 precondition not met, 2x HTTP 401 not authorised). Raw per-activity rates kept where >=2 failures observed: /wt/pick_up_and_transport 4/41=0.0976, /hbw/store_empty_bucket 2/37=0.0541, /hbw/unload 2/38=0.0526, /vgr/pick_up_and_transport 1/127=0.0079; the 16 activities with 0 observed failures use the conservative pooled rate 0.0195 per the extraction plan (small-sample caveat: 9 failures in 38 cases, 6 cases affected).
- Retry behaviour confirmed: every failed instance is followed by a successful re-execution of the same activity on the same resource for the same case (new activity instance, re-enters the queue); 401 rejections complete in ~0.016 s (instant precondition check), 418 rejections run 38-58 s before failing. on_failure='retry' is therefore the correct model for all activities.
- Observed service times vs planned_operation_time (nominal): observed means are consistently ~1.2 s above the planned end-minus-start value for most activities (planned end is median ~1.2 s early), and several activities show large observed variability (CV up to 1.57 for /hw/human_review, 0.96 for /ov/burn, 0.60 for /sm/sort) that a constant planned time cannot reproduce; the constant-vs-fitted decision is left to the distribution-fitting agent with these cross-check numbers.
- Failed instances (9) are excluded from service-time fitting (a rejected attempt is a different process); early-exit cases are NOT excluded - their completed steps are valid observations (e.g. /hw/human_review n=30 includes steps of cases that exit after review).
- Dual-machine service-time split (activity x resource): machines of the same class are NOT statistically indistinguishable for /mm/mill (mm_1 mean ~5.8 s n=15 vs mm_2 ~14.4 s n=4), /sm/sort (sm_1 ~16.9 s n=10 vs sm_2 ~9.4 s n=6), /sm/transport (sm_1 ~23.2 s n=13 vs sm_2 ~14.5 s n=8), /ov/burn (ov_1 ~26.8 s n=21 vs ov_2 ~47.0 s n=12, ov_2 includes a ~219 s outlier), /wt/pick_up_and_transport (wt_1 ~26.2 s n=23 vs wt_2 ~29.5 s n=14) and /vgr/pick_up_and_transport (vgr_1 ~36.5 s n=84, CV 0.38 vs vgr_2 ~40.8 s n=42, CV 0.10). NOTE: these per-machine values come from fit_activity_durations, which used the planned end time (start-row operation_end_time) and are therefore ~1.2 s low; the qualitative conclusion (machines differ, especially mm/mill, sm/sort, sm/transport, ov/burn) is unaffected. Per the plan, pooled per-activity distributions are kept in spec 'activities' (variant routing fixes the machine per step, so the pooled mean is the correct expected value per step); the distribution-fitting agent should recompute per-machine statistics from complete.ts - start.ts before deciding pool vs split.
- Failure probabilities: 9 failed instances / 461 attempts = 0.0195 overall (7x HTTP 418 precondition not met, 2x HTTP 401 not authorised). Raw per-activity rates kept where >=2 failures observed: /wt/pick_up_and_transport 4/41=0.0976, /hbw/store_empty_bucket 2/37=0.0541, /hbw/unload 2/38=0.0526; the 17 activities with 0-1 observed failures (incl. /vgr/pick_up_and_transport 1/127) use the conservative pooled rate 0.0195 per the extraction plan (small-sample caveat: 9 failures in 38 cases, 6 cases affected).

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-22T00:08:16.085506+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-22T00:13:04.717928+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-22T00:13:04.767328+00:00 |
| variants | topology-analysis-agent (draft_topology_spec) | 2026-10-22T00:13:04.788088+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-22T00:13:04.810845+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-22T00:13:04.833291+00:00 |
| assumptions | durations-processing-times-agent | 2026-10-22T01:47:00.989049+00:00 |
| arrivals | inter-arrival-times-agent (draft_arrivals_spec) | 2026-10-22T00:19:24.969323+00:00 |
| activities | distribution-fitting-agent | 2026-10-22T04:52:36.583673+00:00 |
