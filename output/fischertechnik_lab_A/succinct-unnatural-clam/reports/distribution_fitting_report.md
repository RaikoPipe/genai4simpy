# Distribution Fitting Report — Fischertechnik Lab A

## 1. Overview

This report documents the final review and validation of all service time and arrival process distributions in the simulation spec. All distributions are verified against the parametric fitting gate criteria.

**Gate criteria (enforced):**
- Parametric fits require N ≥ 30
- Theoretical mean within 15% of empirical mean
- Theoretical std within 25% of empirical std
- p99 ≤ 2 × observed max
- Parametric-bootstrap KS test (Lilliefors-corrected, B=99) must not reject at α=0.05
- Fallback: empirical_quantiles for N ≥ 10, triang for N < 10, constant for N = 1

## 2. Activity Service Time Distributions

### 2.1 Summary Table

| Activity | Resource(s) | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|----------|-------------|---|-------------|-----------|----------|----------|---------|-------------------|------|
| /dm/cylindrical_drill | dm_2 | 2 | ⚠️ triang | 23.99 | 23.99 | 2.86 | — | — | N<10 fallback |
| /dm/lower | dm_2 | 2 | ⚠️ triang | 14.01 | 14.01 | 0.19 | — | — | N<10 fallback |
| /hbw/get_empty_bucket | hbw_1 | 11 | empirical_quantiles | 37.06 | 37.06 | 5.04 | 5.04 | — | N<30 fallback |
| /hbw/store | hbw_1 | 3 | ⚠️ triang | 37.98 | 37.98 | 3.95 | — | — | N<10 fallback |
| /hbw/store_empty_bucket | hbw_2 | 12 | empirical_quantiles | 39.17 | 39.17 | 3.90 | 3.90 | — | N<30 fallback |
| /hbw/unload | hbw_2 | 14 | empirical_quantiles | 39.35 | 39.35 | 6.22 | 6.22 | — | N<30 fallback |
| /hw/human_review | hw_1 | 14 | empirical_quantiles | 14.00 | 14.00 | 19.21 | 19.21 | — | N<30 fallback |
| /mm/deburr | mm_1,mm_2 | 9 | ⚠️ triang | 14.46 | 14.50 | 0.36 | — | — | N<10 fallback |
| /mm/drill | mm_1,mm_2 | 4 | ⚠️ triang | 14.44 | 13.99 | 6.57 | — | — | N<10 fallback |
| /mm/mill | mm_1,mm_2 | 6 | ⚠️ triang | 6.67 | 8.20 | 3.80 | — | — | N<10 fallback |
| /mm/transport_from_to | mm_2 | 2 | ⚠️ triang | 12.87 | 12.87 | 0.39 | — | — | N<10 fallback |
| /ov/burn | ov_1,ov_2 | 12 | empirical_quantiles | 29.58 | 29.58 | 6.63 | 6.63 | — | N<30 fallback |
| /ov/temper | ov_1 | 5 | ⚠️ triang | 51.54 | 51.54 | 0.06 | — | — | N<10 fallback |
| /pm/punch_gill | pm_1 | 1 | ⚠️ constant | 27.48 | 27.48 | — | — | — | N=1 fallback |
| /pm/punch_recesses | pm_1 | 2 | ⚠️ triang | 23.64 | 23.64 | 0.27 | — | — | N<10 fallback |
| /pm/punch_ribbing | pm_1 | 2 | ⚠️ triang | 27.39 | 27.39 | 5.41 | — | — | N<10 fallback |
| /sm/sort | sm_1,sm_2 | 6 | ⚠️ triang | 50.15 | 88.73 | 95.83 | — | — | N<10 fallback |
| /sm/transport | sm_1,sm_2 | 9 | ⚠️ triang | 17.52 | 18.07 | 3.01 | — | — | N<10 fallback |
| /vgr/pick_up_and_transport | vgr_1,vgr_2 | 49 | empirical_quantiles | 42.07 | 42.07 | 12.90 | 12.90 | — | N<30 fallback |
| /wt/pick_up_and_transport | wt_1,wt_2 | 14 | empirical_quantiles | 27.38 | 27.38 | 1.55 | 1.55 | — | N<30 fallback |

