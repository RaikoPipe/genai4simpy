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
| /hbw/unload | hbw_2 | triang(c=1e-06, loc=31.59, scale=21.13) (mean 38.25; n=35; src fit_activity_durations) | 0.054 |
| /hw/human_review | hw_1 | empirical quantiles [0.328 … 27.1 … 185] (mean 46.81; n=15; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | empirical quantiles [13.8 … 14.2 … 66.6] (mean 17.05; n=19; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_2 | triang(c=0.3566, loc=5.078, scale=27.12) (mean 13.71; n=8; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | empirical quantiles [5.08 … 6.11 … 14.5] (mean 8.713; n=11; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_1, mm_2 | triang(c=0.752, loc=12.2, scale=0.25) (mean 12.35; n=3; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | uniform(loc=21.42, scale=20.11) (mean 30.45; n=32; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | triang(c=0.07038, loc=51.44, scale=1.563) (mean 51.72; n=8; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | triang(c=0.9102, loc=23.86, scale=3.829) (mean 26.56; n=4; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.5, loc=23.67, scale=0.157) (mean 23.75; n=2; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.5, loc=23.34, scale=0.453) (mean 23.57; n=2; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1, sm_2 | empirical quantiles [8.58 … 10.8 … 21.3] (mean 11.78; n=13; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | empirical quantiles [14.2 … 15 … 58.3] (mean 18.92; n=19; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | triang(c=0.9767, loc=4.833, scale=47.72) (mean 36.27; n=101; src fit_activity_durations) | 0.029 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [25.8 … 29.1 … 29.5] (mean 27.71; n=29; src fit_activity_durations) | 0.000 |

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
- Censoring: 0 right-censored and 0 left-censored cases (no case overlaps the window start/end). 13/37 cases complete the full route to /hbw/store; 24/37 end mid-process. Verified these 24 are genuine early exits (scrap/abandonment/failure), NOT window truncation: each ends on a clean 'complete' row, none has a pending 'scheduled' instance for a next step (in complete cases the next step is scheduled within seconds of the prior completing, so an in-progress case would show a queued instance), and their end times are scattered across the window (some end >80 min before window end). Early exits are modelled per-variant with the observed probabilities.
- Failure/retry: 5 failed instances total (2x HTTP 401 'not authorised' at /hbw/unload step 0; 3x HTTP 418 'precondition not met' at /vgr/pick_up_and_transport). All 5 are TERMINAL in-window: each failed instance is the last instance of its case and no retry instance of the same case+activity follows. The 401 unload failures coincide with the step-0 early exits (WF_101 x2, WF_1107 x1); the 418 vgr failures coincide with step-4 early exits (WF_103, WF_1107, WF_104). No retry mechanism is modelled because no retries are observed in the data; failures are subsumed by the per-variant early-exit probabilities. The repeated /vgr/pick_up_and_transport instances per case (up to 8) are the route's legitimate repetition (transport between machines), not retries.
- Queue discipline: hbw class is a PRIORITY queue, not FIFO. FIFO agreement only 50.8% (rejected); case_age and activity_priority both 100%. Learned activity priority order: /hbw/store_empty_bucket > /hbw/unload (122 overtakes of unload by store_empty_bucket). Model with simpy.PriorityResource. vgr class is FIFO (100% agreement over 15 decisions). All other resource classes (dm, hw, mm, ov, pm, sm, wt) show no overtaking (100% extraneous or contention-only waiting) and are modelled FIFO.
- Release control: OPEN with bursty releases (no WIP cap, no completion-triggered release detected; completion-trigger lift 0.75 < 1). Arrivals come in 12 bursts (sizes [9,1,5,5,2,2,2,1,1,5,1,3], mean 3.08); inter-burst gap mean 418.8 s (median 416.8 s), intra-burst spacing mean 1.97 s (median 1.08 s). Model a burst/gap arrival process, not a single mean IAT. Max WIP 9, time-avg WIP 6.07.
- Intra-case concurrency: 4 (previous,next) activity pairs overlap in a material share of cases (81% of cases have >=1 overlap; 1.05 overlapping steps/case). Modelled as concurrent: /hbw/store_empty_bucket||/ov/burn (17x), /hbw/store_empty_bucket||/vgr/pick_up_and_transport (13x), /vgr/pick_up_and_transport||/hbw/get_empty_bucket (5x), /hbw/get_empty_bucket||/vgr/pick_up_and_transport (4x). Physically plausible: the follow-up resource is requested while the previous machine still works (hand-off overlap).
- Resources: 15 concrete resources, each capacity 1, grouped into 9 classes by prefix (dm, hbw, hw, mm, ov, pm, sm, vgr, wt); suffix _1/_2 = shop floor. Activity-to-resource affinity is near-deterministic per variant (e.g. /hbw/unload always hbw_2, /hbw/store always hbw_1, /hw/human_review always hw_1); where a step uses a class with two machines the observed per-step split is used (e.g. WF_102 step2 vgr_2 0.6 / vgr_1 0.4).
- WF_104 has NO complete case in the window (3 cases, all early-exit), so its main_sequence (23 steps) is the longest observed partial sequence and its early_exit_probability=1.0 is a degenerate small-sample estimate; treat WF_104 routing as low-confidence.
- Variant probabilities are estimated from all 37 released cases (share_of_released), not only complete cases, so the early-exit mix does not bias the variant mix.
- Initial state: WIP at window start = 0 (no case has an event before t0); simulation starts empty.
- Waiting-time note: 52% of total waiting is 'extraneous' (resource idle while case waits), concentrated in /hbw/unload (mean wait 465 s, p90 832 s) and the first-step release; this reflects the bursty release + hbw priority queue, not a separate hand-off delay. Timing of these delays is a Phase-3 (distribution) concern, not topology.
- Service-time definition: service time = operation_end_time - time:timestamp on the 'start' row of each instance (3-row lifecycle linked by identifier:id). complete_service_time (scheduled->complete, includes queueing) and planned_operation_time (nominal) were NOT used as observed durations; planned values serve only as a sanity benchmark. 372 of 379 instances enter the fit: 5 failed instances (state=failure) and 2 zero-time /hw/human_review instances (state=success, 0 s) are excluded. NOTE: the 5 failed instances are NOT all 0 s as the plan assumed - the 3 vgr 418 failures show 20.9/50.1/48.5 s (partial work before rejection) and the 2 hbw 401 failures ~0.04 s; they are still excluded from fitting because no completed service was delivered.
- Resource-specific service times (8 dual-machine activities, fit per activity x resource): material differences found and documented - /mm/mill: mm_1 mean 5.52 s (n=7) vs mm_2 14.30 s (n=4) (2.6x; mm_2 runs the WF_104/WF_1106 part type); /sm/transport: sm_1 23.62 s (n=9, one 58.3 s outlier) vs sm_2 14.69 s (n=10); /vgr/pick_up_and_transport: vgr_1 34.23 s (n=65, bimodal 11-26 s and 38-52 s) vs vgr_2 39.96 s (n=36, tight); /ov/burn: ov_1 27.29 s (n=14) vs ov_2 32.92 s (n=18); /wt/pick_up_and_transport: wt_1 26.00 s (n=14) vs wt_2 29.32 s (n=15); /mm/deburr: mm_1 18.08 s (n=14, one 66.6 s outlier) vs mm_2 14.19 s (n=5); /sm/sort: sm_1 12.52 s (n=6) vs sm_2 11.14 s (n=7, one 21.3 s outlier); /mm/transport_from_to: mm_1 12.39 s (n=1) vs mm_2 12.33 s (n=2) - no difference. The spec schema has no per-resource duration field, so spec activities carry the POOLED per-activity distribution (fit_activity_durations, group_by=activity); the per-resource samples are in work_files/service_time_samples.json for the distribution-fitting agent, and the per-resource means above are the reference values if a per-machine override is implemented.
- Low-confidence service-time samples (n<5, flagged): /mm/transport_from_to (n=3), /pm/punch_recesses (n=2), /pm/punch_ribbing (n=2), /dm/cylindrical_drill (n=2), /dm/drill (n=4), /dm/lower (n=4), /pm/punch_gill (n=4), /mm/mill|mm_2 (n=4). Fallback per plan: fixed/empirical duration = sample mean (triang bounded by min/median/max where n>=2).
- Zero-time /hw/human_review instances: 2 of 17 (11.8%) completed in 0 s (a_27823 WF_1106_16, a_28778 WF_102_28, both state=success) - flagged as a possible instant-pass mixture. Excluded from the human_review fit (n=15, mean 46.8 s, CV 1.16, wide 0.3-185 s range); the empirical-quantile distribution over the 15 timed instances is used. If an instant-pass path is modelled, use p=2/17=0.118.
- Planned-vs-observed deviations (observed mean vs planned_operation_time): large negative deviations for /ov/burn (-87%: planned 222 s vs observed ~27-33 s - the nominal value is not the real burn time), /hw/human_review (-54%), /pm/punch_recesses (-39%), /pm/punch_ribbing (-39%), /mm/drill (-38%), /dm/drill (-35%), /sm/transport (+31% pooled, driven by sm_1 outlier), /mm/deburr (+29% pooled, driven by one 66.6 s outlier), /hbw/unload (-26%), /vgr/pick_up_and_transport (-26%), /pm/punch_gill (-24%), /hbw/store_empty_bucket (-21%), /hbw/store (-19%), /hbw/get_empty_bucket (-17%), /wt/pick_up_and_transport (+18% wt_1 / +9% wt_2), /mm/mill|mm_1 (+10%), /ov/temper (-8%), /dm/cylindrical_drill (-9%), /mm/transport_from_to (+3%), /sm/sort (+4%), /mm/mill|mm_2 (+2%), /dm/lower (-1%), /vgr|vgr_2 (-0.1%). planned_operation_time is therefore NOT a reliable duration source and is used only as a sanity benchmark.
- Queueing delays (validation only, NOT model parameters): start-row timestamp minus scheduled-row timestamp. /hbw/unload mean 465.2 s (median 454.6, p90 832.1, max 1042.0) - the dominant wait, consistent with the hbw priority queue + bursty releases; /vgr/pick_up_and_transport mean 19.4 s (median 4.9, max 76.7); /wt/pick_up_and_transport mean 6.5 s; all other activities mean 2.3-6.1 s. Use to validate emergent waits in the simulation.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-21T08:45:27.187227+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-21T09:23:30.280909+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-21T09:23:30.632071+00:00 |
| variants | topology-analysis-agent (draft_topology_spec) | 2026-10-21T09:23:30.822182+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-21T09:23:30.855733+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-21T09:23:30.877704+00:00 |
| assumptions | durations-processing-times-agent | 2026-10-21T11:42:27.766069+00:00 |
| arrivals | inter-arrival-times-agent (draft_arrivals_spec) | 2026-10-21T10:33:05.313162+00:00 |
| activities | durations-processing-times-agent | 2026-10-21T11:35:41.912435+00:00 |
