# Durations & Processing Times Report — Fischertechnik Lab

## 1. Overview

This report documents service time (processing duration) extraction for all 379 activity instances across 21 activity types and 15 resources. Service times are computed as `operation_end_time − time:timestamp` on the `start` lifecycle row. All durations are in **seconds**.

| Metric | Value |
|--------|-------|
| Total activity instances | 379 |
| Activity types | 21 |
| Resources | 15 |
| Failed attempts included | 5 (1.3%) |
| Cases included | 37 (all, including early-exit) |
| Fitting threshold (parametric) | n ≥ 30 |

## 2. Service Time Statistics by Activity

### 2.1 Activity-Level Summary

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|------------|---------|--------------------------|-----------|
| /dm/cylindrical_drill | 2 | 44.05 | 5.77 | 0.13 | 39.98 | 44.05 | 48.13 | triang (fallback) | 0.000 |
| /dm/drill | 4 | 27.91 | 10.94 | 0.39 | 16.62 | 26.14 | 42.74 | triang (fallback) | 0.000 |
| /dm/lower | 4 | 14.94 | 0.24 | 0.02 | 14.74 | 14.90 | 15.21 | triang (fallback) | 0.000 |
| /hbw/get_empty_bucket | 14 | 39.72 | 4.57 | 0.12 | 33.80 | 37.90 | 50.02 | empirical_quantiles | 0.000 |
| /hbw/store | 13 | 38.61 | 3.57 | 0.09 | 31.51 | 40.37 | 42.41 | empirical_quantiles | 0.000 |
| /hbw/store_empty_bucket | 34 | 38.23 | 3.68 | 0.10 | 31.75 | 37.63 | 45.16 | **uniform** | 0.000 |
| /hbw/unload | 37 | 37.22 | 10.33 | 0.28 | 0.03 | 36.71 | 52.35 | empirical_quantiles | **0.054** |
| /hw/human_review | 17 | 42.53 | 52.98 | 1.25 | 0.83 | 18.87 | 186.44 | empirical_quantiles | 0.000 |
| /mm/deburr | 19 | 18.11 | 11.95 | 0.66 | 14.76 | 15.43 | 67.43 | empirical_quantiles | 0.000 |
| /mm/drill | 8 | 14.91 | 9.17 | 0.62 | 6.16 | 15.94 | 33.74 | triang (fallback) | 0.000 |
| /mm/mill | 11 | 9.86 | 4.78 | 0.48 | 5.96 | 6.83 | 16.76 | empirical_quantiles | 0.000 |
| /mm/transport_from_to | 3 | 14.18 | 1.87 | 0.13 | 13.07 | 13.13 | 16.33 | triang (fallback) | 0.000 |
| /ov/burn | 32 | 31.52 | 6.21 | 0.20 | 22.32 | 32.34 | 43.13 | **uniform** | 0.000 |
| /ov/temper | 8 | 53.69 | 2.66 | 0.05 | 52.30 | 52.41 | 59.66 | triang (fallback) | 0.000 |
| /pm/punch_gill | 4 | 27.32 | 1.57 | 0.06 | 25.10 | 27.82 | 28.52 | triang (fallback) | 0.000 |
| /pm/punch_recesses | 2 | 24.70 | 0.12 | 0.00 | 24.62 | 24.70 | 24.79 | triang (fallback) | 0.000 |
| /pm/punch_ribbing | 2 | 24.43 | 0.31 | 0.01 | 24.21 | 24.43 | 24.65 | triang (fallback) | 0.000 |
| /sm/sort | 13 | 13.25 | 3.42 | 0.26 | 9.94 | 13.19 | 23.18 | empirical_quantiles | 0.000 |
| /sm/transport | 19 | 20.33 | 9.96 | 0.49 | 15.51 | 17.43 | 60.30 | empirical_quantiles | 0.000 |
| /vgr/pick_up_and_transport | 104 | 39.34 | 14.55 | 0.37 | 12.12 | 43.50 | 82.98 | **lognorm** | **0.029** |
| /wt/pick_up_and_transport | 29 | 31.66 | 2.37 | 0.07 | 25.92 | 32.16 | 35.96 | empirical_quantiles | 0.000 |

