# Durations & Processing Times Report

## 1. Methodology

- **Service time definition**: `operation_end_time` (on `complete` row) − `time:timestamp` (on `start` row), linked via `identifier:id`
- **Exclusions**: 5 failed completions (`lifecycle:state = 'failure'`) excluded from estimation
- **Early-exit cases**: NOT excluded — their completed activity instances are valid observations
- **Distribution fitting gate**: Parametric fits require N ≥ 30 and must pass moment/tail gate + bootstrap KS test (B=99). Smaller samples fall back to empirical quantiles (N ≥ 10) or triangular (N < 10)
- **Unit**: All durations in **seconds**

## 2. Summary Statistics (Activity-Level)

| Activity | Resource(s) | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | dm_2 | 2 | 42.95 | 5.48 | 0.13 | 39.08 | 46.83 | triang (fallback) | 0.000 |
| /dm/drill | dm_2 | 4 | 27.13 | 10.93 | 0.40 | 15.81 | 41.95 | triang (fallback) | 0.000 |
| /dm/lower | dm_2 | 4 | 13.84 | 0.01 | 0.00 | 13.83 | 13.84 | triang (fallback) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | 14 | 38.38 | 4.23 | 0.11 | 32.95 | 48.11 | empirical_quantiles | 0.000 |
| /hbw/store | hbw_1 | 13 | 37.20 | 3.44 | 0.09 | 30.73 | 40.19 | empirical_quantiles | 0.000 |
| /hbw/store_empty_bucket | hbw_2 | 34 | 37.01 | 3.70 | 0.10 | 31.73 | 44.03 | uniform | 0.000 |
| /hbw/unload | hbw_2 | 35 | 38.25 | 5.22 | 0.14 | 31.59 | 51.20 | triang | 0.054 |
| /hw/human_review | hw_1 | 15 | 46.81 | 54.25 | 1.16 | 0.33 | 185.06 | empirical_quantiles | 0.000 |
| /mm/deburr | mm_1, mm_2 | 19 | 17.05 | 12.43 | 0.73 | 13.84 | 66.56 | empirical_quantiles | 0.000 |
| /mm/drill | mm_2 | 8 | 13.71 | 9.06 | 0.66 | 5.08 | 32.20 | triang (fallback) | 0.000 |
| /mm/mill | mm_1, mm_2 | 11 | 8.71 | 4.52 | 0.52 | 5.08 | 14.45 | empirical_quantiles | 0.000 |
| /mm/transport_from_to | mm_1, mm_2 | 3 | 12.35 | 0.10 | 0.01 | 12.20 | 12.45 | triang (fallback) | 0.000 |
| /ov/burn | ov_1, ov_2 | 32 | 30.45 | 5.55 | 0.18 | 21.42 | 41.53 | uniform | 0.000 |
| /ov/temper | ov_1 | 8 | 51.72 | 0.52 | 0.01 | 51.44 | 53.00 | triang (fallback) | 0.000 |
| /pm/punch_gill | pm_1 | 4 | 26.56 | 1.81 | 0.07 | 23.86 | 27.69 | triang (fallback) | 0.000 |
| /pm/punch_recesses | pm_1 | 2 | 23.75 | 0.11 | 0.00 | 23.67 | 23.83 | triang (fallback) | 0.000 |
| /pm/punch_ribbing | pm_1 | 2 | 23.57 | 0.32 | 0.01 | 23.34 | 23.80 | triang (fallback) | 0.000 |
| /sm/sort | sm_1, sm_2 | 13 | 11.78 | 3.32 | 0.28 | 8.58 | 21.27 | empirical_quantiles | 0.000 |
| /sm/transport | sm_1, sm_2 | 19 | 18.92 | 6.35 | 0.34 | 14.22 | 58.33 | empirical_quantiles | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | 101 | 36.27 | 10.95 | 0.30 | 10.84 | 52.20 | triang | 0.029 |
| /wt/pick_up_and_transport | wt_1, wt_2 | 29 | 27.72 | 2.01 | 0.07 | 25.81 | 29.53 | empirical_quantiles | 0.000 |

**Totals**: 374 successful completions across 21 activities. 5 failures excluded (2× /hbw/unload, 3× /vgr/pick_up_and_transport).

