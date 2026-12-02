# Durations & Processing Times Report (Phase 4)

**Data:** `eventlog_cleaned.parquet` — 461 `start` rows (452 successful, 9 failed).
**Actual service time** = `operation_end_time` − `time:timestamp` on `start` rows only (queueing time excluded by construction).
**Fit set:** 452 successful instances only; the 9 failed instances are excluded from service-time fits and used only for failure probabilities and retry delays.
**Planned durations** (`planned_operation_time` parsed to seconds) are extracted as a **separate** parameter set (`planned_duration` in the spec) for comparison/validation — never mixed with actuals.

## 1. Resource split decisions (two-sample tests on successes)

| Activity | Resource A (n, mean s) | Resource B (n, mean s) | Welch p | MWU p | Cohen's d | Decision |
|---|---|---|---|---|---|---|
| /wt/pick_up_and_transport | wt_1 (23, 26.20) | wt_2 (14, 29.50) | <0.0001 | <0.0001 | −7.67 | **SPLIT** |
| /vgr/pick_up_and_transport | vgr_1 (84, 36.50) | vgr_2 (42, 40.83) | 0.0097 | 0.0097 | −0.42 | **SPLIT** (vgr_1 multimodal ~11–21 s & ~38–55 s; vgr_2 tight ~31–46 s) |
| /sm/sort | sm_1 (10, 16.92) | sm_2 (6, 9.43) | 0.063 | 0.0014 | 0.95 | **SPLIT** (rank test + large effect size) |
| /sm/transport | sm_1 (13, 23.20) | sm_2 (8, 14.46) | 0.0011 | 0.0011 | 1.66 | **SPLIT** |
| /ov/burn | ov_1 (19, 33.9) | ov_2 (14, 34.5) | n.s. | n.s. | ≈0 | POOL |
| /mm/deburr | mm_1 (15, 14.4) | mm_2 (10, 14.4) | n.s. | n.s. | ≈0 | POOL |
| /hbw/store_empty_bucket | hbw_1 (1) | hbw_2 (34) | — | — | — | POOL (hbw_1 n=1 < 10, low-n rule) |
| /mm/mill | mm_1 (15) | mm_2 (4) | — | — | — | POOL (mm_2 n=4 < 10, low-n rule) |
| /mm/transport_from_to | n=3 total | — | — | — | — | POOL (low n) |

Spec schema note: because the spec requires one `duration` per activity, split groups carry the **pooled** distribution in `duration` and the resource-specific distributions in `duration_by_resource` (use the latter when the executing resource is known). Per-resource failure probabilities are in `failure_probability_by_resource` / `failure_counts_by_resource`.

## 2. Actual service times (primary set, successes only)

