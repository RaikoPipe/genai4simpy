# Durations / Processing Times Report — fischertechnik_lab_A (luminous-cordial-zebra)

**Phase 4, task E1 — Service (processing) time extraction.**
Data: `work_files/eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases, 9 variants, 20 activities, 15 resources; window T = 3183.2 s).

## 1. Method (binding rules)

- **Duration definition:** `duration = operation_end_time − time:timestamp`, computed on the **`start` row only** of each instance. `complete_service_time` (includes queueing) was never used; `planned_operation_time` is reference only.
- **Sample inclusion:** successful attempts only — **184 success instances** (192 start rows − 8 failed attempts). The 8 failed attempts (7× HTTP 418, 1× HTTP 401) are censored partial attempts: excluded from service-time samples, counted only in per-activity failure rates (E4).
- **Incomplete cases retained:** the 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) contribute **9 valid start rows** to the samples: `/hbw/unload` ×3, `/hbw/store_empty_bucket` ×2, `/vgr/pick_up_and_transport` ×2, `/ov/burn` ×1. Their one failed attempt (WF_108_18 `/hbw/unload`, HTTP 401) is excluded from samples but counted in the failure rate.
- **Pooling:** one sample set per activity, pooling same-class machine pairs with identical hardware: `/ov/burn` (ov_1+ov_2), `/mm/mill`, `/mm/deburr`, `/mm/drill` (mm_1+mm_2), `/sm/sort`, `/sm/transport` (sm_1+sm_2), `/wt/pick_up_and_transport` (wt_1+wt_2). Single-machine activities kept as-is. **No pooling across different activities.**
- **`/vgr/pick_up_and_transport`:** ONE pooled transport-time distribution across vgr_1 and vgr_2 (identical hardware). **Flagged for revisit at the modeling stage** — transport time may depend on route length (start/end positions); a single pooled distribution is a deliberate simplification.
- **Fitting:** `fit_activity_durations(group_by='activity', include_failures=False, exclude_case_ids=[])` — gate: parametric fit only if it passes moment/tail gate + bootstrap KS; else empirical quantile table; else triangular for n < 10 (constant for n = 1). All groups here are n < 30, so no parametric distribution was recommended; every group uses the bounded empirical fallback (quantile table or triangular/constant).
- **Outliers:** detected (Tukey far fences, k = 3) and **kept** — long service times are real variability the simulation must reproduce. No data-defect removals were applied.

## 2. Per-activity service-time summary (184 success samples, seconds)

| Activity | N | mean | std | CV | min | max | recommended | failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 23.992 | 2.861 | 0.119 | 21.969 | 26.015 | triang (c=0.5, loc=21.969, scale=4.046) | 0.0 |
| /dm/lower | 2 | 14.008 | 0.188 | 0.013 | 13.875 | 14.141 | triang (c=0.5, loc=13.875, scale=0.266) | 0.0 |
| /hbw/get_empty_bucket | 11 | 37.062 | 5.038 | 0.136 | 30.797 | 48.594 | empirical_quantiles | 0.0 |
| /hbw/store | 3 | 37.985 | 3.951 | 0.104 | 34.641 | 42.344 | triang (c=0.30222, loc=34.641, scale=7.703) | 0.0 |
| /hbw/store_empty_bucket | 13 | 39.429 | 3.852 | 0.098 | 32.641 | 44.867 | empirical_quantiles | 0.1333 (2/15) |
| /hbw/unload | 16 | 39.292 | 5.798 | 0.148 | 32.735 | 52.248 | empirical_quantiles | 0.0588 (1/17) |
| /hw/human_review | 14 | 13.996 | 19.210 | 1.373 | 0.438 | 62.250 | empirical_quantiles | 0.0 |
| /mm/deburr | 9 | 14.463 | 0.361 | 0.025 | 14.046 | 15.047 | triang (c=0.35964, loc=14.046, scale=1.001) | 0.0 |
| /mm/drill | 4 | 14.441 | 6.570 | 0.455 | 5.281 | 20.906 | triang (c=0.672512, loc=5.281, scale=15.625) | 0.0 |
| /mm/mill | 6 | 6.672 | 3.805 | 0.570 | 5.047 | 14.437 | triang (c=0.005911, loc=5.047, scale=9.39) | 0.0 |
| /mm/transport_from_to | 2 | 12.868 | 0.387 | 0.030 | 12.594 | 13.141 | triang (c=0.5, loc=12.594, scale=0.547) | 0.0 |
| /ov/burn | 13 | 30.145 | 6.665 | 0.221 | 21.422 | 41.782 | empirical_quantiles | 0.0 |
| /ov/temper | 5 | 51.537 | 0.056 | 0.001 | 51.453 | 51.610 | triang (c=0.592357, loc=51.453, scale=0.157) | 0.0 |
| /pm/punch_gill | 1 | 27.484 | — | — | 27.484 | 27.484 | constant (27.484) | 0.0 |
| /pm/punch_recesses | 2 | 23.641 | 0.265 | 0.011 | 23.453 | 23.828 | triang (c=0.5, loc=23.453, scale=0.375) | 0.0 |
| /pm/punch_ribbing | 2 | 27.391 | 5.414 | 0.198 | 23.562 | 31.219 | triang (c=0.5, loc=23.562, scale=7.657) | 0.0 |
| /sm/sort | 6 | 50.146 | 95.827 | 1.911 | 8.360 | 245.700 | triang (c=0.015929, loc=8.36, scale=237.34) | 0.0 |
| /sm/transport | 9 | 17.523 | 3.011 | 0.172 | 14.390 | 21.578 | triang (c=0.537006, loc=14.39, scale=7.188) | 0.0 |
| /vgr/pick_up_and_transport | 50 | 41.965 | 12.795 | 0.305 | 13.109 | 88.375 | empirical_quantiles | 0.0909 (5/55) |
| /wt/pick_up_and_transport | 14 | 27.377 | 1.546 | 0.057 | 25.906 | 29.235 | empirical_quantiles | 0.0 |

Notes:
- `empirical_quantiles` = inverse-CDF sampling from the 21-point empirical quantile table (kept verbatim in the spec); it preserves the observed mean, spread and range exactly.
- `triang` = bounded empirical fallback triangular(min, median, max) for n < 10; its theoretical mean is approximate (e.g. /mm/mill 8.20 vs empirical 6.67; /sm/sort 88.73 vs 50.15) — the spec `mean` field carries the empirical mean.
- Failure p = failed attempts / total attempts per activity (HTTP 418 + 401 unified as one retryable mechanism; `on_failure: retry`). 8 failures total: /vgr ×5, /hbw/store_empty_bucket ×2, /hbw/unload ×1. Rates are indicative only (small n).

## 3. Flagged outliers (kept, not removed)

Tukey far fences (k = 3) on the 184 success samples:

| Activity | Flagged value(s) | Comment |
|---|---|---|
| /sm/sort | 245.7 s | single long sort; drives CV 1.91 — kept (real variability) |
| /hw/human_review | 62.25 s | long human wait; kept |
| /vgr/pick_up_and_transport | 88.375 s | long transport; kept |
| /mm/mill | 14.437 s | kept |
| /hbw/get_empty_bucket | 30.797, 43.624, 48.594 s | kept |
| /ov/temper | 51.453, 51.610 s | degenerate IQR = 0 (near-constant process); fence artefact, kept |

No data-defect removals: no near-zero or negative durations among the 184 success samples (min 0.438 s, /hw/human_review). The one 0.0157 s start row (WF_108_18 `/hbw/unload`) is a **failed** attempt (HTTP 401) and is excluded from samples by the success-only rule, not by outlier removal.

## 4. Low-confidence groups (flagged, no cross-activity pooling)

n ≤ 2 after pooling: **/pm/punch_gill (n=1), /pm/punch_recesses (n=2), /pm/punch_ribbing (n=2), /dm/lower (n=2), /dm/cylindrical_drill (n=2), /mm/transport_from_to (n=2)**; /ov/temper (n=5) also small. Fits are low-confidence; consider longer observation before finalizing.

## 5. Spec written

`simulation_spec.json` → `activities` (20 entries, durations + failure probabilities, `on_failure: retry`, source `fit_activity_durations`) and `assumptions` (duration definition, pooling rules, VGR single-distribution flag, low-n flags, outlier policy).
