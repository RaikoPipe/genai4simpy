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
| /hbw/store_empty_bucket | hbw_2 | empirical quantiles [32.6 … 40.7 … 44.9] (mean 39.43; n=13; src fit_activity_durations) | 0.133 |
| /hbw/unload | hbw_2 | empirical quantiles [32.7 … 38.4 … 52.2] (mean 39.29; n=16; src fit_activity_durations) | 0.059 |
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
| /sm/sort | sm_1, sm_2 | triang(c=0.01593, loc=8.36, scale=237.3) (mean 50.15; n=6; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | triang(c=0.537, loc=14.39, scale=7.188) (mean 17.52; n=9; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | empirical quantiles [13.1 … 42.8 … 88.4] (mean 41.97; n=50; src fit_activity_durations) | 0.091 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [25.9 … 26.4 … 29.2] (mean 27.38; n=14; src fit_activity_durations) | 0.000 |

## Variants
### WF_101 — p=0.133, early exit p=0.50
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

### WF_102 — p=0.133, early exit p=0.50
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

### WF_103 — p=0.133, early exit p=1.00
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
4. /vgr/pick_up_and_transport [vgr_1 100%]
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
14. /hbw/get_empty_bucket [hbw_1 100%]

### WF_1106 — p=0.133, early exit p=0.50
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

### WF_1107 — p=0.133, early exit p=1.00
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

## Arrivals
model: **two_regime_bursts**
- burst_size: categorical 1:0.43, 2:0.29, 3:0.14, 8:0.14 (mean 2.571; n=7; src extract_inter_arrival_times)
- intra_burst_iat: empirical quantiles [0.51 … 0.906 … 5.53] (mean 1.589; n=11; src extract_inter_arrival_times)
- inter_burst_gap: triang(c=0.2915, loc=93.41, scale=706.6) (mean 377.5; n=6; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/store_empty_bucket', '/hbw/get_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn

## Assumptions
- The 12 cases ending mid-process well inside the window (gaps to window end 175-2102 s, each last instance fully scheduled->start->complete) are genuine early exits (scrap/abandonment), not data loss; they are modelled via per-variant early_exit_probability (detect_censoring + run_python verification).
- The 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16; last activity ends 0-43 s before window end) are excluded from routing and variant-mix estimation; no left-censored cases, initial WIP at window start = 0.
- Early-exit probabilities and variant shares are estimated from 1-2 cases per variant (15 non-censored cases total) and are low-confidence; per-variant main sequences for variants without a complete case (WF_103, WF_104, WF_105, WF_108, WF_109, WF_1107) are the longest observed partial sequences.
- hbw (bucket warehouse) is served by activity priority, not FIFO: learned order /hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload (97.1% agreement vs 55.9% FIFO over 34 decision points); all other resource classes are FIFO (vgr 100% over 10 decision points).
- Release control is open with bursty arrivals: 7 bursts of size 1-8 (mean 2.57), within-burst IAT mean 1.59 s, between-burst gap mean 377.5 s; no completion-triggered release (0% of releases within 30 s of a completion, lift 0.0); max WIP 12, time-averaged WIP 7.09.
- Intra-case concurrency: /ov/burn may start while /hbw/store_empty_bucket is still running (overlap in 4 cases, mean overlap 38.7 s); all other step pairs are sequential. Other observed overlaps (e.g. /hbw/store_empty_bucket || /vgr/pick_up_and_transport, 3 cases) are below the 20%-of-cases threshold and not modelled.
- Failed operation attempts (7x HTTP 418 precondition not met, 1x HTTP 401) are retried as new activity instances of the same case; the topology treats each instance independently and does not model the failure/retry mechanism itself (that is a phase-3 concern).
- All 15 resources have capacity 1; the _1/_2 suffix denotes the two shop floors (dm, hw, pm exist on only one floor: dm_2, hw_1, pm_1).
- Waiting-time decomposition shows most waiting is extraneous (resource idle while case waits, 64% overall; 100% for mm/ov/wt/dm/hw/pm/sm): delays are dominated by hand-off/transport/release timing, not queue contention, except vgr (46% contention) and hbw (18% contention, 18% prioritization).
- Service times are fitted per activity on SUCCESSFUL instances only (service time = operation_end_time - start-row timestamp; queueing excluded by construction). 184 of 192 instances are successful; the 8 failed instances (7x HTTP 418 precondition not met, 1x HTTP 401) are excluded from all duration fits and reported separately (failed durations: mean 28.3 s, median 21.2 s, min 0.02 s, max 65.1 s; the 401 failed in 0.016 s, the 418s ran 19.6-65.1 s before the precondition check failed).
- Per-activity failure probabilities (small-sample flagged): /hbw/store_empty_bucket 2/15 = 0.1333, /vgr/pick_up_and_transport 5/55 = 0.0909, /hbw/unload 1/17 = 0.0588, all other activities 0 observed. Pooled fallback rate 8/192 = 0.0417 (approx 4.2%) is the recommended simulation default where per-activity rates are unreliable (0-1 failures).
- Floor-split diagnostic (Welch t-test, _1 vs _2, success-only): clear non-overlapping floor effects for /wt/pick_up_and_transport (wt_1 26.09 s n=8 vs wt_2 29.09 s n=6, p<0.001, zero overlap) and /sm/transport (sm_1 19.92 s n=5 vs sm_2 14.53 s n=4, p=0.001, zero overlap) -> per-resource parameters emitted in resource_durations for these two activities. /ov/burn shows a borderline difference (ov_1 27.20 s n=8 vs ov_2 34.85 s n=5, p=0.043, d=1.35) but cell samples are too small to support a split -> pooled. /vgr/pick_up_and_transport shows no difference (42.64 vs 40.76 s, p=0.524, d=0.15) -> pooled. All other multi-floor activities have 1-3 observations per floor -> pooled.
- The 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) are excluded from case-level estimation only; their fully completed instances (including the complete failed /hbw/unload instance in WF_108_18) remain in the instance-level service-time and failure-rate samples, per the extraction plan. The 12 interior-stopping (early-exit) cases are fully retained.
- planned_operation_time (nominal) is a sanity reference only, not a fit target: overall median observed/nominal ratio 0.948 (mean 0.968), correlation 0.003; per-activity ratios range 0.14 (hw/human_review, ov/burn - nominal includes waiting) to 4.5 (sm/sort - one 245.7 s outlier instance).
- Flagged outliers are KEPT (real variability, no data-quality defect found): /sm/sort 245.7 s (sm_2, WF_108_17; other 5 instances 8.4-14.0 s), /hw/human_review 62.25 s (median 3.75 s, CV 1.37 - human-paced), /vgr/pick_up_and_transport 88.375 s (max of 50). No values were removed.
- All 20 activities have n < 30 successful instances (range 1-50), so no parametric fit passed the moment/tail/bootstrap-KS gate except none; the spec uses empirical quantile tables (n >= 10) or bounded triangular/constant fallbacks (n < 10) as recommended by fit_activity_durations. /vgr/pick_up_and_transport (n=50) is bimodal (fast ~36-44 s cluster + slow tail to 88 s) and no parametric fit passed the gate, hence the empirical quantile table.
- Failed attempts are modelled as on_failure='retry' (new instance of the same activity), matching the observed log behaviour; the failure mechanism itself (precondition checks) is not modelled.
- KPI population decision (user-justified, phase 5): overlapping_steps_per_case is computed over ALL cases including incomplete/partial cases, matching how the observed value 1.667 was computed. The observed overlap comes exclusively from the partial WF_104/WF_108 cases (the only variants with intra-case concurrency, /hbw/store_empty_bucket || /ov/burn); these variants have early_exit_probability=1.0 and never reach /hbw/store, so completed-case-only populations structurally yield 0 overlap and are not comparable to the observed log. WF_104/WF_108 are NOT extended to /hbw/store (no evidence).
- time_in_system_all_s is likewise evaluated over all cases (including partial early-exit cases), consistent with the overlapping_steps_per_case population decision; the observed 660.5 s includes the partial WF_104/WF_108/WF_109 cases.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-21T08:45:06.284516+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-21T08:50:47.101527+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-21T08:50:47.115583+00:00 |
| variants | topology-analysis-agent (draft_topology_spec) | 2026-10-21T08:50:47.129579+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-21T08:50:47.161545+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-21T08:50:47.177371+00:00 |
| assumptions | simulation-evaluator-agent | 2026-10-22T15:53:20.808181+00:00 |
| activities | durations-processing-times-agent | 2026-10-21T10:13:02.792561+00:00 |
| arrivals | inter-arrival-times-agent | 2026-10-21T09:17:55.948336+00:00 |
