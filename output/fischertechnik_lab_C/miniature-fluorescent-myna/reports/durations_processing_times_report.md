# Durations & Processing Times Report — Miniature Fluorescent Myna (Fischertechnik Lab C)

## 1. Overview

This report documents the extraction of processing (service) durations for all 21 distinct activities observed in the Fischertechnik Lab C manufacturing event log. Durations are computed from **start-transition rows only**:

```
duration = operation_end_time − time:timestamp  (where lifecycle:transition = 'start')
```

**Data source:** `eventlog_cleaned.parquet` (1,137 events, 379 activity instances, 37 cases, 21 activities)

**Grouping:** By activity name (`concept:name`), not by activity × resource. Resources within the same class are identical machines on parallel tracks; pooling increases sample size without introducing heterogeneity.

**Exclusions applied:**
- 5 failure instances (`lifecycle:state = 'failure'`) — excluded from duration estimation
- `/hbw/unload` 0.03s outlier — excluded as known data error (classified as failure)
- WF_104 rework-loop instances — **included** in the same activity pools (same physical operations)

**Units:** All durations in **seconds**.

---

## 2. Duration Statistics by Activity

| # | Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Median (s) | Recommended Distribution | Failure Prob. |
|---|----------|---|----------|---------|-----|---------|---------|------------|--------------------------|---------------|
| 1 | `/hbw/unload` | 35 | 39.34 | 5.21 | 0.132 | 31.62 | 52.35 | 37.05 | triang | 0.054 |
| 2 | `/hbw/store_empty_bucket` | 34 | 38.23 | 3.68 | 0.096 | 31.75 | 45.16 | 37.63 | uniform | 0.000 |
| 3 | `/vgr/pick_up_and_transport` | 101 | 38.66 | 13.37 | 0.346 | 12.12 | 82.65 | 43.47 | lognorm | 0.029 |
| 4 | `/ov/burn` | 32 | 31.52 | 6.21 | 0.197 | 22.32 | 43.13 | 32.34 | uniform | 0.000 |
| 5 | `/wt/pick_up_and_transport` | 29 | 31.66 | 2.37 | 0.075 | 25.92 | 35.96 | 32.16 | empirical_quantiles | 0.000 |
| 6 | `/hbw/get_empty_bucket` | 14 | 39.72 | 4.57 | 0.115 | 33.80 | 50.02 | 37.90 | empirical_quantiles | 0.000 |
| 7 | `/hbw/store` | 13 | 38.61 | 3.57 | 0.092 | 31.51 | 42.41 | 40.37 | empirical_quantiles | 0.000 |
| 8 | `/hw/human_review` | 17 | 42.53 | 52.98 | 1.246 | 0.83 | 186.44 | 18.87 | empirical_quantiles | 0.000 |
| 9 | `/mm/deburr` | 19 | 18.11 | 11.95 | 0.660 | 14.76 | 67.43 | 15.43 | empirical_quantiles | 0.000 |
| 10 | `/sm/transport` | 19 | 20.33 | 9.96 | 0.490 | 15.51 | 60.30 | 17.43 | empirical_quantiles | 0.000 |
| 11 | `/sm/sort` | 13 | 13.25 | 3.42 | 0.258 | 9.94 | 23.18 | 13.19 | empirical_quantiles | 0.000 |
| 12 | `/mm/mill` | 11 | 9.86 | 4.78 | 0.485 | 5.96 | 16.76 | 6.83 | empirical_quantiles | 0.000 |
| 13 | `/mm/drill` | 8 | 14.91 | 9.17 | 0.615 | 6.16 | 33.74 | 15.94 | triang | 0.000 |
| 14 | `/ov/temper` | 8 | 53.69 | 2.66 | 0.050 | 52.30 | 59.66 | 52.41 | triang | 0.000 |
| 15 | `/pm/punch_gill` | 4 | 27.32 | 1.57 | 0.058 | 25.10 | 28.52 | 27.82 | triang | 0.000 |
| 16 | `/dm/drill` | 4 | 27.91 | 10.94 | 0.392 | 16.62 | 42.74 | 26.14 | triang | 0.000 |
| 17 | `/dm/lower` | 4 | 14.94 | 0.24 | 0.016 | 14.74 | 15.21 | 14.90 | triang | 0.000 |
| 18 | `/mm/transport_from_to` | 3 | 14.18 | 1.87 | 0.132 | 13.07 | 16.33 | 13.13 | triang | 0.000 |
| 19 | `/dm/cylindrical_drill` | 2 | 44.05 | 5.77 | 0.131 | 39.98 | 48.13 | 44.05 | triang | 0.000 |
| 20 | `/pm/punch_recesses` | 2 | 24.70 | 0.12 | 0.005 | 24.62 | 24.79 | 24.70 | triang | 0.000 |
| 21 | `/pm/punch_ribbing` | 2 | 24.43 | 0.31 | 0.013 | 24.21 | 24.65 | 24.43 | triang | 0.000 |

---

## 3. Distribution Fitting Details

### 3.1 Parametric Fits (N ≥ 30, passed moment/tail gate + bootstrap KS)

| Activity | N | Distribution | Parameters | KS p-value |
|----------|---|-------------|------------|------------|
| `/hbw/store_empty_bucket` | 34 | uniform | loc=31.75, scale=13.41 | 0.72 |
| `/hbw/unload` | 35 | triang | loc=30.76, c=0.21, scale=22.92 | 0.20 |
| `/ov/burn` | 32 | uniform | loc=22.32, scale=20.81 | 0.48 |
| `/vgr/pick_up_and_transport` | 101 | lognorm | s=0.0097, loc=-1330.46, scale=1369.05 | 0.10 |

