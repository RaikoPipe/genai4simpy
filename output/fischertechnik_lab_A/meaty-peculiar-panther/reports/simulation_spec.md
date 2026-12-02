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
| /hbw/unload | hbw_2 | empirical quantiles [32.7 … 38.4 … 52.2] (mean 39.29; n=16; src fit_activity_durations) | 0.059 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | empirical quantiles [13.1 … 42.8 … 88.4] (mean 41.97; n=50; src fit_activity_durations) | 0.091 |
| /hbw/store_empty_bucket | hbw_2 | empirical quantiles [32.6 … 40.7 … 44.9] (mean 39.43; n=13; src fit_activity_durations) | 0.133 |
| /ov/burn | ov_1, ov_2 | empirical quantiles [21.4 … 31.6 … 41.8] (mean 30.14; n=13; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | triang(c=0.5924, loc=51.45, scale=0.157) (mean 51.54; n=5; src fit_activity_durations) | 0.000 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [25.9 … 26.4 … 29.2] (mean 27.38; n=14; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | triang(c=0.005911, loc=5.047, scale=9.39) (mean 6.672; n=6; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | triang(c=0.3596, loc=14.05, scale=1.001) (mean 14.46; n=9; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_1, mm_2 | triang(c=0.6725, loc=5.281, scale=15.62) (mean 14.44; n=4; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_2 | triang(c=0.5, loc=12.59, scale=0.547) (mean 12.87; n=2; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1, sm_2 | triang(c=0.01593, loc=8.36, scale=237.3) (mean 50.15; n=6; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | triang(c=0.537, loc=14.39, scale=7.188) (mean 17.52; n=9; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | triang(c=0.5, loc=23.45, scale=0.375) (mean 23.64; n=2; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | constant(value=27.48) (mean 27.48; n=1; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | triang(c=0.5, loc=23.56, scale=7.657) (mean 27.39; n=2; src fit_activity_durations) | 0.000 |
| /dm/lower | dm_2 | triang(c=0.5, loc=13.88, scale=0.266) (mean 14.01; n=2; src fit_activity_durations) | 0.000 |
| /dm/cylindrical_drill | dm_2 | triang(c=0.5, loc=21.97, scale=4.046) (mean 23.99; n=2; src fit_activity_durations) | 0.000 |
| /hw/human_review | hw_1 | empirical quantiles [0.438 … 3.75 … 62.2] (mean 14; n=14; src fit_activity_durations) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | empirical quantiles [30.8 … 36.2 … 48.6] (mean 37.06; n=11; src fit_activity_durations) | 0.000 |
| /hbw/store | hbw_1 | triang(c=0.3022, loc=34.64, scale=7.703) (mean 37.98; n=3; src fit_activity_durations) | 0.000 |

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
- burst_size: categorical 1:0.43, 2:0.29, 3:0.14, 8:0.14 (mean 2.571; n=7; src extract_inter_arrival_times)
- intra_burst_iat: empirical quantiles [0.51 … 0.906 … 5.53] (mean 1.589; n=11; src extract_inter_arrival_times)
- inter_burst_gap: triang(c=0.2915, loc=93.41, scale=706.6) (mean 377.5; n=6; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/store_empty_bucket', '/hbw/get_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport

## Assumptions
- [evidence override, source=context_file] variant WF_101: spec early_exit_probability 0.00 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.
- [evidence override, source=context_file] variant WF_102: spec early_exit_probability 0.00 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.
- [evidence override, source=context_file] variant WF_103: spec early_exit_probability 0.00 vs observed 1.00 (2 of 2 cases stop mid-process inside the window — not censored) — justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.
- [evidence override, source=context_file] variant WF_104: spec early_exit_probability 0.00 vs observed 1.00 (1 of 1 cases stop mid-process inside the window — not censored) — justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.
- [evidence override, source=context_file] variant WF_105: spec early_exit_probability 0.00 vs observed 1.00 (2 of 2 cases stop mid-process inside the window — not censored) — justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.
- [evidence override, source=context_file] variant WF_108: spec early_exit_probability 0.00 vs observed 1.00 (1 of 1 cases stop mid-process inside the window — not censored) — justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.
- [evidence override, source=context_file] variant WF_109: spec early_exit_probability 0.00 vs observed 1.00 (1 of 1 cases stop mid-process inside the window — not censored) — justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.
- [evidence override, source=context_file] variant WF_1106: spec early_exit_probability 0.00 vs observed 0.50 (1 of 2 cases stop mid-process inside the window — not censored) — justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.
- [evidence override, source=context_file] variant WF_1107: spec early_exit_probability 0.00 vs observed 1.00 (2 of 2 cases stop mid-process inside the window — not censored) — justification: Per the binding context, the end-of-process warehouse-return tail (hbw_1/get_empty_bucket -> vgr -> hbw_1/store) is canonical for every variant and any absence is time-window truncation, not optionality. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference. Therefore the 'early exits' that discover_variant_routings detected (cases stopping before /hbw/store) are window truncations, not real abandonment/scrap, so no early-exit probability is modelled.
- Canonical warehouse-return tail: for every variant the end-of-process sequence hbw_1/get_empty_bucket -> vgr_1/pick_up_and_transport -> hbw_1/store is mandatory; its absence in a case is time-window truncation, not optionality (context).
- WF_104 cross-line routing is intentional (two-stage design: line-2 burn/mill/sort then line-1 deburr/transport/punch_gill); cross-line routing is allowed for WF_104 only (context).
- Role-based VGR assignment: vgr_2 performs the first transport of each case (hbw_2 -> first machine), vgr_1 performs all subsequent transports; documented source-data exceptions are honored (context).
- Sorting-machine ejection position is modelled as stochastic, uniform over {1,2,3} (context).
- The 8 failure events (HTTP 418 precondition / 401 auth) are modelled as retryable: the operation retries and eventually succeeds, and the workpiece continues (context).
- The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference only; they are retained for service-time and arrival estimation (context).
- Variant mix is uniform 1/9 per variant: 18 released cases, exactly 2 per variant (detect_censoring all_cases variant_mix).
- Release control is open with bursty releases (7 bursts, mean burst size 2.6, gap IAT mean ~377 s, burst IAT mean ~1.6 s); no WIP cap and no completion-triggered release detected (detect_release_control).
- hbw queue discipline is activity priority (FIFO rejected: 56% vs 97% agreement), order /hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload; vgr is FIFO (100% agreement) (test_dispatching_rules).
- Intra-case concurrency: /hbw/store_empty_bucket overlaps the next step /ov/burn (4 cases, mean 38.7 s) and /vgr/pick_up_and_transport (3 cases, mean 35.1 s); these are modelled as concurrent, not a strictly sequential chain (detect_intra_case_concurrency).
- Waiting is dominated by extraneous (resource-idle) delay: 64% overall, driven by hbw (mean 289 s, p90 924 s) and vgr (contention 46%); this is hand-off/transport/release delay, not queueing (decompose_waiting_times).
- WF_104 head: the only non-excluded WF_104 case (WF_104_20) is flagged missing_first_activity (no /hbw/unload). Since the context makes only the warehouse-return TAIL canonical, the /hbw/unload head for WF_104 is an inference: all 8 other variants and the system-level inferred first_activity start with /hbw/unload, so WF_104_20's missing head is treated as left-truncation (case released at/just before window start) and /hbw/unload is included as WF_104's first step.
- quantity (holes/punches) is deterministic per activity in the observed sample: /dm/cylindrical_drill=4 (n=2), /pm/punch_recesses=6 (n=2), /pm/punch_gill=8 (n=1), /pm/punch_ribbing in {6,10} (n=2, one each), /mm/drill in {4,6} (n=4: 3x6, 1x4). No stochastic distribution is fitted; per-value samples are too sparse (n<=4) to separate (quantities_quality_report, run_python on eventlog_cleaned.parquet).
- No evidence that quantity drives processing time: pooled drill-family (/mm/drill + /dm/cylindrical_drill) mean duration is 17.76 s at quantity 4 (n=3) vs 17.49 s at quantity 6 (n=3), corr(quantity,dur) = -0.020; the 5.28 s /mm/drill outlier at quantity 4 dominates the spread. Duration dependence on quantity is unverified and not modelled (quantities_quality_report).
- workpiece_size at /ov/burn is deterministic per variant (13 burn instances, 1 unique size per variant): WF_101=regular, WF_102=middle, WF_103=large, WF_104=maxi, WF_105=regular, WF_108=maxi, WF_109=regular, WF_1106=middle, WF_1107=large. Modelled as a variant->size lookup, no distribution (quantities_quality_report).
- Burn duration increases monotonically with workpiece size (pooled ov_1+ov_2): regular 23.55 s (n=5), middle 29.37 s (n=2), large 33.30 s (n=3), maxi 38.50 s (n=3); within-size spread is small (std <= 3.5 s). Size is a candidate duration modifier at /ov/burn, to be revisited at the modeling stage (quantities_quality_report).
- burn_workpiece_thickness (thin/thick) shows no independent duration effect at /ov/burn: thin 28.57 s (n=8) vs thick 32.67 s (n=5), but thickness is confounded with size (e.g. all 3 regular burns are thin/thick mixed, all maxi are thin except one thick); not modelled separately (quantities_quality_report).
- Drill diameter (workpiece_size numeric 30/40/50/60 at /mm/drill and /dm/cylindrical_drill) shows a positive duration trend (corr 0.815, n=6: 30->12.29 s n=3, 40->20.91 s, 50->21.97 s, 60->26.02 s) but per-value samples are too sparse (n<=3) to separate from quantity effects; pooled within activity and noted as unverified dependence (quantities_quality_report).
- temper_intensity is constant 'ov_1_temper_high' on all 5 observed /ov/temper instances (all on ov_1; durations 51.45-51.61 s, std 0.056 s) - no variation to test; recorded for reference only, not a stochastic model input (quantities_quality_report).
- No quality extraction: the log contains no defect/rework/scrap/quality columns (confirmed via column mapping report and cleaned schema); quality is not modelled (quantities_quality_report).
- Skipped parameters (not stochastic model inputs): hbw_slot, use_nfc, start_position, end_position (deterministic routing/position data); sorting_machine_ejection_position (already specified stochastic uniform over {1,2,3}); temper_intensity and burn_workpiece_thickness (reference only, see above) (quantities_quality_report).
- Service times (E1): duration = operation_end_time - time:timestamp on the `start` lifecycle row only (complete_service_time never used - it includes queueing). 184 successful attempts sampled; the 8 failed attempts (5x /vgr/pick_up_and_transport @ vgr_1, 2x /hbw/store_empty_bucket @ hbw_2, 1x /hbw/unload @ hbw_2; HTTP 418/401) are precondition failures excluded from duration samples (they feed failure rates / retry delay).
- Service times: machine-pair pooling applied where the same activity runs on both identical-hardware machines (vgr_1+vgr_2, ov_1+ov_2, wt_1+wt_2, mm_1+mm_2, sm_1+sm_2); never pooled across different activities. Single-resource activities kept separate (fit_activity_durations, group_by=activity, exclude_case_ids=[]).
- VGR pooling flag (revisit at modeling stage): one transport-time distribution pools vgr_1 (all subsequent transports, n=32, mean 42.64 s, std 15.81 s) and vgr_2 (first transport of each case, n=18, mean 40.76 s, std 3.73 s); identical hardware per binding rule, but vgr_1's spread is ~4x vgr_2's - the role split (first vs subsequent transport) may deserve separate distributions.
- workpiece_size at /ov/burn is categorical and deterministic per variant (1 unique size per variant, 13 burn instances): WF_101=regular, WF_102=middle, WF_103=large, WF_104=maxi, WF_105=regular, WF_108=maxi, WF_109=regular, WF_1106=middle, WF_1107=large. Modelled as a variant->size lookup (no distribution). Burn duration increases monotonically with size (regular 23.55 s n=5, middle 29.37 s n=2, large 33.30 s n=3, maxi 38.50 s n=3) - candidate size modifier to revisit at modeling stage.
- Drill diameter (workpiece_size numeric 30/40/50/60 at /mm/drill, /dm/cylindrical_drill; /dm/lower rows have no size populated) shows a positive duration trend (corr 0.815, n=6) but per-value samples are too sparse (n<=3) to separate from quantity effects; pooled within activity and noted as unverified dependence.
- Sparse estimates flagged (n < 5, deterministic/bounded fallback per binding rule 7): /mm/drill (n=4), /mm/transport_from_to (n=2), /pm/punch_recesses (n=2), /pm/punch_gill (n=1, constant 27.484 s), /pm/punch_ribbing (n=2), /dm/lower (n=2), /dm/cylindrical_drill (n=2), /hbw/store (n=3).
- Outliers kept (real variability, no data defect): /sm/sort 245.7 s (WF_108_17 @ sm_2, start 15:30:40.099 -> end 15:34:45.799, clean lifecycle, HTTP 200) and /mm/mill 14.437 s (WF_104_20 @ mm_2, maxi workpiece vs ~5.1 s on mm_1). No durations were removed.
- The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are RETAINED for service-time estimation (binding rule 6; excluded from routing inference only). WF_108_18's only in-window instance is the failed /hbw/unload, so it contributes 0 duration samples; the other 3 contribute 8 successful samples.
- Resource-level differences observed but pooled per binding rule (revisit at modeling stage): /sm/transport sm_1 mean 19.92 s (n=5) vs sm_2 14.53 s (n=4); /mm/mill mm_1 5.12 s (n=5) vs mm_2 14.44 s (n=1); /sm/sort sm_1 11.70 s (n=4) vs sm_2 127.03 s (n=2, driven by the 245.7 s outlier); /wt/pick_up_and_transport wt_1 26.09 s (n=8) vs wt_2 29.09 s (n=6).
- Failure probabilities (failed attempts / all attempts, unified 418/401 retry mechanism): /vgr/pick_up_and_transport 5/55 = 0.0909, /hbw/store_empty_bucket 2/15 = 0.1333, /hbw/unload 1/17 = 0.0588; all other activities 0. on_failure='retry' for all activities.
- [evidence override, source=tool_evidence] arrivals: the spec implies ~25 released cases over the window, observed 18 (+39%) — check gap / burst parameters — justification: The burst_size / intra_burst_iat / inter_burst_gap parameters are copied verbatim from the extract_inter_arrival_times tool's `recommended` block, which is the binding instruction for the two_regime_bursts model. The tool's rate check (~25 implied vs 18 observed) is a small-sample artifact: the window is short (3183 s, 18 cases) and the inter_burst_gap triang is fit to only n=6 gaps, so its mean (377.5 s) underestimates the true gap and overstates the implied rate. The observed sample is the ground truth (18 cases); the parameters are the best available fit to it and are not adjusted to force a rate match, per the 'copy numbers verbatim from tool results' rule.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-21T13:51:43.393918+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-21T15:08:27.382658+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-21T15:08:27.403274+00:00 |
| variants | topology-analysis-agent | 2026-10-21T16:07:00.673568+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-21T15:08:27.460977+00:00 |
| initial_state | topology-analysis-agent | 2026-10-21T15:55:04.608906+00:00 |
| assumptions | durations-processing-times-agent | 2026-10-22T20:43:37.367585+00:00 |
| activities | distribution-fitting-agent | 2026-10-22T23:30:45.975675+00:00 |
| arrivals | inter-arrival-times-agent | 2026-10-22T21:36:39.390526+00:00 |
