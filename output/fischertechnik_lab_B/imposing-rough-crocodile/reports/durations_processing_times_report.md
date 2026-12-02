# Durations & Processing Times Report

## 1. Methodology

- **Source**: Cleaned event log (`eventlog_cleaned.parquet`), 38 cases, 461 activity instances.
- **Duration computation**: `actual_duration = operation_end_time − time:timestamp` from `start` lifecycle transition rows only.
- **Unit**: Seconds.
- **Grouping**: Primary grouping by activity × resource; pooled at activity level for spec due to low N on many resource-specific combos.
- **Failure handling**: Failed attempts included in pooled fits; failure probabilities computed separately.
- **Distribution fitting**: Gate-based approach — parametric fits must pass moment/tail gate + bootstrap KS test (B=99). Falls back to empirical quantiles (N≥10) or triangular (N<10).
- **No censored cases excluded** (initial_state.excluded_from_estimation is empty).

## 2. Activity-Level Duration Summary

| Activity | Resource(s) | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Recommended Distribution | Failure Rate |
|----------|-------------|---|----------|---------|-----|---------|------------|---------|--------------------------|-------------|
| /hbw/unload | hbw_2 | 36 | 41.14 | 5.74 | 0.14 | 33.42 | 39.80 | 53.46 | triang | 5.26% |
| /hbw/store_empty_bucket | hbw_2 | 35 | 38.06 | 6.12 | 0.16 | 9.39 | 39.18 | 45.53 | empirical_quantiles | 5.41% |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | 126 | 39.92 | 11.50 | 0.29 | 12.20 | 44.66 | 55.34 | empirical_quantiles | 0.79% |
| /ov/burn | ov_1, ov_2 | 33 | 35.28 | 31.00 | 0.88 | 9.53 | 29.32 | 219.82 | empirical_quantiles | 0.00% |
| /ov/temper | ov_1 | 14 | 53.62 | 1.44 | 0.03 | 51.33 | 53.46 | 55.81 | empirical_quantiles | 0.00% |
| /wt/pick_up_and_transport | wt_1, wt_2 | 37 | 31.09 | 3.10 | 0.10 | 29.18 | 30.11 | 35.31 | gamma | 9.76% |
| /mm/mill | mm_1, mm_2 | 19 | 8.76 | 3.80 | 0.43 | 5.92 | 6.51 | 15.98 | empirical_quantiles | 0.00% |
| /mm/deburr | mm_1, mm_2 | 25 | 15.68 | 0.88 | 0.06 | 14.81 | 15.48 | 18.42 | empirical_quantiles | 0.00% |
| /mm/drill | mm_2 | 7 | 12.21 | 5.62 | 0.46 | 6.12 | 16.27 | 17.42 | triang | 0.00% |
| /mm/transport_from_to | mm_1 | 3 | 16.62 | 6.10 | 0.37 | 12.99 | 13.01 | 23.82 | triang | 0.00% |
| /sm/sort | sm_1, sm_2 | 16 | 15.64 | 6.10 | 0.39 | 9.96 | 12.59 | 48.49 | empirical_quantiles | 0.00% |
| /sm/transport | sm_1, sm_2 | 21 | 21.12 | 4.80 | 0.23 | 15.15 | 19.67 | 45.29 | empirical_quantiles | 0.00% |
| /hw/human_review | hw_1 | 30 | 17.90 | 28.05 | 1.57 | 0.73 | 3.49 | 98.39 | empirical_quantiles | 0.00% |
| /hbw/get_empty_bucket | hbw_1 | 15 | 40.44 | 5.23 | 0.13 | 34.34 | 38.23 | 52.51 | empirical_quantiles | 0.00% |
| /hbw/store | hbw_1 | 14 | 38.95 | 2.82 | 0.07 | 34.98 | 39.07 | 43.41 | empirical_quantiles | 0.00% |
| /pm/punch_gill | pm_1 | 3 | 29.65 | 1.94 | 0.07 | 28.28 | 28.81 | 31.86 | triang | 0.00% |
| /pm/punch_recesses | pm_1 | 5 | 24.74 | 0.71 | 0.03 | 23.93 | 24.61 | 25.89 | triang | 0.00% |
| /pm/punch_ribbing | pm_1 | 5 | 25.77 | 3.79 | 0.15 | 23.96 | 24.06 | 32.54 | triang | 0.00% |
| /dm/lower | dm_2 | 4 | 16.10 | 2.05 | 0.13 | 14.81 | 15.22 | 19.15 | triang | 0.00% |
| /dm/cylindrical_drill | dm_2 | 4 | 32.00 | 2.95 | 0.09 | 27.73 | 32.88 | 34.50 | triang | 0.00% |

## 3. Activity-Resource Level Details

