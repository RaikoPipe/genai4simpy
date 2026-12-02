# Durations & Processing Times Report

## 1. Overview

This report documents the extraction and fitting of service (processing) times from the Fischertechnik Lab C event log. Service times are computed as `operation_end_time − time:timestamp` on the `start` lifecycle row, per activity instance.

| Metric | Value |
|---|---|
| Total activity instances | 379 |
| Failed instances (excluded) | 5 (1.3%) |
| Successful instances used | 374 |
| Activities modeled | 21 (20 activity groups + 1 resource split) |
| Right-censored | 0 |
| Left-censored | 0 |

## 2. Service Time Statistics by Activity

All durations are in **seconds**. Failed instances are excluded from estimation.

### 2.1 Activities Grouped by Name (20 groups)

| Activity | N | Mean | Std | CV | Min | Median | Max | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 42.95 | 5.48 | 0.13 | 39.08 | 42.95 | 46.83 | triang (fallback) | 0.000 |
| `/dm/drill` | 4 | 27.13 | 10.93 | 0.40 | 15.81 | 25.38 | 41.95 | triang (fallback) | 0.000 |
| `/dm/lower` | 4 | 13.84 | 0.01 | 0.00 | 13.83 | 13.84 | 13.84 | triang (fallback) | 0.000 |
| `/hbw/get_empty_bucket` | 14 | 38.38 | 4.23 | 0.11 | 32.95 | 36.73 | 48.11 | empirical_quantiles | 0.000 |
| `/hbw/store` | 13 | 37.20 | 3.44 | 0.09 | 30.73 | 39.30 | 40.19 | empirical_quantiles | 0.000 |
| `/hbw/store_empty_bucket` | 34 | 37.01 | 3.70 | 0.10 | 31.73 | 36.14 | 44.03 | **uniform** | 0.000 |
| `/hbw/unload` | 35 | 38.25 | 5.22 | 0.14 | 31.59 | 36.05 | 51.20 | **triang** | 0.054 |
| `/hw/human_review` | 15 | 46.81 | 54.25 | 1.16 | 0.33 | 27.13 | 185.06 | empirical_quantiles | 0.000 |
| `/mm/deburr` | 19 | 17.05 | 13.97 | 0.82 | 13.84 | 14.24 | 66.56 | empirical_quantiles | 0.000 |
| `/mm/drill` | 8 | 13.71 | 9.06 | 0.66 | 5.08 | 14.75 | 32.20 | triang (fallback) | 0.000 |
| `/mm/mill` | 11 | 8.71 | 4.05 | 0.46 | 5.08 | 6.11 | 14.45 | empirical_quantiles | 0.000 |
| `/mm/transport_from_to` | 3 | 12.35 | 0.10 | 0.01 | 12.20 | 12.33 | 12.45 | triang (fallback) | 0.000 |
| `/ov/burn` | 32 | 30.45 | 5.82 | 0.19 | 21.42 | 31.55 | 41.53 | **uniform** | 0.000 |
| `/ov/temper` | 8 | 51.72 | 0.52 | 0.01 | 51.44 | 51.55 | 53.00 | triang (fallback) | 0.000 |
| `/pm/punch_gill` | 4 | 26.56 | 1.81 | 0.07 | 23.86 | 27.34 | 27.69 | triang (fallback) | 0.000 |
| `/pm/punch_recesses` | 2 | 23.75 | 0.11 | 0.00 | 23.67 | 23.75 | 23.83 | triang (fallback) | 0.000 |
| `/pm/punch_ribbing` | 2 | 23.57 | 0.32 | 0.01 | 23.34 | 23.57 | 23.80 | triang (fallback) | 0.000 |
| `/sm/sort` | 13 | 11.78 | 3.28 | 0.28 | 8.58 | 10.78 | 21.27 | empirical_quantiles | 0.000 |
| `/sm/transport` | 19 | 18.92 | 10.17 | 0.54 | 14.22 | 18.96 | 58.33 | empirical_quantiles | 0.000 |
| `/wt/pick_up_and_transport` | 29 | 27.72 | 1.69 | 0.06 | 25.81 | 29.20 | 29.53 | empirical_quantiles | 0.000 |

### 2.2 `/vgr/pick_up_and_transport` — Split by Resource

This activity is modeled separately for each VGR robot due to different transport distances and speeds.

| Resource | N | Mean | Std | CV | Min | Median | Max | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| **vgr_1** | 65 | 34.23 | 14.23 | 0.42 | 10.84 | 41.70 | 52.20 | empirical_quantiles | 0.044 |
| **vgr_2** | 36 | 39.96 | 4.18 | 0.10 | 30.48 | 40.91 | 46.38 | empirical_quantiles | 0.000 |

**Key difference:** vgr_1 has a lower mean (34.2s vs 40.0s) but much higher variability (CV=0.42 vs 0.10), reflecting its role in intra-shop-floor transport with variable distances. vgr_2 performs inter-shop-floor transport with more consistent distances.

## 3. Resource-Specific Observations

Several activities use multiple resources. Resource-specific statistics are shown below to document variability.

### `/ov/burn` (ov_1 vs ov_2)

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| ov_1 | 14 | 27.29 | 5.54 | 0.20 |
| ov_2 | 18 | 32.92 | 5.36 | 0.16 |

ov_2 is ~20% slower than ov_1. Pooled distribution used (uniform).

### `/mm/deburr` (mm_1 vs mm_2)

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| mm_1 | 14 | 18.08 | 13.97 | 0.77 |
| mm_2 | 5 | 14.19 | 0.09 | 0.01 |

mm_1 shows high variability (one outlier at 66.56s); mm_2 is very consistent. Pooled distribution used.

