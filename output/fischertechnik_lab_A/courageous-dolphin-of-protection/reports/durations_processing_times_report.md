# Durations / Processing Times Report — Extraction A (Phase 4)

**Data:** `work_files/eventlog_cleaned.parquet` (576 rows; 192 activity instances × 3 lifecycle rows; 18 cases; 20 activities; 15 resources). Window 2021-07-06 15:08:27.9 → 16:01:31.1 UTC.
**Mandate:** extraction_plan_report.md §2. **Spec written:** `simulation_spec.json` → sections `activities` (20 entries) and `assumptions`.

## 1. Method

- **Service duration** = `operation_end_time − time:timestamp` on the **start row only** (192/192 start rows; 0 negative, 0 zero). `complete_service_time` (includes queueing) was never used.
- **Fits:** successful attempts only (184 of 192). Failed attempts (8) excluded from fits; reported as time-to-failure diagnostics (§4).
- **Pooling:** per activity, pooling only machine pairs performing the same activity on identical hardware (vgr_1+vgr_2, ov_1+ov_2, mm_1+mm_2, sm_1+sm_2, wt_1+wt_2). No cross-activity pooling.
- **Incomplete cases retained:** WF_104_21, WF_108_18, WF_109_16, WF_1107_17 are **retained** for duration statistics per binding rules (all their lifecycle rows are complete). This overrides the default exclusion of `initial_state.excluded_from_estimation` for this extraction (recorded in spec `assumptions`).
- **Fitting gate** (`fit_activity_durations`, min_parametric_n=30): parametric only if moment/tail gate + bootstrap KS pass; else empirical quantile table; else triangular(min, median, max) for n<10; constant for n=1. No activity reached n≥30, so all recommendations are bounded empirical fallbacks — appropriate for small n and conservative.
- **Outliers:** Tukey far fences (k=3) used for detection only; **all flagged values kept** (no documented data-quality defect). Waiting times not extracted (queueing is emergent).

## 2. Per-activity service-time summary (successful attempts)

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | Recommended | failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 23.992 | 2.861 | 0.119 | 21.969 | 26.015 | triang(c=0.5, loc=21.969, scale=4.046) | 0 |
| /dm/lower | 2 | 14.008 | 0.188 | 0.013 | 13.875 | 14.141 | triang(c=0.5, loc=13.875, scale=0.266) | 0 |
| /hbw/get_empty_bucket | 11 | 37.062 | 5.038 | 0.136 | 30.797 | 48.594 | empirical_quantiles | 0 |
| /hbw/store | 3 | 37.985 | 3.951 | 0.104 | 34.641 | 42.344 | triang(c=0.302, loc=34.641, scale=7.703) | 0 |
| /hbw/store_empty_bucket | 13 | 39.429 | 3.852 | 0.098 | 32.641 | 44.867 | empirical_quantiles | 0.1333 (2/15) |
| /hbw/unload | 16 | 39.292 | 5.798 | 0.148 | 32.735 | 52.248 | empirical_quantiles | 0.0588 (1/17) |
| /hw/human_review | 14 | 13.996 | 19.210 | 1.373 | 0.438 | 62.250 | empirical_quantiles | 0 |
| /mm/deburr | 9 | 14.463 | 0.361 | 0.025 | 14.046 | 15.047 | triang(c=0.360, loc=14.046, scale=1.001) | 0 |
| /mm/drill | 4 | 14.441 | 6.570 | 0.455 | 5.281 | 20.906 | triang(c=0.673, loc=5.281, scale=15.625) | 0 |
| /mm/mill | 6 | 6.672 | 3.805 | 0.570 | 5.047 | 14.437 | triang(c=0.006, loc=5.047, scale=9.39) | 0 |
| /mm/transport_from_to | 2 | 12.868 | 0.387 | 0.030 | 12.594 | 13.141 | triang(c=0.5, loc=12.594, scale=0.547) | 0 |
| /ov/burn | 13 | 30.144 | 6.665 | 0.221 | 21.422 | 41.782 | empirical_quantiles | 0 |
| /ov/temper | 5 | 51.537 | 0.056 | 0.001 | 51.453 | 51.610 | triang(c=0.592, loc=51.453, scale=0.157) | 0 |
| /pm/punch_gill | 1 | 27.484 | — | — | 27.484 | 27.484 | constant(27.484) | 0 |
| /pm/punch_recesses | 2 | 23.641 | 0.265 | 0.011 | 23.453 | 23.828 | triang(c=0.5, loc=23.453, scale=0.375) | 0 |
| /pm/punch_ribbing | 2 | 27.391 | 5.414 | 0.198 | 23.562 | 31.219 | triang(c=0.5, loc=23.562, scale=7.657) | 0 |
| /sm/sort | 6 | 50.146 | 95.827 | 1.911 | 8.360 | 245.700 | triang(c=0.016, loc=8.36, scale=237.34) | 0 |
| /sm/transport | 9 | 17.523 | 3.011 | 0.172 | 14.390 | 21.578 | triang(c=0.537, loc=14.39, scale=7.188) | 0 |
| /vgr/pick_up_and_transport | 50 | 41.965 | 12.795 | 0.305 | 13.109 | 88.375 | empirical_quantiles (pooled vgr_1+vgr_2) | 0.0909 (5/55) |
| /wt/pick_up_and_transport | 14 | 27.377 | 1.546 | 0.056 | 25.906 | 29.235 | empirical_quantiles | 0 |