## 3. Resource-Specific Breakdowns

### 3.1 /vgr/pick_up_and_transport (vgr_1 vs vgr_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|
| vgr_1 | 65 | 34.23 | 14.23 | 0.42 | 10.84 | 52.20 | empirical_quantiles |
| vgr_2 | 36 | 39.96 | 4.18 | 0.10 | 30.48 | 46.38 | empirical_quantiles |

**Assessment**: vgr_1 has a much wider spread (CV=0.42 vs 0.10) and lower mean. vgr_1 serves both shop floors (picking up from both sides), while vgr_2 primarily transports from hbw_2. The pooled distribution (triang) is used in the spec; resource routing is handled by variant definitions.

### 3.2 /mm/mill (mm_1 vs mm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|
| mm_1 | 7 | 5.52 | 0.48 | 0.09 | 5.08 | 6.31 | triang (fallback) |
| mm_2 | 4 | 14.30 | 0.21 | 0.01 | 14.02 | 14.45 | triang (fallback) |

**Assessment**: **Major difference** — mm_1 is ~3× faster than mm_2. This likely reflects different milling operations (different variants use different resources). The pooled empirical_quantiles distribution captures the bimodal nature.

### 3.3 /mm/deburr (mm_1 vs mm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|
| mm_1 | 14 | 18.08 | 13.97 | 0.77 | 13.84 | 66.56 | empirical_quantiles |
| mm_2 | 5 | 14.19 | 0.09 | 0.01 | 14.09 | 14.27 | triang (fallback) |

**Assessment**: mm_1 has a long tail (max=66.56s) with most observations near 14s. mm_2 is very consistent (~14.2s). The pooled distribution captures the tail.

### 3.4 /ov/burn (ov_1 vs ov_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|
| ov_1 | 14 | 27.29 | 5.54 | 0.20 | 21.42 | 36.78 | empirical_quantiles |
| ov_2 | 18 | 32.92 | 5.36 | 0.16 | 26.44 | 41.53 | empirical_quantiles |

**Assessment**: ov_2 is ~5.6s slower on average. The pooled uniform distribution (loc=21.42, scale=20.11) captures the combined range.

### 3.5 /sm/sort (sm_1 vs sm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|
| sm_1 | 6 | 12.52 | 0.98 | 0.08 | 10.78 | 13.42 | triang (fallback) |
| sm_2 | 7 | 11.14 | 4.54 | 0.41 | 8.58 | 21.27 | triang (fallback) |

**Assessment**: Similar means but sm_2 has higher variability. Pooled empirical_quantiles used.

### 3.6 /sm/transport (sm_1 vs sm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|
| sm_1 | 9 | 23.62 | 13.02 | 0.55 | 18.92 | 58.33 | triang (fallback) |
| sm_2 | 10 | 14.69 | 0.27 | 0.02 | 14.22 | 14.97 | empirical_quantiles |

**Assessment**: **Major difference** — sm_1 is ~9s slower with high variability (long tail to 58.3s). sm_2 is very consistent (~14.7s). The pooled empirical_quantiles captures both modes.

### 3.7 /wt/pick_up_and_transport (wt_1 vs wt_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|
| wt_1 | 14 | 26.00 | 0.08 | 0.00 | 25.81 | 26.14 | empirical_quantiles |
| wt_2 | 15 | 29.32 | 0.13 | 0.00 | 29.09 | 29.53 | empirical_quantiles |

**Assessment**: Both resources are very consistent (CV < 0.01). wt_2 is ~3.3s slower, likely due to different transport distances. The pooled empirical_quantiles captures the bimodal distribution.

### 3.8 /mm/transport_from_to (mm_1 vs mm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|
| mm_1 | 1 | 12.39 | 0.00 | — | 12.39 | 12.39 | constant (fallback) |
| mm_2 | 2 | 12.33 | 0.18 | 0.01 | 12.20 | 12.45 | triang (fallback) |

**Assessment**: Very small sample (N=3 total). Both resources show similar times (~12.3s). Triangular fallback used.

## 4. Flagged Outliers (Kept as Real Variability)

