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
| /dm/cylindrical_drill | dm_2 | empirical quantiles [13.9 … 18.1 … 26] (mean 19; n=4; src run_python (dm class pool of fit_activity_durations samples; per-activity n=2 < 5)) | 0.250 |
| /dm/lower | dm_2 | empirical quantiles [13.9 … 18.1 … 26] (mean 19; n=4; src run_python (dm class pool of fit_activity_durations samples; per-activity n=2 < 5)) | 0.250 |
| /hbw/get_empty_bucket | hbw_1 | empirical quantiles [30.8 … 36.3 … 48.6] (mean 37.26; n=14; src run_python (hbw_1 pool of /hbw/store n=3 + /hbw/get_empty_bucket n=11 fit_activity_durations samples; /hbw/store n<5)) | 0.077 |
| /hbw/store | hbw_1 | empirical quantiles [30.8 … 36.3 … 48.6] (mean 37.26; n=14; src run_python (hbw_1 pool of /hbw/store n=3 + /hbw/get_empty_bucket n=11 fit_activity_durations samples; /hbw/store n<5)) | 0.200 |
| /hbw/store_empty_bucket | hbw_2 | empirical quantiles [32.6 … 40.7 … 44.9] (mean 39.43; n=13; src fit_activity_durations) | 0.176 |
| /hbw/unload | hbw_2 | empirical quantiles [32.7 … 38.4 … 52.2] (mean 39.29; n=16; src fit_activity_durations) | 0.105 |
| /hw/human_review | hw_1 | empirical quantiles [0.438 … 3.75 … 62.2] (mean 14; n=14; src fit_activity_durations) | 0.062 |
| /mm/deburr | mm_1, mm_2 | triang(c=0.3596, loc=14.05, scale=1.001) (mean 14.46; n=9; src fit_activity_durations) | 0.091 |
| /mm/drill | mm_1, mm_2 | empirical quantiles [5.28 … 14.3 … 20.9] (mean 13.92; n=6; src run_python (mm thin pool of /mm/drill n=4 + /mm/transport_from_to n=2 fit_activity_durations samples; both n<5)) | 0.167 |
| /mm/mill | mm_1, mm_2 | empirical quantiles [5.05 … 5.1 … 14.4] (mean 6.672; n=6; src run_python (empirical quantile table replacing fit_activity_durations triang fallback, which mis-represents the mean: theoretical 8.20 s vs observed 6.67 s, 22.8% off, due to the 14.437 s outlier; same treatment as /sm/sort)) | 0.125 |
| /mm/transport_from_to | mm_2 | empirical quantiles [5.28 … 14.3 … 20.9] (mean 13.92; n=6; src run_python (mm thin pool of /mm/drill n=4 + /mm/transport_from_to n=2 fit_activity_durations samples; both n<5)) | 0.250 |
| /ov/burn | ov_1, ov_2 | empirical quantiles [21.4 … 31.6 … 41.8] (mean 30.14; n=13; src fit_activity_durations) | 0.067 |
| /ov/temper | ov_1 | triang(c=0.5924, loc=51.45, scale=0.157) (mean 51.54; n=5; src fit_activity_durations) | 0.143 |
| /pm/punch_gill | pm_1 | empirical quantiles [23.5 … 23.8 … 31.2] (mean 25.91; n=5; src run_python (pm class pool of punch_gill n=1 + punch_recesses n=2 + punch_ribbing n=2 fit_activity_durations samples; all n<5)) | 0.333 |
| /pm/punch_recesses | pm_1 | empirical quantiles [23.5 … 23.8 … 31.2] (mean 25.91; n=5; src run_python (pm class pool of punch_gill n=1 + punch_recesses n=2 + punch_ribbing n=2 fit_activity_durations samples; all n<5)) | 0.250 |
| /pm/punch_ribbing | pm_1 | empirical quantiles [23.5 … 23.8 … 31.2] (mean 25.91; n=5; src run_python (pm class pool of punch_gill n=1 + punch_recesses n=2 + punch_ribbing n=2 fit_activity_durations samples; all n<5)) | 0.250 |
| /sm/sort | sm_1, sm_2 | empirical quantiles [8.36 … 12.1 … 246] (mean 50.15; n=6; src run_python (empirical quantile table replacing fit_activity_durations triang fallback, which mis-represents the mean: 88.73 s vs observed 50.15 s due to the kept 245.7 s outlier)) | 0.125 |
| /sm/transport | sm_1, sm_2 | triang(c=0.537, loc=14.39, scale=7.188) (mean 17.52; n=9; src fit_activity_durations) | 0.091 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | empirical quantiles [13.1 … 42.8 … 88.4] (mean 41.97; n=50; src fit_activity_durations) | 0.105 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [25.9 … 26.4 … 29.2] (mean 27.38; n=14; src fit_activity_durations) | 0.062 |

