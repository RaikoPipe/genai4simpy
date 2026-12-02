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
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | empirical quantiles [11 … 43.1 … 55.3] (mean 38.01; n=127; src fit_activity_durations (activity, task sample: 126 successes + 1 non-censored failure)) | 0.008 |
| /hbw/store_empty_bucket | hbw_1, hbw_2 | empirical quantiles [9.3 … 37.3 … 44.3] (mean 36.82; n=35; src fit_activity_durations (activity, task sample: 35 successes; 2 censored failures excluded)) | 0.054 |
| /hbw/unload | hbw_2 | empirical quantiles [32.5 … 38.4 … 52.4] (mean 39.87; n=36; src fit_activity_durations (activity, task sample: 36 successes; 2 censored failures excluded)) | 0.053 |
| /hbw/get_empty_bucket | hbw_1 | empirical quantiles [33.6 … 37.2 … 51.7] (mean 39.4; n=15; src fit_activity_durations (activity, task sample)) | 0.000 |
| /hbw/store | hbw_1 | empirical quantiles [33.8 … 37.2 … 42.2] (mean 37.73; n=14; src fit_activity_durations (activity, task sample)) | 0.000 |
| /mm/deburr | mm_1, mm_2 | empirical quantiles [13.8 … 14.2 … 16.4] (mean 14.39; n=25; src fit_activity_durations (activity, task sample)) | 0.000 |
| /mm/drill | mm_2 | triang(loc=5.281, c=0.9784, scale=10.38) (mean 12.12; n=7; src fit_activity_durations (activity, task sample; N=7<10 triang fallback)) | 0.000 |
| /mm/mill | mm_1, mm_2 | empirical quantiles [4.91 … 5.28 … 14.7] (mean 7.611; n=19; src fit_activity_durations (activity, task sample)) | 0.000 |
| /mm/transport_from_to | mm_1, mm_2 | triang(loc=11.75, c=0.04135, scale=11.29) (mean 15.67; n=3; src fit_activity_durations (activity, task sample; N=3<10 triang fallback)) | 0.000 |
| /ov/burn | ov_1, ov_2 | weibull_min(c=0.5546, loc=20.78, scale=9.529) (mean 36.8; n=33; src fit_activity_durations (activity, task sample; N=33, parametric gate passed: bootstrap KS p=0.48, mean_rel_err 7.75%, std_rel_err 7.97%, tail_ratio 0.78)) | 0.000 |
| /ov/temper | ov_1 | empirical quantiles [50.9 … 52.4 … 54.4] (mean 52.69; n=14; src fit_activity_durations (activity, task sample)) | 0.000 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [25.9 … 26.1 … 29.9] (mean 27.32; n=41; src fit_activity_durations (activity, task sample: 37 successes + 4 non-censored failures)) | 0.098 |
| /sm/sort | sm_1, sm_2 | empirical quantiles [8.73 … 10.8 … 47.4] (mean 14.11; n=16; src fit_activity_durations (activity, task sample)) | 0.000 |
| /sm/transport | sm_1, sm_2 | empirical quantiles [14.1 … 18.9 … 44.5] (mean 19.87; n=21; src fit_activity_durations (activity, task sample)) | 0.000 |
| /hw/human_review | hw_1 | empirical quantiles [0 … 2.3 … 98.1] (mean 16.73; n=30; src fit_activity_durations (activity, task sample: 30 successes incl 6 zero-duration)) | 0.000 |
| /pm/punch_gill | pm_1 | triang(loc=27.45, c=0.07341, scale=0.831) (mean 27.75; n=3; src fit_activity_durations (activity, task sample; N=3<10 triang fallback)) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(loc=23.16, c=0.4823, scale=0.452) (mean 23.38; n=5; src fit_activity_durations (activity, task sample; N=5<10 triang fallback)) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(loc=22.83, c=0.04196, scale=8.532) (mean 25.79; n=5; src fit_activity_durations (activity, task sample; N=5<10 triang fallback)) | 0.000 |
| /dm/cylindrical_drill | dm_2 | triang(loc=26.91, c=0.8239, scale=5.907) (mean 30.5; n=4; src fit_activity_durations (activity, task sample; N=4<10 triang fallback)) | 0.000 |
| /dm/lower | dm_2 | triang(loc=13.81, c=0.614, scale=0.215) (mean 13.93; n=4; src fit_activity_durations (activity, task sample; N=4<10 triang fallback)) | 0.000 |

## Variants
### WF_101 — p=0.171, early exit p=0.67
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

