# Durations & Processing Times Report

## 1. Methodology

**Service time definition:** `operation_end_time` − `time:timestamp` on the 'start' row for each successful activity instance (`lifecycle:state = 'success'`).

**Exclusions:**
- 8 failed instances (lifecycle:state = 'failure') excluded from service time extraction
- Right-censored cases (WF_104_21, WF_108_18, WF_109_16) excluded from estimation per initial_state.excluded_from_estimation
- `planned_operation_time` retained as reference only; not used as simulation parameter

**Grouping strategy:**
- Default: per-activity grouping (pooling across resources)
- Per-activity × resource: `/vgr/pick_up_and_transport` (vgr_1 vs vgr_2) and `/wt/pick_up_and_transport` (wt_1 vs wt_2) — different shop floors with distinct transport distances

**Distribution fitting gate:** Parametric fits require N ≥ 30 and must pass moment/tail gate + bootstrap KS test. Smaller samples fall back to empirical quantiles (N ≥ 4) or triangular distributions (N < 4).

---

## 2. Service Time Summary Table

All durations in **seconds**.

| Activity | Resource(s) | N | Mean | Std | CV | Min | Max | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | dm_2 | 2 | 23.99 | 2.86 | 0.12 | 21.97 | 26.02 | triang (fallback) | 0.00 |
| /dm/lower | dm_2 | 2 | 14.01 | 0.19 | 0.01 | 13.88 | 14.14 | triang (fallback) | 0.00 |
| /hbw/get_empty_bucket | hbw_1 | 11 | 37.06 | 5.04 | 0.14 | 30.80 | 48.59 | empirical_quantiles | 0.00 |
| /hbw/store | hbw_1 | 3 | 37.98 | 3.95 | 0.10 | 34.64 | 42.34 | triang (fallback) | 0.00 |
| /hbw/store_empty_bucket | hbw_2 | 12 | 39.17 | 3.90 | 0.10 | 32.64 | 44.87 | empirical_quantiles | 0.14 |
| /hbw/unload | hbw_2 | 14 | 39.35 | 6.22 | 0.16 | 32.74 | 52.25 | empirical_quantiles | 0.00 |
| /hw/human_review | hw_1 | 14 | 14.00 | 19.21 | 1.37 | 0.44 | 62.25 | empirical_quantiles | 0.00 |
| /mm/deburr | mm_1, mm_2 | 9 | 14.46 | 0.36 | 0.03 | 14.05 | 15.05 | triang (fallback) | 0.00 |
| /mm/drill | mm_1, mm_2 | 4 | 14.44 | 6.57 | 0.45 | 5.28 | 20.91 | triang (fallback) | 0.00 |
| /mm/mill | mm_1, mm_2 | 6 | 6.67 | 3.80 | 0.57 | 5.05 | 14.44 | triang (fallback) | 0.00 |
| /mm/transport_from_to | mm_2 | 2 | 12.87 | 0.39 | 0.03 | 12.59 | 13.14 | triang (fallback) | 0.00 |
| /ov/burn | ov_1, ov_2 | 12 | 29.58 | 6.63 | 0.22 | 21.42 | 41.78 | empirical_quantiles | 0.00 |
| /ov/temper | ov_1 | 5 | 51.54 | 0.06 | 0.00 | 51.45 | 51.61 | triang (fallback) | 0.00 |
| /pm/punch_gill | pm_1 | 1 | 27.48 | 0.00 | — | 27.48 | 27.48 | constant (fallback) | 0.00 |
| /pm/punch_recesses | pm_1 | 2 | 23.64 | 0.27 | 0.01 | 23.45 | 23.83 | triang (fallback) | 0.00 |
| /pm/punch_ribbing | pm_1 | 2 | 27.39 | 5.41 | 0.20 | 23.56 | 31.22 | triang (fallback) | 0.00 |
| /sm/sort | sm_1, sm_2 | 6 | 50.15 | 95.83 | 1.91 | 8.36 | 245.70 | triang (fallback) | 0.00 |
| /sm/transport | sm_1, sm_2 | 9 | 17.52 | 3.01 | 0.17 | 14.39 | 21.58 | triang (fallback) | 0.00 |
| /vgr/pick_up_and_transport | vgr_1 | 32 | 42.64 | 15.81 | 0.37 | 13.11 | 88.38 | **norm** (parametric) | 0.14 |
| /vgr/pick_up_and_transport | vgr_2 | 18 | 40.76 | 3.73 | 0.09 | 35.73 | 45.30 | empirical_quantiles | 0.00 |
| /wt/pick_up_and_transport | wt_1 | 8 | 26.09 | 0.18 | 0.01 | 25.91 | 26.37 | triang (fallback) | 0.00 |
| /wt/pick_up_and_transport | wt_2 | 6 | 29.09 | 0.16 | 0.01 | 28.88 | 29.24 | triang (fallback) | 0.00 |

---

## 3. Resource-Specific Splits

### 3.1 /vgr/pick_up_and_transport (split by resource)

| Resource | N | Mean | Std | CV | Distribution | Failure p |
|---|---|---|---|---|---|---|
| vgr_1 | 32 | 42.64 | 15.81 | 0.37 | norm(loc=42.64, scale=15.56) | 0.14 |
| vgr_2 | 18 | 40.76 | 3.73 | 0.09 | empirical_quantiles | 0.00 |