### 3.1 /hbw/unload (hbw_2)
| Stat | Value |
|------|-------|
| N | 36 (38 attempts, 2 failures) |
| Mean | 41.14s | Std | 5.74s | CV | 0.14 |
| Min | 33.42s | Median | 39.80s | Max | 53.46s |
| Distribution | triang(c=0.0, loc=33.42, scale=23.08) — passed bootstrap KS (p=0.43) |

### 3.2 /hbw/store_empty_bucket (hbw_2)
| Stat | Value |
|------|-------|
| N | 34 (36 attempts, 2 failures) |
| Mean | 38.04s | Std | 6.12s | CV | 0.16 |
| Min | 9.39s | Median | 39.18s | Max | 45.53s |
| Distribution | empirical_quantiles — no parametric fit passed gate |
| Note | One extreme low value (9.39s) — likely a failed attempt that exited early |

### 3.3 /vgr/pick_up_and_transport
| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|----------|---|----------|---------|-----|---------|---------|
| vgr_1 | 84 | 38.82 | 13.41 | 0.35 | 12.20 | 55.34 |
| vgr_2 | 42 | 42.11 | 4.48 | 0.11 | 31.34 | 48.93 |
| **Pooled** | **126** | **39.92** | **11.50** | **0.29** | **12.20** | **55.34** |

- vgr_1 has higher variability (CV=0.35) due to diverse transport roles; vgr_2 is more consistent (CV=0.11).
- Pooled distribution: empirical_quantiles.

### 3.4 /ov/burn
| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|----------|---|----------|---------|-----|---------|---------|
| ov_1 | 21 | 27.98 | 5.26 | 0.19 | 21.67 | 38.44 |
| ov_2 | 12 | 48.04 | 54.81 | 1.14 | 9.53 | 219.82 |
| **Pooled** | **33** | **35.28** | **31.00** | **0.88** | **9.53** | **219.82** |

- **FLAGGED**: ov_2 has one extreme outlier at 219.82s (vs median ~35s). This is kept as real variability.
- ov_1 (burn+temper station) is faster and more consistent than ov_2 (burn-only station).

### 3.5 /ov/temper (ov_1)
| Stat | Value |
|------|-------|
| N | 14 |
| Mean | 53.62s | Std | 1.44s | CV | 0.03 |
| Min | 51.33s | Median | 53.46s | Max | 55.81s |
| Distribution | empirical_quantiles — very low variability (CV=0.03) |

### 3.6 /wt/pick_up_and_transport
| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Failure Rate |
|----------|---|----------|---------|-----|---------|---------|-------------|
| wt_1 | 23 | 29.84 | 0.68 | 0.02 | 29.18 | 32.48 | 14.81% |
| wt_2 | 14 | 33.14 | 0.80 | 0.02 | 32.47 | 35.31 | 0.00% |
| **Pooled** | **37** | **31.09** | **3.10** | **0.10** | **29.18** | **35.31** | **9.76%** |

- All 4 failures occurred on wt_1.
- wt_1 is ~3s faster than wt_2; both have very low CV (0.02).
- Pooled distribution: gamma(a=0.85, loc=29.18, scale=2.23).

### 3.7 /mm/mill
| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|----------|---|----------|---------|-----|---------|---------|
| mm_1 | 15 | 6.96 | 2.24 | 0.32 | 5.92 | 14.93 |
| mm_2 | 4 | 15.54 | 0.34 | 0.02 | 15.19 | 15.98 |
| **Pooled** | **19** | **8.76** | **3.80** | **0.43** | **5.92** | **15.98** |

- **FLAGGED**: mm_1 is ~2.2x faster than mm_2. This is a significant resource difference but mm_2 has only N=4.
- Pooled distribution: empirical_quantiles.

### 3.8 /mm/deburr
| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|----------|---|----------|---------|-----|---------|---------|
| mm_1 | 21 | 15.72 | 0.92 | 0.06 | 14.81 | 18.42 |
| mm_2 | 4 | 15.47 | 0.34 | 0.02 | 15.05 | 15.85 |
| **Pooled** | **25** | **15.68** | **0.88** | **0.06** | **14.81** | **18.42** |

- Very consistent across resources (both ~15.5s). Low CV (0.06).

### 3.9 /mm/drill (mm_2)
| Stat | Value |
|------|-------|
| N | 7 |
| Mean | 12.21s | Std | 5.62s | CV | 0.46 |
| Min | 6.12s | Median | 16.27s | Max | 17.42s |
| Distribution | triang — low N fallback |

### 3.10 /mm/transport_from_to (mm_1)
| Stat | Value |
|------|-------|
| N | 3 |
| Mean | 16.62s | Std | 6.10s | CV | 0.37 |
| Min | 12.99s | Median | 13.01s | Max | 23.82s |
| Distribution | triang — low N fallback |

