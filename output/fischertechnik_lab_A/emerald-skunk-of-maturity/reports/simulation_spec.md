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
| /dm/cylindrical_drill | dm_2 | triang(c=0.5, loc=23.71, scale=3.36) (mean 25.39; n=2; src fit_activity_durations) | 0.000 |
| /dm/lower | dm_2 | triang(c=0.5, loc=15.16, scale=0.16) (mean 15.24; n=2; src fit_activity_durations) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | triang(c=0.3156, loc=32.04, scale=17.97) (mean 39.92; n=11; src fit_activity_durations) | 0.000 |
| /hbw/store | hbw_1 | triang(c=0.41, loc=35.44, scale=6.9) (mean 38.69; n=3; src fit_activity_durations) | 0.000 |
| /hbw/store_empty_bucket | hbw_2 | triang(c=0.239, loc=34.18, scale=30.98) (mean 46.98; n=13; src fit_activity_durations) | 0.154 |
| /hbw/unload | hbw_2 | triang(c=0.3046, loc=33.8, scale=19.75) (mean 42.39; n=13; src fit_activity_durations) | 0.000 |
| /hw/human_review | hw_1 | triang(c=0.0547, loc=1.288, scale=61.8) (mean 23.01; n=14; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | triang(c=0.119, loc=14.9, scale=6) (mean 16.25; n=9; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_1, mm_2 | triang(c=0.711, loc=6.15, scale=15.91) (mean 15.78; n=4; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | triang(c=0.107, loc=6.24, scale=9.36) (mean 9.254; n=6; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_2 | triang(c=0.502, loc=13.47, scale=0.43) (mean 13.69; n=2; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | triang(c=0.4264, loc=21.44, scale=21.63) (mean 31.72; n=12; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | triang(c=0.119, loc=52.57, scale=2.62) (mean 53.47; n=5; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | triang(c=0.5, loc=28.27, scale=0.001) (mean 28.27; n=1; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.5, loc=24.24, scale=18.81) (mean 33.65; n=2; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.5, loc=32.73, scale=8.18) (mean 36.82; n=2; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1, sm_2 | triang(c=0.022, loc=9.68, scale=237.3) (mean 52; n=6; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | triang(c=0.556, loc=15.69, scale=9.54) (mean 20.4; n=9; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | gamma(a=11.66, loc=0, scale=3.737) (mean 43.56; n=53; src fit_activity_durations) | 0.094 |
| /wt/pick_up_and_transport | wt_1, wt_2 | triang(c=0.4668, loc=26, scale=9.6) (mean 30.7; n=14; src fit_activity_durations) | 0.000 |

## Variants
### WF_101 — p=0.111, early exit p=0.50
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%]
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

### WF_102 — p=0.111, early exit p=0.50
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /wt/pick_up_and_transport [wt_2 100%]
4. /mm/drill [mm_2 100%]
5. /sm/transport [sm_2 100%]
6. /dm/lower [dm_2 100%]
7. /hbw/store_empty_bucket [hbw_2 100%]
8. /vgr/pick_up_and_transport [vgr_1 100%]
9. /hw/human_review [hw_1 100%]
10. /vgr/pick_up_and_transport [vgr_1 100%]
11. /hbw/get_empty_bucket [hbw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hbw/store [hbw_1 100%]

### WF_103 — p=0.111, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%]
5. /ov/burn [ov_1 100%]
6. /ov/temper [ov_1 100%]
7. /wt/pick_up_and_transport [wt_1 100%]
8. /mm/mill [mm_1 100%]
9. /mm/deburr [mm_1 100%]
10. /sm/transport [sm_1 100%]
11. /pm/punch_recesses [pm_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hw/human_review [hw_1 100%]
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/get_empty_bucket [hbw_1 100%]
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

### WF_104 — p=0.111, early exit p=0.00
1. /vgr/pick_up_and_transport [vgr_2 100%]
2. /hbw/store_empty_bucket [hbw_2 100%]
3. /ov/burn [ov_2 100%]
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
15. /vgr/pick_up_and_transport [vgr_1 100%]
16. /hbw/get_empty_bucket [hbw_1 100%]
17. /vgr/pick_up_and_transport [vgr_1 100%]
18. /hbw/store [hbw_1 100%]

### WF_105 — p=0.111, early exit p=0.50
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%]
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

### WF_108 — p=0.111, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%]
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

### WF_109 — p=0.111, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%]
5. /ov/burn [ov_1 100%]
6. /ov/temper [ov_1 100%]
7. /wt/pick_up_and_transport [wt_1 100%]
8. /mm/mill [mm_1 100%]
9. /mm/deburr [mm_1 100%]
10. /sm/transport [sm_1 100%]
11. /pm/punch_ribbing [pm_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 100%]
13. /hw/human_review [hw_1 100%]
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/get_empty_bucket [hbw_1 100%]
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

### WF_1106 — p=0.111, early exit p=0.00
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

### WF_1107 — p=0.111, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 100%]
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
- burst_size: categorical 1:0.40, 2:0.40, 8:0.20 (mean 2.8; n=5; src extract_inter_arrival_times)
- intra_burst_iat: triang(c=0.2091, loc=0.5096, scale=1.849) (mean 1.106; n=9; src extract_inter_arrival_times)
- inter_burst_gap: triang(c=0.5093, loc=139.1, scale=660.8) (mean 472.6; n=4; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/store_empty_bucket', '/hbw/get_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: none

## Assumptions
- Failure events (response codes 418/401) are retryable: the operation retries and eventually succeeds; the workpiece continues through the process. Failure-caused stops are not modeled as early exits.
- Sorting ejection position is stochastic: uniform over {1, 2, 3}.
- Role-based VGR assignment: vgr_2 performs the first transport from hbw_2, vgr_1 performs all subsequent transports (with documented exceptions in source data).
- WF_104 uses intentional cross-line routing (two-stage design): first stage on line 2 resources, second stage on line 1 resources.
- Warehouse-return sequence (hbw_1/get_empty_bucket, vgr transport, hbw_1/store) is the canonical terminal activity for all variants.
- Early exits at /hw/human_review represent real workpiece rejection; cases stopping at other interior points without the return sequence are window truncation or failure retries, not early exits.
- Variant mix is uniform across all 9 product types (1/9 each), as observed in the full case population.
- [evidence override, source=context_file] variant WF_103: spec early_exit_probability 0.00 vs observed 1.00 (2 of 2 cases stop mid-process inside the window — not censored) — justification: Corrected early exits: only /hw/human_review rejections are real early exits (WF_101, WF_102, WF_105 each have 1/2 cases rejected). All other 'early exits' detected by tool were window truncation (cases with /hbw/get_empty_bucket but missing /hbw/store). Set uniform variant probability (1/9) per context file. Appended canonical return sequence to truncated variant routings.
- [evidence override, source=context_file] variant WF_104: spec early_exit_probability 0.00 vs observed 1.00 (1 of 1 cases stop mid-process inside the window — not censored) — justification: Corrected early exits: only /hw/human_review rejections are real early exits (WF_101, WF_102, WF_105 each have 1/2 cases rejected). All other 'early exits' detected by tool were window truncation (cases with /hbw/get_empty_bucket but missing /hbw/store). Set uniform variant probability (1/9) per context file. Appended canonical return sequence to truncated variant routings.
- [evidence override, source=context_file] variant WF_105: spec early_exit_probability 0.50 vs observed 1.00 (2 of 2 cases stop mid-process inside the window — not censored) — justification: Corrected early exits: only /hw/human_review rejections are real early exits (WF_101, WF_102, WF_105 each have 1/2 cases rejected). All other 'early exits' detected by tool were window truncation (cases with /hbw/get_empty_bucket but missing /hbw/store). Set uniform variant probability (1/9) per context file. Appended canonical return sequence to truncated variant routings.
- [evidence override, source=context_file] variant WF_108: spec early_exit_probability 0.00 vs observed 1.00 (1 of 1 cases stop mid-process inside the window — not censored) — justification: Corrected early exits: only /hw/human_review rejections are real early exits (WF_101, WF_102, WF_105 each have 1/2 cases rejected). All other 'early exits' detected by tool were window truncation (cases with /hbw/get_empty_bucket but missing /hbw/store). Set uniform variant probability (1/9) per context file. Appended canonical return sequence to truncated variant routings.
- [evidence override, source=context_file] variant WF_109: spec early_exit_probability 0.00 vs observed 1.00 (1 of 1 cases stop mid-process inside the window — not censored) — justification: Corrected early exits: only /hw/human_review rejections are real early exits (WF_101, WF_102, WF_105 each have 1/2 cases rejected). All other 'early exits' detected by tool were window truncation (cases with /hbw/get_empty_bucket but missing /hbw/store). Set uniform variant probability (1/9) per context file. Appended canonical return sequence to truncated variant routings.
- [evidence override, source=context_file] variant WF_1106: spec early_exit_probability 0.00 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Corrected early exits: only /hw/human_review rejections are real early exits (WF_101, WF_102, WF_105 each have 1/2 cases rejected). All other 'early exits' detected by tool were window truncation (cases with /hbw/get_empty_bucket but missing /hbw/store). Set uniform variant probability (1/9) per context file. Appended canonical return sequence to truncated variant routings.
- [evidence override, source=context_file] variant WF_1107: spec early_exit_probability 0.00 vs observed 1.00 (2 of 2 cases stop mid-process inside the window — not censored) — justification: Corrected early exits: only /hw/human_review rejections are real early exits (WF_101, WF_102, WF_105 each have 1/2 cases rejected). All other 'early exits' detected by tool were window truncation (cases with /hbw/get_empty_bucket but missing /hbw/store). Set uniform variant probability (1/9) per context file. Appended canonical return sequence to truncated variant routings.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-12-01T13:28:22.320022+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-12-01T13:31:09.249529+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-12-01T13:31:09.269088+00:00 |
| variants | topology-analysis-agent | 2026-12-01T13:56:03.233202+00:00 |
| control_policies | topology-analysis-agent | 2026-12-01T13:56:17.242756+00:00 |
| initial_state | topology-analysis-agent | 2026-12-01T13:56:17.266278+00:00 |
| assumptions | topology-analysis-agent | 2026-12-01T13:38:27.893814+00:00 |
| arrivals | inter-arrival-times-agent (draft_arrivals_spec) | 2026-12-01T14:04:03.596100+00:00 |
| activities | distribution-fitting-agent | 2026-12-01T14:40:42.776165+00:00 |