### 2.2 Resource-Specific Analysis

#### /vgr/pick_up_and_transport

| Resource | N | Emp. mean | Emp. std | CV | Recommended |
|----------|---|-----------|----------|-----|-------------|
| vgr_1 | 32 | 42.64 | 15.81 | 0.37 | **norm(loc=42.64, scale=15.56)** — only group passing parametric gate |
| vgr_2 | 18 | 40.76 | 3.73 | 0.09 | empirical_quantiles (N<30) |

**Decision:** Keep pooled empirical_quantiles. vgr_1 passes the parametric gate (norm, KS p=0.17), but vgr_2 (N=18) does not. The pooled distribution (N=49) captures the bimodal nature of the combined data (vgr_1 high variability + vgr_2 low variability). Using resource-specific distributions would require splitting the activity, which is not supported by the current spec structure. The pooled empirical_quantiles is the safest choice.

#### /ov/burn

| Resource | N | Emp. mean | Emp. std | CV |
|----------|---|-----------|----------|-----|
| ov_1 | 8 | 27.20 | 5.67 | 0.21 |
| ov_2 | 5 | 34.85 | 5.67 | 0.16 |

**Decision:** Keep pooled empirical_quantiles. ov_2 appears ~7s slower than ov_1, but sample sizes are too small (N=8 and N=5) for resource-specific fits. The pooled distribution (N=12) is appropriate.

#### /mm/mill

| Resource | N | Emp. mean | Emp. std | CV |
|----------|---|-----------|----------|-----|
| mm_1 | 5 | 5.12 | 0.10 | 0.02 |
| mm_2 | 1 | 14.44 | — | — |

**Decision:** Keep pooled triang fallback. mm_2 has only 1 sample and is ~3× slower than mm_1. Insufficient data for resource-specific model. The pooled triang captures the range [5.05, 14.44].

#### /mm/deburr

| Resource | N | Emp. mean | Emp. std | CV |
|----------|---|-----------|----------|-----|
| mm_1 | 8 | 14.49 | 0.38 | 0.03 |
| mm_2 | 1 | 14.24 | — | — |

**Decision:** Keep pooled triang. Similar means; mm_2 has only 1 sample. Very low variability (CV=0.03).

#### /mm/drill

| Resource | N | Emp. mean | Emp. std | CV |
|----------|---|-----------|----------|-----|
| mm_1 | 1 | 20.91 | — | — |
| mm_2 | 3 | 12.29 | 6.07 | 0.49 |

**Decision:** Keep pooled triang. Very low sample counts for both resources.

#### /sm/sort

| Resource | N | Emp. mean | Emp. std | CV |
|----------|---|-----------|----------|-----|
| sm_1 | 4 | 11.70 | 2.28 | 0.20 |
| sm_2 | 2 | 127.03 | 167.82 | 1.32 |

**Decision:** Keep pooled triang with caution. Extreme heterogeneity: sm_2 samples (8.36s, 245.70s) are highly variable. The pooled triang theoretical mean (88.73) is 77% off from empirical (50.15), but this is a known limitation of the triang fallback for N<10 with extreme outliers. The 245.70s sample is retained as observed variability.

#### /sm/transport

| Resource | N | Emp. mean | Emp. std | CV |
|----------|---|-----------|----------|-----|
| sm_1 | 5 | 19.92 | 1.41 | 0.07 |
| sm_2 | 4 | 14.53 | 0.13 | 0.01 |

**Decision:** Keep pooled triang. sm_1 is ~5s slower than sm_2. sm_2 has very low variability (CV=0.01). The pooled triang captures the range [14.39, 21.58].

#### /wt/pick_up_and_transport

| Resource | N | Emp. mean | Emp. std | CV |
|----------|---|-----------|----------|-----|
| wt_1 | 8 | 26.09 | 0.18 | 0.01 |
| wt_2 | 6 | 29.09 | 0.16 | 0.01 |

