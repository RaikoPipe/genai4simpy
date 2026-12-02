# Durations & Processing Times Report — fischertechnik_lab_B / magnificent-unbeatable-echidna

**Phase 4 — service-time & failure-probability extraction → spec `activities`**
Source: `work_files/eventlog_cleaned.parquet` (1383 rows = 461 activity instances × 3 lifecycle rows; 38 cases; 20 activities; 15 resources). Window 2021-06-30 15:24:34 → 17:03:37 UTC.

## 1. Method

- **Service time** = `operation_end_time` − `time:timestamp` of the instance's `start` row (per extraction plan §3.1). All 461 instances non-negative, range 0–218.7 s. The dropped `complete_service_time` column was NOT used (inconsistent on 12 instances).
- **Failed instances excluded from the fit**: 9 of 461 (7×418 precondition-not-met, 2×401 not-authorised) performed no real processing; they are used only for failure-probability estimation.
- **No censored cases** (`initial_state.excluded_from_estimation` empty); early-exiting cases NOT excluded (all their instances have complete start→complete spans).
- **Grouping**: per activity × resource for the 9 multi-machine activities (plan §3.1); per activity for the 11 single-machine activities. Cells with n < 5 pooled to activity level and flagged for the distribution-fitting-agent.
- **Fitting gate** (`fit_activity_durations`): parametric only if moment/tail gate + bootstrap KS pass (min parametric n = 30); else empirical quantile table (n ≥ 10); else triangular(min, median, max) fallback (n < 10).
- **Waiting times out of scope** (queueing handled by spec queue disciplines).

## 2. Activity-name discrepancy resolved (20 vs 19)

Enumerating distinct `concept:name` values from the log yields **20 activities**. The 20th, missing from the topology resource table, is **`/mm/drill`** (n = 7, all on mm_2; used by WF_102 and WF_108). It is included in spec `activities`.

## 3. Per-activity service-time summary (successful instances only)

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | recommended | failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | 30.8172 | 2.6529 | 0.086 | 26.907 | 32.814 | triang (fallback, n<10) | 0 |
| /dm/lower | 4 | 13.9337 | 0.1061 | 0.008 | 13.814 | 14.029 | triang (fallback, n<10) | 0 |
| /hbw/get_empty_bucket | 15 | 39.4026 | 5.1100 | 0.130 | 33.594 | 51.719 | empirical_quantiles | 0 |
| /hbw/store | 14 | 37.7296 | 2.7976 | 0.074 | 33.768 | 42.229 | empirical_quantiles | 0 |
| /hbw/store_empty_bucket | 35 | 36.8164 | 5.95* | 0.16* | 9.298 | 44.344 | empirical_quantiles (pooled) | 0.0541 (2/37) |
| /hbw/unload | 36 | 39.8734 | 5.7461 | 0.144 | 32.531 | 52.357 | **triang** (parametric, KS p=0.48) | 0.0526 (2/38) |
| /hw/human_review | 24 | 20.9192 | 29.9365 | 1.431 | 0.109 | 98.143 | empirical_quantiles | 0 |
| /mm/deburr | 25 | 14.3934 | 0.66* | 0.046* | 13.843 | 16.45 | empirical_quantiles (pooled) | 0 |
| /mm/drill | 7 | 11.1264 | 5.4634 | 0.491 | 5.281 | 15.657 | triang (fallback, n<10) | 0 |
| /mm/mill | 19 | 7.6111 | 3.94* | 0.52* | 4.906 | 14.656 | empirical_quantiles (pooled) | 0 |
| /mm/transport_from_to | 3 | 15.6717 | 6.0* | 0.38* | 11.751 | 23.046 | triang (fallback, n<10) | 0 |
| /ov/burn | 33 | 34.1506 | 33.8311 | 0.991 | 9.250 | 218.688 | empirical_quantiles (pooled) | 0 |
| /ov/temper | 14 | 52.6866 | 1.2846 | 0.024 | 50.921 | 54.359 | empirical_quantiles | 0 |
| /pm/punch_gill | 3 | 27.7503 | 0.4632 | 0.017 | 27.453 | 28.284 | triang (fallback, n<10) | 0 |
| /pm/punch_recesses | 5 | 23.3470 | 0.1832 | 0.008 | 23.157 | 23.609 | triang (fallback, n<10) | 0 |
| /pm/punch_ribbing | 5 | 24.7464 | 3.7033 | 0.150 | 22.828 | 31.360 | triang (fallback, n<10) | 0 |
| /sm/sort | 16 | 14.1144 | 5.55* | 0.39* | 8.728 | 47.391 | empirical_quantiles (pooled) | 0 |
| /sm/transport | 21 | 19.8682 | 6.94* | 0.35* | 14.093 | 44.468 | empirical_quantiles (pooled) | 0 |
| /vgr/pick_up_and_transport | 126 | 37.9448 | 11.20* | 0.295* | 11.030 | 55.312 | empirical_quantiles (pooled) | 0.0079 (1/127) |
| /wt/pick_up_and_transport | 37 | 27.4511 | 1.62* | 0.059* | 25.917 | 29.852 | empirical_quantiles (pooled) | 0.0976 (4/41) |