| Activity | Resource | Value (s) | Group Mean (s) | Flag Reason |
|---|---|---|---|---|
| /hw/human_review | hw_1 | 185.06 | 46.81 | Extreme upper value (human timing variability) |
| /hw/human_review | hw_1 | 108.80 | 46.81 | Extreme upper value |
| /hw/human_review | hw_1 | 114.98 | 46.81 | Extreme upper value |
| /hw/human_review | hw_1 | 136.52 | 46.81 | Extreme upper value |
| /mm/deburr | mm_1 | 66.56 | 18.08 | Long tail (possible setup delay) |
| /sm/transport | sm_1 | 58.33 | 23.62 | Long tail (possible setup delay) |
| /mm/drill | mm_2 | 32.20 | 13.71 | Upper outlier |
| /mm/drill | mm_2 | 5.08 | 13.71 | Lower outlier |
| /vgr/pick_up_and_transport | vgr_1 | 10.84 | 34.23 | Lower outlier (short transport) |

**Policy**: All outliers are **kept** in the estimation. They represent real process variability (human timing, setup delays, different transport distances) that the simulation must reproduce.

## 5. Small Sample Warnings (N ≤ 5)

| Activity | N | Recommendation |
|---|---|---|
| /dm/cylindrical_drill | 2 | Triangular fallback (min=39.08, median=42.95, max=46.83). Very limited data. |
| /pm/punch_recesses | 2 | Triangular fallback (min=23.67, median=23.75, max=23.83). Near-constant. |
| /pm/punch_ribbing | 2 | Triangular fallback (min=23.34, median=23.57, max=23.80). Near-constant. |
| /mm/transport_from_to | 3 | Triangular fallback (min=12.20, median=12.33, max=12.45). Near-constant. |
| /dm/drill | 4 | Triangular fallback (min=15.81, median=25.38, max=41.95). Moderate spread. |
| /dm/lower | 4 | Triangular fallback (min=13.83, median=13.84, max=13.84). Near-constant. |
| /pm/punch_gill | 4 | Triangular fallback (min=23.86, median=27.34, max=27.69). Near-constant. |

These activities use triangular distributions bounded by observed min/median/max. With such small samples, the distributions are conservative approximations.

## 6. Failure Probabilities

| Activity | Attempts | Failures | Failure Probability |
|---|---|---|---|
| /hbw/unload | 37 | 2 | 5.41% |
| /vgr/pick_up_and_transport | 104 | 3 | 2.88% |
| All other activities | — | 0 | 0.00% |

Failures are modeled with `on_failure = "retry"` — a failed attempt is immediately retried as a new activity instance.

## 7. Distribution Fitting Summary

| Category | Count | Details |
|---|---|---|
| Parametric (passed gate) | 3 | /hbw/store_empty_bucket (uniform), /hbw/unload (triang), /ov/burn (uniform) |
| Empirical quantiles | 8 | /hbw/get_empty_bucket, /hbw/store, /hw/human_review, /mm/deburr, /mm/mill, /sm/sort, /sm/transport, /wt/pick_up_and_transport |
| Triangular fallback (N<10) | 9 | /dm/cylindrical_drill, /dm/drill, /dm/lower, /mm/drill, /mm/transport_from_to, /ov/temper, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing |
| Triangular (pooled, N≥30) | 1 | /vgr/pick_up_and_transport (no parametric fit passed KS test) |

## 8. Key Observations

1. **Resource heterogeneity is significant**: /mm/mill (mm_1 vs mm_2 differ by factor of ~2.6×), /sm/transport (sm_1 vs sm_2 differ by ~60%), and /wt/pick_up_and_transport (wt_1 vs wt_2 differ by ~13%) show clear resource-specific timing differences.

2. **Human review dominates variability**: /hw/human_review has CV=1.16 and a range of 0.3–185s, reflecting human operator timing. This is the most variable activity in the system.

3. **Near-constant activities**: /dm/lower (CV=0.001), /ov/temper (CV=0.01), /wt/pick_up_and_transport (CV=0.07), and several punch activities show very low variability, suggesting machine-controlled operations.

4. **Thin samples**: 7 of 21 activities have ≤4 observations. Their distributions are conservative triangular approximations.

5. **No data-defect removals**: All flagged outliers are retained as real process variability.
