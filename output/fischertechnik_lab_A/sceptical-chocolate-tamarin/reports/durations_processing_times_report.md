# Durations & Processing Times Report

## 1. Overview

Service times were extracted from the event log using `operation_end_time − time:timestamp` on the `start` lifecycle row. All durations are in **seconds**.

- **Total activity instances**: 192 (across 18 cases)
- **Excluded cases** (right-censored): WF_104_21, WF_108_18, WF_109_16
- **Failed instances included**: 8 (genuine processing attempts)
- **Distribution fitting gate**: min_parametric_n=30; parametric fits require moment/tail gate + bootstrap KS pass

## 2. Per-Activity Service Time Summary

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 23.99 | 2.86 | 0.12 | 21.97 | 26.02 | triang (fallback) | 0.00 |
| /dm/lower | 2 | 14.01 | 0.19 | 0.01 | 13.88 | 14.14 | triang (fallback) | 0.00 |
| /hbw/get_empty_bucket | 11 | 37.06 | 5.04 | 0.14 | 30.80 | 48.59 | empirical_quantiles | 0.00 |
| /hbw/store | 3 | 37.98 | 3.95 | 0.10 | 34.64 | 42.34 | triang (fallback) | 0.00 |
| /hbw/store_empty_bucket | 12 | 39.17 | 7.83 | 0.20 | 32.64 | 65.14 | empirical_quantiles | **0.14** |
| /hbw/unload | 14 | 39.35 | 6.22 | 0.16 | 32.74 | 52.25 | empirical_quantiles | 0.00 |
| /hw/human_review | 14 | 14.00 | 19.21 | 1.37 | 0.44 | 62.25 | empirical_quantiles | 0.00 |
| /mm/deburr | 9 | 14.46 | 0.38 | 0.03 | 14.05 | 15.05 | triang (fallback) | 0.00 |
| /mm/drill | 4 | 14.44 | 6.07 | 0.49 | 5.28 | 20.91 | triang (fallback) | 0.00 |
| /mm/mill | 6 | 6.67 | 3.87 | 0.58 | 5.05 | 14.44 | triang (fallback) | 0.00 |
| /mm/transport_from_to | 2 | 12.87 | 0.39 | 0.03 | 12.59 | 13.14 | triang (fallback) | 0.00 |
| /ov/burn | 12 | 29.58 | 5.98 | 0.20 | 21.42 | 41.78 | empirical_quantiles | 0.00 |
| /ov/temper | 5 | 51.54 | 0.06 | 0.00 | 51.45 | 51.61 | triang (fallback) | 0.00 |
| /pm/punch_gill | 1 | 27.48 | 0.00 | — | 27.48 | 27.48 | constant | 0.00 |
| /pm/punch_recesses | 2 | 23.64 | 0.27 | 0.01 | 23.45 | 23.83 | triang (fallback) | 0.00 |
| /pm/punch_ribbing | 2 | 27.39 | 5.41 | 0.20 | 23.56 | 31.22 | triang (fallback) | 0.00 |
| /sm/sort | 6 | 50.15 | 89.33 | 1.78 | 8.36 | 245.70 | triang (fallback) | 0.00 |
| /sm/transport | 9 | 17.52 | 2.44 | 0.14 | 14.39 | 21.58 | triang (fallback) | 0.00 |
| /vgr/pick_up_and_transport | 49 | 42.07 | 14.51 | 0.34 | 13.11 | 88.38 | empirical_quantiles | **0.09** |
| /wt/pick_up_and_transport | 14 | 27.38 | 1.30 | 0.05 | 25.91 | 29.24 | empirical_quantiles | 0.00 |

**Total distributions written to spec**: 20 activities

## 3. Resource-Specific Analysis

### 3.1 /vgr/pick_up_and_transport (split by resource)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Failure p | Distribution |
|---|---|---|---|---|---|---|---|---|
| vgr_1 | 37 | 40.20 | 16.21 | 0.40 | 13.11 | 88.38 | **0.14** | triang (parametric, KS p=0.22) |
| vgr_2 | 17 | 41.00 | 3.70 | 0.09 | 35.73 | 45.30 | 0.00 | empirical_quantiles |

