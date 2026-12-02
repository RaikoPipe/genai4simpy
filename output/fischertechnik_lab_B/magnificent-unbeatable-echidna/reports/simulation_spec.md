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
| /hw/human_review | hw_1 | empirical quantiles [0.109 … 5.63 … 98.1] (mean 20.92; n=24; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | empirical quantiles [13.8 … 14.2 … 16.4] (mean 14.39; n=25; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_2 | triang(c=0.9784, loc=5.281, scale=10.38) (mean 11.13; n=7; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | empirical quantiles [4.91 … 5.28 … 14.7] (mean 7.611; n=19; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_1, mm_2 | triang(c=0.04135, loc=11.75, scale=11.29) (mean 15.67; n=3; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | empirical quantiles [9.25 … 28.4 … 219] (mean 34.15; n=33; src fit_activity_durations) | 0.000 |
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
- intra_burst_iat: empirical quantiles [0.563 … 1.44 … 9.87] (mean 2.443; n=24; src extract_inter_arrival_times)
- inter_burst_gap: empirical quantiles [32.3 … 294 … 1.34e+03] (mean 394.7; n=13; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/get_empty_bucket', '/hbw/store_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport

## Assumptions
- All 15 resources have capacity 1 (verified: max concurrent service on any machine = 1); no machine runs two operations at once.
- The two hbw machines serve disjoint activity sets: hbw_2 = /hbw/unload + /hbw/store_empty_bucket; hbw_1 = /hbw/store + /hbw/get_empty_bucket. They are modelled as one 'hbw' resource class with a shared priority queue (case_age / activity priority).
- 24 of 38 cases terminate mid-process well inside the window (spread 7-95 min in, all ending on a 'complete' row, none cut at the window end) -> modelled as genuine early exits (scrap/abandonment), NOT window truncation. Early-exit probabilities are estimated per variant from all cases.
- Queue discipline: hbw = priority (FIFO rejected, 50% agreement; best rule case_age 98.5% ~= activity_priority 97%); vgr = FIFO (100% agreement). All other resource classes (dm, hw, mm, ov, pm, sm, wt) show ~0% contention (waiting is extraneous/hand-off), so FIFO is a non-binding default there.
- Release control = open with bursty arrivals (14 bursts, mean burst size 2.7, mean gap ~395 s, mean within-burst IAT ~2.4 s); no WIP cap and no completion-triggered release detected (lift 0.86 within 5 s).
- Intra-case concurrency is material (0.97 overlapping steps/case, 68% of cases): /hbw/store_empty_bucket overlaps the following /ov/burn (31.6% of cases) and /vgr/pick_up_and_transport (28.9% of cases) -> the next resource is requested before the previous hbw step releases.
- 9 failed instances (7 x 418 precondition-not-met, 2 x 401 not-authorised) are modelled as new activity instances of the same case (retry), per data semantics; failure/retry distribution fitting is out of scope for this phase.
- WF_102/WF_104/WF_1106 show /hbw/store_empty_bucket at 0.5 presence in complete cases because one complete case's store_empty_bucket instance FAILED (e.g. WF_102_15) and was dropped from the main sequence; the step is effectively always attempted, with the 0.5 reflecting the failed-instance artifact.
- Routing sequences and per-step resource assignments are taken from COMPLETE cases only (14 of 38); variants WF_103 and WF_109 have no complete case, so their main_sequence is the longest observed partial sequence (flagged in the tool output).
- Service time = operation_end_time minus the timestamp of the instance's `start` row (461 instances, all non-negative, 0-218.7 s); the dropped `complete_service_time` column is not used (inconsistent on 12 instances).
- The log contains 20 distinct activities, not 19: the 20th is /mm/drill (n=7, mm_2 only, used by WF_102/WF_108). It is included in spec activities.
- 9 failed instances (7x418 precondition-not-met, 2x401 not-authorised) are excluded from service-time fitting (they performed no real processing) but used for per-attempt failure probabilities; retries are separate instances, so p_failure is per attempt. Activities with 0 failures get p_failure = 0.
- Per-activity x resource service-time distributions (duration_by_resource) are provided for the 6 multi-machine activities whose machines clearly differ: /vgr/pick_up_and_transport (vgr_1 mean 36.5 s vs vgr_2 40.8 s), /wt/pick_up_and_transport (wt_1 26.2 s vs wt_2 29.5 s), /ov/burn (ov_1 26.8 s vs ov_2 47.0 s, ov_2 has a 218.7 s outlier kept as real variability), /sm/transport (sm_1 23.2 s vs sm_2 14.5 s), /sm/sort (sm_1 16.9 s vs sm_2 9.4 s), and /mm/mill (mm_1 5.8 s vs mm_2 14.4 s - 2.5x difference, decided by the distribution-fitting-agent; the pooled table is kept as fallback).
- Small-sample final treatment (distribution-fitting-agent): cells with n < 5 are pooled to activity level and fitted with the triangular(min, median, max) fallback - /hbw/store_empty_bucket|hbw_1 (n=1), /mm/deburr|mm_2 (n=4, machines statistically indistinguishable 14.41 vs 14.32 s), /mm/transport_from_to (n=3 total), /pm/punch_gill (n=3), /dm/cylindrical_drill (n=4), /dm/lower (n=4), /mm/drill (n=7, single machine). Constant-at-mean was rejected as the fallback because it would erase the observed spread (e.g. /dm/cylindrical_drill CV 0.086, /pm/punch_ribbing CV 0.15); the triangular fallback keeps min/median/max. The only n=1 cells (hbw_1 store_empty_bucket, mm_1 transport_from_to) are absorbed into their pooled activity tables, so no constant distribution appears in the final spec.
- No censored cases (initial_state.excluded_from_estimation is empty); early-exiting cases are NOT excluded - all their instances have complete start->complete spans.
- 6 zero/near-zero durations exist: 6x /hw/human_review (0.0 s, auto-excluded by the fitter's min_duration>0 default, so hw_1 is fitted on n=24 of 30) and 2x /hbw/unload (0.016 s, the two 401 failures, already excluded as failures). No data-defect removals were applied beyond these.
- Waiting times (scheduled->start) are out of scope; queueing is modelled via the spec's queue disciplines (hbw priority, vgr FIFO, others default FIFO).
- Per-resource failure probabilities (failure_probability_by_resource) are given where both cells have n>=5: /vgr/pick_up_and_transport (vgr_1 1/85=0.0118, vgr_2 0/42) and /wt/pick_up_and_transport (wt_1 4/27=0.1481, wt_2 0/14); all 4 wt_1 failures are 418 precondition-not-met on the MM_1 turntable NFC read. /hbw/store_empty_bucket (2/37) and /hbw/unload (2/38) keep activity-level p_failure because hbw_1 has n=1 for store_empty_bucket.
- Fitted distributions (final, distribution-fitting-agent): parametric only where the moment/tail gate and bootstrap KS passed - /hbw/unload (triang, c=1e-06, loc=32.531, scale=22.095, bootstrap KS p=0.48). All other cells use the empirical quantile table (n>=10) or the triangular(min,median,max) fallback (n<10), per the fitting gate. /ov/burn keeps the POOLED empirical quantile table (deliberate deviation from the gate-passing pooled weibull_min, p=0.48): the two ovens differ strongly (ov_2 mean 47.0 s vs ov_1 26.8 s) and the per-resource tables are authoritative, so the pooled table only needs to be a safe fallback, not a parametric approximation.
- Sanity check vs planned_operation_time (nominal durations): the cleaned log's planned_operation_time column is entirely empty, so values were joined back from the raw eventlog.parquet (all 452 fitted instances matched). Per-activity observed/planned mean ratios are within [0.63, 1.39] for 18 of 20 activities; per-instance ratio median 1.004. Two activities deviate and were investigated, NOT corrected: /hw/human_review (ratio 0.18; median 3.5 s vs 102 s nominal - operator-driven green-button step, 6 zero-duration auto-approvals) and /ov/burn (ratio 0.16; median 29.5 s vs 222 s nominal - burn terminates when the target is reached, nominal is a worst-case bound). No order-of-magnitude mismatch in the fitted distributions.
- Arrivals final (distribution-fitting-agent): two_regime_bursts kept. burst_size = categorical over the 14 observed bursts (values [1,2,4,5,6,9], probs [0.5714,0.0714,0.1429,0.0714,0.0714,0.0714]); intra_burst_iat (n=24) and inter_burst_gap (n=13) keep the empirical quantile tables - both samples are below the n>=30 parametric threshold and the gap distribution is heavy-tailed (max 1336.6 s ~ 3.4x mean), so no parametric substitution is supported. Variant mix verified: empirical mix of the 38 releases matches spec variants probabilities exactly; variant assignment is independent of burst membership.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-21T18:45:30.807563+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-21T19:25:49.596765+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-21T19:25:49.643948+00:00 |
| variants | topology-analysis-agent (draft_topology_spec) | 2026-10-21T19:25:49.661636+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-21T19:25:49.682575+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-21T19:25:49.703717+00:00 |
| assumptions | distribution-fitting-agent | 2026-10-23T03:26:01.645886+00:00 |
| arrivals | inter-arrival-times-agent (draft_arrivals_spec) | 2026-10-21T20:50:29.880325+00:00 |
| activities | distribution-fitting-agent | 2026-10-23T03:24:27.035978+00:00 |
