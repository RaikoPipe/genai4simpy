# Durations & Processing Times Report — Fischertechnik Lab A

## 1 Methodology

- **Duration formula:** `duration = operation_end_time − time:timestamp(start_row)` (service time only, no queueing).
- **Grouping:** Pooled by activity name (not activity × resource). Identical hardware performing the same activity shares one distribution.
- **Exclusions:**
  - Incomplete cases excluded from all estimation: `WF_104_21`, `WF_108_18`, `WF_109_16`, `WF_1107_17`.
  - Failed attempts (response codes 418/401) excluded from duration estimation but used for failure-rate extraction.
- **Distribution fitting:** Parametric fits (gamma, lognormal, Weibull, exponential) assessed via moment/tail gate and bootstrap KS test. Activities failing the gate receive empirical quantile tables. Activities with N < 10 receive triangular fits. Single observations receive constant.
- **Outlier policy:** Outliers detected (Tukey fences, k=3) but **retained** — they represent real process variability. No data-defect removals were applied.

## 2 Duration Statistics by Activity

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Fit | Failure Rate |
|---|---|---|---|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | 48 | 46.40 | 12.19 | 0.26 | 16.33 | 92.49 | empirical_quantiles | 0.0943 (5/53) |
| `/hw/human_review` | 14 | 15.46 | 19.43 | 1.26 | 1.29 | 63.08 | empirical_quantiles | 0.0000 |
| `/wt/pick_up_and_transport` | 14 | 31.31 | 2.37 | 0.08 | 26.20 | 35.60 | empirical_quantiles | 0.0000 |
| `/hbw/unload` | 13 | 41.33 | 6.43 | 0.16 | 33.80 | 53.55 | empirical_quantiles | 0.0000 |
| `/ov/burn` | 12 | 30.88 | 7.04 | 0.23 | 22.21 | 43.07 | empirical_quantiles | 0.0000 |
| `/hbw/store_empty_bucket` | 11 | 39.97 | 3.50 | 0.09 | 34.18 | 45.90 | empirical_quantiles | 0.1538 (2/13) |
| `/hbw/get_empty_bucket` | 11 | 38.84 | 5.40 | 0.14 | 32.04 | 50.01 | empirical_quantiles | 0.0000 |
| `/mm/deburr` | 9 | 16.25 | 1.84 | 0.11 | 14.90 | 20.90 | triangular | 0.0000 |
| `/sm/transport` | 9 | 20.40 | 3.18 | 0.16 | 15.69 | 25.23 | triangular | 0.0000 |
| `/mm/mill` | 6 | 9.25 | 4.02 | 0.43 | 6.24 | 15.60 | triangular | 0.0000 |
| `/sm/sort` | 6 | 52.00 | 95.55 | 1.84 | 9.68 | 246.97 | triangular | 0.0000 |
| `/ov/temper` | 5 | 53.47 | 1.13 | 0.02 | 52.57 | 55.19 | triangular | 0.0000 |
| `/mm/drill` | 4 | 15.78 | 6.78 | 0.43 | 6.15 | 22.06 | triangular | 0.0000 |
| `/hbw/store` | 3 | 38.70 | 3.48 | 0.09 | 35.44 | 42.37 | triangular | 0.0000 |
| `/dm/cylindrical_drill` | 2 | 25.39 | 2.37 | 0.09 | 23.71 | 27.07 | triangular | 0.0000 |
| `/dm/lower` | 2 | 15.24 | 0.11 | 0.01 | 15.16 | 15.32 | triangular | 0.0000 |
| `/mm/transport_from_to` | 2 | 13.69 | 0.30 | 0.02 | 13.48 | 13.90 | triangular | 0.0000 |
| `/pm/punch_recesses` | 2 | 33.65 | 13.30 | 0.40 | 24.24 | 43.05 | triangular | 0.0000 |
| `/pm/punch_ribbing` | 2 | 36.82 | 5.79 | 0.16 | 32.73 | 40.91 | triangular | 0.0000 |
| `/pm/punch_gill` | 1 | 28.27 | — | — | 28.27 | 28.27 | constant | 0.0000 |

