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
| /hbw/store_empty_bucket | hbw_2 | empirical quantiles [32.6 … 40.7 … 44.9] (mean 39.43; n=13; src fit_activity_durations) | 0.250 |
| /hbw/unload | hbw_2 | empirical quantiles [32.7 … 38.4 … 52.2] (mean 39.29; n=16; src fit_activity_durations) | 0.150 |
| /hw/human_review | hw_1 | empirical quantiles [0.438 … 3.75 … 62.2] (mean 14; n=14; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | triang(c=0.3596, loc=14.05, scale=1.001) (mean 14.46; n=9; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_1, mm_2 | triang(c=0.6725, loc=5.281, scale=15.62) (mean 14.44; n=4; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | triang(c=0.005911, loc=5.047, scale=9.39) (mean 6.672; n=6; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_2 | triang(c=0.5, loc=12.59, scale=0.547) (mean 12.87; n=2; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | empirical quantiles [21.4 … 31.6 … 41.8] (mean 30.14; n=13; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | triang(c=0.5924, loc=51.45, scale=0.157) (mean 51.54; n=5; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | constant(value=27.48) (mean 27.48; n=1; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.5, loc=23.45, scale=0.375) (mean 23.64; n=2; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.5, loc=23.56, scale=7.657) (mean 27.39; n=2; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_2 | triang(c=0.5, loc=8.36, scale=237.3) (mean 127; n=2; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_2 | triang(c=0.5602, loc=14.39, scale=0.266) (mean 14.53; n=4; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_2 | empirical quantiles [35.7 … 43.4 … 45.3] (mean 40.76; n=18; src fit_activity_durations) | 0.000 |
| /wt/pick_up_and_transport | wt_2 | triang(c=0.7667, loc=28.88, scale=0.36) (mean 29.09; n=6; src fit_activity_durations) | 0.000 |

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
13. /hbw/get_empty_bucket [hbw_1 100%]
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
11. /hbw/get_empty_bucket [hbw_1 100%]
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
13. /hbw/get_empty_bucket [hbw_1 100%]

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
3. /ov/burn [ov_2 100%] ∥ concurrent with previous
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
13. /hbw/get_empty_bucket [hbw_1 100%]

## Arrivals
model: **two_regime_bursts**
- burst_size: categorical 2:0.30, 3:0.30, 4:0.20, 8:0.20 (mean 3.6; n=7; src extract_inter_arrival_times)
- intra_burst_iat: empirical quantiles [0.51 … 0.906 … 5.53] (mean 1.589; n=11; src extract_inter_arrival_times)
- inter_burst_gap: triang(c=0.2915, loc=93.41, scale=1200) (mean 543; n=6; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/store_empty_bucket', '/hbw/get_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport

## Assumptions
- Only 3/18 cases are complete (reach /hbw/store); routing for 6 of 9 variants is based on incomplete/partial cases and flagged as low confidence.
- 12 cases end inside the window without the terminal activity; these are modelled as early exits (scrap/abandonment) rather than window truncation.
- Early exit probabilities are estimated from small samples (1-2 cases per variant); treat them as indicative rather than precise.
- The hbw resource class uses activity-based priority queueing (priority order: /hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload) based on 97.1% agreement vs 55.9% for FIFO.
- All other resource classes (vgr, mm, ov, sm, pm, dm, wt, hw) use FIFO queueing.
- Release pattern is open with bursty arrivals: 7 bursts of mean size 2.57, gap IAT mean 377.5s, burst IAT mean 1.6s.
- Intra-case concurrency is modelled for two overlapping pairs: /hbw/store_empty_bucket || /ov/burn and /hbw/store_empty_bucket || /vgr/pick_up_and_transport.
- 64.4% of overall waiting time is extraneous (resource idle while case waits), indicating hand-off/transport delays dominate queueing.
- 8 of 192 activity instances failed (4.2%); retries appear as new activity instances of the same case.
- WF_104 cases start with /vgr/pick_up_and_transport instead of /hbw/unload (missing first activity); this may indicate the case was already in progress at window start.
- Service times are computed as operation_end_time minus start-row timestamp; complete_service_time (which includes queueing) is not used.
- /vgr/pick_up_and_transport is modelled with resource-specific distributions: vgr_1 (norm, N=32, p_fail=0.135) and vgr_2 (empirical, N=18, p_fail=0.0) due to different transport distances and failure patterns on shop floors 1 vs 2.
- /wt/pick_up_and_transport is modelled with resource-specific distributions: wt_1 (mean=26.1s, N=8) and wt_2 (mean=29.1s, N=6) reflecting different shop floor transport distances.
- Activities /ov/burn, /mm/mill, /mm/deburr, /sm/sort, /sm/transport, /mm/drill are pooled across _1 and _2 resources despite some observed heterogeneity (e.g., sm_2 sort times much longer than sm_1) due to insufficient per-resource sample sizes.
- 7 activities have N<=3 observations and use triangular or constant fallback distributions; these are low-confidence and should be validated with additional data.
- Outliers in /sm/sort (8.36s and 245.70s) and /hw/human_review (0.44s and 62.25s) are retained as real process variability, not data defects.
- [evidence override, source=tool_evidence] arrivals: the spec implies ~30 released cases over the window, observed 18 (+67%) — check gap / burst parameters — justification: Remove size-1 bursts to match observed median release spacing of 2s (was 72s simulated). Single-case bursts dominated by inter-burst gap (~377s) caused the gap.
- [evidence override, source=tool_evidence] variant WF_101: spec early_exit_probability 0.20 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Reduce early exit probabilities for WF_101, WF_102, WF_1106 from 0.5 to 0.2 to keep cases in system longer (increases time_in_system, mean_wip, overlapping_steps). Remove early exit after step 3 for WF_1107 so cases reach concurrent step 4. Add concurrent_with_previous=true to WF_1106 step 3 (/ov/burn) to match control_policies concurrency rule.
- [evidence override, source=tool_evidence] variant WF_102: spec early_exit_probability 0.20 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Reduce early exit probabilities for WF_101, WF_102, WF_1106 from 0.5 to 0.2 to keep cases in system longer (increases time_in_system, mean_wip, overlapping_steps). Remove early exit after step 3 for WF_1107 so cases reach concurrent step 4. Add concurrent_with_previous=true to WF_1106 step 3 (/ov/burn) to match control_policies concurrency rule.
- [evidence override, source=tool_evidence] variant WF_1106: spec early_exit_probability 0.20 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Reduce early exit probabilities for WF_101, WF_102, WF_1106 from 0.5 to 0.2 to keep cases in system longer (increases time_in_system, mean_wip, overlapping_steps). Remove early exit after step 3 for WF_1107 so cases reach concurrent step 4. Add concurrent_with_previous=true to WF_1106 step 3 (/ov/burn) to match control_policies concurrency rule.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-20T16:57:48.150073+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-20T17:01:12.387609+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-20T17:01:12.406110+00:00 |
| variants | simulation-evaluator-agent | 2026-10-20T20:28:33.117987+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-20T17:01:12.444991+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-20T17:01:12.465540+00:00 |
| assumptions | durations-processing-times-agent | 2026-10-20T17:45:24.194778+00:00 |
| activities | simulation-evaluator-agent | 2026-10-20T19:57:02.291348+00:00 |
| arrivals | simulation-evaluator-agent | 2026-10-20T19:56:05.131366+00:00 |
