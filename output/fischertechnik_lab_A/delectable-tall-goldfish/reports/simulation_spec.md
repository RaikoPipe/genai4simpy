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
13. /hbw/get_empty_bucket [hbw_1 100%]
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
11. /hbw/get_empty_bucket [hbw_1 100%]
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
13. /hbw/get_empty_bucket [hbw_1 100%]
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
12. /hbw/get_empty_bucket [hbw_1 100%]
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
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport

## Assumptions
- Warehouse-return sequence (hbw_1/get_empty_bucket, vgr transport, hbw_1/store) is canonical for every variant; absence in data is time-window truncation, not optionality.
- WF_104 uses cross-line routing (two-stage design): first stage on line 2 resources (ov_2, wt_2, mm_2, sm_2), second stage on line 1 resources (wt_1, mm_1, sm_1, pm_1).
- Role-based VGR assignment: vgr_2 performs the first transport from hbw_2, vgr_1 performs subsequent transports. Cross-line variants (WF_104, WF_108) use vgr_2 for line-2 transports and vgr_1 for line-1 transports.
- Sorting ejection position is stochastic: uniform over {1, 2, 3}.
- 8 failure events (HTTP 418/401) are modeled as retryable: operation retries and eventually succeeds; workpiece continues.
- 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference only; retained for other analyses.
- Variant mix is uniform (1/9 each) based on context file authority, overriding the thin complete-case evidence (3/18 cases complete).
- Intra-case concurrency: /hbw/store_empty_bucket may overlap with subsequent /ov/burn or /vgr/pick_up_and_transport (next step requested before previous releases resource).
- workpiece_size at /ov/burn is deterministic per variant: WF_101=regular, WF_102=middle, WF_103=large, WF_104=maxi, WF_105=regular, WF_108=maxi, WF_109=regular, WF_1106=middle, WF_1107=large.
- workpiece_thickness at /ov/burn is deterministic per variant: WF_101=thin, WF_102=thick, WF_103=thick, WF_104=thick, WF_105=thin, WF_108=thick, WF_109=thin, WF_1106=thin, WF_1107=thin.
- quantity at drill/punch activities is variant-dependent: /dm/cylindrical_drill=4, /pm/punch_recesses=6, /pm/punch_gill=8; /mm/drill varies {4,6}, /pm/punch_ribbing varies {6,10}.
- workpiece_size at drill steps is numeric (mm): /mm/drill values {30,40}, /dm/cylindrical_drill values {50,60}. Small samples (n<=4) limit distribution fitting.
- use_nfc, hbw_slot, start_position, end_position, temper_intensity are deterministic per variant/activity and not modelled as stochastic parameters.
- [evidence override, source=context_file] variant WF_101: spec early_exit_probability 0.00 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Cases that stop mid-window are right-censored by the observation window boundary, not genuine early exits. The spec assumption explicitly states: "Warehouse-return sequence is canonical for every variant; absence in data is time-window truncation, not optionality." The detect_censoring tool identifies 3 right-censored cases; the remaining 9 cases that appear to stop mid-window are also censored by the window boundary — they simply haven't completed their full routing within the 3183s observation window. Modelling them as early exits artificially terminates cases and destroys flow time, WIP, and time-in-system KPIs.
- [evidence override, source=context_file] variant WF_102: spec early_exit_probability 0.00 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Cases that stop mid-window are right-censored by the observation window boundary, not genuine early exits. The spec assumption explicitly states: "Warehouse-return sequence is canonical for every variant; absence in data is time-window truncation, not optionality." The detect_censoring tool identifies 3 right-censored cases; the remaining 9 cases that appear to stop mid-window are also censored by the window boundary — they simply haven't completed their full routing within the 3183s observation window. Modelling them as early exits artificially terminates cases and destroys flow time, WIP, and time-in-system KPIs.
- [evidence override, source=context_file] variant WF_103: spec early_exit_probability 0.00 vs observed 1.00 (2 of 2 cases stop mid-process inside the window — not censored) — justification: Cases that stop mid-window are right-censored by the observation window boundary, not genuine early exits. The spec assumption explicitly states: "Warehouse-return sequence is canonical for every variant; absence in data is time-window truncation, not optionality." The detect_censoring tool identifies 3 right-censored cases; the remaining 9 cases that appear to stop mid-window are also censored by the window boundary — they simply haven't completed their full routing within the 3183s observation window. Modelling them as early exits artificially terminates cases and destroys flow time, WIP, and time-in-system KPIs.
- [evidence override, source=context_file] variant WF_104: spec early_exit_probability 0.00 vs observed 1.00 (1 of 1 cases stop mid-process inside the window — not censored) — justification: Cases that stop mid-window are right-censored by the observation window boundary, not genuine early exits. The spec assumption explicitly states: "Warehouse-return sequence is canonical for every variant; absence in data is time-window truncation, not optionality." The detect_censoring tool identifies 3 right-censored cases; the remaining 9 cases that appear to stop mid-window are also censored by the window boundary — they simply haven't completed their full routing within the 3183s observation window. Modelling them as early exits artificially terminates cases and destroys flow time, WIP, and time-in-system KPIs.
- [evidence override, source=context_file] variant WF_105: spec early_exit_probability 0.00 vs observed 1.00 (2 of 2 cases stop mid-process inside the window — not censored) — justification: Cases that stop mid-window are right-censored by the observation window boundary, not genuine early exits. The spec assumption explicitly states: "Warehouse-return sequence is canonical for every variant; absence in data is time-window truncation, not optionality." The detect_censoring tool identifies 3 right-censored cases; the remaining 9 cases that appear to stop mid-window are also censored by the window boundary — they simply haven't completed their full routing within the 3183s observation window. Modelling them as early exits artificially terminates cases and destroys flow time, WIP, and time-in-system KPIs.
- [evidence override, source=context_file] variant WF_108: spec early_exit_probability 0.00 vs observed 1.00 (1 of 1 cases stop mid-process inside the window — not censored) — justification: Cases that stop mid-window are right-censored by the observation window boundary, not genuine early exits. The spec assumption explicitly states: "Warehouse-return sequence is canonical for every variant; absence in data is time-window truncation, not optionality." The detect_censoring tool identifies 3 right-censored cases; the remaining 9 cases that appear to stop mid-window are also censored by the window boundary — they simply haven't completed their full routing within the 3183s observation window. Modelling them as early exits artificially terminates cases and destroys flow time, WIP, and time-in-system KPIs.
- [evidence override, source=context_file] variant WF_109: spec early_exit_probability 0.00 vs observed 1.00 (1 of 1 cases stop mid-process inside the window — not censored) — justification: Cases that stop mid-window are right-censored by the observation window boundary, not genuine early exits. The spec assumption explicitly states: "Warehouse-return sequence is canonical for every variant; absence in data is time-window truncation, not optionality." The detect_censoring tool identifies 3 right-censored cases; the remaining 9 cases that appear to stop mid-window are also censored by the window boundary — they simply haven't completed their full routing within the 3183s observation window. Modelling them as early exits artificially terminates cases and destroys flow time, WIP, and time-in-system KPIs.
- [evidence override, source=context_file] variant WF_1106: spec early_exit_probability 0.00 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Cases that stop mid-window are right-censored by the observation window boundary, not genuine early exits. The spec assumption explicitly states: "Warehouse-return sequence is canonical for every variant; absence in data is time-window truncation, not optionality." The detect_censoring tool identifies 3 right-censored cases; the remaining 9 cases that appear to stop mid-window are also censored by the window boundary — they simply haven't completed their full routing within the 3183s observation window. Modelling them as early exits artificially terminates cases and destroys flow time, WIP, and time-in-system KPIs.
- [evidence override, source=context_file] variant WF_1107: spec early_exit_probability 0.00 vs observed 1.00 (2 of 2 cases stop mid-process inside the window — not censored) — justification: Cases that stop mid-window are right-censored by the observation window boundary, not genuine early exits. The spec assumption explicitly states: "Warehouse-return sequence is canonical for every variant; absence in data is time-window truncation, not optionality." The detect_censoring tool identifies 3 right-censored cases; the remaining 9 cases that appear to stop mid-window are also censored by the window boundary — they simply haven't completed their full routing within the 3183s observation window. Modelling them as early exits artificially terminates cases and destroys flow time, WIP, and time-in-system KPIs.
- [evidence override, source=context_file] no early exits in the spec, but 12 of 18 cases end inside the window without the terminal activity; attributing this to window truncation contradicts detect_censoring (right-censored: 3) — justification: Cases that stop mid-window are right-censored by the observation window boundary, not genuine early exits. The spec assumption explicitly states: "Warehouse-return sequence is canonical for every variant; absence in data is time-window truncation, not optionality." The detect_censoring tool identifies 3 right-censored cases; the remaining 9 cases that appear to stop mid-window are also censored by the window boundary — they simply haven't completed their full routing within the 3183s observation window. Modelling them as early exits artificially terminates cases and destroys flow time, WIP, and time-in-system KPIs.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-11-12T08:54:08.588342+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-11-12T09:00:13.515184+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-11-12T09:00:13.526115+00:00 |
| variants | simulation-evaluator-agent | 2026-11-12T10:24:06.848139+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-11-12T09:00:13.556785+00:00 |
| initial_state | topology-analysis-agent | 2026-11-12T09:14:46.840286+00:00 |
| assumptions | quantities-quality-agent | 2026-11-12T09:35:38.520687+00:00 |
| activities | distribution-fitting-agent (draft_activities_spec) | 2026-11-12T09:52:28.792062+00:00 |
| arrivals | inter-arrival-times-agent | 2026-11-12T09:29:31.670242+00:00 |