**Observation**: vgr_1 shows much higher variability (CV=0.40 vs 0.09) and all 5 failures occurred on vgr_1. vgr_2 is very consistent (narrow range 35.7–45.3s). The pooled distribution (empirical_quantiles, n=49) captures the combined behavior. The high variability of vgr_1 likely reflects different transport distances within zone 1.

### 3.2 /mm/mill (split by resource)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|
| mm_1 | 5 | 5.12 | 0.10 | 0.02 | 5.05 | 5.28 | triang (fallback) |
| mm_2 | 1 | 14.44 | 0.00 | — | 14.44 | 14.44 | constant |

**Observation**: mm_1 is very fast (~5.1s) and consistent. mm_2 has only 1 observation at 14.4s — this single point is unreliable for a distribution. The pooled triang distribution (mean=6.67s) is dominated by mm_1. The mm_2 observation may represent a different milling operation or an outlier.

### 3.3 /mm/deburr (split by resource)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|
| mm_1 | 8 | 14.49 | 0.38 | 0.03 | 14.05 | 15.05 | triang (fallback) |
| mm_2 | 1 | 14.24 | 0.00 | — | 14.24 | 14.24 | constant |

**Observation**: Similar means (14.49 vs 14.24s). Pooling is appropriate. mm_2 has only 1 observation.

### 3.4 Other activities (no split needed)

| Activity | Resource(s) | N | Mean (s) | Notes |
|---|---|---|---|---|
| /ov/burn | ov_1 (8), ov_2 (4) | 12 | 29.58 | ov_1: 27.2s, ov_2: 34.3s — small N, pooled |
| /sm/sort | sm_1 (4), sm_2 (2) | 6 | 50.15 | sm_2 has extreme values (8.4, 245.7s) — kept |
| /sm/transport | sm_1 (5), sm_2 (4) | 9 | 17.52 | sm_1: 19.9s, sm_2: 14.5s — pooled |
| /wt/pick_up_and_transport | wt_1 (8), wt_2 (6) | 14 | 27.38 | wt_1: 26.1s, wt_2: 29.1s — pooled |
| /mm/drill | mm_1 (1), mm_2 (3) | 4 | 14.44 | mm_1: 20.9s, mm_2: 12.3s — pooled |

## 4. Failure Rates

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| /hbw/store_empty_bucket | 14 | 2 | 14.3% |
| /vgr/pick_up_and_transport | 49 | 5 | 9.3% |
| All other activities | 129 | 0 | 0.0% |
| **Total** | **192** | **7** | **3.6%** |

Note: 5 failures on /vgr/pick_up_and_transport all occurred on vgr_1. 2 failures on /hbw/store_empty_bucket.

## 5. Flagged Outliers (kept in data)

| Activity | Resource | Value (s) | Reason |
|---|---|---|---|
| /sm/sort | sm_2 | 245.70 | Extreme value (CV=1.78 for pooled). Kept as genuine variability. |
| /sm/sort | sm_2 | 8.36 | Very short sort time. Kept as genuine variability. |
| /hw/human_review | hw_1 | 62.25 | Long review time (max). Kept — human tasks are variable. |
| /hw/human_review | hw_1 | 0.44 | Very short review time (min). Kept — quick approvals. |
| /vgr/pick_up_and_transport | vgr_1 | 88.38 | Long transport (max). Kept — long-distance transport. |
| /vgr/pick_up_and_transport | vgr_1 | 13.11 | Short transport (min). Kept — short-distance transport. |
| /mm/mill | mm_2 | 14.44 | Single observation, much longer than mm_1 mean. Kept — may reflect different milling parameters. |

## 6. Distribution Fitting Notes

- **Parametric fits (N≥30)**: Only /vgr/pick_up_and_transport@vgr_1 (n=37) passed the full fitting gate (triang, KS p=0.22).
- **Empirical quantiles**: Used for activities with 11–49 observations where no parametric fit passed the gate.
- **Triangular fallback**: Used for activities with N<10 where min/median/max provide a bounded approximation.
- **Constant**: Used for single-observation activities (/pm/punch_gill, /mm/mill@mm_2).

## 7. Data Quality Notes

- No data-defect outlier removals were performed.
- All 8 failed instances were included in service time estimation.
- 3 right-censored cases were excluded (WF_104_21, WF_108_18, WF_109_16).
- Small sample sizes (average ~10 per activity) limit the reliability of parametric fits. Empirical quantiles and triangular distributions are used as conservative fallbacks.
