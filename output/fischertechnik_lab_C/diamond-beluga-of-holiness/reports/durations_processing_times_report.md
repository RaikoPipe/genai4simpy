# Durations & Processing Times Report — fischertechnik_lab_C

**Data basis:** `eventlog_cleaned.parquet` — 379 activity instances × 3 lifecycle rows (scheduled/start/complete); 37 cases, 21 activities, 15 resources, 9 variants; window 2021-07-01 18:48:23 → 20:19:24 UTC (≈ 91 min).
**Service-time definition:** `operation_end_time − time:timestamp` on the `start` row (pure processing time; queueing excluded by design). No negative durations; 0 left/right-censored instances.
**Fitting gate:** parametric fit only if it passes the moment/tail gate and the bootstrap KS test (min N=30 for parametric); else empirical quantile table; else triangular (N<10). Fits use **successful attempts only**; failed attempts feed the failure probabilities.

---

## 1. Per-activity service times (spec `activities` — pooled per activity)

| Activity | N (fit) | mean (s) | std (s) | CV | min (s) | max (s) | Recommended distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 42.953 | 5.480 | 0.128 | 39.078 | 46.828 | triang (fallback, low conf.) | 0.0 |
| /dm/drill | 4 | 27.129 | 10.935 | 0.403 | 15.812 | 41.954 | triang (fallback, low conf.) | 0.0 |
| /dm/lower | 4 | 13.840 | 0.008 | 0.001 | 13.828 | 13.844 | triang (fallback, low conf.) | 0.0 |
| /hbw/get_empty_bucket | 14 | 38.381 | 4.226 | 0.110 | 32.953 | 48.109 | empirical_quantiles | 0.0 |
| /hbw/store | 13 | 37.200 | 3.437 | 0.092 | 30.734 | 40.188 | empirical_quantiles | 0.0 |
| /hbw/store_empty_bucket | 34 | 37.013 | 3.702 | 0.100 | 31.734 | 44.031 | uniform(loc=31.734, scale=12.297), KS p=0.26 | 0.0 |
| /hbw/unload | 35 | 38.249 | 5.220 | 0.137 | 31.593 | 51.200 | triang (passed gate, KS p=0.27) | **0.0541** (2/37) |
| /hw/human_review | 15 | 46.810 | 54.253 | 1.159 | 0.328 | 185.063 | empirical_quantiles | 0.0 |
| /mm/deburr | 19 | 17.053 | 11.998 | 0.704 | 13.843 | 66.562 | empirical_quantiles | 0.0 |
| /mm/drill | 8 | 13.711 | 9.056 | 0.661 | 5.078 | 32.203 | triang (fallback, low conf.) | 0.0 |
| /mm/mill | 11 | 8.713 | 4.451 | 0.511 | 5.078 | 14.453 | empirical_quantiles | 0.0 |
| /mm/transport_from_to | 3 | 12.349 | 0.130 | 0.011 | 12.203 | 12.453 | triang (fallback, low conf.) | 0.0 |
| /ov/burn | 32 | 30.453 | 6.054 | 0.199 | 21.421 | 41.532 | uniform (passed gate) | 0.0 |
| /ov/temper | 8 | 51.717 | 0.520 | 0.010 | 51.437 | 53.000 | triang (fallback, low conf.) | 0.0 |
| /pm/punch_gill | 4 | 26.559 | 1.809 | 0.068 | 23.859 | 27.688 | triang (fallback, low conf.) | 0.0 |
| /pm/punch_recesses | 2 | 23.751 | 0.111 | 0.005 | 23.672 | 23.829 | triang (fallback, low conf.) | 0.0 |
| /pm/punch_ribbing | 2 | 23.571 | 0.320 | 0.014 | 23.344 | 23.797 | triang (fallback, low conf.) | 0.0 |
| /sm/sort | 13 | 11.775 | 3.347 | 0.284 | 8.578 | 21.266 | empirical_quantiles | 0.0 |
| /sm/transport | 19 | 18.920 | 9.821 | 0.519 | 14.219 | 58.328 | empirical_quantiles | 0.0 |
| /vgr/pick_up_and_transport | 101 | 36.270 | 12.027 | 0.332 | 10.843 | 52.203 | triang (passed gate) | **0.0288** (3/104) |
| /wt/pick_up_and_transport | 29 | 27.715 | 1.692 | 0.061 | 25.812 | 29.531 | empirical_quantiles | 0.0 |

Notes:
- N (fit) excludes failed attempts (see §3) and, for /hw/human_review, the 2 zero-duration instances (see §4). min/max are from the fit sample (successful attempts); the raw minimum for /hbw/unload is 0.031 s (a failed 401 attempt, see §3).
- Overall failure rate: 5/379 = 0.0132.
- `planned_operation_time` is null for all rows in the cleaned log → no nominal-duration sanity check possible.

## 2. Per activity × resource (multi-machine activities)

