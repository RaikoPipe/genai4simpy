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
- intra_burst_iat: triang(c=0.2091, loc=0.5096, scale=5.022) (mean 1.589; n=11; src extract_inter_arrival_times)
- inter_burst_gap: triang(c=0.2915, loc=93.41, scale=706.6) (mean 377.5; n=6; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/store_empty_bucket', '/hbw/get_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn

## Assumptions
- Early exits: 12 of 18 cases (67%) end mid-process well inside the observation window (not window truncation) and are modelled as early exits (scrap/abandonment). Per-variant early_exit_probability is estimated from all released cases of that variant; for single-case variants (WF_104, WF_108, WF_109) this is based on n=1 and is low-confidence.
- Variant mix (probability) is estimated from the 15 released cases (3 right-censored cases excluded). Each variant has only 1-2 cases, so the mix is low-confidence.
- Routing for WF_103, WF_104, WF_105, WF_108, WF_109, WF_1107 is the longest observed partial sequence (no complete case of these variants); the final steps after the observed early-exit point are not observed and are not modelled.
- hbw resource class uses a priority queue (FIFO rejected: 56% vs 97% activity-priority agreement over 34 decisions). Priority order: /hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload. vgr uses FIFO (100% agreement over 10 decisions). All other resource classes default to FIFO.
- Release is open with bursty arrivals (two regimes: bursts with mean IAT 1.59 s and mean size 2.6, separated by gaps with mean 377 s). Not completion-triggered (0% of releases within 30 s of a completion) and no WIP cap detected (WIP at release ranges 0-11).
- Intra-case concurrency: /hbw/store_empty_bucket and /ov/burn may run in parallel (overlap in >=20% of cases). Additional minor overlaps (store_empty_bucket->vgr, vgr->get_empty_bucket) were below the 20% threshold and are modelled as sequential.
- All 15 resources have capacity 1 (single machine per concrete resource). The _1/_2 suffix denotes the shop floor; resources of the same class on different floors are distinct machines.
- Initial WIP at window start is 0 (no cases in progress at t0). The 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) are excluded from routing/variant-mix estimation but included in arrival/service-time estimation.
- Per-variant routing is derived from the tool's main_sequence (from complete cases). For variants with a single complete case (WF_101, WF_102, WF_1106) the routing is low-confidence; step ordering follows the tool's canonical sequence, which may differ from the raw temporal order of a single case (e.g. WF_1106's early /hbw/get_empty_bucket pre-fetch).
- Quantity: no case-level quantity field exists in the parameters column; each case is a single workpiece (quantity = 1, constant across all 18 cases), so no further quantity extraction is needed. The parameter_quantity child (11 instances, 10 cases, values 4-10) is a per-operation feature count on drilling/punching activities (e.g. number of holes), not a workpiece quantity, and is not modelled as case quantity.
- Quality gate /hw/human_review: 14 of 18 cases reached the gate; 3 of 14 (21.4%) were rejected immediately after it (case ends at the gate). Per variant: WF_101 1/2, WF_102 1/2, WF_105 1/2 rejected; all other variants 0 (n=1-2). This validates the spec p=0.5 gate-exit for WF_101/WF_102 (and WF_105). Overall gate rejection rate 3/14 = 0.214.
- Process-failure signal: 7 of 192 instances (3.6%) failed with HTTP 418 (precondition not met) - 5/55 at /vgr/pick_up_and_transport (9.1%), 2/15 at /hbw/store_empty_bucket (13.3%); plus 1x HTTP 401 (not authorised) at /hbw/unload (1/17). Failed operations are retried as new instances of the same case.
- Early-exit validation: spec early_exit_after (activity) matches the observed exit activity for 11 of 12 early-exit cases; WF_105_21 ended at /hbw/get_empty_bucket, which is not among the spec's named WF_105 exit activities (/vgr, /hw/human_review). early_exit_after_n_steps matches the observed raw instance count for 7 of 12 exit cases; the other 5 are off by 1 (spec counts the named exit activity's index; the observed case executed one further /vgr move after it). WF_103's 0.5/0.5 split between step 13 and 14 is not supported: both observed WF_103 cases exited at /hbw/get_empty_bucket (step 14). All per-variant early-exit probabilities remain low-confidence (n=1-2 cases per variant).
- hbw pre-service (idle-wait) delay: 64.3% of hbw scheduled->start wait time (evidence: decompose_waiting_times.json) occurred while the assigned hbw machine was idle (no higher-priority job running or queued) - i.e. extraneous delay, not queue contention. This share is modelled as a pre-service delay drawn from the empirical idle-gap sample (n=12, mean 143.6 s, median 46.3 s, p90 823.0 s, max 823.0 s; dominated by one 823 s gap on hbw_1 for a_33643, verified: hbw_1 genuinely idle 15:30:50->15:46:11). The contention (18.1%) and priority (17.6%) shares are NOT included in this delay - they emerge from the priority-queue resource model. Final distribution fitting is delegated to the distribution-fitting-agent.
- Service-time machine sensitivity (5 dual-machine activities): /wt/pick_up_and_transport shows a clear consistent machine difference (wt_1 mean 26.0 s n=7 vs wt_2 mean 28.9 s n=7; non-overlapping ranges 25.9-26.4 vs 28.4-29.2) but the pooled empirical-quantile estimate is retained (difference ~2.9 s, ~10%, within the pooled spread). /ov/burn: ov_1 mean 26.5 s n=7 vs ov_2 mean 33.8 s n=6 - a ~7 s difference, but planned_operation_time also differs per machine (ov_1 ~26 s, ov_2 ~34 s), so the observed split mirrors the planned split; pooled estimate retained. /vgr/pick_up_and_transport, /mm/*, /sm/*: no consistent machine difference beyond case-mix; pooled estimates retained. No per-machine split is applied in the spec.
- Service times estimated from 184 successful instances only (8 failed instances excluded: 7x HTTP 418, 1x HTTP 401). The 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) ARE included in service-time estimation (all their instances are fully observed start->complete); they are excluded only from routing/variant-mix estimation.
- Failure probabilities (per activity, failed/all attempts): /vgr/pick_up_and_transport 5/55=0.0909, /hbw/store_empty_bucket 2/15=0.1333, /hbw/unload 1/17=0.0588; all other activities 0. Global rate 8/192=0.0417. Failed operation -> retry as a new instance of the same activity (on_failure=retry).
- Outliers kept (real variability, not removed): /sm/sort max 245.7 s (a_32773, sm_2 busy the entire window - genuine long service), /vgr/pick_up_and_transport max 88.4 s, /hw/human_review max 62.3 s (human review time is inherently variable). No data-defect removals were applied.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-21T18:53:24.388164+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-21T20:07:30.731922+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-21T20:07:30.752348+00:00 |
| variants | topology-analysis-agent (draft_topology_spec) | 2026-10-21T20:07:30.769718+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-21T20:07:30.790758+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-21T20:07:30.809931+00:00 |
| assumptions | durations-processing-times-agent | 2026-10-22T16:12:02.687214+00:00 |
| activities | distribution-fitting-agent | 2026-10-22T18:06:49.031989+00:00 |
| arrivals | inter-arrival-times-agent | 2026-10-21T21:31:09.357877+00:00 |