\* std/CV derived from the two resource cells (pooled variance); all other values verbatim from `fit_activity_durations`.
N = successful instances used for the fit (failures excluded; 6 zero-duration /hw/human_review instances excluded by the fitter's min-duration>0 default, so hw_1 is fitted on n=24 of 30).

Only **/hbw/unload** passed the parametric gate (triang, c=1e-06, loc=32.531, scale=22.095; bootstrap KS p=0.48). All other cells use the empirical quantile table or the triangular fallback, per the gate.

## 4. Multi-machine activities — per-resource comparison (9 activities, 16 cells)

| Activity | Resource | n | mean (s) | std (s) | min–max (s) |
|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | vgr_1 | 84 | 36.5033 | 13.8229 | 11.030–55.312 |
| | vgr_2 | 42 | 40.8278 | 4.2253 | 31.332–46.188 |
| /hbw/store_empty_bucket | hbw_1 | 1 | 37.295 | — | 37.295 |
| | hbw_2 | 34 | 36.8023 | 5.9504 | 9.298–44.344 |
| /ov/burn | ov_1 | 21 | 26.7901 | 5.2730 | 20.781–37.502 |
| | ov_2 | 12 | 47.0314 | 54.7230 | 9.250–218.688 |
| /wt/pick_up_and_transport | wt_1 | 23 | 26.2049 | 0.5942 | 25.917–28.887 |
| | wt_2 | 14 | 29.4984 | 0.1275 | 29.329–29.852 |
| /mm/deburr | mm_1 | 21 | 14.4074 | 0.6657 | 13.843–16.450 |
| | mm_2 | 4 | 14.3200 | 0.1217 | 14.233–14.500 |
| /mm/mill | mm_1 | 15 | 5.8001 | 2.2975 | 4.906–14.048 |
| | mm_2 | 4 | 14.4020 | 0.2067 | 14.219–14.656 |
| /mm/transport_from_to | mm_1 | 1 | 23.046 | — | 23.046 |
| | mm_2 | 2 | 11.9845 | 0.3302 | 11.751–12.218 |
| /sm/transport | sm_1 | 13 | 23.1979 | 7.4290 | 18.078–44.468 |
| | sm_2 | 8 | 14.4574 | 0.2529 | 14.093–14.829 |
| /sm/sort | sm_1 | 10 | 16.9230 | 11.1529 | 10.775–47.391 |
| | sm_2 | 6 | 9.4335 | 0.7805 | 8.728–10.375 |

**Decision (documented in spec `assumptions`):**
- **Per-resource distributions written** (`duration_by_resource`) for the 5 activities where the machines clearly differ and both cells have n ≥ 5: **/vgr/pick_up_and_transport** (vgr_1 36.5 s vs vgr_2 40.8 s; vgr_1 also has a low-time mode 11–21 s), **/wt/pick_up_and_transport** (wt_1 26.2 s vs wt_2 29.5 s), **/ov/burn** (ov_1 26.8 s vs ov_2 47.0 s), **/sm/transport** (sm_1 23.2 s vs sm_2 14.5 s), **/sm/sort** (sm_1 16.9 s vs sm_2 9.4 s). The pooled activity-level distribution is kept as fallback.
- **Pooled to activity level** (small-sample rule, flagged for the distribution-fitting-agent): /hbw/store_empty_bucket (hbw_1 n=1), /mm/deburr (mm_2 n=4 — machines statistically indistinguishable, 14.41 vs 14.32 s), /mm/mill (mm_2 n=4 — note the 5.8 s vs 14.4 s gap is real but the mm_2 cell is too small to fit; pooled table keeps both modes), /mm/transport_from_to (n=3 total).
- **/ov/burn correction**: the draft's pooled weibull_min was replaced by the pooled empirical quantile table — the two ovens differ strongly (ov_2 mean 47.0 s, CV 1.16, driven by two long burns) and no single parametric family is adequate; per-resource tables are provided.

## 5. Failure probabilities (per attempt; retries are separate instances)

9 failed instances of 461 (1.95%): 7×418 precondition-not-met, 2×401 not-authorised.

| Activity | failed / attempts | p_failure | detail |
|---|---|---|---|
| /wt/pick_up_and_transport | 4 / 41 | 0.0976 | all 4 on wt_1 (4/27 = 0.1481), all 418: MM_1 turntable NFC read precondition (cases WF_104_8 ×2, WF_109_6, WF_1107_7); wt_2: 0/14 |
| /hbw/store_empty_bucket | 2 / 37 | 0.0541 | both on hbw_2 (418: hbw_2 state ≠ ready; cases WF_102_15, WF_104_8) |
| /hbw/unload | 2 / 38 | 0.0526 | both 401: workpiece not in HBW (cases WF_104_9, WF_102_17) |
| /vgr/pick_up_and_transport | 1 / 127 | 0.0079 | vgr_1 1/85 = 0.0118 (418: hw_1 light barrier interrupted, case WF_102_16); vgr_2 0/42 |
| all other 16 activities | 0 | 0 | — |

Per-resource failure probabilities (`failure_probability_by_resource`) are written where both cells have n ≥ 5: /vgr/pick_up_and_transport and /wt/pick_up_and_transport. /hbw/store_empty_bucket and /hbw/unload keep activity-level p_failure (hbw_1 has n=1 for store_empty_bucket). All activities use `on_failure: retry` (retries appear as new instances in the log).

## 6. Outliers (flagged, KEPT — real variability) and data defects

- **/ov/burn | ov_2**: 218.688 s and 121.226 s burns (Tukey far-fence outliers) — kept; long burns are genuine process variability, and the empirical quantile table reproduces them.
- **/hbw/store_empty_bucket | hbw_2**: 9.298 s (far below the 37.3 s median) — kept (no documented defect).
- **/vgr/pick_up_and_transport | vgr_1**: bimodal (11–21 s and 38–55 s modes) — kept; the quantile table preserves both modes.
- **/hw/human_review**: 6 instances with 0.0 s duration (all successful; 30 total − 24 fitted) — excluded from the fit by the fitter's min-duration>0 default (not a documented data-defect removal); hw_1 fitted on n=24.
- **/hbw/unload**: 2 instances with 0.016 s duration are the two 401 failures — excluded as failures (no real processing), not as data defects.
- **No data-defect removals** were applied (`remove_outliers` never used).

## 7. Small-sample cells flagged for the distribution-fitting-agent

| Cell | n | handling |
|---|---|---|
| /mm/transport_from_to (mm_1 n=1, mm_2 n=2) | 3 | pooled, triang fallback |
| /pm/punch_gill | 3 | triang fallback |
| /dm/cylindrical_drill | 4 | triang fallback |
| /dm/lower | 4 | triang fallback |
| /hbw/store_empty_bucket \| hbw_1 | 1 | pooled into activity-level table |
| /mm/deburr \| mm_2 | 4 | pooled (machines indistinguishable) |
| /mm/mill \| mm_2 | 4 | pooled (both modes kept in table) |
| /mm/drill | 7 | triang fallback (single machine) |

## 8. Assumptions (autonomous mode)

1. Service time = `operation_end_time` − `start`-row timestamp; timestamps are ground truth (the 12 inconsistent `complete_service_time` values are ignored).
2. Failed instances excluded from service-time fitting, included in per-attempt failure-probability estimation.
3. Per-activity × resource grouping only for the 9 multi-machine activities (variant routings bind each step to a concrete machine); single-machine activities grouped per activity.
4. Cells with n < 5 pooled to activity level and flagged (table in §7).
5. The 20-vs-19 discrepancy is `/mm/drill` (n=7, mm_2) — included.
6. Waiting times not extracted (queueing via spec queue disciplines).
7. No censored cases; early-exiting cases not excluded.
