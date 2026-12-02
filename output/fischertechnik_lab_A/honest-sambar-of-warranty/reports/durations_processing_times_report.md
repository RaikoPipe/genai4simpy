# Durations & Processing Times Report — Fischertechnik Lab A

## 1. Overview

| Attribute | Value |
|-----------|-------|
| Source | `eventlog_cleaned.parquet` (576 rows, 192 activity instances) |
| Successful instances used | 184 (8 failures excluded) |
| Right-censored cases excluded | 4 (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) |
| Estimation method | Lifecycle timestamps: `complete` − `start` transitions (seconds) |
| Distribution fitting | `fit_activity_durations` (moment/tail gate + bootstrap KS; fallback: empirical quantiles or triangular) |
| Pooling | Identical hardware pooled per activity (ov_1+ov_2, mm_1+mm_2, sm_1+sm_2, wt_1+wt_2, vgr_1+vgr_2) |

## 2. Service Time Statistics per Activity

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|---------|--------------------------|-----------|
| `/vgr/pick_up_and_transport` | 48 | 43.98 | 14.07 | 0.32 | 16.33 | 92.49 | empirical_quantiles | 0.0943 |
| `/hw/human_review` | 14 | 15.46 | 19.43 | 1.26 | 1.29 | 63.08 | empirical_quantiles | 0.0000 |
| `/wt/pick_up_and_transport` | 14 | 31.09 | 2.56 | 0.08 | 26.00 | 35.60 | empirical_quantiles | 0.0000 |
| `/hbw/unload` | 13 | 40.99 | 6.17 | 0.15 | 33.80 | 53.55 | empirical_quantiles | 0.0000 |
| `/hbw/store_empty_bucket` | 11 | 39.97 | 3.64 | 0.09 | 34.18 | 45.90 | empirical_quantiles | 0.1538 |
| `/ov/burn` | 12 | 30.82 | 6.58 | 0.21 | 21.44 | 43.07 | empirical_quantiles | 0.0000 |
| `/hbw/get_empty_bucket` | 11 | 38.84 | 5.40 | 0.14 | 32.04 | 50.01 | empirical_quantiles | 0.0000 |
| `/mm/deburr` | 9 | 16.25 | 1.88 | 0.12 | 14.90 | 20.90 | triang (fallback) | 0.0000 |
| `/sm/transport` | 9 | 20.40 | 3.01 | 0.15 | 15.69 | 25.23 | triang (fallback) | 0.0000 |
| `/mm/mill` | 6 | 9.25 | 3.51 | 0.38 | 6.24 | 15.60 | triang (fallback) | 0.0000 |
| `/sm/sort` | 6 | 52.00 | 95.83 | 1.84 | 9.68 | 246.97 | triang (fallback) | 0.0000 |
| `/ov/temper` | 5 | 53.47 | 1.13 | 0.02 | 52.57 | 55.19 | triang (fallback) | 0.0000 |
| `/mm/drill` | 4 | 15.78 | 6.57 | 0.42 | 6.15 | 22.06 | triang (fallback) | 0.0000 |
| `/hbw/store` | 3 | 38.69 | 3.47 | 0.09 | 35.44 | 42.34 | triang (fallback) | 0.0000 |
| `/dm/cylindrical_drill` | 2 | 25.39 | 2.37 | 0.09 | 23.71 | 27.07 | triang (fallback) | 0.0000 |
| `/dm/lower` | 2 | 15.24 | 0.11 | 0.01 | 15.16 | 15.32 | triang (fallback) | 0.0000 |
| `/mm/transport_from_to` | 2 | 13.69 | 0.30 | 0.02 | 13.48 | 13.90 | triang (fallback) | 0.0000 |
| `/pm/punch_recesses` | 2 | 33.65 | 13.30 | 0.40 | 24.24 | 43.05 | triang (fallback) | 0.0000 |
| `/pm/punch_ribbing` | 2 | 36.82 | 5.79 | 0.16 | 32.73 | 40.91 | triang (fallback) | 0.0000 |
| `/pm/punch_gill` | 1 | 28.27 | 0.00 | — | 28.27 | 28.27 | constant (fallback) | 0.0000 |

## 3. Failure Rates

| Activity | Total Attempts | Failures | Failure Probability |
|----------|---------------|----------|---------------------|
| `/vgr/pick_up_and_transport` | 53 | 5 | 0.0943 |
| `/hbw/store_empty_bucket` | 13 | 2 | 0.1538 |
| All other activities | — | 0 | 0.0000 |

**Notes:**
- 8 total failures across all activities (all HTTP 418 except 1× HTTP 401 on `/hbw/unload`).
- `/hbw/unload` had 1 failure (WF_108_18, HTTP 401) but that case is censored and excluded; the failure is counted in the overall attempt pool.
- All failures are modeled as retryable (`on_failure: "retry"`).