### 3.11 /sm/sort
| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|----------|---|----------|---------|-----|---------|---------|
| sm_1 | 10 | 18.34 | 11.11 | 0.61 | 11.91 | 48.49 |
| sm_2 | 6 | 11.15 | 0.80 | 0.07 | 9.96 | 12.03 |
| **Pooled** | **16** | **15.64** | **6.10** | **0.39** | **9.96** | **48.49** |

- sm_1 has one extreme outlier (48.49s) inflating its mean. sm_2 is very consistent.

### 3.12 /sm/transport
| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|----------|---|----------|---------|-----|---------|---------|
| sm_1 | 13 | 24.43 | 7.27 | 0.30 | 19.46 | 45.29 |
| sm_2 | 8 | 15.76 | 0.64 | 0.04 | 15.15 | 17.14 |
| **Pooled** | **21** | **21.12** | **4.80** | **0.23** | **15.15** | **45.29** |

- sm_1 is ~55% slower than sm_2. sm_1 has one outlier (45.29s).

### 3.13 /hw/human_review (hw_1)
| Stat | Value |
|------|-------|
| N | 30 |
| Mean | 17.90s | Std | 28.05s | CV | 1.57 |
| Min | 0.73s | Median | 3.49s | Max | 98.39s |
| Distribution | empirical_quantiles — highly right-skewed |
| Note | Very high CV (1.57). Median is 3.49s but mean is 17.90s due to long-tail outliers. |

### 3.14 /hbw/get_empty_bucket (hbw_1)
| Stat | Value |
|------|-------|
| N | 15 |
| Mean | 40.44s | Std | 5.23s | CV | 0.13 |
| Min | 34.34s | Median | 38.23s | Max | 52.51s |
| Distribution | empirical_quantiles |

### 3.15 /hbw/store (hbw_1)
| Stat | Value |
|------|-------|
| N | 14 |
| Mean | 38.95s | Std | 2.82s | CV | 0.07 |
| Min | 34.98s | Median | 39.07s | Max | 43.41s |
| Distribution | empirical_quantiles |

### 3.16 /pm/punch_gill (pm_1)
| Stat | Value |
|------|-------|
| N | 3 |
| Mean | 29.65s | Std | 1.94s | CV | 0.07 |
| Min | 28.28s | Median | 28.81s | Max | 31.86s |
| Distribution | triang — low N fallback |

### 3.17 /pm/punch_recesses (pm_1)
| Stat | Value |
|------|-------|
| N | 5 |
| Mean | 24.74s | Std | 0.71s | CV | 0.03 |
| Min | 23.93s | Median | 24.61s | Max | 25.89s |
| Distribution | triang — low N fallback |

### 3.18 /pm/punch_ribbing (pm_1)
| Stat | Value |
|------|-------|
| N | 5 |
| Mean | 25.77s | Std | 3.79s | CV | 0.15 |
| Min | 23.96s | Median | 24.06s | Max | 32.54s |
| Distribution | triang — low N fallback |

### 3.19 /dm/lower (dm_2)
| Stat | Value |
|------|-------|
| N | 4 |
| Mean | 16.10s | Std | 2.05s | CV | 0.13 |
| Min | 14.81s | Median | 15.22s | Max | 19.15s |
| Distribution | triang — low N fallback |

### 3.20 /dm/cylindrical_drill (dm_2)
| Stat | Value |
|------|-------|
| N | 4 |
| Mean | 32.00s | Std | 2.95s | CV | 0.09 |
| Min | 27.73s | Median | 32.88s | Max | 34.50s |
| Distribution | triang — low N fallback |

## 4. Failure Analysis

### 4.1 Activities with Observed Failures

| Activity | Resource | Total Attempts | Failures | Failure Rate |
|----------|----------|---------------|----------|-------------|
| /wt/pick_up_and_transport | wt_1 | 27 | 4 | 14.81% |
| /wt/pick_up_and_transport | wt_2 | 14 | 0 | 0.00% |
| /wt/pick_up_and_transport | **Pooled** | **37** | **4** | **9.76%** |
| /hbw/unload | hbw_2 | 38 | 2 | 5.26% |
| /hbw/store_empty_bucket | hbw_2 | 36 | 2 | 5.56% |
| /vgr/pick_up_and_transport | vgr_1 | 85 | 1 | 1.18% |
| /vgr/pick_up_and_transport | vgr_2 | 42 | 0 | 0.00% |
| /vgr/pick_up_and_transport | **Pooled** | **126** | **1** | **0.79%** |

### 4.2 Activities with No Failures

All other 14 activities had 0 observed failures across all instances.

### 4.3 Failure Duration Comparison