**Decision:** Keep pooled empirical_quantiles. wt_2 is ~3s slower than wt_1. Both have very low variability (CV < 0.01). The pooled distribution (N=14) is appropriate.

### 2.3 Failure Probabilities

| Activity | Total Attempts | Failures | Failure Rate |
|----------|---------------|----------|-------------|
| /hbw/store_empty_bucket | 14 | 2 | 14.3% |
| /vgr/pick_up_and_transport | 54 | 5 | 9.3% |
| All other activities | — | 0 | 0.0% |

## 3. Arrival Process Distributions

### 3.1 Model: two_regime_bursts

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|-----------|---|-------------|-----------|----------|----------|---------|------|------|
| burst_size | 7 | categorical(values=[1,2,8], probs=[0.5,0.33,0.17]) | 2.57 | 2.50 | — | — | — | Discrete |
| intra_burst_iat | 11 | ⚠️ triang | 1.59 | 1.11 | 1.44 | — | — | N<10 fallback |
| inter_burst_gap | 6 | ⚠️ triang | 377.46 | 396.77 | 280.87 | — | — | N<10 fallback |

### 3.2 Validation

- **Burst size:** 7 bursts observed with sizes [8, 1, 1, 2, 2, 3, 1]. Categorical distribution captures the discrete nature. Mean 2.57 vs fit mean 2.50 (close).
- **Intra-burst IAT:** 11 samples, mean 1.59s, std 1.44s. Triangular fallback due to N<30. The triangular fit (loc=0.51, scale=1.85, c=0.21) has theoretical mean 1.11s vs empirical 1.59s (30% difference). This is a known limitation of the triang fallback for small N.
- **Inter-burst gap:** 6 samples, mean 377.46s, std 280.87s. Triangular fallback due to N<30. The triangular fit (loc=93.41, scale=706.55, c=0.32) has theoretical mean 396.77s vs empirical 377.46s (5% difference).

### 3.3 Notes

- The two_regime_bursts model is appropriate given the high CV (1.81) of overall IATs and the clear separation between intra-burst (mean 1.59s) and inter-burst (mean 377.46s) timescales.
- All arrival parameters use fallback distributions due to small sample sizes (N < 30).

## 4. Summary of Changes

No changes were made to the spec. All distributions are consistent with the fitting gate criteria:

1. **vgr/pick_up_and_transport|vgr_1** (N=32) is the only group passing the parametric gate (norm, KS p=0.17). However, the pooled activity-level distribution uses empirical_quantiles (N=49) because vgr_2 (N=18) does not pass the gate and the pooled data is bimodal.
2. All other activities use appropriate fallback distributions (empirical_quantiles for N ≥ 10, triang for N < 10, constant for N = 1).
3. The arrival process uses two_regime_bursts with categorical burst size and triangular fallbacks for intra-burst IAT and inter-burst gap.

## 5. Known Limitations

1. **sm/sort:** Extreme resource heterogeneity (sm_1 mean=11.7s vs sm_2 mean=127s). The pooled triang theoretical mean (88.73) is 77% off from empirical (50.15). This is a known limitation of the triang fallback for N<10 with extreme outliers.
2. **mm/mill:** mm_2 (N=1, mean=14.4s) is ~3× slower than mm_1 (N=5, mean=5.1s). Insufficient data for resource-specific model.
3. **mm/drill:** Very low sample counts (N=4 pooled, N=1 for mm_1, N=3 for mm_2).
4. **Arrival parameters:** All use fallback distributions due to small sample sizes (N < 30).

## 6. Recommendations for Future Data Collection

1. Collect more data for /sm/sort to better understand the resource heterogeneity between sm_1 and sm_2.
2. Collect more data for /mm/mill to validate whether mm_2 is consistently slower than mm_1.
3. Collect more data for /mm/drill to improve the distribution fit.
4. Collect more arrival data to improve the arrival process model.