### 3.2 Empirical Quantile Fallbacks (10 ≤ N < 30)

Activities with 10–29 samples use empirical quantile tables (inverse-CDF sampling) to preserve observed mean, spread, and range:

| Activity | N | Mean (s) | Std (s) |
|----------|---|----------|---------|
| `/hbw/get_empty_bucket` | 14 | 39.72 | 4.57 |
| `/hbw/store` | 13 | 38.61 | 3.57 |
| `/hw/human_review` | 17 | 42.53 | 52.98 |
| `/mm/deburr` | 19 | 18.11 | 11.95 |
| `/mm/mill` | 11 | 9.86 | 4.78 |
| `/sm/sort` | 13 | 13.25 | 3.42 |
| `/sm/transport` | 19 | 20.33 | 9.96 |
| `/wt/pick_up_and_transport` | 29 | 31.66 | 2.37 |

### 3.3 Triangular Fallbacks (N < 10)

Activities with fewer than 10 samples use triangular distributions bounded by (min, median, max):

| Activity | N | Mean (s) | Min (s) | Median (s) | Max (s) |
|----------|---|----------|---------|------------|---------|
| `/dm/cylindrical_drill` | 2 | 44.05 | 39.98 | 44.05 | 48.13 |
| `/dm/drill` | 4 | 27.91 | 16.62 | 26.14 | 42.74 |
| `/dm/lower` | 4 | 14.94 | 14.74 | 14.90 | 15.21 |
| `/mm/drill` | 8 | 14.91 | 6.16 | 15.94 | 33.74 |
| `/mm/transport_from_to` | 3 | 14.18 | 13.07 | 13.13 | 16.33 |
| `/ov/temper` | 8 | 53.69 | 52.30 | 52.41 | 59.66 |
| `/pm/punch_gill` | 4 | 27.32 | 25.10 | 27.82 | 28.52 |
| `/pm/punch_recesses` | 2 | 24.70 | 24.62 | 24.70 | 24.79 |
| `/pm/punch_ribbing` | 2 | 24.43 | 24.21 | 24.43 | 24.65 |

---

## 4. Failure Probabilities

| Activity | Total Attempts | Failures | Failure Probability |
|----------|---------------|----------|---------------------|
| `/hbw/unload` | 37 | 2 | 0.054 (5.4%) |
| `/vgr/pick_up_and_transport` | 104 | 3 | 0.029 (2.9%) |
| All other activities | — | 0 | 0.000 |

Failed instances are excluded from duration estimation. Failure probabilities are recorded in the spec for simulation of retry/abort behavior.

---

## 5. Special Notes

### 5.1 `/ov/burn` — Actual Observed Mean (~31s), Not Planned (222s)

The planned burn time is 222 seconds, but the actual observed mean is **31.52 seconds** (N=32). The digital twin models actual observed behavior, not planned targets. The fitted uniform distribution (loc=22.32, scale=20.81) captures the observed range of 22–43 seconds.

### 5.2 `/hbw/unload` — 0.03s Outlier Excluded

A 0.03s duration outlier was identified as a data error and excluded. This instance was classified as a failure (`lifecycle:state = 'failure'`) and was automatically excluded from duration estimation. The remaining 35 valid samples have a range of 31.62–52.35 seconds.

### 5.3 `/hw/human_review` — High Variability

Human-dependent activity with very high coefficient of variation (CV=1.25). Range: 0.83–186.44 seconds. Modeled with empirical quantiles to preserve the heavy-tailed distribution.

### 5.4 Low-Sample Activities (N ≤ 4)

Six activities have ≤4 observations:
- `/dm/cylindrical_drill` (N=2)
- `/pm/punch_recesses` (N=2)
- `/pm/punch_ribbing` (N=2)
- `/mm/transport_from_to` (N=3)
- `/dm/drill` (N=4)
- `/dm/lower` (N=4)
- `/pm/punch_gill` (N=4)

These use triangular distributions bounded by observed (min, median, max). They are flagged for potential review if additional data becomes available.

### 5.5 WF_104 Rework Loop

WF_104 cases include a rework loop that revisits `/ov/burn`, `/wt/pick_up_and_transport`, `/mm/mill`, and `/sm/sort`. Rework pass durations are **included** in the same activity pools as first-pass durations, since they represent the same physical operations on the same resources.

### 5.6 `/vgr/pick_up_and_transport` — Most Frequent Activity

With 101 samples, this is the best-sampled activity. The lognormal fit (s=0.0097) passed the bootstrap KS test (p=0.10). Note: this activity covers various transport distances (within-track and cross-track), which contributes to its moderate variability (CV=0.35).

---

## 6. Summary

- **21 activities** extracted with processing durations
- **4 parametric fits** (N ≥ 30, passed all validation gates)
- **8 empirical quantile tables** (10 ≤ N < 30)
- **9 triangular fallbacks** (N < 10)
- **2 activities** with non-zero failure probabilities (`/hbw/unload`: 5.4%, `/vgr/pick_up_and_transport`: 2.9%)
- **5 failure instances** excluded from duration estimation
- **1 data-defect outlier** excluded (`/hbw/unload` 0.03s)
- All durations in **seconds**

The spec `activities` section has been written with all distribution parameters, failure probabilities, and eligible resources.