- **/wt/pick_up_and_transport**: All 4 failures on wt_1. Success durations on wt_1: mean=29.84s. Failure durations are included in the pooled fit.
- **/hbw/unload**: 2 failures out of 38 attempts. Failure durations included in pooled fit.
- **/hbw/store_empty_bucket**: 2 failures out of 36 attempts. One failure produced the extreme low value (9.39s).
- **/vgr/pick_up_and_transport**: 1 failure on vgr_1 out of 85 attempts.

## 5. Flagged Outliers (Kept as Real Variability)

| Activity | Resource | Value (s) | Context |
|----------|----------|-----------|---------|
| /ov/burn | ov_2 | 219.82 | Extreme outlier vs median ~35s. Kept as real variability. |
| /hw/human_review | hw_1 | 98.39 | Long-tail outlier. Median=3.49s, mean=17.90s. |
| /hw/human_review | hw_1 | 88.18 | Second-longest review. |
| /sm/sort | sm_1 | 48.49 | Outlier vs median ~13s. |
| /sm/transport | sm_1 | 45.29 | Outlier vs median ~20s. |
| /hbw/store_empty_bucket | hbw_2 | 9.39 | Very short — likely a failed attempt. |
| /mm/mill | mm_1 | 14.93 | Outlier vs median ~6.35s. |

## 6. Distribution Fitting Summary

| Activity | N | Recommended Family | Passed Gate? | Notes |
|----------|---|-------------------|--------------|-------|
| /hbw/unload | 36 | triang | ✅ Yes (KS p=0.43) | Best AIC among valid fits |
| /hbw/store_empty_bucket | 35 | empirical_quantiles | ❌ No parametric passed | Outlier at 9.39s prevents fit |
| /vgr/pick_up_and_transport | 126 | empirical_quantiles | ❌ No parametric passed | High variability (CV=0.29) |
| /ov/burn | 33 | empirical_quantiles | ❌ No parametric passed | Extreme outlier at 219.82s |
| /ov/temper | 14 | empirical_quantiles | N<30 fallback | Very low CV (0.03) |
| /wt/pick_up_and_transport | 37 | gamma | ✅ Yes | a=0.85, loc=29.18, scale=2.23 |
| /mm/mill | 19 | empirical_quantiles | N<30 fallback | |
| /mm/deburr | 25 | empirical_quantiles | N<30 fallback | Very low CV (0.06) |
| /mm/drill | 7 | triang | N<10 fallback | |
| /mm/transport_from_to | 3 | triang | N<10 fallback | |
| /sm/sort | 16 | empirical_quantiles | N<30 fallback | |
| /sm/transport | 21 | empirical_quantiles | N<30 fallback | |
| /hw/human_review | 30 | empirical_quantiles | ❌ No parametric passed | Extreme skew (CV=1.57) |
| /hbw/get_empty_bucket | 15 | empirical_quantiles | N<30 fallback | |
| /hbw/store | 14 | empirical_quantiles | N<30 fallback | |
| /pm/punch_gill | 3 | triang | N<10 fallback | |
| /pm/punch_recesses | 5 | triang | N<10 fallback | |
| /pm/punch_ribbing | 5 | triang | N<10 fallback | |
| /dm/lower | 4 | triang | N<10 fallback | |
| /dm/cylindrical_drill | 4 | triang | N<10 fallback | |

## 7. Key Observations

1. **Low-variability activities** (CV < 0.1): /ov/temper (0.03), /mm/deburr (0.06), /hbw/store (0.07), /pm/punch_recesses (0.03), /dm/cylindrical_drill (0.09), /wt/pick_up_and_transport per-resource (0.02). These are highly deterministic processes.

2. **High-variability activities** (CV > 0.5): /hw/human_review (1.57), /ov/burn (0.88, driven by ov_2 outlier). These require careful distribution modeling.

3. **Resource specialization**: Clear differences between mm_1 and mm_2 for /mm/mill (2.2x speed difference), and between sm_1 and sm_2 for /sm/transport (55% difference). These are documented in assumptions.

4. **Failure concentration**: All wt failures on wt_1 (14.81% vs 0% on wt_2). All vgr failures on vgr_1 (1.18% vs 0% on vgr_2).

5. **Low-sample activities**: 7 activities have N < 10 and use triangular fallback distributions. These are /mm/transport_from_to (N=3), /pm/punch_gill (N=3), /dm/lower (N=4), /dm/cylindrical_drill (N=4), /mm/drill (N=7), /pm/punch_recesses (N=5), /pm/punch_ribbing (N=5).

## 8. Spec Activities Written

The spec `activities` section has been written with 20 activity entries, each containing:
- `eligible_resources`: List of resources that can perform the activity
- `duration`: Recommended distribution with parameters, mean, and sample size
- `failure_probability`: Empirical failure rate (failed / total attempts)
- `on_failure`: "retry" (per modeling context)

Source: `fit_activity_durations` tool (group_by="activity" for pooled, group_by="activity_resource" for detailed analysis).