Notes:
- **/vgr/pick_up_and_transport:** one single pooled distribution per binding context (55 attempts, 50 successful). No parametric fit passed the gate (norm/lognorm/gamma all rejected by bootstrap KS, p≈0.01); empirical quantile table used.
- **/hw/human_review** (CV 1.37) and **/sm/sort** (CV 1.91) are highly variable; the quantile/triangular fallbacks preserve the observed spread. /sm/sort's mean (50.1 s) is dominated by one 245.7 s observation — see §3.
- **Small-n confidence:** n=1 (/pm/punch_gill) → constant, no variability estimate; n=2–4 → triangular on (min, median, max), low confidence, revisit with more data; n≥5 → moderate confidence; n≥10 → quantile table, good confidence.

## 3. Flagged outliers (Tukey far fence k=3) — all KEPT

| Activity | event_id | resource | duration (s) | Note |
|---|---|---|---|---|
| /sm/sort | 2542 | sm_2 | 245.700 | dominates /sm/sort mean; kept (real variability) |
| /vgr/pick_up_and_transport | 2496 | vgr_1 | 88.375 | kept |
| /mm/mill | 2487 | mm_2 | 14.437 | mm_2's only mill observation; kept |
| /hw/human_review | 2462 | hw_1 | 62.250 | kept |
| /hbw/get_empty_bucket | 2465 / 2594 / 2523 | hbw_1 | 48.594 / 43.624 / 30.797 | kept |
| /ov/temper | 2482 / 2560 | ov_1 | 51.610 / 51.453 | fence artifact of near-constant data; kept |

**No data-defect removals** were made: no flagged value has a documented data-quality defect (no sensor glitch, no negative/zero duration).

## 4. Failure / retry diagnostics

8 failed attempts (7× HTTP 418 precondition, 1× HTTP 401 auth), all retryable, unified as one failure class. Spans below are **time-to-failure** (excluded from fits):

| event_id | case | activity | resource | code | time-to-failure (s) | retry observed? |
|---|---|---|---|---|---|---|
| 2473 | WF_103_29 | /hbw/store_empty_bucket | hbw_2 | 418 | 65.141 | no (case proceeded without re-attempt) |
| 2513 | WF_103_29 | /vgr/pick_up_and_transport | vgr_1 | 418 | 20.687 | yes (2475, 2499) |
| 2536 | WF_104_20 | /vgr/pick_up_and_transport | vgr_1 | 418 | 21.672 | yes (2508, 2528) |
| 2541 | WF_1106_21 | /vgr/pick_up_and_transport | vgr_1 | 418 | 40.175 | yes (2537) |
| 2575 | WF_105_22 | /hbw/store_empty_bucket | hbw_2 | 418 | 38.563 | no |
| 2587 | WF_109_15 | /vgr/pick_up_and_transport | vgr_1 | 418 | 20.813 | yes (2554, 2577) |
| 2604 | WF_103_30 | /vgr/pick_up_and_transport | vgr_1 | 418 | 19.578 | yes (2570, 2597) |
| 2645 | WF_108_18 | /hbw/unload | hbw_2 | 401 | 0.016 | no (case incomplete — no workpiece in HBW) |

