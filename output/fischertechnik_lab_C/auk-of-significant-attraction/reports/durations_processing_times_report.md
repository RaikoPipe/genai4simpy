# Durations / Processing Times Report

## 1. Overview

Service times were extracted from the cleaned event log by computing `complete.timestamp − start.timestamp` for each activity instance. Only successful instances (`lifecycle:state = "success"`) were included — 374 of 379 total instances. The 5 failed instances (1.3%) were excluded because their retry behavior means their durations are not representative.

**Unit:** All durations are in **seconds** (native timestamp unit).

## 2. Methodology

- **Service time:** `time:timestamp` on `complete` row minus `time:timestamp` on `start` row, linked by `identifier:id`.
- **Filtering:** Only `lifecycle:state = "success"` instances (374 of 379).
- **Grouping:** Per activity × resource for activities running on multiple resources; per activity name only for single-resource activities.
- **Distribution fitting:** Parametric fits (gamma, lognormal, weibull, uniform, normal, triangular) evaluated via AIC with moment/tail gate and bootstrap KS test (B=99). For N < 30, empirical quantile tables or triangular fallbacks are used.

## 3. Service Time Statistics by Activity and Resource

### 3.1 Single-Resource Activities

| Activity | Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|----------|----------|---|----------|---------|-----|---------|---------|--------------------------|-----------|
| /dm/cylindrical_drill | dm_2 | 2 | 44.05 | 5.77 | 0.13 | 39.98 | 48.13 | triang (fallback) | 0.000 |
| /dm/drill | dm_2 | 4 | 27.91 | 10.94 | 0.39 | 16.62 | 42.74 | triang (fallback) | 0.000 |
| /dm/lower | dm_2 | 4 | 14.94 | 0.24 | 0.02 | 14.74 | 15.21 | triang (fallback) | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | 14 | 39.72 | 4.57 | 0.12 | 33.80 | 50.02 | empirical_quantiles | 0.000 |
| /hbw/store | hbw_1 | 13 | 38.61 | 3.57 | 0.09 | 31.51 | 42.41 | empirical_quantiles | 0.000 |
| /hbw/store_empty_bucket | hbw_2 | 34 | 38.23 | 3.68 | 0.10 | 31.75 | 45.16 | uniform | 0.000 |
| /hbw/unload | hbw_2 | 35 | 39.34 | 5.21 | 0.13 | 31.62 | 52.35 | triang | **0.054** |
| /hw/human_review | hw_1 | 17 | 42.53 | 52.98 | 1.25 | 0.83 | 186.44 | empirical_quantiles | 0.000 |
| /ov/temper | ov_1 | 8 | 53.69 | 2.66 | 0.05 | 52.30 | 59.66 | triang (fallback) | 0.000 |
| /pm/punch_gill | pm_1 | 4 | 27.32 | 1.57 | 0.06 | 25.10 | 28.52 | triang (fallback) | 0.000 |
| /pm/punch_recesses | pm_1 | 2 | 24.70 | 0.12 | 0.00 | 24.62 | 24.79 | triang (fallback) | 0.000 |
| /pm/punch_ribbing | pm_1 | 2 | 24.43 | 0.31 | 0.01 | 24.21 | 24.65 | triang (fallback) | 0.000 |

### 3.2 Multi-Resource Activities (Resource-Specific Durations)

#### /vgr/pick_up_and_transport

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|---------|--------------------------|-----------|
| vgr_1 | 65 | 37.29 | 16.20 | 0.43 | 12.12 | 82.65 | lognorm | **0.044** |
| vgr_2 | 36 | 41.12 | 4.55 | 0.11 | 30.65 | 48.52 | triang | 0.000 |

**Note:** vgr_1 shows high variability (CV=0.43) and all 3 failures occurred on vgr_1. vgr_2 is much more consistent.

#### /hbw activities (all on hbw_2 except get_empty_bucket and store on hbw_1)

Already listed in single-resource section above — hbw_1 handles `get_empty_bucket` and `store`; hbw_2 handles `unload` and `store_empty_bucket`.

#### /ov/burn

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|---------|--------------------------|-----------|
| ov_1 | 14 | 28.45 | 5.87 | 0.21 | 22.32 | 38.33 | empirical_quantiles | 0.000 |
| ov_2 | 18 | 33.90 | 5.50 | 0.16 | 26.53 | 43.13 | empirical_quantiles | 0.000 |

**Note:** ov_2 is ~19% slower than ov_1 (33.9s vs 28.5s).

#### /wt/pick_up_and_transport

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|---------|--------------------------|-----------|
| wt_1 | 14 | 29.58 | 1.13 | 0.04 | 25.92 | 30.72 | empirical_quantiles | 0.000 |
| wt_2 | 15 | 33.60 | 1.29 | 0.04 | 32.16 | 35.96 | empirical_quantiles | 0.000 |

**Note:** wt_2 is ~14% slower than wt_1 (33.6s vs 29.6s). Both have very low variability.

#### /mm/deburr

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|---------|--------------------------|-----------|
| mm_1 | 14 | 19.06 | 13.93 | 0.73 | 14.76 | 67.43 | empirical_quantiles | 0.000 |
| mm_2 | 5 | 15.45 | 0.26 | 0.02 | 15.01 | 15.65 | triang (fallback) | 0.000 |