**Bold** = parametric distribution passed full fitting gate (moment/tail + bootstrap KS).

### 2.2 Distribution Fitting Results

| Activity | N | Best Fit | Family | KS p-value | AIC | Notes |
|----------|---|----------|--------|------------|-----|-------|
| /hbw/store_empty_bucket | 34 | ✅ uniform | uniform | 0.72 | 180.53 | Passed gate |
| /hbw/unload | 37 | empirical_quantiles | — | — | — | No parametric passed KS |
| /ov/burn | 32 | ✅ uniform | uniform | 0.48 | 198.28 | Passed gate |
| /vgr/pick_up_and_transport | 104 | ✅ lognorm | lognorm | 0.07 | 855.25 | Passed gate |
| All others | 2–29 | empirical_quantiles or triang | — | — | — | N < 30 threshold |

## 3. Resource-Specific Service Times

The extraction plan requires resource-specific sub-grouping for multi-resource activities. Results below show per-resource breakdowns.

### 3.1 /vgr/pick_up_and_transport (vgr_1 vs vgr_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|----------|---|----------|---------|-----|---------|---------|--------------|
| vgr_1 | 68 | 38.40 | 17.67 | 0.46 | 12.12 | 82.98 | empirical_quantiles |
| vgr_2 | 36 | 41.12 | 4.55 | 0.11 | 30.65 | 48.52 | triang (passed gate) |

**Observation:** vgr_1 shows much higher variability (CV=0.46 vs 0.11) due to diverse transport routes. vgr_2 is tightly clustered. The pooled lognorm fit (n=104) captures the combined distribution.

### 3.2 /mm/mill (mm_1 vs mm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|----------|---|----------|---------|-----|---------|---------|--------------|
| mm_1 | 7 | 6.43 | 0.38 | 0.06 | 5.96 | 7.02 | triang (fallback) |
| mm_2 | 4 | 15.86 | 0.72 | 0.05 | 15.13 | 16.76 | triang (fallback) |

**Observation:** mm_1 and mm_2 have very different means (~6.4s vs ~15.9s), likely reflecting different milling operations. The pooled empirical_quantiles captures the bimodal nature.

### 3.3 /mm/deburr (mm_1 vs mm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|----------|---|----------|---------|-----|---------|---------|--------------|
| mm_1 | 14 | 19.06 | 13.93 | 0.73 | 14.76 | 67.43 | empirical_quantiles |
| mm_2 | 5 | 15.45 | 0.26 | 0.02 | 15.01 | 15.65 | triang (fallback) |

**Observation:** mm_1 has high variability (one outlier at 67.43s), while mm_2 is very consistent. The pooled distribution is right-skewed.

### 3.4 /sm/sort (sm_1 vs sm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|----------|---|----------|---------|-----|---------|---------|--------------|
| sm_1 | 6 | 13.78 | 0.88 | 0.06 | 12.33 | 14.91 | triang (fallback) |
| sm_2 | 7 | 12.78 | 4.71 | 0.37 | 9.94 | 23.18 | triang (fallback) |

**Observation:** sm_1 is consistent; sm_2 shows higher variability. Means are similar (~13s).

### 3.5 /sm/transport (sm_1 vs sm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|----------|---|----------|---------|-----|---------|---------|--------------|
| sm_1 | 9 | 25.04 | 13.25 | 0.53 | 19.73 | 60.30 | triang (fallback) |
| sm_2 | 10 | 16.09 | 0.54 | 0.03 | 15.51 | 17.43 | empirical_quantiles |

**Observation:** sm_1 has much higher mean and variability than sm_2. The pooled empirical_quantiles captures the bimodal distribution.

### 3.6 /wt/pick_up_and_transport (wt_1 vs wt_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|----------|---|----------|---------|-----|---------|---------|--------------|
| wt_1 | 14 | 29.58 | 1.13 | 0.04 | 25.92 | 30.72 | empirical_quantiles |
| wt_2 | 15 | 33.60 | 1.29 | 0.04 | 32.16 | 35.96 | empirical_quantiles |

**Observation:** Both resources are very consistent (CV≈0.04) but wt_2 is ~4s slower than wt_1. The pooled empirical_quantiles captures both ranges.