| Activity (group) | N | mean (s) | std (s) | CV | min (s) | max (s) | Recommended | Failure p |
|---|---|---|---|---|---|---|---|---|
| /hbw/unload (hbw_2) | 36 | 39.87 | 5.75 | 0.14 | 32.53 | 54.63 | triang (c=1e-06, loc=32.531, scale=22.095) | 2/38 = 0.0526 |
| /hbw/store_empty_bucket (pooled) | 35 | 36.82 | 5.86 | 0.16 | 9.30 | 44.34 | empirical quantiles | 2/37 = 0.0541 |
| /hbw/get_empty_bucket (hbw_1) | 15 | 39.40 | 5.11 | 0.13 | 33.59 | 51.72 | empirical quantiles | 0/15 |
| /hbw/store (hbw_1) | 14 | 37.73 | 2.80 | 0.07 | 33.77 | 42.23 | empirical quantiles | 0/14 |
| /hw/human_review (hw_1) | 24 | 20.92 | 29.94 | 1.43 | 0.00 | 98.14 | empirical quantiles (6 zero-duration kept) | 0/30 |
| /ov/burn (pooled ov_1+ov_2) | 33 | 34.15 | 33.83 | 0.99 | 20.78 | 218.69 | weibull_min (c=0.5546, loc=20.781, scale=9.5294), bootstrap KS p=0.48 | 0/33 |
| /ov/temper (ov_1) | 14 | 52.69 | 1.28 | 0.02 | 50.92 | 54.36 | empirical quantiles | 0/14 |
| /wt/pick_up_and_transport — wt_1 | 23 | 26.20 | 0.59 | 0.02 | 25.92 | 28.89 | empirical quantiles | 4/27 = 0.1481 |
| /wt/pick_up_and_transport — wt_2 | 14 | 29.50 | 0.13 | 0.004 | 29.33 | 29.85 | empirical quantiles | 0/14 |
| /vgr/pick_up_and_transport — vgr_1 | 84 | 36.50 | 13.82 | 0.38 | 11.03 | 55.31 | empirical quantiles | 1/85 = 0.0118 |
| /vgr/pick_up_and_transport — vgr_2 | 42 | 40.83 | 4.23 | 0.10 | 31.33 | 46.19 | empirical quantiles | 0/42 |
| /mm/mill (pooled) | 19 | 7.61 | 4.13 | 0.54 | 4.91 | 14.66 | empirical quantiles | 0/19 |
| /mm/deburr (pooled) | 25 | 14.39 | 0.61 | 0.04 | 13.84 | 16.45 | empirical quantiles | 0/25 |
| /mm/drill (mm_2) | 7 | 11.13 | 5.46 | 0.49 | 5.28 | 15.66 | triang (low-n fallback) | 0/7 |
| /mm/transport_from_to (pooled) | 3 | 15.67 | 6.39 | 0.41 | 11.75 | 23.05 | triang (low-n fallback) | 0/3 |
| /sm/sort — sm_1 | 10 | 16.92 | 11.15 | 0.66 | 10.78 | 47.39 | empirical quantiles | 0/10 |
| /sm/sort — sm_2 | 6 | 9.43 | 0.78 | 0.08 | 8.73 | 10.38 | triang (low-n fallback) | 0/6 |
| /sm/transport — sm_1 | 13 | 23.20 | 7.43 | 0.32 | 18.08 | 44.47 | empirical quantiles | 0/13 |
| /sm/transport — sm_2 | 8 | 14.46 | 0.25 | 0.02 | 14.09 | 14.83 | triang (low-n fallback) | 0/8 |
| /pm/punch_gill (pm_1) | 3 | 27.75 | 0.46 | 0.02 | 27.45 | 28.28 | triang (low-n fallback) | 0/3 |
| /pm/punch_recesses (pm_1) | 5 | 23.35 | 0.18 | 0.01 | 23.16 | 23.61 | triang (low-n fallback) | 0/5 |
| /pm/punch_ribbing (pm_1) | 5 | 24.75 | 3.70 | 0.15 | 22.83 | 31.36 | triang (low-n fallback) | 0/5 |
| /dm/lower (dm_2) | 4 | 13.93 | 0.11 | 0.01 | 13.81 | 14.03 | triang (low-n fallback) | 0/4 |
| /dm/cylindrical_drill (dm_2) | 4 | 30.82 | 2.65 | 0.09 | 26.91 | 32.81 | triang (low-n fallback) | 0/4 |

Fitting gate: parametric only where moments/tail/bootstrap-KS passed (only /ov/burn → weibull_min, /hbw/unload → near-constant triang); otherwise empirical quantile tables; triangular(min, median, max) fallback for n < 10.

## 3. Planned durations (separate set, all 461 instances)

| Activity | N | mean (s) | std (s) | min | max | Notes |
|---|---|---|---|---|---|---|
| /hbw/unload | 38 | 52.0 | 0.0 | 52 | 52 | constant |
| /hbw/store_empty_bucket | 37 | 46.97 | 0.16 | 46 | 47 | 36×46 s, 1×47 s |
| /hbw/get_empty_bucket | 15 | 46.0 | 0.0 | 46 | 46 | constant |
| /hbw/store | 14 | 46.0 | 0.0 | 46 | 46 | constant |
| /hw/human_review | 30 | 102.0 | 0.0 | 102 | 102 | constant |
| /ov/burn | 33 | 222.0 | 0.0 | 222 | 222 | constant |
| /ov/temper | 14 | 56.0 | 0.0 | 56 | 56 | constant |
| /wt/pick_up_and_transport | 41 | 23.54 | 2.72 | 22 | 27 | wt_1=22 s (n=27), wt_2=27 s (n=14) |
| /vgr/pick_up_and_transport | 127 | 36.59 | 10.62 | 15 | 47 | vgr_1 mean 35.72 (n=85), vgr_2 mean 38.0 (n=42) |
| /mm/mill | 19 | 7.37 | 4.07 | 5 | 14 | 15×5 s, 4×14 s |
| /mm/deburr | 25 | 14.16 | 0.37 | 14 | 15 | 23×14 s, 2×15 s |
| /mm/drill | 7 | 17.71 | 5.35 | 12 | 22 | 6×12 s, 1×22 s |
| /mm/transport_from_to | 3 | 12.0 | 0.0 | 12 | 12 | constant |
| /sm/sort | 16 | 11.62 | 0.50 | 11 | 12 | 14×11 s, 2×12 s |
| /sm/transport | 21 | 16.86 | 1.49 | 15 | 18 | 19×15 s, 2×18 s |
| /pm/punch_gill | 3 | 35.0 | 0.0 | 35 | 35 | constant |
| /pm/punch_recesses | 5 | 39.0 | 0.0 | 39 | 39 | constant |
| /pm/punch_ribbing | 5 | 39.0 | 0.0 | 39 | 39 | constant |
| /dm/lower | 4 | 14.0 | 0.0 | 14 | 14 | constant |
| /dm/cylindrical_drill | 4 | 47.0 | 0.0 | 47 | 47 | constant |

