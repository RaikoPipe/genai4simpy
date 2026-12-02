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
### WF_101 — p=0.133, early exit p=0.00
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

### WF_102 — p=0.133, early exit p=0.00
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

### WF_103 — p=0.133, early exit p=0.00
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
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

### WF_104 — p=0.067, early exit p=0.00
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
15. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

### WF_105 — p=0.133, early exit p=0.00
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
12. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

### WF_108 — p=0.067, early exit p=0.00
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

### WF_109 — p=0.067, early exit p=0.00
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
14. /vgr/pick_up_and_transport [vgr_1 100%]
15. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
16. /vgr/pick_up_and_transport [vgr_1 100%]
17. /hbw/store [hbw_1 100%]

### WF_1106 — p=0.133, early exit p=0.00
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

### WF_1107 — p=0.133, early exit p=0.00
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
- burst_size: categorical 1:0.43, 2:0.29, 3:0.14, 8:0.14 (mean 2.571; n=7; src extract_inter_arrival_times)
- intra_burst_iat: empirical quantiles [0.51 … 0.906 … 5.53] (mean 1.589; n=11; src extract_inter_arrival_times)
- inter_burst_gap: triang(c=0.2915, loc=93.41, scale=706.6) (mean 377.5; n=6; src extract_inter_arrival_times)

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/store_empty_bucket', '/hbw/get_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket

