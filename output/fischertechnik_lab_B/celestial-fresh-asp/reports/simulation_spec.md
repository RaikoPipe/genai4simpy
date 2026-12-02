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
| /hbw/unload | hbw_2 | triang(c=1e-06, loc=32.53, scale=22.09) (mean 39.87; n=36; src fit_activity_durations (group_by=activity, successes only; bootstrap KS p=0.48)) | 0.053 |
| /hbw/store_empty_bucket | hbw_1, hbw_2 | empirical quantiles [9.3 … 37.3 … 44.3] (mean 36.82; n=35; src fit_activity_durations (group_by=activity, successes only; pooled hbw_1+hbw_2, hbw_1 n=1)) | 0.054 |
| /hbw/get_empty_bucket | hbw_1 | empirical quantiles [33.6 … 37.2 … 51.7] (mean 39.4; n=15; src fit_activity_durations (group_by=activity, successes only)) | 0.000 |
| /hbw/store | hbw_1 | empirical quantiles [33.8 … 37.2 … 42.2] (mean 37.73; n=14; src fit_activity_durations (group_by=activity, successes only)) | 0.000 |
| /hw/human_review | hw_1 | empirical quantiles [0 … 2.3 … 98.1] (mean 16.74; n=30; src run_python (recomputed on all 30 successful instances incl. 6 zero-duration reviews; previous n=24 table had silently dropped the zeros via the fitter's min_value=0.0 default, contradicting the documented keep-decision in durations report §6; zeros are real instantaneous reviews, kept per extraction plan §5.1)) | 0.000 |
| /ov/burn | ov_1, ov_2 | weibull_min(c=0.5546, loc=20.78, scale=9.529) (mean 34.15; n=33; src fit_activity_durations (group_by=activity, successes only; pooled ov_1+ov_2; bootstrap KS p=0.48; 218.688s outlier kept)) | 0.000 |
| /ov/temper | ov_1 | empirical quantiles [50.9 … 52.4 … 54.4] (mean 52.69; n=14; src fit_activity_durations (group_by=activity, successes only)) | 0.000 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [25.9 … 26.1 … 29.9] (mean 27.45; n=37; src fit_activity_durations (group_by=activity, successes only; pooled; split recommended via duration_by_resource)) | 0.098 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | empirical quantiles [11 … 43 … 55.3] (mean 37.94; n=126; src fit_activity_durations (group_by=activity, successes only; pooled; split recommended via duration_by_resource)) | 0.008 |
| /mm/mill | mm_1, mm_2 | empirical quantiles [4.91 … 5.28 … 14.7] (mean 7.611; n=19; src fit_activity_durations (group_by=activity, successes only; pooled mm_1+mm_2 per low-n rule, mm_2 n=4)) | 0.000 |
| /mm/deburr | mm_1, mm_2 | empirical quantiles [13.8 … 14.2 … 16.4] (mean 14.39; n=25; src fit_activity_durations (group_by=activity, successes only; pooled mm_1+mm_2, no measurable difference)) | 0.000 |
| /mm/drill | mm_2 | triang(c=0.9784, loc=5.281, scale=10.38) (mean 11.13; n=7; src fit_activity_durations (group_by=activity, successes only; triang fallback, low n)) | 0.000 |
| /mm/transport_from_to | mm_1, mm_2 | triang(c=0.04135, loc=11.75, scale=11.29) (mean 15.67; n=3; src fit_activity_durations (group_by=activity, successes only; pooled mm_1+mm_2 per low-n rule; triang fallback, low n)) | 0.000 |
| /sm/sort | sm_1, sm_2 | empirical quantiles [8.73 … 10.8 … 47.4] (mean 14.11; n=16; src fit_activity_durations (group_by=activity, successes only; pooled; split recommended via duration_by_resource)) | 0.000 |
| /sm/transport | sm_1, sm_2 | empirical quantiles [14.1 … 18.9 … 44.5] (mean 19.87; n=21; src fit_activity_durations (group_by=activity, successes only; pooled; split recommended via duration_by_resource)) | 0.000 |
| /pm/punch_gill | pm_1 | triang(c=0.07341, loc=27.45, scale=0.831) (mean 27.75; n=3; src fit_activity_durations (group_by=activity, successes only; triang fallback, low n)) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.4823, loc=23.16, scale=0.452) (mean 23.35; n=5; src fit_activity_durations (group_by=activity, successes only; triang fallback, low n)) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.04196, loc=22.83, scale=8.532) (mean 24.75; n=5; src fit_activity_durations (group_by=activity, successes only; triang fallback, low n)) | 0.000 |
| /dm/lower | dm_2 | triang(c=0.614, loc=13.81, scale=0.215) (mean 13.93; n=4; src fit_activity_durations (group_by=activity, successes only; triang fallback, low n)) | 0.000 |
| /dm/cylindrical_drill | dm_2 | triang(c=0.8239, loc=26.91, scale=5.907) (mean 30.82; n=4; src fit_activity_durations (group_by=activity, successes only; triang fallback, low n)) | 0.000 |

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
- intra_burst_iat: expon(scale=2.443) (mean 2.443; n=24; src extract_inter_arrival_times + scipy.stats.kstest (KS D=0.2056, p=0.2285))
- inter_burst_gap: expon(scale=394.7) (mean 394.7; n=13; src extract_inter_arrival_times + scipy.stats.kstest (KS D=0.2276, p=0.4454))

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/get_empty_bucket', '/hbw/store_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport

## Assumptions
- Service times are fitted on the 452 successful instances only (operation_end_time - start timestamp on 'start' rows); the 9 failed instances are excluded from the service-time fit and used only for failure probabilities and retry delays.
- Resource split decisions (two-sample tests on successes, Welch t + Mann-Whitney U + pooled-SD Cohen's d): SPLIT /wt/pick_up_and_transport (wt_1 n=23 mean 26.20s vs wt_2 n=14 mean 29.50s; Welch p<0.0001, d=-7.67), /vgr/pick_up_and_transport (vgr_1 n=84 mean 36.50s vs vgr_2 n=42 mean 40.83s; Welch p=0.0097, d=-0.42; vgr_1 is multimodal ~11-21s and ~38-55s, vgr_2 tight ~31-46s), /sm/sort (sm_1 n=10 mean 16.92s vs sm_2 n=6 mean 9.43s; MWU p=0.0014, d=0.95, Welch p=0.063), /sm/transport (sm_1 n=13 mean 23.20s vs sm_2 n=8 mean 14.46s; Welch p=0.0011, d=1.66). POOLED: /ov/burn (ov_1 n=19 vs ov_2 n=14, no measurable difference), /mm/deburr (mm_1 n=15 vs mm_2 n=10, no measurable difference), /hbw/store_empty_bucket (hbw_1 n=1 < 10, pooled per low-n rule), /mm/mill (mm_2 n=4 < 10, pooled per low-n rule), /mm/transport_from_to (n=3 total, pooled).
- Because the spec schema requires one duration per activity, split groups carry the pooled distribution in 'duration' and the resource-specific distributions in 'duration_by_resource' (use the latter when the executing resource is known); failure probabilities are given per resource in 'failure_probability_by_resource' / 'failure_counts_by_resource'.
- Planned durations (planned_operation_time parsed to seconds) are a separate parameter set ('planned_duration') for comparison/validation only and are NOT mixed with actual service times. Actuals are systematically shorter than planned for most activities (e.g. /ov/burn actual mean 34.2s vs planned 222s; /hw/human_review 20.9s vs 102s; /hbw/unload 39.9s vs 52s).
- Retry delays: only 4 of 9 failed instances were retried on the same resource (same case/activity/resource, later start row); retry delay = retry start - failure time (operation_end_time of the failed start row). The 5 unretried failures (WF_102_15, WF_102_16, WF_102_17, WF_104_8, WF_104_9) contribute only to failure probability. The 4 delays are pooled across activities into one sample (n=4, LOW N - flagged; mean 61.83s, std 28.13s, range 43.0-103.6s); all 4 observed delays occur on wt_1 (/wt/pick_up_and_transport).
- Failure probabilities (failed/total instances, small-sample caveat - 95% CI for 4/41 is roughly 0.04-0.25): /hbw/unload 2/38=0.0526, /hbw/store_empty_bucket 2/37=0.0541, /wt/pick_up_and_transport 4/41=0.0976 (wt_1 4/27=0.1481, wt_2 0/14), /vgr/pick_up_and_transport 1/127=0.0079 (vgr_1 1/85, vgr_2 0/42); all other activities 0 failures. on_failure='retry' for all activities.
- Outliers kept (real variability, not removed): /ov/burn max 218.688s (Tukey far-fence outlier, kept; weibull_min fit passed bootstrap KS p=0.48), /hw/human_review max 98.143s and 6 zero-duration instances (kept; empirical quantile table preserves them), /hbw/store_empty_bucket min 9.298s (kept). No data-defect removals were performed.
- Low-n groups (n<10) use the triangular(min, median, max) fallback from the fitting gate: /mm/drill (n=7), /mm/transport_from_to (n=3), /pm/punch_gill (n=3), /pm/punch_recesses (n=5), /pm/punch_ribbing (n=5), /dm/lower (n=4), /dm/cylindrical_drill (n=4), /sm/sort|sm_2 (n=6), /sm/transport|sm_2 (n=8).
- Early-exit probabilities are estimated over ALL released cases of a variant (denominator = all cases, not just non-failure cases), counting every case that stops mid-process inside the window (success- or failure-terminated) as an early exit, matching discover_variant_routings. This supersedes the earlier context-file decision to exclude failure-terminated cases (WF_102_16, WF_102_17, WF_104_9) from early-exit estimation: WF_102 corrected 0.3333 -> 0.6 (3/5: WF_102_14 success after /hw/human_review, WF_102_16 failure at /vgr/pick_up_and_transport, WF_102_17 failure at /hbw/unload) and WF_104 corrected 0.5 -> 0.6 (3/5: WF_104_10 success after /hw/human_review, WF_104_7 success after /ov/burn, WF_104_9 failure at /hbw/unload). Failure-terminated cases are still modelled via on_failure='retry' + failure probabilities; the early-exit probability now additionally captures the observed mid-process abandonment rate. Verified against the cleaned log (eventlog_cleaned.parquet) and the discover_variant_routings evidence; all 9 variants' early_exit_probability and early_exit_after_n_steps now match the evidence exactly.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-21T08:44:55.685507+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-21T08:53:30.522878+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-21T08:53:30.536777+00:00 |
| variants | topology-analysis-agent | 2026-10-21T09:13:51.533051+00:00 |
| control_policies | topology-analysis-agent | 2026-10-21T09:47:09.629975+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-21T08:53:30.584189+00:00 |
| assumptions | topology-analysis-agent | 2026-10-23T00:43:56.658073+00:00 |
| arrivals | inter-arrival-times-agent | 2026-10-21T10:57:38.166934+00:00 |
| activities | distribution-fitting-agent | 2026-10-23T00:07:08.349748+00:00 |
