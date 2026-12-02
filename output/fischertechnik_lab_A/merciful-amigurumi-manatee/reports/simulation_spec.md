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
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | lognorm(s=0.1023, loc=-80.56, scale=121.9) (mean 41.97; n=50; src run_python AIC fit (lognorm AIC 394.18, KS p=0.061; gamma AIC 394.33, KS p=0.063; uniform AIC 432.10 / expon AIC 436.23 rejected by KS p<0.001); vgr_1/vgr_2 pooled (means 42.64 vs 40.76 s, diff 4.6% < 30%, KS p=0.031 but no visible shift). Param key renamed sigma->s for scipy.stats.lognorm compatibility (value unchanged).) | 0.105 |
| /hbw/unload | hbw_2 | expon(loc=32.73, scale=6.557) (mean 39.29; n=16; src run_python AIC fit: shifted-expon AIC 92.18 (KS p=0.707) vs gamma AIC 87.47 (KS p=0.172) - the gamma MLE (a=0.906, loc=32.735, scale=5.577) implies CV=1.05 vs observed CV=0.148 (7x over-dispersion, mean 37.79 vs 39.29 s) - a small-sample loc overfit; shifted-expon (loc=32.735, scale=6.557, CV=0.167) matches mean and CV, so it is retained (see assumptions)) | 0.105 |
| /hbw/store_empty_bucket | hbw_2 | uniform(loc=32.64, scale=12.23) (mean 39.43; n=13; src run_python AIC fit (uniform AIC 65.09, KS p=0.644; lognorm AIC 70.91, KS p=0.798; gamma AIC 70.99, KS p=0.764; expon AIC 75.79, KS p=0.258)) | 0.176 |
| /wt/pick_up_and_transport | wt_1, wt_2 | constant(value=27.38) (mean 27.38; n=14; src run_python: pooled deterministic check FAILS (pooled obs 27.377 s vs pooled planned 24.14 s = +13.4% > 10%), so constant = pooled observed mean. Real wt_1/wt_2 split exists (wt_1 26.09 s n=8 vs wt_2 29.09 s n=6, non-overlapping ranges, KS p=0.0007; per-resource planned 22 vs 27 s) but spec schema has no per-resource duration, so pooled constant used; split documented in assumptions) | 0.062 |
| /hw/human_review | hw_1 | gamma(a=0.6721, loc=0.438, scale=19.18) (mean 14; n=14; src run_python AIC fit (gamma AIC 74.24, KS p=0.371; lognorm AIC 96.81, KS p=0.828; expon AIC 101.00, KS p=0.068; uniform AIC 115.47, KS p=0.001 rejected); CV 1.37, high human variability, outlier 62.25 s kept) | 0.062 |
| /ov/burn | ov_1, ov_2 | uniform(loc=21.42, scale=20.36) (mean 30.14; n=13; src run_python AIC fit (uniform AIC 78.35, KS p=0.488; expon AIC 82.31, KS p=0.456; lognorm AIC 85.04, KS p=0.869; gamma AIC 85.06, KS p=0.861); ov_1/ov_2 pooled (means 27.21 vs 34.85 s, diff 28.1% < 30%, KS p=0.079)) | 0.067 |
| /hbw/get_empty_bucket | hbw_1 | expon(loc=30.8, scale=6.265) (mean 37.06; n=11; src run_python AIC fit (expon AIC 62.37, KS p=0.212; gamma AIC 62.61, KS p=0.459; lognorm AIC 62.83, KS p=0.444; uniform AIC 63.34, KS p=0.008 rejected); far-fence outliers 30.797/43.624/48.594 s kept) | 0.077 |
| /mm/deburr | mm_1, mm_2 | constant(value=14.11) (mean 14.11; n=9; src run_python deterministic check PASSED (obs mean 14.463 s deviates +2.5% from planned mean 14.111 s and CV 0.025 < 0.15) -> constant = planned value per policy 3.2 (planned varies 14/15 s across instances, mean 14.111); mm_1/mm_2 pooled (14.49 vs 14.24 s)) | 0.091 |
| /sm/transport | sm_1, sm_2 | empirical quantiles [14.4 … 18.2 … 21.6] (mean 17.52; n=9; src run_python empirical (3<=n<10), 21-pt linear quantiles of the 9 observed values; resource split documented in assumptions (sm_1 19.92 s n=5 vs sm_2 14.53 s n=4, diff 37.1% > 30%, KS p=0.016) but spec schema has no per-resource duration, so pooled empirical used) | 0.091 |
| /mm/mill | mm_1, mm_2 | empirical quantiles [5.05 … 5.1 … 14.4] (mean 6.672; n=6; src run_python empirical (3<=n<10), 21-pt linear quantiles of the 6 observed values; mm_1/mm_2 pooled (mm_2 has n=1, 14.437 s, kept)) | 0.125 |
| /sm/sort | sm_1, sm_2 | empirical quantiles [8.36 … 12.1 … 246] (mean 50.15; n=6; src run_python empirical (3<=n<10), 21-pt linear quantiles of the 6 observed values; sm_1/sm_2 pooled (sm_2 n=2, mean 127.0 s, KS p=0.933, no split); far-fence outlier 245.7 s kept (no documented defect)) | 0.125 |
| /ov/temper | ov_1 | constant(value=56) (mean 56; n=5; src run_python deterministic check PASSED (obs mean 51.537 s deviates -8.0% from planned 56 s and CV 0.001 < 0.15) -> constant = planned value per policy 3.2 (observed range 51.45-51.61 s, planned is a conservative bound)) | 0.143 |
| /mm/drill | mm_1, mm_2 | empirical quantiles [5.28 … 15.8 … 20.9] (mean 14.44; n=4; src run_python empirical (3<=n<10), 21-pt linear quantiles of the 4 observed values; mm_1/mm_2 pooled (mm_1 n=1, 20.906 s, sub-sample too small for split check)) | 0.167 |
| /hbw/store | hbw_1 | empirical quantiles [34.6 … 37 … 42.3] (mean 37.98; n=3; src run_python empirical (3<=n<10), 21-pt linear quantiles of the 3 observed values; deviates -17.4% from planned 46 s so not deterministic) | 0.200 |
| /dm/cylindrical_drill | dm_2 | constant(value=23.99) (mean 23.99; n=2; src run_python fixed mean (n<3); deviates -49.0% from planned 47 s (planned not trustworthy here)) | 0.250 |
| /dm/lower | dm_2 | constant(value=14) (mean 14; n=2; src run_python deterministic check PASSED (obs mean 14.008 s deviates +0.1% from planned 14 s and CV 0.013 < 0.15) -> constant = planned value per policy 3.2; n<3 so low confidence) | 0.250 |
| /mm/transport_from_to | mm_2 | constant(value=12) (mean 12; n=2; src run_python deterministic check PASSED (obs mean 12.868 s deviates +7.2% from planned 12 s and CV 0.030 < 0.15) -> constant = planned value per policy 3.2; n<3 so low confidence) | 0.250 |
| /pm/punch_recesses | pm_1 | constant(value=23.64) (mean 23.64; n=2; src run_python fixed mean (n<3); deviates -39.4% from planned 39 s) | 0.250 |
| /pm/punch_ribbing | pm_1 | constant(value=27.39) (mean 27.39; n=2; src run_python fixed mean (n<3); deviates -29.8% from planned 39 s) | 0.250 |
| /pm/punch_gill | pm_1 | constant(value=27.48) (mean 27.48; n=1; src run_python fixed value (single observation); deviates -21.5% from planned 35 s) | 0.333 |