### WF_102 — p=0.086, early exit p=0.33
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
12. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
13. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
14. /hbw/store [hbw_1 100%]

### WF_103 — p=0.143, early exit p=1.00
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

### WF_104 — p=0.114, early exit p=0.50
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

### WF_105 — p=0.114, early exit p=0.50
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

### WF_108 — p=0.086, early exit p=0.33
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

### WF_109 — p=0.114, early exit p=1.00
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

### WF_1106 — p=0.057, early exit p=0.50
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

### WF_1106_b — p=0.057, early exit p=0.50
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous
5. /wt/pick_up_and_transport [wt_2 100%]
6. /mm/transport_from_to [mm_2 100%]
7. /sm/transport [sm_2 100%]
8. /dm/cylindrical_drill [dm_2 100%]
9. /vgr/pick_up_and_transport [vgr_1 100%]
10. /hw/human_review [hw_1 100%]
11. /hbw/get_empty_bucket [hbw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

### WF_1107 — p=0.029, early exit p=0.00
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

### WF_1107_b — p=0.029, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /wt/pick_up_and_transport [wt_1 100%]
7. /mm/mill [mm_1 100%]
8. /sm/transport [sm_1 100%]
9. /pm/punch_recesses [pm_1 100%]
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
- Failure-terminated cases WF_102_16, WF_102_17, WF_104_9 terminate on a failure with no recovery; per the context file these are truncation artifacts and are excluded from routing, variant-mix and early-exit estimation (not modelled as early exits).
- Early-exit probabilities for WF_102 (0.333) and WF_104 (0.500) are recomputed excluding the failure-terminated cases; all other variants are unchanged because they have no failure-terminated cases.
- Variant arrival mix is estimated over the 35 non-failure-terminated released cases (WF_102 3/35, WF_104 4/35); the tool's share_of_released used all 38 cases.
- Genuine alternative routings observed in complete cases are captured as separate sub-type variants (WF_105_a/_b, WF_1106_a/_b, WF_1107_a/_b), each 0.5 of the parent variant's probability, per the context-file instruction to capture ALL observed variants as separate sub-types.
- WF_102 and WF_104 are kept as single variants: their only observed sequence difference is the presence of /hbw/store_empty_bucket, which is failure-driven (the step was attempted and failed in 1 of 2 complete cases and the case continued), not a routing branch; /hbw/store_empty_bucket is therefore kept at probability 1.0 (always attempted).
- Failure/rework (fitted in Phase 4): /wt/pick_up_and_transport failures are modelled as retry-on-same-resource with a delay (per-attempt p=0.0976, 95%CI[0.0272,0.2313]; observed retry delay mean 61.83s, std 24.77s, n=4: WF_104_8 x2, WF_109_6 x1, WF_1107_7 x1, all on wt_1). /hbw/store_empty_bucket failures are NOT retried - the case continues without the step (per-attempt p=0.0541, 95%CI[0.0066,0.1819]; observed WF_102_15, WF_104_8). /hbw/unload (p=0.0526, 95%CI[0.0064,0.1775]) and /vgr/pick_up_and_transport (p=0.0079, 95%CI[0.0002,0.0431]) failures are terminal (case ends/scrap): the 3 failure-terminated cases end on these steps with no recovery.
- Service-time sample (E1): all successful steps INCLUDING the 3 failure-terminated cases' successfully-completed steps (WF_102_16, WF_102_17, WF_104_9) are valid service observations and are included. Non-censored failures (failure after full service) are included in the service-time distribution: /wt/pick_up_and_transport x4 (post-transport NFC/light-barrier check, dur~26s vs planned 22s) and /vgr/pick_up_and_transport x1 (post-transport light-barrier check, dur=46.45s vs planned 42s). Censored/aborted failures are EXCLUDED from the service-time distribution: /hbw/store_empty_bucket x2 (aborted before completion, dur=36/42s vs planned 47s) and /hbw/unload x2 (immediate 0.0156s abort). All 9 failures are retained for E4 failure-probability estimation. The 6 zero-duration /hw/human_review instances are kept (genuine instantaneous reviews).
- Resource-level service-time heterogeneity is POOLED at the activity level in the spec because the activities schema supports a single duration distribution per activity name (no per-resource duration objects). Where the resource difference is real and measurable (Mann-Whitney U + relative-median-difference >=10-20%), it is documented here and in the durations report: /vgr/pick_up_and_transport vgr_1(n=85,med~37s) vs vgr_2(n=42,med~43s) p=0.0001 relMedDiff=4.2% (below threshold, pooled); /mm/mill mm_1(n=15,~5s) vs mm_2(n=4,~14s) p=0.0006 relMedDiff=64.3% (real, pooled); /ov/burn ov_1(n=21,~26s) vs ov_2(n=12,~34s+outliers 121/219s) p=0.0001 relMedDiff=24.4% (real, pooled); /wt/pick_up_and_transport wt_1(n=27,~26s) vs wt_2(n=14,~29.5s) p=0.0001 relMedDiff=11.2% (real, pooled); /sm/sort sm_1(n=10,~12s) vs sm_2(n=6,~9.4s) p=0.0001 relMedDiff=24.9% (real, pooled); /sm/transport sm_1(n=13,~21s) vs sm_2(n=8,~14.5s) p=0.0001 relMedDiff=30.0% (real, pooled). No real difference: /mm/deburr mm_1 vs mm_2 p=0.93 relMedDiff=0.3% (pooled). Low-sample combos (pm n=13 across 3 activities, dm n=8 across 2) are pooled within resource class (pm_1, dm_2).
- Planned durations (E2) are extracted per activity (and per activity x resource where they vary) as a SEPARATE parameter set for comparison/validation against E1 actual service times; they are NOT used as the service-time distribution. Notable planned-vs-actual gaps: /ov/burn planned 222s vs actual mean 34.2s (planned is a batch/oven cycle, actual is per-part handling); /hw/human_review planned 102s vs actual mean 16.7s (actual is highly variable, 6 instantaneous reviews); /mm/drill planned 17.7s vs actual 11.1s.
- Storage steps /hbw/get_empty_bucket -> /hbw/store are present in all complete cases (probability 1.0) and are captured; they are conditional only in the sense that early-exiting cases never reach them.
- Intra-case concurrency: the next step's resource is requested before the previous step releases it for the 5 overlapping (previous,next) activity pairs; modelled via concurrent_with_previous on the affected steps.
- Queue discipline: hbw is served by activity priority (FIFO rejected, 50% agreement vs 98% case_age); all other resource classes are FIFO (vgr 100% FIFO).
- Release is open with bursty arrivals (two-regime: burst IAT ~2.4 s, gap IAT ~395 s, mean burst size 2.7); no WIP cap or completion-triggered release detected.
- Initial WIP at window start is 0 (no case overlaps the window start); the simulation starts empty.
- [evidence override, source=context_file] variant WF_102: spec early_exit_probability 0.33 vs observed 0.60 (3 of 5 cases stop mid-process inside the window — not censored) — justification: Context file (authoritative) instructs: (1) 'exclude only cases that terminate immediately after a failure with no recovery' - WF_102_16, WF_102_17, WF_104_9 each end on a failure with no subsequent step, so they are truncation artifacts excluded from routing/early-exit/variant-mix estimation. This lowers WF_102 early_exit from the tool's 0.60 (3/5) to 0.333 (1/3 retained) and WF_104 from 0.60 (3/5) to 0.50 (2/4 retained), and re-bases all variant probabilities on the 35 retained cases (denominator 35, not 38). (2) 'capture ALL observed variants as separate sub-types' - WF_1106 and WF_1107 each have a genuine alternative routing in complete cases (different activities: /mm/mill vs /mm/transport_from_to; /pm/punch_ribbing vs /pm/punch_recesses), captured as sub-types WF_1106_b and WF_1107_b at 0.5 of the parent probability; the parent names WF_1106/WF_1107 are retained. WF_105's only 'alternative' is the logged order of the concurrent pair /vgr + /hbw/get_empty_bucket (same routing), so it stays a single variant. (3) WF_102's sequence includes /hbw/store_empty_bucket (prob 1.0): both complete cases attempt it (WF_102_15 failed it and continued, WF_102_18 succeeded), so its absence from the tool's main_sequence is failure-driven, not a routing branch.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-22T00:11:41.786924+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-22T00:23:46.204185+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-22T00:23:46.223944+00:00 |
| variants | topology-analysis-agent | 2026-10-22T01:15:22.384349+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-22T00:23:46.287476+00:00 |
| initial_state | topology-analysis-agent | 2026-10-22T01:16:53.340015+00:00 |
| assumptions | durations-processing-times-agent | 2026-10-22T03:45:07.191190+00:00 |
| arrivals | inter-arrival-times-agent | 2026-10-22T02:11:39.797413+00:00 |
| activities | distribution-fitting-agent | 2026-10-23T04:44:31.470787+00:00 |