### `/mm/mill` (mm_1 vs mm_2)

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| mm_1 | 7 | 5.52 | 0.48 | 0.09 |
| mm_2 | 4 | 14.30 | 0.21 | 0.01 |

**Significant difference:** mm_1 is ~2.6x faster than mm_2. This bimodal pattern is captured in the pooled empirical quantiles.

### `/sm/sort` (sm_1 vs sm_2)

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| sm_1 | 6 | 12.52 | 0.98 | 0.08 |
| sm_2 | 7 | 11.14 | 4.54 | 0.41 |

Similar means; sm_2 has higher variability. Pooled distribution used.

### `/sm/transport` (sm_1 vs sm_2)

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| sm_1 | 9 | 23.62 | 13.02 | 0.55 |
| sm_2 | 10 | 14.69 | 0.27 | 0.02 |

**Significant difference:** sm_1 is ~1.6x slower than sm_2. Pooled distribution used.

### `/wt/pick_up_and_transport` (wt_1 vs wt_2)

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| wt_1 | 14 | 26.00 | 0.08 | 0.00 |
| wt_2 | 15 | 29.32 | 0.13 | 0.00 |

Both very consistent; wt_2 is ~13% slower. Pooled distribution used.

### `/mm/transport_from_to` (mm_1 vs mm_2)

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| mm_1 | 1 | 12.39 | 0.00 | — |
| mm_2 | 2 | 12.33 | 0.18 | 0.01 |

Very similar; pooled distribution used.

## 4. Distribution Fitting Summary

### Fitting Methodology

- **Parametric fits** tested: exponential, lognormal, gamma, weibull_min, uniform, normal, triangular.
- **Selection gate:** moment/tail gate + bootstrap KS test (B=99).
- **N ≥ 30:** parametric fit used if it passes the gate; otherwise empirical quantiles.
- **10 ≤ N < 30:** empirical quantiles (insufficient data for reliable parametric fits).
- **N < 10:** triangular fallback (min, median, max).

### Distribution Assignment

| Distribution Type | Activities |
|---|---|
| **Parametric (passed gate)** | `/hbw/store_empty_bucket` (uniform), `/hbw/unload` (triang), `/ov/burn` (uniform) |
| **Empirical quantiles (10 ≤ N < 30)** | `/hbw/get_empty_bucket`, `/hbw/store`, `/hw/human_review`, `/mm/deburr`, `/mm/mill`, `/sm/sort`, `/sm/transport`, `/wt/pick_up_and_transport`, `/vgr/pick_up_and_transport\|vgr_1`, `/vgr/pick_up_and_transport\|vgr_2` |
| **Triangular fallback (N < 10)** | `/dm/cylindrical_drill`, `/dm/drill`, `/dm/lower`, `/mm/drill`, `/mm/transport_from_to`, `/ov/temper`, `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing` |

## 5. Failed Instances

5 failed activity instances were excluded from service time estimation:

| Activity | Resource | Failure Count | Failure Rate |
|---|---|---|---|
| `/hbw/unload` | hbw_2 | 2 | 5.4% (2/37) |
| `/vgr/pick_up_and_transport` | vgr_1 | 3 | 4.4% (3/68) |
| **Total** | — | **5** | **1.3% (5/379)** |

Failure probabilities are recorded in the spec for `/hbw/unload` (0.0541) and `/vgr/pick_up_and_transport` at vgr_1 (0.0441).

## 6. Outliers (Flagged, Not Removed)

The following observations are flagged as outliers by Tukey far fences (k=3) but are **kept** as they represent real process variability:

| Activity | Resource | Value (s) | Reason |
|---|---|---|---|
| `/hw/human_review` | hw_1 | 185.06 | Extreme upper value; high CV (1.16) reflects human variability |
| `/mm/deburr` | mm_1 | 66.56 | Upper outlier; most values cluster around 14s |
| `/sm/transport` | sm_1 | 58.33 | Upper outlier; most values cluster around 19s |

No data-defect removals were performed.

## 7. Low-Count Warnings

The following activities have very few observations (N ≤ 4), making distribution fits unreliable:

| Activity | N | Recommendation |
|---|---|---|
| `/dm/cylindrical_drill` | 2 | Triangular fallback; verify with more data |
| `/pm/punch_recesses` | 2 | Triangular fallback; verify with more data |
| `/pm/punch_ribbing` | 2 | Triangular fallback; verify with more data |
| `/dm/drill` | 4 | Triangular fallback |
| `/dm/lower` | 4 | Triangular fallback; near-constant (CV=0.001) |
| `/pm/punch_gill` | 4 | Triangular fallback |
| `/mm/transport_from_to` | 3 | Triangular fallback; near-constant |

## 8. Assumptions

1. **Service time = operation_end_time − time:timestamp** on the `start` lifecycle row. Queueing time is excluded by design.
2. **Failed instances excluded** from service time estimation but failure probabilities are recorded.
3. **`/vgr/pick_up_and_transport` split by resource** (vgr_1 vs vgr_2) due to different transport roles and statistically different distributions.
4. **Multi-resource activities pooled** (e.g., `/ov/burn`, `/mm/mill`, `/sm/transport`) despite resource-specific differences, because sample sizes per resource are too small for reliable separate fits. Resource-specific means are documented above for reference.
5. **Early-exit cases included**: completed activity instances from early-exit cases are valid observations.
6. **No right/left censoring**: all activity instances in the log have complete start→complete lifecycle data.
7. **Triangular fallback** used for activities with N < 10 observations (min, median, max).
8. **Empirical quantiles** used for activities with 10 ≤ N < 30 observations (parametric fits not trusted at these sample sizes).
