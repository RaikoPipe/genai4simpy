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
| /hbw/store_empty_bucket | hbw_2 | empirical quantiles [34.2 … 39.8 … 45.9] (mean 39.97; n=11; src fit_activity_durations) | 0.154 |
| /hbw/unload | hbw_2 | empirical quantiles [33.8 … 39.8 … 53.6] (mean 40.99; n=13; src fit_activity_durations) | 0.000 |
| /hw/human_review | hw_1 | empirical quantiles [1.29 … 4.67 … 63.1] (mean 15.46; n=14; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | triang(c=0.1197, loc=14.9, scale=6) (mean 16.25; n=9; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_1, mm_2 | triang(c=0.7115, loc=6.147, scale=15.91) (mean 15.78; n=4; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | triang(c=0.107, loc=6.241, scale=9.358) (mean 9.254; n=6; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_2 | triang(c=0.5, loc=13.47, scale=0.422) (mean 13.69; n=2; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | empirical quantiles [21.4 … 30.7 … 43.1] (mean 30.82; n=12; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | triang(c=0.1189, loc=52.57, scale=2.624) (mean 53.47; n=5; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | constant(value=28.27) (mean 28.27; n=1; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.5, loc=24.24, scale=18.81) (mean 33.65; n=2; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.5, loc=32.73, scale=8.188) (mean 36.82; n=2; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1, sm_2 | triang(c=0.02206, loc=9.678, scale=237.3) (mean 52; n=6; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | triang(c=0.5565, loc=15.69, scale=9.531) (mean 20.4; n=9; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | empirical quantiles [16.3 … 43.8 … 92.5] (mean 43.98; n=48; src fit_activity_durations) | 0.094 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [26 … 30.5 … 35.6] (mean 31.09; n=14; src fit_activity_durations) | 0.000 |

## Variants
### WF_101 — p=0.111, early exit p=0.00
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

### WF_102 — p=0.111, early exit p=0.00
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

### WF_103 — p=0.111, early exit p=0.00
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

### WF_104 — p=0.111, early exit p=0.00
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

### WF_105 — p=0.111, early exit p=0.00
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

### WF_108 — p=0.111, early exit p=0.00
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
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/store [hbw_1 100%]

### WF_109 — p=0.111, early exit p=0.00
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
12. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

### WF_1107 — p=0.111, early exit p=0.00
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
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket

## Assumptions
- All 9 variants have uniform probability (1/9) per context specification, overriding observed variant mix from incomplete window.
- End-of-process warehouse-return sequence (hbw_1/get_empty_bucket, hbw_1/store, associated vgr transports) is canonical for every variant; absence in data is time-window truncation, not optionality.
- WF_104 uses cross-line routing (two-stage design): first stage on line 2 resources (ov_2, wt_2, mm_2, sm_2), second stage on line 1 resources (wt_1, mm_1, sm_1, pm_1).
- WF_104 starts with /hbw/unload at hbw_2 (added per context: all variants start with unload), then proceeds to line 2 for first stage.
- Role-based VGR assignment: vgr_2 performs first transport, vgr_1 performs subsequent transports (with documented exceptions for cross-line routing in WF_104, WF_108).
- Sorting ejection position is stochastic (uniform over {1,2,3}).
- 8 failure events (response codes 418/401) are modelled as retryable: operation retries and eventually succeeds; workpiece continues.
- 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) excluded from routing inference only; retained elsewhere.
- Early exits are not modelled: cases that appear to stop mid-process are truncated by the short observation window (~53 min), not real process abandonments.
- HBW resources use activity-based priority queue (not FIFO): /hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload.
- VGR resources use FIFO queue discipline.
- Intra-case concurrency: /hbw/store_empty_bucket may overlap with /ov/burn and /vgr/pick_up_and_transport; /vgr/pick_up_and_transport may overlap with /hbw/get_empty_bucket.
- Release pattern is open with bursty arrivals: 6 bursts observed, mean burst size 2.83, mean burst IAT 1.59s, mean gap IAT 452.95s.
- parameter_quantity is deterministic per variant and appears only on specific activities (drill/punch steps). Lookup: WF_102=6, WF_103=6, WF_104=8, WF_108=4, WF_109=6, WF_1106=4. WF_1107 has two quantities: 6 at /mm/drill and 10 at /pm/punch_ribbing. WF_101 and WF_105 have no quantity parameter.
- parameter_burn_workpiece_size at /ov/burn is categorical and deterministic per variant: WF_101=regular, WF_102=middle, WF_103=large, WF_104=maxi, WF_105=regular, WF_108=maxi, WF_109=regular, WF_1106=middle, WF_1107=large.
- parameter_burn_workpiece_size at drill activities (/mm/drill, /dm/cylindrical_drill) is numeric (diameter in mm): WF_102=30, WF_108=30, WF_1107=40 at /mm/drill; WF_1106=50 or 60 at /dm/cylindrical_drill (varies by case).
- No yield, scrap, or quality-grade metrics exist in the event log. All 184 successful completions produce valid output. The 8 failures (4.2%) are transient retries, not scrap.
- parameter_burn_workpiece_thickness is deterministic per variant at /ov/burn (thin/thick) and co-varies with burn_workpiece_size.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-11-06T18:00:35.243150+00:00 |
| window | topology-analysis-agent | 2026-11-06T18:26:41.897270+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-11-06T18:06:14.580816+00:00 |
| variants | topology-analysis-agent | 2026-11-06T18:25:21.739130+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-11-06T18:06:14.638321+00:00 |
| initial_state | topology-analysis-agent | 2026-11-06T18:26:41.922343+00:00 |
| assumptions | quantities-quality-agent | 2026-11-06T19:35:09.724954+00:00 |
| activities | distribution-fitting-agent (draft_activities_spec) | 2026-11-06T20:11:18.306197+00:00 |
| arrivals | inter-arrival-times-agent | 2026-11-06T19:22:51.028426+00:00 |