## Variants
### WF_101 — p=0.133, early exit p=0.50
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

### WF_102 — p=0.133, early exit p=0.50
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

### WF_103 — p=0.133, early exit p=1.00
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
4. /vgr/pick_up_and_transport [vgr_1 100%] ∥ concurrent with previous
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
13. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous

### WF_109 — p=0.067, early exit p=1.00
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
12. /hbw/get_empty_bucket [hbw_1 100%] ∥ concurrent with previous
13. /vgr/pick_up_and_transport [vgr_1 100%]
14. /hbw/store [hbw_1 100%]

### WF_1107 — p=0.133, early exit p=1.00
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

## Arrivals
model: **two_regime_bursts**
- burst_size: categorical 1:0.43, 2:0.29, 3:0.14, 8:0.14 (mean 2.571; n=7; src extract_inter_arrival_times (18 case release times, 7 bursts at 90 s threshold); empirical categorical per plan 3.4)
- intra_burst_iat: empirical quantiles [0.51 … 0.906 … 5.53] (mean 1.589; n=11; src extract_inter_arrival_times; 21-pt linear quantiles of the 11 observed intra-burst IATs (values 0.510-5.531 s); empirical resampling per plan 3.4)
- inter_burst_gap: empirical quantiles [93.4 … 318 … 800] (mean 377.5; n=6; src extract_inter_arrival_times; 6-pt empirical quantiles of the 6 observed inter-burst gaps (values 93.406/139.110/280.906/317.875/633.497/799.957 s); empirical resampling per plan 3.4 (n=6 too small for parametric). Secondary option (NOT default): lognormal fit shape=0.7608, scale=289.441 (loc=0), median 289.4 s, mean 386.6 s, KS p=0.966 (no power at n=6))

