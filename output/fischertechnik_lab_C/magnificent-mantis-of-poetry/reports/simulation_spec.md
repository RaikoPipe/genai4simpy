# Simulation specification (generated from simulation_spec.json — do not edit)

## Window
t0 2021-07-01T18:48:23.227456+00:00 · horizon 5462 s · first /hbw/unload · terminal /hbw/store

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
| /dm/cylindrical_drill | dm_2 | constant(value=42.95) (mean 42.95; n=2; src fit_activity_durations) | 0.000 |
| /dm/drill | dm_2 | expon(scale=27.13) (mean 27.13; n=4; src fit_activity_durations) | 0.000 |
| /dm/lower | dm_2 | constant(value=13.84) (mean 13.84; n=4; src fit_activity_durations) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | empirical quantiles [33 … 36.7 … 48.1] (mean 38.38; n=14; src fit_activity_durations) | 0.000 |
| /hbw/store | hbw_1 | empirical quantiles [30.7 … 39.3 … 40.2] (mean 37.2; n=13; src fit_activity_durations) | 0.000 |
| /hbw/store_empty_bucket | hbw_2 | uniform(loc=31.73, scale=12.3) (mean 37.01; n=34; src fit_activity_durations) | 0.000 |
| /hbw/unload | hbw_2 | triang(c=1e-06, loc=31.59, scale=21.13) (mean 38.25; n=35; src fit_activity_durations) | 0.054 |
| /hw/human_review | hw_1 | empirical quantiles [0.328 … 27.1 … 185] (mean 46.81; n=15; src fit_activity_durations) | 0.000 |
| /mm/deburr | mm_1, mm_2 | empirical quantiles [13.8 … 14.2 … 66.6] (mean 17.05; n=19; src fit_activity_durations) | 0.000 |
| /mm/drill | mm_2 | expon(scale=13.71) (mean 13.71; n=8; src fit_activity_durations) | 0.000 |
| /mm/mill | mm_1, mm_2 | empirical quantiles [5.08 … 6.11 … 14.5] (mean 8.713; n=11; src fit_activity_durations) | 0.000 |
| /mm/transport_from_to | mm_1, mm_2 | constant(value=12.35) (mean 12.35; n=3; src fit_activity_durations) | 0.000 |
| /ov/burn | ov_1, ov_2 | uniform(loc=21.42, scale=20.11) (mean 30.45; n=32; src fit_activity_durations) | 0.000 |
| /ov/temper | ov_1 | constant(value=51.72) (mean 51.72; n=8; src fit_activity_durations) | 0.000 |
| /pm/punch_gill | pm_1 | constant(value=26.56) (mean 26.56; n=4; src fit_activity_durations) | 0.000 |
| /pm/punch_recesses | pm_1 | constant(value=23.75) (mean 23.75; n=2; src fit_activity_durations) | 0.000 |
| /pm/punch_ribbing | pm_1 | constant(value=23.57) (mean 23.57; n=2; src fit_activity_durations) | 0.000 |
| /sm/sort | sm_1, sm_2 | empirical quantiles [8.58 … 10.8 … 21.3] (mean 11.78; n=13; src fit_activity_durations) | 0.000 |
| /sm/transport | sm_1, sm_2 | empirical quantiles [14.2 … 15 … 58.3] (mean 18.92; n=19; src fit_activity_durations) | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | triang(c=0.9767, loc=4.833, scale=47.72) (mean 36.27; n=101; src fit_activity_durations) | 0.029 |
| /wt/pick_up_and_transport | wt_1, wt_2 | empirical quantiles [25.8 … 29.1 … 29.5] (mean 27.71; n=29; src fit_activity_durations) | 0.000 |

## Variants
### WF_101 — p=0.108, early exit p=0.50
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /ov/temper [ov_1 100%]
7. /wt/pick_up_and_transport [wt_1 100%]
8. /mm/mill [mm_1 100%]
9. /mm/deburr [mm_1 100%]
10. /sm/sort [sm_1 100%]
11. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
12. /hw/human_review [hw_1 100%]
13. /hbw/get_empty_bucket [hbw_1 100%]
14. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
15. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
16. /hbw/store [hbw_1 100%]