## Variants
### WF_101 — p=0.133, early exit p=0.50
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /ov/temper [ov_1 100%]
7. /mm/mill [mm_1 100%]
8. /mm/deburr [mm_1 100%]
9. /sm/sort [sm_1 100%]
10. /vgr/pick_up_and_transport [vgr_1 100%]
11. /hw/human_review [hw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/store [hbw_1 100%]

### WF_102 — p=0.133, early exit p=0.50
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /wt/pick_up_and_transport [wt_2 100%]
4. /mm/drill [mm_2 100%]
5. /sm/transport [sm_2 100%]
6. /dm/lower [dm_2 100%]
7. /hbw/store_empty_bucket [hbw_2 100%]
8. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
9. /hw/human_review [hw_1 100%]
10. /vgr/pick_up_and_transport [vgr_1 100%]
11. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hbw/store [hbw_1 100%]

### WF_103 — p=0.133, early exit p=1.00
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

### WF_104 — p=0.067, early exit p=1.00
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
15. /hbw/get_empty_bucket [hbw_1 100%]

### WF_105 — p=0.133, early exit p=1.00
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
11. /hbw/get_empty_bucket [hbw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%]

### WF_108 — p=0.067, early exit p=1.00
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

### WF_109 — p=0.067, early exit p=1.00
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

### WF_1106 — p=0.133, early exit p=0.50
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /ov/burn [ov_2 100%]
4. /wt/pick_up_and_transport [wt_2 100%]
5. /hbw/get_empty_bucket [hbw_1 100%]
6. /mm/transport_from_to [mm_2 100%] ∥ concurrent with previous
7. /sm/transport [sm_2 100%]
8. /dm/cylindrical_drill [dm_2 100%]
9. /vgr/pick_up_and_transport [vgr_1 100%]
10. /hw/human_review [hw_1 100%]
11. /vgr/pick_up_and_transport [vgr_1 100%]
12. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

### WF_1107 — p=0.133, early exit p=1.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /wt/pick_up_and_transport [wt_1 100%]
7. /mm/drill [mm_1 100%]
8. /sm/transport [sm_1 100%]
9. /pm/punch_ribbing [pm_1 100%]
10. /vgr/pick_up_and_transport [vgr_1 100%]
11. /hw/human_review [hw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous

## Arrivals
model: **two_regime_bursts**
- burst_size: categorical 1:0.43, 2:0.29, 3:0.14, 8:0.14 (mean 2.571; n=7; src extract_inter_arrival_times)
- intra_burst_iat: empirical quantiles [0.51 … 0.906 … 5.53] (mean 1.589; n=11; src extract_inter_arrival_times)
- inter_burst_gap: triang(c=0.2915, loc=93.41, scale=706.6) (mean 377.5; n=6; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/store_empty_bucket', '/hbw/get_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/get_empty_bucket || /mm/transport_from_to; /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /hbw/store_empty_bucket || /wt/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket

## Assumptions
- Service time = operation_end_time - time:timestamp on the 'start' row (verified invariant); 'scheduled' rows (predicted end) and 'complete' rows (lag in 31/192 instances) are never used.
- Service-time fitting uses the 184 successful instances only; the 8 failed instances (7x HTTP 418, 1x HTTP 401) are excluded from duration fitting and used solely for failure probabilities.
- No service-time censoring: all 192 instances have complete rows; window-cut cases (WF_104_21, WF_108_18, WF_109_16) and interior-terminating cases are right-censored at case level only, and their completed activity instances are included in fitting.
- Parallel machines of a class are pooled for service time (mm_1+mm_2, ov_1+ov_2, sm_1+sm_2, wt_1+wt_2, vgr_1+vgr_2); no per-activity x resource split (topology shows no resource-specific service-time behaviour; vgr_1 vs vgr_2 means 42.64 s vs 40.76 s, pooled).
- Thin-sample rule: activities with n<5 successful instances are pooled at machine-class level - pm (punch_gill+punch_recesses+punch_ribbing, n=5), dm (cylindrical_drill+lower, n=4), mm thin (drill+transport_from_to, n=6), hbw_1 (store+get_empty_bucket, n=14); the pooled distribution is assigned to each member activity.
- Failure probabilities use Laplace smoothing (failures+1)/(n+2) over all 192 attempts as the model input; raw frequencies are reported in the durations report. Observed failures: /vgr/pick_up_and_transport 5/55 (all vgr_1, 418), /hbw/store_empty_bucket 2/15 (hbw_2, 418), /hbw/unload 1/17 (hbw_2, 401), all others 0.
- Retry policy (authoritative): on failure, retry the same activity as a new instance of the same case, for both 418 and 401. Note: the observed data shows no same-activity re-instances after failure (cases skip or terminate); the spec follows the authoritative decision.
- /sm/sort: one 245.7 s instance (WF_108_17, planned 11 s) is a real observed value and is KEPT (no documented data defect); the empirical quantile table is used instead of the triang fallback because the fallback mis-represents the mean (88.7 s vs observed 50.1 s).
- /hw/human_review is highly variable (CV 1.37, 0.44-62.25 s, planned 102 s); the empirical quantile table preserves the observed heavy right tail.
- planned_operation_time (constant per activity, 24 distinct values) is used only as a sanity anchor, not as observed data; several planned values are far from observed means (e.g. /ov/burn planned 222 s vs observed 30.1 s, /hw/human_review planned 102 s vs observed 14.0 s, /dm/cylindrical_drill planned 47 s vs observed 24.0 s).
- SIMPY SAMPLING - empirical_quantiles (all service times except the 3 kept triang, and intra_burst_iat): inverse-CDF by linear interpolation, t = np.interp(u, quantile_probs, quantiles) with u ~ Uniform(0,1); result is bounded by [quantiles[0], quantiles[-1]]. The 'mean' field is the empirical mean of the underlying sample (the anchor); the sampled mean equals it by construction of the table.
- SIMPY SAMPLING - triang (/mm/deburr, /ov/temper, /sm/transport): sample with scipy.stats.triang(c, loc=loc, scale=scale).rvs(); the sampled (theoretical) mean is loc + scale*(c+1)/3 and std is scale*sqrt((c^2 - c + 1.5)/18). For these three the theoretical mean is within 3.1% of the empirical 'mean' field (deburr 14.50 vs 14.46, temper 51.54 vs 51.54, transport 18.07 vs 17.52). /mm/mill was NOT kept as triang because its theoretical mean (8.20 s) was 22.8% above the empirical (6.67 s); it uses the empirical quantile table instead.
- SIMPY SAMPLING - categorical (arrivals.burst_size): n = np.random.choice(values, p=probs) giving the number of cases in the burst.
- SIMPY SAMPLING - arrivals model two_regime_bursts: repeat { n = sample(burst_size); release n cases, the first immediately and each subsequent one after a fresh sample from intra_burst_iat; then wait a fresh sample from inter_burst_gap before the next burst }. Open system, no WIP cap, not completion-triggered. All three arrival distributions are provisional (7 bursts / 11 intra-burst IATs / 6 gaps in a 53-min window).

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-21T13:47:30.326769+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-21T14:42:29.369393+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-21T14:42:29.402705+00:00 |
| variants | topology-analysis-agent (draft_topology_spec) | 2026-10-21T14:42:29.417079+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-21T14:42:29.434501+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-21T14:42:29.452540+00:00 |
| assumptions | distribution-fitting-agent | 2026-10-22T16:21:09.005672+00:00 |
| arrivals | inter-arrival-times-agent | 2026-10-22T15:26:25.240657+00:00 |
| activities | distribution-fitting-agent | 2026-10-22T16:18:24.758835+00:00 |