**Note:** mm_1 has high variability (CV=0.73) with one outlier at 67.43s. mm_2 is very consistent.

#### /mm/drill

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|---------|--------------------------|-----------|
| mm_2 | 8 | 14.91 | 9.17 | 0.62 | 6.16 | 33.74 | triang (fallback) | 0.000 |

#### /mm/mill

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|---------|--------------------------|-----------|
| mm_1 | 7 | 6.43 | 0.38 | 0.06 | 5.96 | 7.02 | triang (fallback) | 0.000 |
| mm_2 | 4 | 15.86 | 0.72 | 0.05 | 15.13 | 16.76 | triang (fallback) | 0.000 |

**Note:** mm_2 is ~147% slower than mm_1 (15.9s vs 6.4s). This is a major difference — likely due to different workpiece types or machine configurations.

#### /mm/transport_from_to

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|---------|--------------------------|-----------|
| mm_1 | 1 | 13.13 | 0.00 | — | 13.13 | 13.13 | constant (fallback) | 0.000 |
| mm_2 | 2 | 14.70 | 2.31 | 0.16 | 13.07 | 16.33 | triang (fallback) | 0.000 |

#### /sm/sort

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|---------|--------------------------|-----------|
| sm_1 | 6 | 13.78 | 0.88 | 0.06 | 12.33 | 14.91 | triang (fallback) | 0.000 |
| sm_2 | 7 | 12.78 | 4.71 | 0.37 | 9.94 | 23.18 | triang (fallback) | 0.000 |

#### /sm/transport

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|---------|--------------------------|-----------|
| sm_1 | 9 | 25.04 | 13.25 | 0.53 | 19.73 | 60.30 | triang (fallback) | 0.000 |
| sm_2 | 10 | 16.09 | 0.54 | 0.03 | 15.51 | 17.43 | empirical_quantiles | 0.000 |

**Note:** sm_1 is ~56% slower than sm_2 (25.0s vs 16.1s) and has much higher variability (CV=0.53 vs 0.03), with one outlier at 60.30s.

## 4. Flagged Outliers (Kept)

The following outliers were detected but **kept** as they represent real process variability:

| Activity | Resource | N | Outlier Value(s) (s) | Reason kept |
|----------|----------|---|----------------------|-------------|
| /mm/deburr | mm_1 | 14 | 67.43 | Real variability; not a data defect |
| /sm/transport | sm_1 | 9 | 60.30 | Real variability; not a data defect |
| /hw/human_review | hw_1 | 17 | 186.44 | Human activity inherently variable |
| /vgr/pick_up_and_transport | vgr_1 | 65 | 82.65 | High variability on vgr_1 (CV=0.43) |

## 5. Failure Summary

| Activity | Resource | Total Attempts | Failures | Failure Probability |
|----------|----------|---------------|----------|---------------------|
| /hbw/unload | hbw_2 | 37 | 2 | 5.4% |
| /vgr/pick_up_and_transport | vgr_1 | 68 | 3 | 4.4% |
| /vgr/pick_up_and_transport | vgr_2 | 36 | 0 | 0.0% |
| All other activities | — | — | 0 | 0.0% |

**Total:** 5 failures out of 379 instances (1.3%). Failed instances are excluded from duration estimation; their retry attempts are counted as separate successful instances.

## 6. Low-Sample Activities (N < 10)

The following activities have very few observations, limiting the reliability of distribution fitting:

| Activity | Resource | N | Recommendation |
|----------|----------|---|----------------|
| /dm/cylindrical_drill | dm_2 | 2 | triang fallback (min, median, max) |
| /dm/drill | dm_2 | 4 | triang fallback |
| /dm/lower | dm_2 | 4 | triang fallback |
| /mm/mill | mm_2 | 4 | triang fallback |
| /mm/transport_from_to | mm_1 | 1 | constant (single observation) |
| /mm/transport_from_to | mm_2 | 2 | triang fallback |
| /ov/temper | ov_1 | 8 | triang fallback |
| /pm/punch_gill | pm_1 | 4 | triang fallback |
| /pm/punch_recesses | pm_1 | 2 | triang fallback |
| /pm/punch_ribbing | pm_1 | 2 | triang fallback |
| /sm/sort | sm_1 | 6 | triang fallback |
| /sm/sort | sm_2 | 7 | triang fallback |

## 7. Key Findings

1. **Resource-specific durations matter:** Several activities show significant differences between resources:
   - `/mm/mill`: mm_1 (6.4s) vs mm_2 (15.9s) — 147% difference
   - `/sm/transport`: sm_1 (25.0s) vs sm_2 (16.1s) — 56% difference
   - `/ov/burn`: ov_1 (28.5s) vs ov_2 (33.9s) — 19% difference
   - `/wt/pick_up_and_transport`: wt_1 (29.6s) vs wt_2 (33.6s) — 14% difference

2. **Human review is highly variable:** `/hw/human_review` has CV=1.25 (mean=42.5s, range 0.8–186.4s), reflecting unpredictable human behavior.

3. **Failures are rare but concentrated:** All failures occurred on `/hbw/unload` (hbw_2) and `/vgr/pick_up_and_transport` (vgr_1 only).

4. **Most automated activities are consistent:** Activities like `/dm/lower` (CV=0.02), `/wt/pick_up_and_transport` (CV=0.04), and `/mm/deburr` on mm_2 (CV=0.02) show very low variability.
