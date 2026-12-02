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
| /dm/cylindrical_drill | dm_2 | triang(c=0.5, loc=23.71, scale=3.358) (mean 25.39; n=2; src fit_activity_durations) | 0.000 |
| /dm/lower | dm_2 | triang(c=0.5, loc=15.16, scale=0.156) (mean 15.24; n=2; src fit_activity_durations) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | empirical quantiles [32 … 37.7 … 50] (mean 38.84; n=11; src fit_activity_durations) | 0.000 |
| /hbw/store | hbw_1 | triang(c=0.4098, loc=35.44, scale=6.901) (mean 38.69; n=3; src fit_activity_durations) | 0.000 |
| /hbw/store_empty_bucket | hbw_2 | empirical quantiles [34.2 … 41.8 … 46] (mean 40.73; n=13; src fit_activity_durations) | 0.133 |
| /hbw/unload | hbw_2 | empirical quantiles [33.8 … 40 … 53.6] (mean 41.18; n=16; src fit_activity_durations) | 0.059 |
| /hw/human_review | hw_1 | empirical quantiles [1.29 … 4.67 … 63.1] (mean 15.46; n=14; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | triang(c=0.1197, loc=14.9, scale=6) (mean 16.25; n=9; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_1, mm_2 | triang(c=0.7115, loc=6.147, scale=15.91) (mean 15.78; n=4; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | triang(c=0.107, loc=6.241, scale=9.358) (mean 9.254; n=6; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_2 | triang(c=0.5, loc=13.47, scale=0.422) (mean 13.69; n=2; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | empirical quantiles [21.4 … 32.6 … 43.1] (mean 31.35; n=13; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | triang(c=0.1189, loc=52.57, scale=2.624) (mean 53.47; n=5; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | constant(value=28.27) (mean 28.27; n=1; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.5, loc=24.24, scale=18.81) (mean 33.65; n=2; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.5, loc=32.73, scale=8.188) (mean 36.82; n=2; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1, sm_2 | triang(c=0.02206, loc=9.678, scale=237.3) (mean 52; n=6; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | triang(c=0.5565, loc=15.69, scale=9.531) (mean 20.4; n=9; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | empirical quantiles [16.3 … 43.8 … 92.5] (mean 43.85; n=50; src fit_activity_durations) | 0.091 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [26 … 30.5 … 35.6] (mean 31.09; n=14; src fit_activity_durations) | 0.000 |

## Variants
### WF_101 — p=0.133, early exit p=0.85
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

### WF_102 — p=0.133, early exit p=0.85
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

### WF_103 — p=0.133, early exit p=0.90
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
16. /hbw/store [hbw_1 100%]

### WF_104 — p=0.067, early exit p=0.90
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
16. /hbw/get_empty_bucket [hbw_1 100%]
17. /vgr/pick_up_and_transport [vgr_1 100%]
18. /hbw/store [hbw_1 100%]

### WF_105 — p=0.133, early exit p=0.90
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
13. /hbw/store [hbw_1 100%]

### WF_108 — p=0.067, early exit p=0.90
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

### WF_109 — p=0.067, early exit p=0.90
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
16. /hbw/store [hbw_1 100%]

### WF_1106 — p=0.133, early exit p=0.85
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /ov/burn [ov_2 100%]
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

### WF_1107 — p=0.133, early exit p=0.90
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
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/store [hbw_1 100%]

## Arrivals
model: **two_regime_bursts**
- burst_size: categorical 1:0.40, 2:0.40, 8:0.20 (src extract_inter_arrival_times)
- intra_burst_iat: triang(c=0.2091, loc=0.5096, scale=1.849) (src extract_inter_arrival_times)
- inter_burst_gap: triang(c=0.5093, loc=139.1, scale=660.8) (src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/store_empty_bucket', '/hbw/get_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport

## Assumptions
- Service times extracted from actual_duration on start lifecycle rows only (operation_end_time - time:timestamp).
- Failed attempts (8 instances: 7x status 418, 1x status 401) excluded from service time estimation; successful retries retained.
- Censored cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) included for service time estimation — excluded from routing only.
- Identical hardware pairs pooled: vgr_1/vgr_2, ov_1/ov_2, mm_1/mm_2, sm_1/sm_2, wt_1/wt_2. Never pooled across different activities.
- /sm/sort contains one extreme outlier (245.7s on sm_2, WF_108_17) — retained as real variability (no data defect identified). Other 5 instances range 8.36-13.95s.
- /hw/human_review shows high variability (CV=1.26) due to human-dependent timing; modeled with empirical quantiles.
- /vgr/pick_up_and_transport is the most observed activity (n=50, pooled across vgr_1/vgr_2); no parametric fit passed bootstrap KS, using empirical quantiles.
- All durations in seconds. Distribution fits use min_parametric_n=30 gate; most activities fall below this threshold and use triang or empirical_quantiles fallbacks.
- [evidence override, source=tool_evidence] arrivals: the spec implies ~27 released cases over the window, observed 18 (+49%) — check gap / burst parameters — justification: Behavioural check shows median release spacing sim=106s vs observed=2s. The initial burst of 8 cases needs explicit modeling with tight IAT to match observed pattern.
- [evidence override, source=tool_evidence] variant WF_101: spec early_exit_probability 0.85 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Raising early_exit_probability to 0.85-0.90 to better match observed completed_cases=3 (was 4.6 with 0.5-1.0 probs). The compiler pre-determines exit at case start, so higher probability is needed.
- [evidence override, source=tool_evidence] variant WF_102: spec early_exit_probability 0.85 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Raising early_exit_probability to 0.85-0.90 to better match observed completed_cases=3 (was 4.6 with 0.5-1.0 probs). The compiler pre-determines exit at case start, so higher probability is needed.
- [evidence override, source=tool_evidence] variant WF_1106: spec early_exit_probability 0.85 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Raising early_exit_probability to 0.85-0.90 to better match observed completed_cases=3 (was 4.6 with 0.5-1.0 probs). The compiler pre-determines exit at case start, so higher probability is needed.
- [evidence override, source=tool_evidence] variant WF_101: spec early_exit_probability 0.75 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Pushing early exits later in the process (higher step counts) and reducing probability to 0.75-0.80 to allow cases more time in system before exiting, addressing the -50.8% time_in_system_all_s bias.
- [evidence override, source=tool_evidence] variant WF_102: spec early_exit_probability 0.75 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Pushing early exits later in the process (higher step counts) and reducing probability to 0.75-0.80 to allow cases more time in system before exiting, addressing the -50.8% time_in_system_all_s bias.
- [evidence override, source=tool_evidence] variant WF_103: spec early_exit_probability 0.80 vs observed 1.00 (2 of 2 cases stop mid-process inside the window — not censored) — justification: Pushing early exits later in the process (higher step counts) and reducing probability to 0.75-0.80 to allow cases more time in system before exiting, addressing the -50.8% time_in_system_all_s bias.
- [evidence override, source=tool_evidence] variant WF_104: spec early_exit_probability 0.80 vs observed 1.00 (1 of 1 cases stop mid-process inside the window — not censored) — justification: Pushing early exits later in the process (higher step counts) and reducing probability to 0.75-0.80 to allow cases more time in system before exiting, addressing the -50.8% time_in_system_all_s bias.
- [evidence override, source=tool_evidence] variant WF_105: spec early_exit_probability 0.80 vs observed 1.00 (2 of 2 cases stop mid-process inside the window — not censored) — justification: Pushing early exits later in the process (higher step counts) and reducing probability to 0.75-0.80 to allow cases more time in system before exiting, addressing the -50.8% time_in_system_all_s bias.
- [evidence override, source=tool_evidence] variant WF_108: spec early_exit_probability 0.80 vs observed 1.00 (1 of 1 cases stop mid-process inside the window — not censored) — justification: Pushing early exits later in the process (higher step counts) and reducing probability to 0.75-0.80 to allow cases more time in system before exiting, addressing the -50.8% time_in_system_all_s bias.
- [evidence override, source=tool_evidence] variant WF_109: spec early_exit_probability 0.80 vs observed 1.00 (1 of 1 cases stop mid-process inside the window — not censored) — justification: Pushing early exits later in the process (higher step counts) and reducing probability to 0.75-0.80 to allow cases more time in system before exiting, addressing the -50.8% time_in_system_all_s bias.
- [evidence override, source=tool_evidence] variant WF_1106: spec early_exit_probability 0.75 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Pushing early exits later in the process (higher step counts) and reducing probability to 0.75-0.80 to allow cases more time in system before exiting, addressing the -50.8% time_in_system_all_s bias.
- [evidence override, source=tool_evidence] variant WF_1107: spec early_exit_probability 0.80 vs observed 1.00 (2 of 2 cases stop mid-process inside the window — not censored) — justification: Pushing early exits later in the process (higher step counts) and reducing probability to 0.75-0.80 to allow cases more time in system before exiting, addressing the -50.8% time_in_system_all_s bias.
- [evidence override, source=tool_evidence] variant WF_101: spec early_exit_probability 0.85 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Reverting to Round 2 settings (0.85-0.90 probs) which gave best completed_cases (-5.6%) and flow_time (-1.0%) results.
- [evidence override, source=tool_evidence] variant WF_102: spec early_exit_probability 0.85 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Reverting to Round 2 settings (0.85-0.90 probs) which gave best completed_cases (-5.6%) and flow_time (-1.0%) results.
- [evidence override, source=tool_evidence] variant WF_1106: spec early_exit_probability 0.85 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Reverting to Round 2 settings (0.85-0.90 probs) which gave best completed_cases (-5.6%) and flow_time (-1.0%) results.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-11-06T23:02:35.351378+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-11-06T23:19:48.955479+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-11-06T23:19:48.971103+00:00 |
| variants | simulation-evaluator-agent | 2026-11-07T03:29:40.155770+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-11-06T23:19:49.046726+00:00 |
| initial_state | topology-analysis-agent | 2026-11-06T23:38:47.070449+00:00 |
| assumptions | durations-processing-times-agent | 2026-11-07T01:01:58.278374+00:00 |
| activities | durations-processing-times-agent | 2026-11-07T01:01:02.732458+00:00 |
| arrivals | simulation-evaluator-agent | 2026-11-07T02:37:51.656210+00:00 |