Per-activity failure rates (failed/total attempts): **/hbw/store_empty_bucket 2/15 = 0.1333**, **/hbw/unload 1/17 = 0.0588**, **/vgr/pick_up_and_transport 5/55 = 0.0909**; all other activities 0. All 5 /vgr failures occurred on vgr_1 (precondition: hbw_1 light barrier / NFC business_key not satisfied) — consistent with vgr_1 picking up from the hbw_1 waiting platform. Successful retries are new event_ids and enter the fit as normal observations.

## 5. VGR per-resource diagnostic (flagged for revisit at modeling stage)

Pooled (binding): n=50, mean 41.965 s, std 12.795 s.

| Split | n | mean (s) | std (s) | min (s) | max (s) |
|---|---|---|---|---|---|
| vgr_1 | 32 | 42.644 | 15.806 | 13.109 | 88.375 |
| vgr_2 | 18 | 40.759 | 3.729 | 35.734 | 45.297 |
| first transport (all vgr_2) | 16 | 40.424 | 3.832 | 35.734 | 45.297 |
| subsequent (32× vgr_1, 2× vgr_2) | 34 | 42.690 | 15.321 | 13.109 | 88.375 |

vgr_2 transports are tight (35.7–45.3 s); vgr_1 is far more variable (13.1–88.4 s), including the 88.4 s outlier and the 5 failed attempts. Means are close (42.6 vs 40.8 s), so the single pooled distribution is defensible, but the variance split is large — **flagged for revisit at the modeling stage** (candidate: resource-specific or first-vs-subsequent distributions).

## 6. Other per-resource diagnostics (pooled fits retained per plan)

- **/ov/burn:** ov_1 n=8 mean 27.20 s vs ov_2 n=5 mean 34.85 s. Likely driven by workpiece size (ov_2 serves the larger-burn variants), not by the machine; pooled fit retained.
- **/sm/transport:** sm_1 n=5 mean 19.92 s vs sm_2 n=4 mean 14.53 s — a real ~5 s gap; pooled fit retained, noted for modeling stage.
- **/wt/pick_up_and_transport:** wt_1 n=8 mean 26.09 s vs wt_2 n=6 mean 29.09 s — small gap, pooled fit fine.
- **/mm/mill:** mm_1 n=5 mean 5.12 s (tight) vs mm_2 n=1 14.437 s — single mm_2 observation inflates the pooled mean (6.67 s); low confidence, revisit with more data.
- **/mm/drill:** mm_1 n=1 (20.906 s) vs mm_2 n=3 (mean 12.29 s); pooled triang retained.
- **/mm/deburr:** mm_1 n=8 mean 14.49 s vs mm_2 n=1 14.24 s — consistent.

## 7. Assumptions (autonomous decisions)

1. Failed attempts excluded from service-time fits (time-to-failure ≠ time-to-completion); reported as diagnostics. Successful retries are normal observations.
2. 418 and 401 unified as one retryable failure class; p_fail = failed/total attempts per activity.
3. The 4 incomplete cases are retained for duration statistics (binding rule), overriding the default `excluded_from_estimation` exclusion for this extraction.
4. 3 of 8 failures (2× /hbw/store_empty_bucket, 1× /hbw/unload) have no observed retry in the window; `on_failure='retry'` is retained for them as a modeling assumption (the 5 /vgr failures do show observed successful retries).
5. Single pooled VGR transport distribution per binding context; per-resource/first-vs-subsequent split kept as diagnostic, flagged for revisit.
6. All Tukey-flagged outliers kept (no documented data defect); no removals.
7. Small-n activities use low-parameter fallbacks (triangular/constant); empirical quantile tables for n≥10.
8. Waiting times not extracted; queueing is emergent.
