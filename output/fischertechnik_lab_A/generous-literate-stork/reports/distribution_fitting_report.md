# Distribution Fitting Report — Fischertechnik Lab A

## 1. Overview

| Parameter | Value |
|-----------|-------|
| Activity instances | 192 |
| Successful completions used | 184 |
| Failed attempts | 8 |
| Cases excluded | 4 (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) |
| Distinct activities | 20 |
| Duration unit | seconds |
| Duration formula | `operation_end_time − time:timestamp` at `lifecycle:transition = 'start'` |

**Fitting gate enforced:** A parametric family is used only when N ≥ 30, theoretical mean within 15% and std within 25% of empirical moments, p99 ≤ 2× observed max, and the parametric-bootstrap KS test (Lilliefors-type: parameters re-estimated in every bootstrap sample) does not reject at α=0.05. Otherwise, empirical quantile tables (inverse-CDF sampling) are used for N ≥ 10, or triangular(min, median, max) for N < 10.

## 2. Activity Distributions

### 2.1 Summary Table

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|----------|---|-------------|-----------|----------|----------|---------|-------------------|------|
| /dm/cylindrical_drill | ⚠️ 2 | triang | 23.99 | 23.99 | 2.86 | — | — | N<10: triang fallback |
| /dm/lower | ⚠️ 2 | triang | 14.01 | 14.01 | 0.19 | — | — | N<10: triang fallback |
| /hbw/get_empty_bucket | ⚠️ 11 | empirical_quantiles | 37.06 | 37.06 | 5.04 | 5.04 | — | N<30: empirical fallback |
| /hbw/store | ⚠️ 3 | triang | 37.98 | 37.98 | 3.95 | — | — | N<10: triang fallback |
| /hbw/store_empty_bucket | ⚠️ 13 | empirical_quantiles | 39.43 | 39.43 | 3.85 | 3.85 | — | N<30: empirical fallback |
| /hbw/unload | ⚠️ 16 | empirical_quantiles | 39.29 | 39.29 | 5.80 | 5.80 | — | N<30: empirical fallback |
| /hw/human_review | ⚠️ 14 | empirical_quantiles | 14.00 | 14.00 | 19.21 | 19.21 | — | N<30: empirical fallback |
| /mm/deburr | ⚠️ 9 | triang | 14.46 | 14.50 | 0.36 | — | — | N<10: triang fallback |
| /mm/drill | ⚠️ 4 | triang | 14.44 | 13.99 | 6.57 | — | — | N<10: triang fallback |
| /mm/mill | ⚠️ 6 | triang | 6.67 | 8.20 | 3.80 | — | — | N<10: triang fallback |
| /mm/transport_from_to | ⚠️ 2 | triang | 12.87 | 12.87 | 0.39 | — | — | N<10: triang fallback |
| /ov/burn | ⚠️ 13 | empirical_quantiles | 30.14 | 30.14 | 6.67 | 6.67 | — | N<30: empirical fallback |
| /ov/temper | ⚠️ 5 | triang | 51.54 | 51.54 | 0.06 | — | — | N<10: triang fallback |
| /pm/punch_gill | ⚠️ 1 | constant | 27.48 | 27.48 | 0.00 | 0.00 | — | N=1: constant fallback |
| /pm/punch_recesses | ⚠️ 2 | triang | 23.64 | 23.64 | 0.27 | — | — | N<10: triang fallback |
| /pm/punch_ribbing | ⚠️ 2 | triang | 27.39 | 27.39 | 5.41 | — | — | N<10: triang fallback |
| /sm/sort | ⚠️ 6 | triang | 50.15 | 88.73 | 95.83 | — | — | N<10: triang fallback |
| /sm/transport | ⚠️ 9 | triang | 17.52 | 18.07 | 3.01 | — | — | N<10: triang fallback |
| /vgr/pick_up_and_transport (pooled) | ⚠️ 50 | empirical_quantiles | 41.97 | 41.97 | 12.80 | 12.80 | — | No parametric passed gate |
| /vgr/pick_up_and_transport (vgr_1) | 32 | **norm(μ=42.64, σ=15.56)** | 42.64 | 42.64 | 15.81 | 15.56 | 0.17 | ✅ PASSED |
| /vgr/pick_up_and_transport (vgr_2) | ⚠️ 18 | empirical_quantiles | 40.76 | 40.76 | 3.73 | 3.73 | — | N<30: empirical fallback |
| /wt/pick_up_and_transport | ⚠️ 14 | empirical_quantiles | 27.38 | 27.38 | 1.55 | 1.55 | — | N<30: empirical fallback |

### 2.2 Failure Rates

| Activity | Total Attempts | Failures | Failure Probability |
|----------|---------------|----------|---------------------|
| /hbw/store_empty_bucket | 15 | 2 | 0.1333 |
| /vgr/pick_up_and_transport (vgr_1) | 37 | 5 | 0.1351 |
| /hbw/unload | 17 | 1 | 0.0588 |
| /vgr/pick_up_and_transport (pooled) | 55 | 5 | 0.0909 |
| All other activities | — | 0 | 0.000 |

**Note:** 8 total failures observed (HTTP 418 precondition and 401 auth errors). Both treated as unified retry mechanism. Failed attempt durations excluded from processing time estimation.