**Total successful observations:** 176
**Total failed observations (excluded from durations):** 7 (within estimation set) + 1 (in excluded case WF_108_18) = 8

## 3 Failure Rate Analysis

8 total failures observed across the full dataset (response codes 418 × 7, 401 × 1). All treated as a unified retry mechanism.

| Activity | Total Attempts | Failed | Failure Rate | Response Codes |
|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | 53 | 5 | 9.43% | 418 |
| `/hbw/store_empty_bucket` | 13 | 2 | 15.38% | 418 |
| `/hbw/unload` | 14 | 1 | 7.14% | 401 (in excluded case) |

**Note:** The `/hbw/unload` failure occurred in excluded case `WF_108_18` and is not included in the estimation set. Within the estimation set, only `/vgr/pick_up_and_transport` (5/53 = 9.43%) and `/hbw/store_empty_bucket` (2/13 = 15.38%) show failures.

All failures are modelled as `on_failure: "retry"` — the failed event is abandoned and a new `event_id` (retry attempt) is created.

## 4 Flagged Outliers (Retained)

The following observations exceed Tukey upper fences (k=3) and are flagged for awareness. They are **retained** as they represent genuine process variability:

| Activity | Outlier Value (s) | Upper Fence (s) | Notes |
|---|---|---|---|
| `/sm/sort` | 246.97 | 28.13 | WF_108_17 on sm_2; 4+ min sort vs ~10-15 s typical. Possible manual intervention or equipment issue. |
| `/hw/human_review` | 63.08 | 61.75 | Near-fence; high CV (1.26) reflects human variability. |
| `/hbw/get_empty_bucket` | 50.01 | 47.89 | Near-fence; within expected range. |
| `/mm/deburr` | 20.90 | 18.88 | Near-fence; low CV overall. |
| `/vgr/pick_up_and_transport` | 92.49 | 84.60 | Near-fence; VGR transport variability. |

## 5 Sparse Data Activities (N ≤ 3)

The following activities have very few observations and are flagged for manual review at the modelling stage:

| Activity | N | Mean (s) | Fit Used | Concern |
|---|---|---|---|---|
| `/pm/punch_gill` | 1 | 28.27 | constant | Single observation; no variability estimate possible. |
| `/dm/cylindrical_drill` | 2 | 25.39 | triangular | Minimal sample; triangular with c=0.5 (symmetric). |
| `/dm/lower` | 2 | 15.24 | triangular | Minimal sample; very low variability observed. |
| `/mm/transport_from_to` | 2 | 13.69 | triangular | WF_1106 only; minimal sample. |
| `/pm/punch_recesses` | 2 | 33.65 | triangular | Minimal sample; moderate variability. |
| `/pm/punch_ribbing` | 2 | 36.82 | triangular | Minimal sample; moderate variability. |
| `/hbw/store` | 3 | 38.70 | triangular | Terminal step; low variability. |

**Recommendation:** Consider pooling functionally similar activities (e.g., all `/pm/*` punching activities) at the modelling stage if domain knowledge supports shared mechanics.

## 6 Assumptions

1. **Pooling by activity name:** Resources performing the same activity (e.g., `ov_1` and `ov_2` for `/ov/burn`) share a single duration distribution. This is justified by identical hardware performing identical operations.
2. **No data-defect removals:** All flagged outliers are retained as genuine variability.
3. **Failure retry semantics:** On failure, the activity is retried with a new `event_id`. No scrap or abandonment occurs.
4. **Right-censored cases excluded:** Incomplete cases (`WF_104_21`, `WF_108_18`, `WF_109_16`, `WF_1107_17`) are excluded entirely to avoid truncation bias.
5. **`burn_workpiece_size` context:** At `/ov/burn` this parameter is categorical (deterministic per variant); at drill activities it is numeric. No duration adjustment by this parameter was applied.