## 4. Resource-Level Observations (Pooling Verification)

### 4.1 VGR Transport (pooled vgr_1 + vgr_2)

| Resource | N | Mean (s) | Std (s) | CV |
|----------|---|----------|---------|-----|
| vgr_1 (subsequent) | 32 | 44.97 | 15.30 | 0.34 |
| vgr_2 (first) | 18 | 41.87 | 3.97 | 0.09 |

vgr_1 shows much higher variability (CV=0.34 vs 0.09) due to diverse downstream destinations. A single pooled distribution is used.

### 4.2 SM Sort (pooled sm_1 + sm_2)

| Resource | N | Mean (s) | Std (s) | CV |
|----------|---|----------|---------|-----|
| sm_1 | 4 | 13.84 | 2.55 | 0.18 |
| sm_2 | 2 | 128.32 | 167.79 | 1.31 |

**WARNING:** sm_2 sort times are dramatically longer (mean 128s vs 14s). With only 2 observations on sm_2, this may reflect a data artifact or genuine process difference. The pooled distribution is heavily influenced by these outliers. Flag for modeling-stage review.

### 4.3 Other Pooled Resources

| Activity | Resource | N | Mean (s) |
|----------|----------|---|----------|
| /ov/burn | ov_1 | 8 | 28.60 |
| /ov/burn | ov_2 | 5 | 35.76 |
| /mm/deburr | mm_1 | 8 | 16.39 |
| /mm/deburr | mm_2 | 1 | 15.15 |
| /mm/mill | mm_1 | 5 | 7.99 |
| /mm/mill | mm_2 | 1 | 15.60 |
| /mm/drill | mm_1 | 1 | 22.06 |
| /mm/drill | mm_2 | 3 | 13.69 |
| /sm/transport | sm_1 | 5 | 22.76 |
| /sm/transport | sm_2 | 4 | 17.44 |
| /wt/pick_up_and_transport | wt_1 | 8 | 30.18 |
| /wt/pick_up_and_transport | wt_2 | 6 | 32.30 |

Most pooled resources show similar means. Notable differences:
- `/ov/burn`: ov_2 mean (35.8s) higher than ov_1 (28.6s) — small N, pooled.
- `/mm/mill`: mm_2 single observation (15.6s) vs mm_1 mean (8.0s) — small N, pooled.

## 5. Sparse Data Activities (≤2 observations)

| Activity | N | Recommendation |
|----------|---|----------------|
| `/pm/punch_gill` | 1 | Constant fallback (28.27s); insufficient for distribution |
| `/dm/cylindrical_drill` | 2 | Triangular fallback; insufficient for parametric fit |
| `/dm/lower` | 2 | Triangular fallback; insufficient for parametric fit |
| `/mm/transport_from_to` | 2 | Triangular fallback; insufficient for parametric fit |
| `/pm/punch_recesses` | 2 | Triangular fallback; insufficient for parametric fit |
| `/pm/punch_ribbing` | 2 | Triangular fallback; insufficient for parametric fit |

These activities are variant-specific and appear only once or twice in the observation window. Consider using planned durations (`planned_operation_time`) as fallback at modeling stage.

## 6. Outliers Flagged (Retained)

No outliers were removed. The following activities show high variability (high CV) that should be preserved in the simulation:

| Activity | CV | Notes |
|----------|-----|-------|
| `/sm/sort` | 1.84 | Driven by 2 very long sm_2 observations (128s, 247s) |
| `/hw/human_review` | 1.26 | Wide range (1.3s–63.1s); likely reflects review complexity |
| `/vgr/pick_up_and_transport` | 0.32 | Driven by vgr_1 variability; max 92.5s |
| `/mm/mill` | 0.38 | Small N, wide range (6.2s–15.6s) |

## 7. Distribution Fitting Summary

| Category | Activities | Method |
|----------|-----------|--------|
| ≥10 obs, parametric passed | `/vgr/pick_up_and_transport` (vgr_1: norm) | Parametric (norm for vgr_1, empirical for pooled) |
| 5–9 obs | `/mm/deburr`, `/sm/transport`, `/mm/mill`, `/sm/sort`, `/ov/temper`, `/ov/burn` | Triangular or empirical quantiles (N < 30) |
| 3–4 obs | `/hbw/store`, `/mm/drill` | Triangular fallback |
| ≤2 obs | 6 activities | Triangular or constant fallback |

**Fitting gate:** No activity reached N ≥ 30 for a trusted parametric fit. The vgr_1 sub-population (N=32) passed the norm fit (KS p=0.22), but the pooled VGR distribution uses empirical quantiles due to the bimodal nature of first vs subsequent transports.