### 2.3 VGR Transport — Resource-Specific Modeling

Transport times are modeled separately for each VGR resource due to fundamentally different route profiles:

| Resource | N | Mean (s) | Std (s) | CV | Distribution | KS p-value |
|----------|---|----------|---------|-----|--------------|------------|
| vgr_1 | 32 | 42.64 | 15.81 | 0.37 | **norm(μ=42.64, σ=15.56)** | 0.17 (passed) |
| vgr_2 | 18 | 40.76 | 3.73 | 0.09 | empirical_quantiles | N/A |

- **vgr_1** serves longer, varied routes (all subsequent transports after initial pickup). High variance (CV=0.37) reflects diverse route lengths. The normal distribution passed the bootstrap KS test (p=0.17).
- **vgr_2** serves shorter initial routes (first transport from hbw_2). Low variance (CV=0.09) reflects consistent short distances. N=18 is below the parametric threshold (30), so empirical quantiles are used.

**Pooled vs. Resource-specific:** The pooled distribution (n=50) uses empirical_quantiles because no parametric fit passed the bootstrap KS test for the combined data. The resource-specific entries should be preferred when the simulation model dispatches to specific VGR resources.

## 3. Arrival Process

### 3.1 Model: two_regime_bursts

| Component | Distribution | Parameters | N | Emp. mean | Fit mean | Gate |
|-----------|-------------|------------|---|-----------|----------|------|
| Burst size | categorical | values=[1,2,8], probs=[0.4,0.4,0.2] | ⚠️ 5 | 2.80 | 2.80 | N<30: empirical |
| Intra-burst IAT | triang | loc=0.51, c=0.209, scale=1.85 | ⚠️ 9 | 1.11 | 1.11 | N<10: triang fallback |
| Inter-burst gap | triang | loc=139.11, c=0.509, scale=660.85 | ⚠️ 4 | 472.61 | 472.61 | N<10: triang fallback |

### 3.2 Arrival Statistics

| Statistic | Value |
|-----------|-------|
| Cases used (after exclusions) | 14 |
| Observation span | 1900.39 s (~31.7 min) |
| Total inter-arrival intervals | 13 |
| Overall mean IAT | 146.18 s |
| Overall CV | 1.86 |
| Number of bursts | 5 |
| Gap-to-burst ratio | 427× |

The high CV (1.86) and 427× gap-to-burst ratio confirm a clear two-regime structure.

## 4. Corrections Applied

The following corrections were made to the spec during this review:

1. **`/hbw/store_empty_bucket`**: Updated quantiles (n=11→13), corrected failure rate (0.1538→0.1333), updated mean (38.65→39.43)
2. **`/hbw/unload`**: Updated quantiles (n=13→16), added failure rate (0.0→0.0588), updated mean (38.95→39.29)
3. **`/ov/burn`**: Updated quantiles (n=12→13), updated mean (29.58→30.14)
4. **`/vgr/pick_up_and_transport` (pooled)**: Changed from norm to empirical_quantiles (no parametric passed gate for pooled n=50), updated failure rate (0.1351→0.0909)
5. **Resource-specific VGR entries**: Added `/vgr/pick_up_and_transport_vgr1` (norm, n=32) and `/vgr/pick_up_and_transport_vgr2` (empirical_quantiles, n=18) with correct distributions
6. **Removed duplicate VGR entries**: Cleaned up redundant entries

## 5. Known Limitations

1. **Small sample sizes**: 14 of 20 activities have N < 10. Distribution fits carry high uncertainty.
2. **VGR pooling**: The pooled distribution ignores route-specific differences. Resource-specific entries are preferred.
3. **Burst model**: Only 5 bursts observed. Burst size and gap IAT distributions are based on very small samples.
4. **Failure data**: Only 8 failures total. Per-activity failure rates may be unreliable.
5. **Right-censored cases**: 3 cases truncated at window end. If these had different processing characteristics, estimates may be biased.
6. **`/sm/sort` outlier**: One observation at 245.7s far exceeds other sort times (next highest: 13.95s). Retained as real variability but flagged for sensitivity analysis.
7. **Triangular mean mismatch**: For some activities with N<10, the triangular(min, median, max) theoretical mean differs from the empirical mean (e.g., /sm/sort: 88.73 vs 50.15, /mm/mill: 8.20 vs 6.67). This is inherent to the triangular approximation with very small samples.

## 6. Distribution Type Summary

| Distribution Type | Activities | Count |
|-------------------|------------|-------|
| **norm** | /vgr/pick_up_and_transport (vgr_1) | 1 |
| **empirical_quantiles** | /hbw/get_empty_bucket, /hbw/store_empty_bucket, /hbw/unload, /hw/human_review, /ov/burn, /vgr/pick_up_and_transport (pooled), /vgr/pick_up_and_transport (vgr_2), /wt/pick_up_and_transport | 8 |
| **triang** | /dm/cylindrical_drill, /dm/lower, /hbw/store, /mm/deburr, /mm/drill, /mm/mill, /mm/transport_from_to, /ov/temper, /pm/punch_recesses, /pm/punch_ribbing, /sm/sort, /sm/transport | 12 |
| **constant** | /pm/punch_gill | 1 |

**Total: 20 activities** (1 parametric, 19 fallbacks due to small samples or failed gate tests)