**Rationale:** vgr_1 handles post-processing transport (longer distances, higher variability, failures from precondition checks). vgr_2 handles initial transport (shorter, more consistent). The distributions are clearly different: vgr_1 has CV=0.37 vs vgr_2 CV=0.09.

### 3.2 /wt/pick_up_and_transport (split by resource)

| Resource | N | Mean | Std | CV | Distribution |
|---|---|---|---|---|---|
| wt_1 | 8 | 26.09 | 0.18 | 0.01 | triang |
| wt_2 | 6 | 29.09 | 0.16 | 0.01 | triang |

**Rationale:** wt_1 and wt_2 serve different shop floors with different transport distances (26s vs 29s). Both have very low variability (CV < 0.01), suggesting highly automated, deterministic processes.

---

## 4. Flagged Outliers (Retained)

The following observations show extreme values but are **retained** as they represent real process variability:

| Activity | Resource | Value (s) | Group Mean | Notes |
|---|---|---|---|---|
| /sm/sort | sm_2 | 245.70 | 50.15 | Extreme outlier — likely reflects a long sorting cycle or operator delay. Retained as real variability. |
| /sm/sort | sm_2 | 8.36 | 50.15 | Very short — may reflect a quick sort. Retained. |
| /hw/human_review | hw_1 | 62.25 | 14.00 | Long review time — human-dependent variability. Retained. |
| /hw/human_review | hw_1 | 0.44 | 14.00 | Very short review — quick approval. Retained. |
| /vgr/pick_up_and_transport | vgr_1 | 88.38 | 42.64 | Long transport — possible congestion. Retained. |
| /vgr/pick_up_and_transport | vgr_1 | 13.11 | 42.64 | Short transport — nearby destination. Retained. |
| /mm/mill | mm_2 | 14.44 | 6.67 | Much longer than mm_1 (mean 5.12s). Retained as resource heterogeneity. |

---

## 5. Low-Confidence Activities (N ≤ 3)

These activities have very few observations. Their parameters should be treated as provisional and validated with additional data:

| Activity | N | Mean | Std | Distribution | Confidence |
|---|---|---|---|---|---|
| /pm/punch_gill | 1 | 27.48 | 0.00 | constant | **Very Low** — single observation |
| /dm/cylindrical_drill | 2 | 23.99 | 2.86 | triang | **Very Low** — two observations |
| /dm/lower | 2 | 14.01 | 0.19 | triang | **Very Low** — two observations |
| /mm/transport_from_to | 2 | 12.87 | 0.39 | triang | **Very Low** — two observations |
| /pm/punch_recesses | 2 | 23.64 | 0.27 | triang | **Very Low** — two observations |
| /pm/punch_ribbing | 2 | 27.39 | 5.41 | triang | **Very Low** — two observations |
| /hbw/store | 3 | 37.98 | 3.95 | triang | **Low** — three observations |

---

## 6. Resource Heterogeneity Notes

### 6.1 /ov/burn (pooled across ov_1, ov_2)

| Resource | N | Mean | Std |
|---|---|---|---|
| ov_1 | 8 | 27.20 | 5.67 |
| ov_2 | 5 | 34.85 | 5.67 |

ov_2 mean is ~28% higher than ov_1. However, with only 12 total observations and overlapping ranges, we pool across resources. The empirical quantile table captures the combined distribution.

### 6.2 /mm/mill (pooled across mm_1, mm_2)

| Resource | N | Mean | Std |
|---|---|---|---|
| mm_1 | 5 | 5.12 | 0.10 |
| mm_2 | 1 | 14.44 | 0.00 |

mm_2 shows a much longer service time (14.44s vs 5.12s). With only 1 observation on mm_2, we cannot confirm this is systematic. Pooled distribution used with caution.

### 6.3 /sm/sort (pooled across sm_1, sm_2)

| Resource | N | Mean | Std |
|---|---|---|---|
| sm_1 | 4 | 11.70 | 2.28 |
| sm_2 | 2 | 127.03 | 167.82 |

sm_2 observations are dramatically longer (8.36s and 245.70s) compared to sm_1 (8.58–13.95s). This may indicate different sorting modes or a data anomaly. With only 2 sm_2 observations, we pool but flag this as a key uncertainty.

---

## 7. Failure Probabilities

| Activity | Failure p | Failure Count | Total Attempts |
|---|---|---|---|
| /vgr/pick_up_and_transport (vgr_1) | 0.1351 | 5 | 37 |
| /hbw/store_empty_bucket | 0.1429 | 2 | 14 |
| /vgr/pick_up_and_transport (pooled) | 0.0926 | 5 | 54 |

All other activities have 0 observed failures.

---

## 8. Summary

- **Total successful activity instances:** 184 (after excluding 8 failures and censored cases)
- **Activities modeled:** 21 (including 2 resource-specific splits for vgr and wt)
- **Parametric fits:** 1 (vgr_1: normal distribution, N=32)
- **Empirical quantile fits:** 7 (activities with 4–14 observations)
- **Triangular fallbacks:** 11 (activities with < 4 observations)
- **Constant fallback:** 1 (pm/punch_gill, N=1)
- **Low-confidence activities:** 7 (N ≤ 3)