### WF_102 — p=0.135, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 60%, vgr_1 40%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous
5. /wt/pick_up_and_transport [wt_2 100%] (p=0.50)
6. /mm/drill [mm_2 100%]
7. /sm/transport [sm_2 100%]
8. /dm/lower [dm_2 100%]
9. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
10. /hw/human_review [hw_1 100%]
11. /hbw/get_empty_bucket [hbw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
13. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
14. /hbw/store [hbw_1 100%]

### WF_103 — p=0.135, early exit p=0.20
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /ov/temper [ov_1 100%]
7. /wt/pick_up_and_transport [wt_1 100%]
8. /mm/mill [mm_1 100%]
9. /mm/deburr [mm_1 100%]
10. /sm/transport [sm_1 100%]
11. /pm/punch_recesses [pm_1 100%] (p=0.50)
12. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
13. /hw/human_review [hw_1 100%]
14. /hbw/get_empty_bucket [hbw_1 100%]
15. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
16. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
17. /hbw/store [hbw_1 100%]

### WF_104 — p=0.081, early exit p=0.33
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous
5. /wt/pick_up_and_transport [wt_2 100%]
6. /sm/sort [sm_2 100%]
7. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
8. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
9. /wt/pick_up_and_transport [wt_1 100%]
10. /mm/deburr [mm_1 100%]
11. /sm/transport [sm_1 100%]
12. /pm/punch_gill [pm_1 100%]
13. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
14. /hw/human_review [hw_1 100%]
15. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
16. /hbw/store_empty_bucket [hbw_2 100%]
17. /ov/burn [ov_2 100%] ∥ concurrent with previous
18. /wt/pick_up_and_transport [wt_2 100%]
19. /mm/mill [mm_2 100%]
20. /sm/sort [sm_2 100%]
21. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
22. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
23. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
24. /hbw/store [hbw_1 100%]

### WF_105 — p=0.108, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /wt/pick_up_and_transport [wt_1 100%]
7. /mm/deburr [mm_1 100%]
8. /sm/sort [sm_1 100%]
9. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
10. /hw/human_review [hw_1 100%]
11. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
12. /hbw/get_empty_bucket [hbw_1 100%] (p=0.50)
13. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
14. /hbw/store [hbw_1 100%]

### WF_108 — p=0.081, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous
5. /wt/pick_up_and_transport [wt_2 100%]
6. /mm/drill [mm_2 100%]
7. /mm/deburr [mm_2 100%]
8. /sm/sort [sm_2 100%]
9. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
10. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
11. /hw/human_review [hw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
13. /hbw/get_empty_bucket [hbw_1 100%]
14. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
15. /hbw/store [hbw_1 100%]

### WF_109 — p=0.081, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /ov/temper [ov_1 100%]
7. /wt/pick_up_and_transport [wt_1 100%]
8. /mm/mill [mm_1 100%]
9. /mm/deburr [mm_1 100%]
10. /sm/transport [sm_1 100%]
11. /pm/punch_ribbing [pm_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
13. /hw/human_review [hw_1 100%]
14. /hbw/get_empty_bucket [hbw_1 100%]
15. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
16. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
17. /hbw/store [hbw_1 100%]

### WF_1106 — p=0.162, early exit p=0.00
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /ov/burn [ov_2 100%] ∥ concurrent with previous
5. /wt/pick_up_and_transport [wt_2 100%]
6. /mm/transport_from_to [mm_2 100%]
7. /sm/transport [sm_2 100%]
8. /dm/drill [dm_2 100%] (p=0.67)
9. /dm/cylindrical_drill [dm_2 100%] (p=0.33)
10. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
11. /hw/human_review [hw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
13. /hbw/get_empty_bucket [hbw_1 100%]
14. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
15. /hbw/store [hbw_1 100%]

### WF_1107 — p=0.108, early exit p=0.25
1. /hbw/unload [hbw_2 100%]
2. /vgr/pick_up_and_transport [vgr_2 100%]
3. /hbw/store_empty_bucket [hbw_2 100%]
4. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%] ∥ concurrent with previous
5. /ov/burn [ov_1 100%]
6. /mm/transport_from_to [mm_1 100%]
7. /sm/transport [sm_1 100%]
8. /pm/punch_gill [pm_1 100%]
9. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
10. /hw/human_review [hw_1 100%]
11. /hbw/get_empty_bucket [hbw_1 100%]
12. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
13. /vgr/pick_up_and_transport [vgr_1 50%, vgr_2 50%]
14. /hbw/store [hbw_1 100%]

## Arrivals
model: **two_regime_bursts**
- burst_size: categorical 1:0.33, 2:0.25, 3:0.08, 5:0.25, 9:0.08 (mean 3.083; n=12; src extract_inter_arrival_times)
- intra_burst_iat: expon(scale=1.974) (mean 1.974; n=25; src extract_inter_arrival_times)
- inter_burst_gap: expon(scale=418.8) (mean 418.8; n=11; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport

## Assumptions
- Resource topology: 15 instances across 9 classes. ov/mm/wt/sm are PAIRED per production line (track 1 = *_1, track 2 = *_2); each variant is routed to one line's machines (e.g. WF_101/103/105/109/1107 use *_1; WF_102/108/1106 use *_2). WF_104 and WF_108 use BOTH lines (workpiece exchange between the two lines).
- hbw and vgr are SHARED across both lines (not paired): hbw_2 (unload, store_empty_bucket) and hbw_1 (get_empty_bucket, store) are used by all 9 variants; vgr_1 and vgr_2 (both pick_up_and_transport) are used by all 9 variants. They act as shared handling/transport resources at the line exchange points.
- pm_1 (punch_ribbing/punch_gill/punch_recesses) is single-instance, shop-floor-1 only; dm_2 (drill/cylindrical_drill/lower) is single-instance, shop-floor-2 only; hw_1 (human_review) is a single shared human workstation.
- Early exits (scrap) are FAILURE-only: 5 cases end on a failed activity and abort (WF_101_26/28 at /hbw/unload HTTP 401; WF_103_27, WF_104_17, WF_1107_13 at /vgr/pick_up_and_transport HTTP 418). The 19 other interior-incomplete cases end on SUCCESS at a non-terminal activity (gap to window end 146-4840 s) = missing data / partial log, NOT real early exits. Per context, lifecycle:state is used to disambiguate; the tool's early_exit_probability (which counts all mid-window stops) is therefore inflated and the spec uses failure-only rates.
- The 5 failed instances are precondition violations (HTTP 401 'workpiece not in warehouse' on hbw/unload; HTTP 418 unsatisfied NFC precondition on vgr), not service failures; each aborts its case (scrap). This contradicts the column-mapping report's note that the 3 vgr failures were 'retried successfully' - verified in the data that all 5 failures are terminal (no subsequent activity in the same case).
- WF_1106 variability is a single process model with a mutually-exclusive (XOR) branch at the dm step: /dm/drill (4/6 = 0.667) vs /dm/cylindrical_drill (2/6 = 0.333); exactly one executes per case. Model as a choice node, not two sequential optional steps.
- Optional steps (present in ~1/2 of COMPLETE cases, so real conditional routing, not truncation): WF_102 /wt/pick_up_and_transport (0.5), WF_103 /pm/punch_recesses (0.5), WF_105 /hbw/get_empty_bucket (0.5).
- WF_104 has NO complete case in the window (all 3 cases are incomplete or scrapped), so its terminal /hbw/store is not observed. Its 23-step sequence is the longest observed (WF_104_18) and includes a rework pass after /hw/human_review (steps 15-23: vgr, store_empty_bucket, burn, wt, mill, sort, vgr, vgr, vgr), consistent with the context's 'quality rework loop (failed human review -> reprocessed)'. The rework is conditional on a failed review but is modelled inline in the sequence because the schema has no branch node and only one case exhibits it.
- Queue discipline: hbw is NOT FIFO - a priority queue with order [/hbw/store_empty_bucket, /hbw/unload] (case_age agreement 100%, FIFO 51%, 65 decision points; store_empty_bucket overtakes unload 122 times). vgr is FIFO (100% over 15 decision points). All other resource classes show no observable queueing (waiting is extraneous/hand-off, not contention).
- Release control: OPEN with bursty releases - 37 releases in 12 bursts (mean burst size 3.1, range 1-9), burst IAT ~2.0 s, gap IAT ~419 s (two-regime). No WIP cap or completion-triggered release detected (max WIP 9, time-avg 6.07).
- Intra-case concurrency: /hbw/store_empty_bucket overlaps the next step in a material share of cases - with /ov/burn (17 cases, mean overlap 35.5 s) and /vgr/pick_up_and_transport (13 cases, mean overlap 28.8 s). The follow-up resource is requested before the bucket-store step releases, so these are modelled as concurrent (concurrent_with_previous=true), not a strictly sequential chain.
- Initial state: wip_at_start = 0 (no case has activity before the window start t0); no cases excluded from estimation (censoring found 0 right/left-censored cases).
- Batch quantity: every work order is a SINGLE workpiece (1 per case) - confirmed: no batch/workpiece-count field exists in parameters or requested_service_url; business_key equals the variant id for all 37 cases. The 'quantity' field (4-10) appears ONLY on drill/punch operations (/mm/drill, /dm/drill, /dm/cylindrical_drill, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing) and counts holes/punches per operation, not workpieces - it is an operation parameter, not a batch size. Model all cases as quantity=1.
- Operation-level 'quantity' (holes/punches per drill/punch op) is variant-specific: WF_102 /mm/drill=6, WF_103 /pm/punch_recesses=6, WF_104 /pm/punch_gill=8, WF_108 /mm/drill=4, WF_109 /pm/punch_ribbing=6, WF_1107 /pm/punch_gill=6-8, WF_1106 /dm/drill=4-10 (varies with workpiece size 35-60). Treat as fixed per-variant operation parameters (WF_1106 varies with size).
- Scrap (failure-only) rates per variant, 95% Wilson CI: WF_101 2/4=0.50 [0.150,0.850], WF_103 1/5=0.20 [0.036,0.624], WF_104 1/3=0.333 [0.061,0.792], WF_1107 1/4=0.25 [0.046,0.699], WF_102/105/108/109/1106 0 (CIs up to 0.39-0.56). Pooled global 5/37=0.135 [0.059,0.280]. Denominators 3-6 cases -> wide CIs; use pooled rate for sanity, per-variant rates for early-exit modelling.
- WF_104 rework branch: observed in 1 of 3 WF_104 cases (WF_104_18, 9 steps after /hw/human_review: vgr, store_empty_bucket, burn, wt, mill, sort, vgr, vgr, vgr) and in 1 of 2 cases that actually REACHED /hw/human_review (WF_104_19 never reached review). The rework case is the only green=0 review among WF_104. Model as probabilistic branch after /hw/human_review with p=1/3 (per plan; conditional on reaching review p=1/2) - HIGH UNCERTAINTY, n=1-2.
- Human review outcome: human_workstation_green_button_pressed=1 in 15/17 instances (0.882, 95% CI [0.657,0.967]); the 2 green=0 instances are WF_103_25 (case ends at review, non-terminal stub) and WF_104_18 (triggers the rework pass). Green button = review passed; green=0 = review failed -> rework (WF_104) or case incomplete (WF_103_25, missing data).
- Service times = operation_end_time - time:timestamp on `start` rows only (no queueing); complete_service_time and planned_operation_time used for context/sanity only.
- Data-defect removals (documented): (1) /hbw/unload 0.031 s instance (WF_101_28, a_29921) dropped as data error per plan; (2) 2 zero-duration /hw/human_review instances (a_27823, a_28778) dropped - start row has operation_end_time == start timestamp (missing end timestamp), while the complete row shows ~3 s service; (3) 5 failed instances (2x /hbw/unload HTTP 401, 3x /vgr HTTP 418) excluded from service-time fitting (precondition violations, no real service) but included in failure-probability estimation.
- Route-dependent transport activities POOLED (not per-route): /vgr/pick_up_and_transport has 11 routes with max n=21 per route but 4 routes with n<=2 (route means 15.3-47.3 s, residual variance from route mix); /wt/pick_up_and_transport has 2 routes (n=14/15, means 26.0 vs 29.3 s - bimodal, pooled empirical quantiles preserve both modes); /mm/transport_from_to n=3 total (n=1/2 per route). Per-route grouping requires n>=10 per route, not met; pooled distributions carry the route-mix residual variance.
- Small-sample guardrail applied (n<10 -> 1-parameter fits only): /dm/cylindrical_drill, /dm/lower, /mm/transport_from_to, /ov/temper, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing -> constant at observed mean (CV <= 0.13); /dm/drill (CV 0.40) and /mm/drill (CV 0.66) -> exponential at observed mean. This overrides the draft's 3-parameter triangular fits for these 9 activities.
- /ov/burn: observed mean 30.45 s (n=32, uniform 21.42-41.53 s) is authoritative per plan, NOT the planned 222 s (digital twin of actual behaviour).
- Failure probabilities (per activity, complete rows, Clopper-Pearson 95% CI): /hbw/unload 2/37 = 0.0541 [0.0066, 0.1819]; /vgr/pick_up_and_transport 3/104 = 0.0288 [0.0060, 0.0820]; all other 19 activities 0 (upper CI 0.10-0.84 depending on n). on_failure='retry' kept as schema default; observed failures are terminal precondition violations (case aborts), so the retry path is never exercised in the data.
- Outliers kept (real variability, not removed): /mm/deburr 66.56 s, /sm/transport 58.33 s, /ov/temper 53.00 s (Tukey far fence k=3).

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-22T10:17:42.341774+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-22T10:58:25.046219+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-22T10:58:25.065493+00:00 |
| variants | simulation-evaluator-agent | 2026-10-22T13:14:54.091370+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-22T10:58:25.125252+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-22T10:58:25.148337+00:00 |
| assumptions | durations-processing-times-agent | 2026-10-22T11:45:18.458099+00:00 |
| arrivals | simulation-evaluator-agent | 2026-10-22T12:25:51.255220+00:00 |
| activities | simulation-evaluator-agent | 2026-10-22T12:54:32.238592+00:00 |