| Activity | Resource | N | mean (s) | std (s) | CV | min (s) | max (s) | Recommended |
|---|---|---|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | vgr_1 | 65 | 34.228 | 14.227 | 0.416 | 10.843 | 52.203 | empirical_quantiles |
| /vgr/pick_up_and_transport | vgr_2 | 36 | 39.958 | 4.176 | 0.105 | 30.484 | 46.375 | empirical_quantiles |
| /ov/burn | ov_1 | 14 | 27.286 | 5.539 | 0.203 | 21.421 | 36.782 | empirical_quantiles |
| /ov/burn | ov_2 | 18 | 32.917 | 5.357 | 0.163 | 26.437 | 41.532 | empirical_quantiles |
| /mm/deburr | mm_1 | 14 | 18.076 | 13.966 | 0.773 | 13.843 | 66.562 | empirical_quantiles |
| /mm/deburr | mm_2 | 5 | 14.188 | 0.087 | 0.006 | 14.093 | 14.266 | triang (low conf.) |
| /mm/transport_from_to | mm_1 | 1 | 12.391 | 0.000 | — | 12.391 | 12.391 | constant (low conf.) |
| /mm/transport_from_to | mm_2 | 2 | 12.328 | 0.177 | 0.014 | 12.203 | 12.453 | triang (low conf.) |
| /sm/sort | sm_1 | 6 | 12.518 | 0.981 | 0.078 | 10.781 | 13.422 | triang (low conf.) |
| /sm/sort | sm_2 | 7 | 11.138 | 4.536 | 0.407 | 8.578 | 21.266 | triang (low conf.) |
| /sm/transport | sm_1 | 9 | 23.625 | 13.025 | 0.551 | 18.922 | 58.328 | triang (low conf.) |
| /sm/transport | sm_2 | 10 | 14.686 | 0.266 | 0.018 | 14.219 | 14.969 | empirical_quantiles |
| /wt/pick_up_and_transport | wt_1 | 14 | 25.998 | 0.082 | 0.003 | 25.812 | 26.141 | empirical_quantiles |
| /wt/pick_up_and_transport | wt_2 | 15 | 29.318 | 0.127 | 0.004 | 29.094 | 29.531 | empirical_quantiles |
| /mm/mill *(not in plan's 7, but observed on both machines)* | mm_1 | 7 | 5.518 | 0.483 | 0.088 | 5.078 | 6.312 | triang (low conf.) |
| /mm/mill | mm_2 | 4 | 14.305 | 0.206 | 0.014 | 14.016 | 14.453 | triang (low conf.) |

**Resource differences (documented in spec `assumptions`):** clear for /vgr (34.2 vs 40.0 s), /ov/burn (27.3 vs 32.9 s), /mm/deburr (18.1 vs 14.2 s), /sm/transport (23.6 vs 14.7 s), /wt (26.0 vs 29.3 s), /mm/mill (5.5 vs 14.3 s); no material difference for /mm/transport_from_to and /sm/sort. The spec schema keeps one pooled per-activity distribution (both machines share it) — a documented approximation.

## 3. Failures (5 of 379 attempts)

| Instance | Activity | Resource | HTTP code | Time-to-failure (s) |
|---|---|---|---|---|
| a_27720 | /vgr/pick_up_and_transport | vgr_1 | 418 (precondition not met) | 20.891 |
| a_27814 | /hbw/unload | hbw_2 | 401 (not authorised) | 0.047 |
| a_28875 | /vgr/pick_up_and_transport | vgr_1 | 418 | 50.094 |
| a_29921 | /hbw/unload | hbw_2 | 401 | 0.031 |
| a_30545 | /vgr/pick_up_and_transport | vgr_1 | 418 | 48.453 |

- Per-activity failure probabilities (failed / all attempts): **/hbw/unload 2/37 = 0.0541**, **/vgr/pick_up_and_transport 3/104 = 0.0288**; all other activities 0.
- The 401 rejections fail almost instantly (≈0.03–0.05 s); the 418 precondition failures occur mid-operation (20.9–50.1 s).
- Failed attempts are **excluded from the service-time fits** (fits use successful attempts only) and included in the failure-probability denominators. A retry is a new activity instance of the same case → `on_failure: "retry"` in the spec.

## 4. Data-quality handling

- **Excluded from fit (documented defect):** 2 zero-duration /hw/human_review instances — `a_27823` and `a_28778` (0.0 s each, hw_1). Treated as logging artifacts of the human step; the human_review fit uses the remaining n=15. Kept in the raw sample for transparency.
- **Outliers flagged but KEPT (real variability, no removal):** /hw/human_review max 185.063 s (CV 1.16 — human step is highly variable), /mm/deburr max 66.562 s, /sm/transport max 58.328 s, /mm/drill max 32.203 s, /vgr min 10.843 s (vgr_1). No `remove_outliers` applied anywhere.

## 5. Small samples (n < 10) — raw data, low confidence

| Activity | n | Raw service times (s) |
|---|---|---|
| /dm/cylindrical_drill | 2 | 39.078, 46.828 |
| /dm/drill | 4 | 15.812, 23.844, 26.906, 41.954 |
| /dm/lower | 4 | 13.828, 13.843, 13.844, 13.844 |
| /mm/drill | 8 | 5.078, 5.282, 5.312, 14.062, 15.437, 15.453, 16.860, 32.203 |
| /mm/transport_from_to | 3 | 12.203, 12.391, 12.453 |
| /ov/temper | 8 | 51.437, 51.531, 51.531, 51.547, 51.547, 51.563, 51.578, 53.000 |
| /pm/punch_gill | 4 | 23.859, 27.235, 27.453, 27.688 |
| /pm/punch_recesses | 2 | 23.672, 23.829 |
| /pm/punch_ribbing | 2 | 23.344, 23.797 |

These use triangular/constant fallbacks (bounded by observed min/median/max) and should be treated as low-confidence; /dm/lower, /ov/temper, /pm/* are near-constant in the sample.

## 6. Assumptions (mirrored in spec `assumptions`)

1. Zero-duration human_review instances are logging artifacts → excluded from fit.
2. Failed attempts excluded from service-time fits, included in failure-probability estimates; retry = new instance.
3. Pooled per-activity distributions in the spec (schema constraint) despite clear resource differences for 6 multi-machine activities — documented approximation.
4. No per-variant service-time split; variant mix captured by routing.
5. `planned_operation_time` all-null → no nominal sanity check.
6. Long service times kept as real variability.