## Control policies
- queue discipline: {'hbw': 'priority', 'vgr': 'fifo'}
- priority order: {'hbw': ['/hbw/store', '/hbw/store_empty_bucket', '/hbw/get_empty_bucket', '/hbw/unload']}
- release rule: open (bursty releases)
- intra-case concurrency: /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket

## Assumptions
- Window 2021-07-06 15:08:27.9 -> 16:01:31.1 UTC (3183.2 s); 18 cases, 192 activity instances, 184 success / 8 failure (7x HTTP 418 precondition not met, 1x HTTP 401 not authorised).
- Censoring: 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) end at the window edge and are excluded from routing/variant-mix estimation; no left-censored cases; initial WIP at window start = 0.
- 12 cases stop mid-process well inside the window without the terminal activity /hbw/store; these are modelled as early exits (scrap/abandonment), not window truncation. Early-exit probabilities per variant are estimated from 1-2 cases each and are LOW CONFIDENCE (flagged).
- Only 3 of 18 cases reach the terminal activity /hbw/store; per-variant main sequences for WF_103, WF_104, WF_105, WF_108, WF_109, WF_1107 are the longest observed partial sequences (no complete case) and are LOW CONFIDENCE.
- Machine assignment is deterministic per step position, not a random pool: the executing machine's floor suffix (_1/_2) follows the floor of the previous step (verified 13/13 ov/burn, 6/6 mm/mill, 4/4 mm/drill, 9/9 mm/deburr, 6/6 sm/sort, 9/9 sm/transport, 14/14 wt). Exception: /vgr/pick_up_and_transport always runs first on vgr_2 (16/16) and on vgr_1 for all subsequent occurrences (40/54 suffix matches; all 14 mismatches are vgr_2->vgr_1). The spec's per-step fixed resources encode this rule.
- Queue discipline: hbw class uses activity priority (learned order /hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload; 97.1% agreement vs 55.9% FIFO over 34 decision points); vgr class is FIFO (100% over 10 decision points); all other resource classes have no contention (100% extraneous waiting) and are modelled FIFO.
- Release control: open (no WIP cap, no completion trigger; 0% of releases within 30 s of a completion) but bursty - 7 bursts of size 1-8 (mean 2.57, burst IAT mean 1.59 s) separated by gaps (mean 377.5 s, 6 gaps). Model arrivals as burst/gap process, not a single exponential IAT.
- Intra-case concurrency: next step is requested before the previous one releases its resource in a material share of cases (0.72 overlapping steps/case overall, 1.67 in completed cases). Modelled concurrent pairs: (/hbw/store_empty_bucket, /ov/burn), (/hbw/store_empty_bucket, /vgr/pick_up_and_transport), (/vgr/pick_up_and_transport, /hbw/get_empty_bucket).
- Retries/failures: 8 failed instances (7x 418, 1x 401) are NOT re-attempted as new instances of the same activity in the log; the case either continues with the next workflow step (e.g. WF_109_15, WF_103_30 continue to /hbw/get_empty_bucket after a failed /vgr/pick_up_and_transport) or the case ends at the failure. Failure handling is therefore modelled as: on failure the case proceeds to its next step or terminates (early exit), with no automatic retry loop. Failure probabilities fitted in Phase 4 (see activities section).
- Waiting-time decomposition: 64.4% of all waiting is extraneous (resource idle while case waits - hand-off/transport/release delay); contention 20.2%, prioritization 15.4%. hbw shows the largest waits (mean 289 s, p90 924 s) driven by /hbw/unload (mean 609 s).
- planned_operation_time is the nominal duration; observed service time = operation_end_time - start-row timestamp. No preemption observed (no instance is interrupted and resumed).
- Resource-split decision (Phase 4, plan 1.2): dual-machine activities are pooled per activity because the spec schema has no per-resource duration field. /vgr/pick_up_and_transport: vgr_1 42.64 s (n=32) vs vgr_2 40.76 s (n=18), mean diff 4.6% < 30% (KS p=0.031, no visible shift) -> pooled. /ov/burn: ov_1 27.21 s (n=8) vs ov_2 34.85 s (n=5), diff 28.1% < 30%, KS p=0.079 -> pooled. /wt/pick_up_and_transport: wt_1 26.09 s (n=8) vs wt_2 29.09 s (n=6), non-overlapping ranges, KS p=0.0007, per-resource planned 22 vs 27 s -> a real split exists but is NOT modelled (schema limitation); pooled constant 27.377 s used, so wt_1 is slightly over-estimated and wt_2 slightly under-estimated. /sm/transport: sm_1 19.92 s (n=5) vs sm_2 14.53 s (n=4), diff 37.1% > 30%, KS p=0.016 -> real split, NOT modelled (schema limitation); pooled empirical used. /sm/sort: sm_1 11.70 s (n=4) vs sm_2 127.03 s (n=2), KS p=0.933 (no rejection, driven by the single 245.7 s outlier) -> pooled. mm_1/mm_2 sub-samples for /mm/mill, /mm/drill, /mm/deburr are n<=1 on one machine -> no split check possible, pooled.
- Per-variant service-time comparison (Phase 4, plan 1.3): only /vgr/pick_up_and_transport has variant cells with n>=4 (8 variants); max deviation from the pooled mean is +17.6% (WF_105) / -17.5% (WF_108, WF_1106), all < 30% -> no variant split. The other 5 deep activities (/hbw/unload, /hbw/store_empty_bucket, /ov/burn, /wt/pick_up_and_transport, /hw/human_review) have no variant cell with n>=4, so no variant comparison is statistically supportable; pooled per activity.
- /hbw/unload distribution choice: AIC nominally favours 3-parameter gamma (AIC 87.5) over shifted exponential (AIC 92.2), but the gamma MLE (a=0.906, loc=32.735, scale=5.577) implies CV=1.05 vs the observed CV=0.148 (a ~7x over-dispersion, mean 37.79 vs 39.29 s) - a small-sample location-parameter overfit. The shifted exponential (loc=32.735, scale=6.557, CV=0.167, KS p=0.707) matches both mean and CV, so it is retained as the better descriptive fit.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-10-22T05:08:22.404904+00:00 |
| window | topology-analysis-agent (draft_topology_spec) | 2026-10-22T05:18:03.980195+00:00 |
| resources | topology-analysis-agent (draft_topology_spec) | 2026-10-22T05:18:04.002544+00:00 |
| variants | topology-analysis-agent (draft_topology_spec) | 2026-10-22T05:18:04.025530+00:00 |
| control_policies | topology-analysis-agent (draft_topology_spec) | 2026-10-22T05:18:04.045954+00:00 |
| initial_state | topology-analysis-agent (draft_topology_spec) | 2026-10-22T05:18:04.066258+00:00 |
| assumptions | durations-processing-times-agent | 2026-10-22T07:08:57.716976+00:00 |
| activities | simulation-evaluator-agent | 2026-10-22T07:59:35.051221+00:00 |
| arrivals | distribution-fitting-agent | 2026-10-22T07:35:31.251136+00:00 |