Actuals are systematically shorter than planned for most activities (e.g. /ov/burn 34.2 s vs 222 s; /hw/human_review 20.9 s vs 102 s; /hbw/unload 39.9 s vs 52 s) — the planned set is useful for validation only.

## 4. Retry delays (pooled, LOW N — flagged)

Retry delay = retry start time − failure time (`operation_end_time` of the failed instance's `start` row), for failures retried on the **same resource** (same case, activity, resource, later start row).

| Case | Activity | Resource | Delay (s) |
|---|---|---|---|
| WF_102_14 | /wt/pick_up_and_transport | wt_1 | 43.0 |
| WF_102_18 | /wt/pick_up_and_transport | wt_1 | 58.7 |
| WF_104_7 | /wt/pick_up_and_transport | wt_1 | 71.2 |
| WF_104_10 | /wt/pick_up_and_transport | wt_1 | 103.6 |

Pooled sample: **n = 4** (mean 61.83 s, std 28.13 s, range 43.0–103.6 s) → empirical quantile table in spec `retry_delay`. **Low-n flag:** n=4 is far too small for a reliable distribution; treat as indicative only. All 4 observed delays occur on wt_1.

**Assumption (noted per autonomous mode):** the task expected ≈6 retried failures (3 unretried: WF_102_16, WF_102_17, WF_104_9). Under the strict same-resource matching rule, only **4** failures have a later start row on the same resource; the other 5 failures (WF_102_15, WF_102_16, WF_102_17, WF_104_8, WF_104_9) have no same-resource retry and contribute only to failure probability. The 3 named unretried failures are confirmed unretried; WF_102_15 and WF_104_8 additionally have no same-resource retry (their re-execution, if any, is on a different resource and is not counted as a same-resource retry delay).

## 5. Failure probabilities (failed / total instances)

| Activity (group) | Failed / Total | p | Small-sample caveat |
|---|---|---|---|
| /hbw/unload | 2/38 | 0.0526 | 95% CI ≈ 0.01–0.15 |
| /hbw/store_empty_bucket | 2/37 | 0.0541 | 95% CI ≈ 0.01–0.15 |
| /wt/pick_up_and_transport (pooled) | 4/41 | 0.0976 | 95% CI ≈ 0.04–0.25 |
| — wt_1 | 4/27 | 0.1481 | 95% CI ≈ 0.06–0.31 |
| — wt_2 | 0/14 | 0.0 | upper 95% bound ≈ 0.21 |
| /vgr/pick_up_and_transport (pooled) | 1/127 | 0.0079 | 95% CI ≈ 0.001–0.03 |
| — vgr_1 | 1/85 | 0.0118 | 95% CI ≈ 0.002–0.05 |
| — vgr_2 | 0/42 | 0.0 | upper 95% bound ≈ 0.08 |
| all other 12 activities | 0 each | 0.0 | upper 95% bounds 0.08–0.78 (n=3–30) |

`on_failure = "retry"` for all activities (every observed failure that was retried was retried on the same resource).

## 6. Outliers & data quality

- **Kept (real variability, no removals performed):**
  - /ov/burn max **218.688 s** (Tukey far-fence outlier; weibull_min fit still passed bootstrap KS p=0.48).
  - /hw/human_review max **98.143 s** and **6 zero-duration instances** (kept; the empirical quantile table preserves both the zeros and the long tail).
  - /hbw/store_empty_bucket min **9.298 s** (kept).
- **No data-defect removals** were made (`remove_outliers` never used); no documented sensor/log defect was found.
- Low-n groups (n<10) use the triangular fallback and are flagged in the spec `source` fields.