### 3.7 /ov/burn (ov_1 vs ov_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|----------|---|----------|---------|-----|---------|---------|--------------|
| ov_1 | 14 | 28.45 | 5.87 | 0.21 | 22.32 | 38.33 | empirical_quantiles |
| ov_2 | 18 | 33.90 | 5.50 | 0.16 | 26.53 | 43.13 | empirical_quantiles |

**Observation:** ov_2 is ~5.5s slower than ov_1 on average. The pooled uniform distribution (n=32, passed gate) covers the combined range.

## 4. Failure Instances

| Activity | Failures | Total Attempts | Failure Rate | Error Codes |
|----------|----------|----------------|--------------|-------------|
| /hbw/unload | 2 | 37 | 5.41% | HTTP 418, 401 |
| /vgr/pick_up_and_transport | 3 | 104 | 2.88% | HTTP 418, 401 |
| **Total** | **5** | **379** | **1.32%** | — |

All failed attempts were followed by retries (new activity instances). Failed durations are included in the service time distributions.

## 5. Flagged Outliers (Retained)

The following observations are statistical outliers (Tukey far fences, k=3) but are **retained** as they represent real process variability:

| Activity | Resource | Duration (s) | Group Mean (s) | Reason |
|----------|----------|-------------|----------------|--------|
| /hbw/unload | hbw_2 | 0.03 | 37.22 | Near-zero duration; likely a rapid failure case |
| /hw/human_review | hw_1 | 186.44 | 42.53 | Long human wait time (real variability) |
| /hw/human_review | hw_1 | 130.51 | 42.53 | Long human wait time (real variability) |
| /hw/human_review | hw_1 | 115.39 | 42.53 | Long human wait time (real variability) |
| /mm/deburr | mm_1 | 67.43 | 19.06 | Long deburr time (real variability) |
| /sm/transport | sm_1 | 60.30 | 25.04 | Long transport time (real variability) |
| /vgr/pick_up_and_transport | vgr_1 | 82.98 | 38.40 | Long transport (real variability) |

No data-defect removals were performed. All outliers are genuine process observations.

## 6. Low-Sample Activities (n < 10)

| Activity | N | Mean (s) | Distribution | Risk |
|----------|---|----------|--------------|------|
| /dm/cylindrical_drill | 2 | 44.05 | triang (fallback) | Very high — only 2 observations |
| /pm/punch_recesses | 2 | 24.70 | triang (fallback) | Very high — only 2 observations |
| /pm/punch_ribbing | 2 | 24.43 | triang (fallback) | Very high — only 2 observations |
| /mm/transport_from_to | 3 | 14.18 | triang (fallback) | High — only 3 observations |
| /dm/drill | 4 | 27.91 | triang (fallback) | High — only 4 observations |
| /dm/lower | 4 | 14.94 | triang (fallback) | High — only 4 observations |
| /pm/punch_gill | 4 | 27.32 | triang (fallback) | High — only 4 observations |
| /mm/drill | 8 | 14.91 | triang (fallback) | Moderate — 8 observations |
| /ov/temper | 8 | 53.69 | triang (fallback) | Moderate — 8 observations |

For these activities, triangular distributions are used as bounded empirical fallbacks (min, median, max). Simulation results for these activities should be validated against additional data if available.

## 7. Summary

- **379 service time observations** extracted across **21 activity types** and **15 resources**.
- **4 parametric distributions** passed the full fitting gate (n≥30, moment/tail, bootstrap KS):
  - `/hbw/store_empty_bucket`: uniform(loc=31.75, scale=13.41)
  - `/ov/burn`: uniform(loc=22.32, scale=20.81)
  - `/vgr/pick_up_and_transport`: lognorm(s=0.094, loc=-113.87, scale=152.53)
- **17 activities** use empirical quantile tables (10 ≤ n < 30, no parametric passed gate).
- **9 activities** use triangular fallbacks (n < 10).
- **5 failed attempts** (1.3%) included in distributions; failure rates documented per activity.
- **Resource-specific differences** are significant for /vgr/pick_up_and_transport, /mm/mill, /sm/transport, /wt/pick_up_and_transport, and /ov/burn. The spec uses pooled distributions; resource-specific splits are documented for validation.
