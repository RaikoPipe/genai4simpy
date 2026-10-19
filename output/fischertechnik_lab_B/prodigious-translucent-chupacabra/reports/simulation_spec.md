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
| /dm/lower | dm_2 | triang(c=0.9221, loc=13.88, scale=0.154) (mean 13.97; n=3; src fit_activity_durations) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | empirical quantiles [33.6 … 37.2 … 51.7] (mean 38.88; n=13; src fit_activity_durations) | 0.000 |
| /hbw/store | hbw_1 | empirical quantiles [33.8 … 37.3 … 42.2] (mean 37.78; n=13; src fit_activity_durations) | 0.000 |
| /hbw/store_empty_bucket | hbw_2 | empirical quantiles [32.1 … 37.9 … 44.3] (mean 37.63; n=29; src fit_activity_durations) | 0.065 |
| /hbw/unload | hbw_2 | triang(c=0, loc=32.53, scale=22.04) (mean 39.53; n=31; src fit_activity_durations) | 0.061 |
| /hw/human_review | hw_1 | empirical quantiles [0.109 … 2.85 … 88.6] (mean 16.94; n=22; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | empirical quantiles [13.8 … 14.2 … 16.4] (mean 14.41; n=23; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_2 | triang(c=0.9951, loc=5.281, scale=10.2) (mean 11.39; n=5; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | empirical quantiles [4.91 … 5.2 … 14.7] (mean 7.74; n=18; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_1, mm_2 | triang(c=0.04135, loc=11.75, scale=11.29) (mean 15.67; n=3; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | empirical quantiles [20.8 … 28.4 … 41.5] (mean 29.26; n=29; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | empirical quantiles [50.9 … 52.5 … 54.4] (mean 52.74; n=13; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | triang(c=0.07341, loc=27.45, scale=0.831) (mean 27.75; n=3; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.4823, loc=23.16, scale=0.452) (mean 23.35; n=5; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.04196, loc=22.83, scale=8.532) (mean 24.75; n=5; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1, sm_2 | empirical quantiles [8.73 … 11.4 … 47.4] (mean 14.62; n=14; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | empirical quantiles [14.1 … 19 … 44.5] (mean 20.14; n=20; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | empirical quantiles [11 … 43.2 … 55.3] (mean 38.35; n=111; src fit_activity_durations) | 0.009 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [25.9 … 26.1 … 29.6] (mean 27.36; n=34; src fit_activity_durations) | 0.105 |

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
- burst_size: categorical 1:0.58, 2:0.08, 4:0.08, 5:0.08, 6:0.08, 9:0.08 (mean 2.75; n=12; src extract_inter_arrival_times)
- intra_burst_iat: empirical quantiles [0.563 … 1.71 … 9.87] (mean 2.612; n=21; src extract_inter_arrival_times)
- inter_burst_gap: empirical quantiles [61.9 … 299 … 1.34e+03] (mean 388.4; n=11; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/get_empty_bucket', '/hbw/store_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/get_empty_bucket || /vgr/pick_up_and_transport; /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /hbw/store_empty_bucket || /wt/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket

## Assumptions
- Service times are modeled at the activity level (pooled across resources) due to small per-resource sample sizes (many groups <10).
- Resource-specific duration differences were observed but not modeled separately: /ov/burn on ov_2 (mean 47.0s, n=12) is longer than on ov_1 (mean 26.8s, n=21); /mm/mill on mm_2 (mean 14.4s, n=4) is longer than on mm_1 (mean 5.8s, n=15); /sm/sort on sm_1 (mean 16.9s, n=10) is longer than on sm_2 (mean 9.4s, n=6); /sm/transport on sm_1 (mean 23.2s, n=13) is longer than on sm_2 (mean 14.5s, n=8); /wt/pick_up_and_transport on wt_2 (mean 29.5s, n=14) is longer than on wt_1 (mean 26.2s, n=23).
- Failure probabilities are estimated per activity across all resources: /hbw/unload (6.06%), /hbw/store_empty_bucket (6.45%), /wt/pick_up_and_transport (10.53%), /vgr/pick_up_and_transport (0.89%). All other activities have 0% observed failure rate.
- All 9 observed failures (response codes 418 and 401) are followed by retries appearing as new activity instances of the same case.
- Cases excluded from estimation (WIP at simulation start): WF_101_13, WF_102_14, WF_103_14, WF_104_7, WF_108_9.
- Distributions with N<30 use empirical quantile tables or triangular fallbacks; parametric fits were only accepted for N>=30 passing moment/tail gate and bootstrap KS test.
- Service time is computed as operation_end_time minus time:timestamp on the start row (excludes queueing delay).
- Units: all durations are in seconds.
- [evidence override, source=tool_evidence] variant WF_101: spec early_exit_probability 0.67 vs observed 1.00 (5 of 5 cases stop mid-process inside the window — not censored) — justification: All 5 overlapping pairs with material overlap counts (>=3 occurrences) are included as concurrent pairs. The hbw resource class has FIFO rejected (50% agreement vs 98.5% for case_age/activity_priority), so it is designated as priority class.
- [evidence override, source=tool_evidence] variant WF_102: spec early_exit_probability 0.60 vs observed 1.00 (4 of 4 cases stop mid-process inside the window — not censored) — justification: All 5 overlapping pairs with material overlap counts (>=3 occurrences) are included as concurrent pairs. The hbw resource class has FIFO rejected (50% agreement vs 98.5% for case_age/activity_priority), so it is designated as priority class.
- [evidence override, source=tool_evidence] variant WF_104: spec early_exit_probability 0.60 vs observed 1.00 (4 of 4 cases stop mid-process inside the window — not censored) — justification: All 5 overlapping pairs with material overlap counts (>=3 occurrences) are included as concurrent pairs. The hbw resource class has FIFO rejected (50% agreement vs 98.5% for case_age/activity_priority), so it is designated as priority class.
- [evidence override, source=tool_evidence] variant WF_105: spec early_exit_probability 0.50 vs observed 1.00 (4 of 4 cases stop mid-process inside the window — not censored) — justification: All 5 overlapping pairs with material overlap counts (>=3 occurrences) are included as concurrent pairs. The hbw resource class has FIFO rejected (50% agreement vs 98.5% for case_age/activity_priority), so it is designated as priority class.
- [evidence override, source=tool_evidence] variant WF_108: spec early_exit_probability 0.33 vs observed 1.00 (2 of 2 cases stop mid-process inside the window — not censored) — justification: All 5 overlapping pairs with material overlap counts (>=3 occurrences) are included as concurrent pairs. The hbw resource class has FIFO rejected (50% agreement vs 98.5% for case_age/activity_priority), so it is designated as priority class.
- [evidence override, source=tool_evidence] variant WF_1106: spec early_exit_probability 0.50 vs observed 1.00 (4 of 4 cases stop mid-process inside the window — not censored) — justification: All 5 overlapping pairs with material overlap counts (>=3 occurrences) are included as concurrent pairs. The hbw resource class has FIFO rejected (50% agreement vs 98.5% for case_age/activity_priority), so it is designated as priority class.
- [evidence override, source=tool_evidence] variant WF_1107: spec early_exit_probability 0.00 vs observed 1.00 (2 of 2 cases stop mid-process inside the window — not censored) — justification: All 5 overlapping pairs with material overlap counts (>=3 occurrences) are included as concurrent pairs. The hbw resource class has FIFO rejected (50% agreement vs 98.5% for case_age/activity_priority), so it is designated as priority class.
- No cases (0/38) are complete within the observation window; all variant routings are based on longest observed partial sequences, not confirmed complete paths.
- Early exit probabilities in the spec represent the fraction of cases that stop before reaching the end of the longest observed sequence per variant; these are low-confidence estimates due to 0 complete cases.
- Initial WIP of 4 cases (WF_101_13, WF_102_14, WF_103_14, WF_104_7) were left-censored and excluded from routing estimation.
- The hbw resource class uses activity-based priority queue discipline (not FIFO) with order: /hbw/store > /hbw/get_empty_bucket > /hbw/store_empty_bucket > /hbw/unload.
- All other resource classes (vgr, mm, ov, sm, pm, dm, wt, hw) use FIFO queue discipline.
- Release control is open (no WIP cap or completion-triggered release detected).
- Intra-case concurrency exists for 5 activity pairs where the next step is requested before the previous one completes.
- 9 failures observed (response_status_code 418 or 401); retries appear as new activity instances of the same case.
- Unit processing only — no batch/quantity columns exist; each case represents a single workpiece with batch size = 1.
- Overall activity success rate is 98.0% (452/461 instances); 9 failures concentrated on wt_1 (14.8% failure rate, 4/27), hbw_2 (5.4%, 4/74), and vgr_1 (1.2%, 1/85).
- Failed operations are retried on the same resource within the same case; no cases are scrapped or abandoned after failure.
- No explicit yield or scrap columns exist in the event log; the 98.0% success rate serves as a proxy for process yield.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-16T13:52:48.351437+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-16T13:59:20.374489+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-16T13:59:20.383462+00:00 |
| variants | topology-analysis-agent (draft_topology_spec) | 2026-10-16T13:59:20.397270+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-16T13:59:20.408752+00:00 |
| initial_state | topology-analysis-agent | 2026-10-16T14:02:50.500632+00:00 |
| assumptions | quantities-quality-agent | 2026-10-16T14:28:28.411985+00:00 |
| arrivals | inter-arrival-times-agent (draft_arrivals_spec) | 2026-10-16T14:15:44.612307+00:00 |
| activities | distribution-fitting-agent (draft_activities_spec) | 2026-10-16T14:57:14.782521+00:00 |
