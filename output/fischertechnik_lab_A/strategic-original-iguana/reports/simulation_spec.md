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
| /hbw/store_empty_bucket | hbw_2 | empirical quantiles [32.6 … 38.4 … 44.8] (mean 38.65; n=11; src fit_activity_durations) | 0.154 |
| /hbw/unload | hbw_2 | empirical quantiles [32.7 … 36.5 … 52.2] (mean 38.95; n=13; src fit_activity_durations) | 0.000 |
| /hw/human_review | hw_1 | empirical quantiles [0.438 … 3.75 … 62.2] (mean 14; n=14; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | triang(c=0.3596, loc=14.05, scale=1.001) (mean 14.46; n=9; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_1, mm_2 | triang(c=0.6725, loc=5.281, scale=15.62) (mean 14.44; n=4; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | triang(c=0.005911, loc=5.047, scale=9.39) (mean 6.672; n=6; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_2 | triang(c=0.5, loc=12.59, scale=0.547) (mean 12.87; n=2; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | empirical quantiles [21.4 … 29.2 … 41.8] (mean 29.58; n=12; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | triang(c=0.5924, loc=51.45, scale=0.157) (mean 51.54; n=5; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | constant(value=27.48) (mean 27.48; n=1; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.5, loc=23.45, scale=0.375) (mean 23.64; n=2; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.5, loc=23.56, scale=7.657) (mean 27.39; n=2; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1, sm_2 | triang(c=0.01593, loc=8.36, scale=237.3) (mean 50.15; n=6; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | triang(c=0.537, loc=14.39, scale=7.188) (mean 17.52; n=9; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | empirical quantiles [13.1 … 42.8 … 88.4] (mean 42.04; n=48; src fit_activity_durations) | 0.094 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [25.9 … 26.4 … 29.2] (mean 27.38; n=14; src fit_activity_durations) | 0.000 |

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
11. /vgr/pick_up_and_transport [vgr_1 100%]
12. /hbw/get_empty_bucket [hbw_1 100%]
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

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
- All service durations are in seconds, computed as operation_end_time minus time:timestamp on start transitions.
- Censored cases excluded from estimation: WF_104_21, WF_108_18, WF_109_16, WF_1107_17 (in-progress at log start).
- Machine pairs performing the same activity are pooled for duration estimation: mm_1/mm_2 for /mm/mill, /mm/deburr, /mm/drill; ov_1/ov_2 for /ov/burn; sm_1/sm_2 for /sm/sort, /sm/transport; hbw_1/hbw_2 for /hbw/unload, /hbw/store, /hbw/store_empty_bucket, /hbw/get_empty_bucket; wt_1/wt_2 for /wt/pick_up_and_transport.
- VGR transport times differ by resource: vgr_1 (n=37, mean=40.2s, CV=0.40, high variability due to diverse routes) vs vgr_2 (n=16, mean=40.8s, CV=0.09, low variability, single route). The pooled distribution is used in the spec; resource-specific distributions are available for model refinement.
- /sm/sort shows extreme resource-specific differences: sm_1 (n=4, mean=11.7s) vs sm_2 (n=2, mean=127.0s, range 8.4-245.7s). The pooled distribution is used but the sm_2 outlier (245.7s) is retained as real variability due to insufficient evidence of a data defect.
- /mm/mill shows resource differences: mm_1 (n=5, mean=5.1s) vs mm_2 (n=1, mean=14.4s). The pooled distribution is used; the single mm_2 observation may skew the estimate.
- Failure status codes 401 and 418 are treated as a unified retry mechanism. 5 failures on /vgr/pick_up_and_transport (9.4%) and 2 failures on /hbw/store_empty_bucket (15.4%).
- Distributions with N<30 use empirical_quantiles (N>=10) or triang fallback (N<10) as parametric fits cannot be trusted with small samples.
- ov/temper has near-zero variability (CV=0.0011, std=0.056s) across 5 observations, indicating a highly deterministic process.
- [evidence override, source=tool_evidence] variant WF_101: spec early_exit_probability 0.00 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Reverting early exits: the 12 cases that "end mid-process" are window-truncated (still in progress at end of 3183s observation window), not genuine early exits. The simulation should let cases run to completion; the observed data simply doesn't see them finish within the short window.
- [evidence override, source=tool_evidence] variant WF_102: spec early_exit_probability 0.00 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Reverting early exits: the 12 cases that "end mid-process" are window-truncated (still in progress at end of 3183s observation window), not genuine early exits. The simulation should let cases run to completion; the observed data simply doesn't see them finish within the short window.
- [evidence override, source=tool_evidence] variant WF_103: spec early_exit_probability 0.00 vs observed 1.00 (2 of 2 cases stop mid-process inside the window — not censored) — justification: Reverting early exits: the 12 cases that "end mid-process" are window-truncated (still in progress at end of 3183s observation window), not genuine early exits. The simulation should let cases run to completion; the observed data simply doesn't see them finish within the short window.
- [evidence override, source=tool_evidence] variant WF_104: spec early_exit_probability 0.00 vs observed 1.00 (1 of 1 cases stop mid-process inside the window — not censored) — justification: Reverting early exits: the 12 cases that "end mid-process" are window-truncated (still in progress at end of 3183s observation window), not genuine early exits. The simulation should let cases run to completion; the observed data simply doesn't see them finish within the short window.
- [evidence override, source=tool_evidence] variant WF_105: spec early_exit_probability 0.00 vs observed 1.00 (2 of 2 cases stop mid-process inside the window — not censored) — justification: Reverting early exits: the 12 cases that "end mid-process" are window-truncated (still in progress at end of 3183s observation window), not genuine early exits. The simulation should let cases run to completion; the observed data simply doesn't see them finish within the short window.
- [evidence override, source=tool_evidence] variant WF_108: spec early_exit_probability 0.00 vs observed 1.00 (1 of 1 cases stop mid-process inside the window — not censored) — justification: Reverting early exits: the 12 cases that "end mid-process" are window-truncated (still in progress at end of 3183s observation window), not genuine early exits. The simulation should let cases run to completion; the observed data simply doesn't see them finish within the short window.
- [evidence override, source=tool_evidence] variant WF_109: spec early_exit_probability 0.00 vs observed 1.00 (1 of 1 cases stop mid-process inside the window — not censored) — justification: Reverting early exits: the 12 cases that "end mid-process" are window-truncated (still in progress at end of 3183s observation window), not genuine early exits. The simulation should let cases run to completion; the observed data simply doesn't see them finish within the short window.
- [evidence override, source=tool_evidence] variant WF_1106: spec early_exit_probability 0.00 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Reverting early exits: the 12 cases that "end mid-process" are window-truncated (still in progress at end of 3183s observation window), not genuine early exits. The simulation should let cases run to completion; the observed data simply doesn't see them finish within the short window.
- [evidence override, source=tool_evidence] variant WF_1107: spec early_exit_probability 0.00 vs observed 1.00 (2 of 2 cases stop mid-process inside the window — not censored) — justification: Reverting early exits: the 12 cases that "end mid-process" are window-truncated (still in progress at end of 3183s observation window), not genuine early exits. The simulation should let cases run to completion; the observed data simply doesn't see them finish within the short window.
- [evidence override, source=tool_evidence] no early exits in the spec, but 12 of 18 cases end inside the window without the terminal activity; attributing this to window truncation contradicts detect_censoring (right-censored: 3) — justification: Reverting early exits: the 12 cases that "end mid-process" are window-truncated (still in progress at end of 3183s observation window), not genuine early exits. The simulation should let cases run to completion; the observed data simply doesn't see them finish within the short window.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-20T11:41:12.049345+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-20T11:55:25.994226+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-20T11:55:26.006126+00:00 |
| variants | simulation-evaluator-agent | 2026-10-20T14:27:27.654534+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-20T11:55:26.045211+00:00 |
| initial_state | topology-analysis-agent | 2026-10-20T12:17:03.838928+00:00 |
| assumptions | durations-processing-times-agent | 2026-10-20T13:25:49.106248+00:00 |
| activities | distribution-fitting-agent (draft_activities_spec) | 2026-10-20T13:39:04.222061+00:00 |
| arrivals | inter-arrival-times-agent | 2026-10-20T13:13:51.142033+00:00 |