## Assumptions
- Canonical return sequence: every variant ends with /vgr/pick_up_and_transport (vgr_1) -> /hbw/get_empty_bucket (hbw_1) -> /vgr/pick_up_and_transport (vgr_1) -> /hbw/store (hbw_1); absence in the log is window truncation, not optionality (context file).
- No early exits modelled: the 12 cases ending mid-process inside the window are truncated observations of the canonical return sequence, not scrap/abandonment (context file overrides detect_censoring 'incomplete_interior' flag).
- The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference only; they are retained for arrival/service-time estimation (context file).
- WF_104 cross-line routing (line-2 burn/mill/sort then line-1 deburr/transport/punch) is intentional two-stage design; cross-line routing allowed for WF_104 only (context file).
- Role-based VGR assignment: vgr_2 performs the first transport of a case, vgr_1 performs the rest; documented exceptions in source data (WF_104_20 and WF_108_17 use vgr_2 for a second transport) are honored as observed per-step resource shares (context file).
- Sorting ejection position is stochastic: uniform over {1,2,3} (parameter_sorting_machine_ejection_position) (context file).
- The 8 failure events (7x HTTP 418, 1x HTTP 401) are retryable: the operation retries under a new event_id and eventually succeeds; the workpiece continues. Failure/retry rates are out of scope for topology (context file).
- hbw queue discipline is activity priority (store > store_empty_bucket > get_empty_bucket > unload), not FIFO: test_dispatching_rules agreement 0.971 vs 0.559 over 34 decision points; FIFO rejected.
- vgr queue discipline is FIFO (agreement 1.0 over 10 decision points); all other resource classes show no contention (100% extraneous waiting) and are modelled as plain capacity-1 resources with FIFO.
- Releases are open (no WIP cap, no completion trigger) but bursty: two-regime arrivals with burst IAT mean 1.59 s (n=11) and gap IAT mean 377.46 s (n=6), burst size mean 2.57 (values 8,1,1,2,2,3,1); model the gap process between bursts, not the mixed mean IAT.
- Intra-case concurrency: the next step is requested before the previous step releases its resource for the pairs (store_empty_bucket -> burn), (store_empty_bucket -> vgr transport), (vgr transport -> get_empty_bucket); overlaps observed in 50% of cases, up to ~40 s mean overlap.
- Waiting-time decomposition: 64% of all waiting is extraneous (resource idle while case waits), dominated by hbw (mean wait 289 s, p90 924 s) and vgr (mean wait 26.4 s); queueing contention is material only for vgr (46%) and hbw (18%).
- Initial WIP at window start is 0 (detect_censoring: no left-censored cases); the simulation starts empty.
- Variant mix estimated from all 18 released cases (uniform 1/9 per variant in the log; 3 complete cases only, so per-variant routing confidence is low - flagged).
- WF_1106 main sequence taken from the single complete case WF_1106_22 (burn before wt transport, get_empty_bucket before mm transport); WF_1106_21 (store_empty_bucket, no burn) is an alternative routing not modelled as a branch due to n=1.
- Resource capacities are all 1 (single concrete resource per class observed; no parallel servers evidenced).
- Service times: duration = operation_end_time - time:timestamp on the 'start' row only (complete_service_time includes queueing and is never used; planned_operation_time is reference only). Successful attempts only (184 instances); the 8 failed attempts (7x HTTP 418, 1x HTTP 401) are censored partial attempts, excluded from service-time samples, and feed failure_probability (per-activity failed/total attempts, on_failure='retry').
- Service-time sample sets pool same-class machine pairs performing the same activity (identical hardware): /ov/burn (ov_1+ov_2), /mm/mill, /mm/deburr, /mm/drill, /sm/sort, /sm/transport (mm_1+mm_2), /wt/pick_up_and_transport (wt_1+wt_2); no per-activity x resource splits (topology shows no resource-specific behaviour). No pooling across different activities.
- /vgr/pick_up_and_transport uses ONE pooled transport-time distribution across vgr_1 and vgr_2 (identical hardware). Flagged for revisit at the modeling stage: transport time may depend on route length (start/end positions); a single pooled distribution is a deliberate simplification.
- Low-confidence service-time groups (n <= 2 after pooling, flagged): /pm/punch_gill (n=1), /pm/punch_recesses (n=2), /pm/punch_ribbing (n=2), /dm/lower (n=2), /dm/cylindrical_drill (n=2), /mm/transport_from_to (n=2); /ov/temper (n=5) also small. No cross-activity pooling permitted; consider longer observation before finalizing.
- The 4 incomplete cases are retained in service-time estimation wherever their start rows have valid operation_end_time (9 valid rows: /hbw/unload x3, /hbw/store_empty_bucket x2, /vgr/pick_up_and_transport x2, /ov/burn x1); the 1 failed attempt among them (WF_108_18 /hbw/unload, HTTP 401) is excluded from samples but counted in the failure rate.
- Outliers are kept (real variability, not removed): Tukey far-fence (k=3) flags on the 184 success samples: /sm/sort 245.7 s, /hw/human_review 62.25 s, /vgr/pick_up_and_transport 88.375 s, /mm/mill 14.437 s, /hbw/get_empty_bucket 30.797/43.624/48.594 s, /ov/temper 51.453/51.61 s (degenerate IQR=0). No data-defect removals were applied.
- [evidence override, source=user] arrivals: the spec implies ~30 released cases over the window, observed 18 (+64%) — check gap / burst parameters — justification: Binding user decision (re-delegation): the context file requires a two-phase arrival process with an INITIAL NEAR-SIMULTANEOUS BURST OF 8 CASES as a guaranteed phase, followed by steady-state burst/gap arrivals kept 'per spec'. The validator's ~30-vs-18 total-release concern is a PRE-EXISTING steady-state-rate deviation (the current model already implies ~26 releases because inter_burst_gap mean 377 s yields ~9 steady-state bursts x mean size 2.57); the user explicitly instructed to keep the steady-state burst_size and inter_burst_gap unchanged ('per spec') and to NOT tune arrival numbers to close KPI gaps. The purpose of this field is to fix the release-spacing defect (sim median 36.9 s vs observed 2.0 s) by guaranteeing the first 7 inter-release gaps are drawn from the small intra_burst_iat (~1.59 s) rather than the steady-state gap. The completed_cases / total-release gap is an accepted, documented consequence of the binding no-early-exit decision and is out of scope for this change.
- Two-phase arrival process (binding user decision, context file): phase 1 is a GUARANTEED initial near-simultaneous burst of 8 cases (arrivals.initial_burst = constant 8), with within-burst IATs drawn from intra_burst_iat (phase-1 sample, mean 1.59 s); phase 2 is the steady-state two_regime_bursts process (burst_size + inter_burst_gap, unchanged per spec). This guarantees the first 7 inter-release gaps are small (~1.59 s) so the release-spacing median reflects the initial burst (observed 2.0 s) instead of the steady-state gap (mean 377 s).
- Sampled activity attributes (binding user decision): /sm/sort samples ejection_position ~ uniform {1,2,3} (stochastic, parameter_sorting_machine_ejection_position); /ov/burn samples burn_workpiece_size as a categorical DETERMINISTIC per variant (variant->size mapping from quantities_quality_report.md); /mm/drill and /dm/cylindrical_drill sample burn_workpiece_size as a numeric per the finalized spec distribution. These attributes are recorded in the simulation output (per-case attributes) for verifiability but do NOT affect routing or durations (no data evidence they do; variant routings stay fixed per topology).
- RESOLVED (supersedes the PLACEHOLDER entry): the variant->burn_workpiece_size mapping and the drill-step burn_workpiece_size distribution are now set from the rewritten quantities_quality_report.md (re-verified against eventlog_cleaned.parquet). /ov/burn: categorical, deterministic per variant — WF_101: regular, WF_102: middle, WF_103: large, WF_104: maxi, WF_105: regular, WF_108: maxi, WF_109: regular, WF_1106: middle, WF_1107: large (no conflicts across cases). Drill steps: numeric (hole diameter, mm), empirical samples, low-n flagged, NOT deterministic per variant — /mm/drill [30,30,30,40] (n=4, mean 32.5, std 5.0); /dm/cylindrical_drill [50,60] (n=2, mean 55.0, std 7.07). These attributes do NOT affect routing or durations; spec-level update only, no KPI re-tuning.
- E3 re-verified (quantities_quality_report.md rewritten after downstream read failures; all values recomputed from eventlog_cleaned.parquet, superseding the PLACEHOLDER entry): (1) parameter_quantity is NOT constant — 11 instances on drill/punch activities only, raw values [4,4,4,6,6,6,6,6,6,8,10] (n=11, min 4, max 10, mean 6.0, std 1.79); per-activity: /mm/drill [6,4,6,6], /dm/cylindrical_drill [4,4], /pm/punch_gill [8], /pm/punch_recesses [6,6], /pm/punch_ribbing [10,6]; model as per-activity discrete distribution. (2) parameter_burn_workpiece_size at /ov/burn is categorical and DETERMINISTIC per variant (nunique=1 for all 9 variants, no conflicts): WF_101: regular, WF_102: middle, WF_103: large, WF_104: maxi, WF_105: regular, WF_108: maxi, WF_109: regular, WF_1106: middle, WF_1107: large. (3) parameter_burn_workpiece_size at drill steps is NUMERIC (mm): /mm/drill [30,30,30,40] (n=4, min 30, max 40, mean 32.5, std 5.0); /dm/cylindrical_drill [50,60] (n=2, min 50, max 60, mean 55.0, std 7.07); pooled [30,30,30,40,50,60] (n=6, mean 40.0, std 12.65); not deterministic per variant (WF_1106: 60 in WF_1106_21, 50 in WF_1106_22); low-n flagged. (4) parameter_burn_workpiece_thickness is NOT globally constant (thin x8, thick x5) but deterministic per variant: WF_101 thin, WF_102 thin, WF_103 thin, WF_104 thin, WF_105 thick, WF_108 thick, WF_109 thin, WF_1106 thick, WF_1107 thick. (5) parameter_sorting_machine_ejection_position observed frequencies: 1 x2, 2 x2, 3 x2 (n=6) — uniform over {1,2,3} confirmed. (6) parameter_temper_intensity constant: ov_1_temper_high on all 5 /ov/temper instances. (7) parameters column is a Python-repr string (ast.literal_eval, {'value':None,'children':[(k,v),...]}), identical across the 3 lifecycle rows of every instance (0/192 mismatches); /hw/human_review (14 instances) has empty dicts.
- parameter_quantity is NOT constant (observed, no simulation role): values {4,6,8,10} on drill/punch activities only (11 instances, mean 6.0, std 1.79); recorded for completeness, not sampled in the simulation.
- parameter_burn_workpiece_thickness is deterministic per variant (observed, no simulation role): thin = WF_101, WF_102, WF_103, WF_104, WF_109; thick = WF_105, WF_108, WF_1106, WF_1107; recorded for completeness, not sampled in the simulation.
- Ejection position uniform {1,2,3} confirmed by observation: frequencies 1 x2, 2 x2, 3 x2 (n=6) — consistent with the uniform sampling already modelled at /sm/sort.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-21T18:56:08.491821+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-21T20:19:28.896135+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-21T20:19:28.915326+00:00 |
| variants | topology-analysis-agent | 2026-10-21T20:42:43.860609+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-21T20:19:28.974172+00:00 |
| initial_state | topology-analysis-agent | 2026-10-21T20:50:36.272362+00:00 |
| assumptions | simulation-evaluator-agent | 2026-10-22T22:06:01.875182+00:00 |
| arrivals | simulation-evaluator-agent | 2026-10-22T20:24:38.284084+00:00 |
| activities | simulation-evaluator-agent | 2026-10-22T22:04:44.055013+00:00 |
