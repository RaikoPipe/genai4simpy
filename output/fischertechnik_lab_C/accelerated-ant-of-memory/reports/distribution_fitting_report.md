# Distribution Fitting Report — Fischertechnik Lab C

## 1. Methodology

- **Service time definition**: `operation_end_time` (complete row) − `time:timestamp` (start row), linked via `identifier:id`
- **Exclusions**: 5 failed completions excluded; early-exit cases retained (their completed instances are valid)
- **Gate criteria**: Parametric fit used only when ALL hold:
  - N ≥ 30
  - Theoretical mean within 15% of empirical mean
  - Theoretical std within 25% of empirical std
  - p99 ≤ 2 × observed max
  - Parametric-bootstrap KS test (B=99, Lilliefors-corrected) does not reject at α=0.05
- **Fallbacks**: Empirical quantile table for 10 ≤ N < 30; triangular(min, median, max) for N < 10
- **Unit**: All durations in **seconds**

## 2. Activity Service Times

### 2.1 Gate-Passed Parametric Fits (N ≥ 30)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /hbw/store_empty_bucket | 34 | uniform(loc=31.73, scale=12.30) | 37.01 | 37.88 | 3.70 | 3.55 | 0.26 | ✅ PASS |
| /hbw/unload | 35 | triang(loc=31.59, c≈0, scale=21.13) | 38.25 | 38.64 | 5.22 | 4.98 | 0.27 | ✅ PASS |
| /ov/burn | 32 | uniform(loc=21.42, scale=20.11) | 30.45 | 31.48 | 6.05 | 5.81 | 0.17 | ✅ PASS |
| /vgr/pick_up_and_transport | 101 | triang(loc=4.83, c=0.977, scale=47.72) | 36.27 | 36.27 | 11.97 | 11.12 | 0.09 | ✅ PASS |

### 2.2 Empirical Quantile Fallbacks (10 ≤ N < 30)

| Parameter | N | Recommended | Emp. mean | Emp. std | Gate |
|---|---|---|---|---|---|
| ⚠️ /hbw/get_empty_bucket | 14 | empirical_quantiles | 38.38 | 4.23 | ⚠️ N<30 |
| ⚠️ /hbw/store | 13 | empirical_quantiles | 37.20 | 3.44 | ⚠️ N<30 |
| ⚠️ /hw/human_review | 15 | empirical_quantiles | 46.81 | 54.25 | ⚠️ N<30 |
| ⚠️ /mm/deburr | 19 | empirical_quantiles | 17.05 | 12.00 | ⚠️ N<30 |
| ⚠️ /mm/mill | 11 | empirical_quantiles | 8.71 | 4.45 | ⚠️ N<30 |
| ⚠️ /sm/sort | 13 | empirical_quantiles | 11.78 | 3.35 | ⚠️ N<30 |
| ⚠️ /sm/transport | 19 | empirical_quantiles | 18.92 | 9.82 | ⚠️ N<30 |
| ⚠️ /wt/pick_up_and_transport | 29 | empirical_quantiles | 27.72 | 1.69 | ⚠️ N<30 |

### 2.3 Triangular Fallbacks (N < 10)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Gate |
|---|---|---|---|---|---|---|
| ⚠️ /dm/cylindrical_drill | 2 | triang(loc=39.08, c=0.5, scale=7.75) | 42.95 | 42.95 | 5.48 | ⚠️ N<10 |
| ⚠️ /dm/drill | 4 | triang(loc=15.81, c=0.366, scale=26.14) | 27.13 | 27.71 | 10.93 | ⚠️ N<10 |
| ⚠️ /dm/lower | 4 | triang(loc=13.83, c=0.969, scale=0.016) | 13.84 | 13.84 | 0.01 | ⚠️ N<10 |
| ⚠️ /mm/drill | 8 | triang(loc=5.08, c=0.357, scale=27.13) | 13.71 | 17.34 | 9.06 | ⚠️ N<10 |
| ⚠️ /mm/transport_from_to | 3 | triang(loc=12.20, c=0.752, scale=0.25) | 12.35 | 12.35 | 0.13 | ⚠️ N<10 |
| ⚠️ /ov/temper | 8 | triang(loc=51.44, c=0.070, scale=1.56) | 51.72 | 51.99 | 0.52 | ⚠️ N<10 |
| ⚠️ /pm/punch_gill | 4 | triang(loc=23.86, c=0.910, scale=3.83) | 26.56 | 26.30 | 1.81 | ⚠️ N<10 |
| ⚠️ /pm/punch_recesses | 2 | triang(loc=23.67, c=0.5, scale=0.16) | 23.75 | 23.75 | 0.11 | ⚠️ N<10 |
| ⚠️ /pm/punch_ribbing | 2 | triang(loc=23.34, c=0.5, scale=0.45) | 23.57 | 23.57 | 0.32 | ⚠️ N<10 |

### 2.4 Failure Probabilities

| Activity | Attempts | Failures | Failure Probability |
|---|---|---|---|
| /hbw/unload | 37 | 2 | 5.41% |
| /vgr/pick_up_and_transport | 104 | 3 | 2.88% |
| All other activities | — | 0 | 0.00% |

## 3. Arrival Process

### 3.1 Model: two_regime_bursts

The arrival process is bursty: 12 bursts of cases separated by long idle gaps.

| Parameter | N | Recommended | Emp. mean | Gate |
|---|---|---|---|---|
| burst_size | 12 | categorical: {1:0.333, 2:0.250, 3:0.083, 5:0.250, 9:0.083} | 3.08 | ⚠️ N<30 |
| intra_burst_iat | 25 | empirical_quantiles | 1.97 | ⚠️ N<30 |
| inter_burst_gap | 11 | empirical_quantiles | 418.83 | ⚠️ N<30 |

All three arrival distributions use empirical/categorical representations (no parametric fit attempted due to small N and bimodal structure).

### 3.2 Why Not Renewal?

- Overall IAT CV = 2.04 (far above ~1.0 for renewal)
- Gap-to-burst ratio = 212× (clean two-regime separation)
- Median IAT = 1.64s vs mean = 129.35s (extreme bimodality)

## 4. Resource Heterogeneity Assessment

Resource-specific fits were examined for activities served by multiple resources. The decision to keep pooled fits is justified:

| Activity | Resource | N | Mean | Other Resource Mean | Difference | Decision |
|---|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | vgr_1 | 65 | 34.23 | vgr_2: 39.96 | 14% | **Pooled** — variant routing handles resource assignment |
| /mm/mill | mm_1 | 7 | 5.52 | mm_2: 14.30 | 161% | **Pooled** — bimodal empirical_quantiles captures both modes |
| /mm/deburr | mm_1 | 14 | 18.08 | mm_2: 14.19 | 28% | **Pooled** — empirical_quantiles captures tail |
| /ov/burn | ov_1 | 14 | 27.29 | ov_2: 32.92 | 17% | **Pooled** — uniform passed gate on pooled data |
| /sm/sort | sm_1 | 6 | 12.52 | sm_2: 11.14 | 12% | **Pooled** — similar means, empirical_quantiles used |
| /sm/transport | sm_1 | 9 | 23.62 | sm_2: 14.69 | 61% | **Pooled** — empirical_quantiles captures bimodality |
| /wt/pick_up_and_transport | wt_1 | 14 | 26.00 | wt_2: 29.32 | 13% | **Pooled** — empirical_quantiles captures bimodality |

**Rationale**: Variant definitions already specify which resource serves each activity step. The pooled distributions are appropriate because:
1. The simulation routes each case to a specific resource via the variant definition
2. For activities with significant resource differences (mm/mill, sm/transport), the pooled empirical_quantiles distribution captures the bimodal structure
3. Splitting would further reduce already-thin samples (e.g., mm/mill: 7 vs 4)

## 5. Spec Corrections

- **Arrivals**: Fixed `burst_size.values` from floats [1.0, 2.0, 3.0, 5.0, 9.0] to integers [1, 2, 3, 5, 9]
- **Activities**: All distributions confirmed correct — no changes needed

## 6. Summary

| Category | Count | Activities |
|---|---|---|
| ✅ Parametric (gate passed) | 4 | /hbw/store_empty_bucket, /hbw/unload, /ov/burn, /vgr/pick_up_and_transport |
| ⚠️ Empirical quantiles (N<30) | 8 | /hbw/get_empty_bucket, /hbw/store, /hw/human_review, /mm/deburr, /mm/mill, /sm/sort, /sm/transport, /wt/pick_up_and_transport |
| ⚠️ Triangular (N<10) | 9 | /dm/cylindrical_drill, /dm/drill, /dm/lower, /mm/drill, /mm/transport_from_to, /ov/temper, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing |

**Total**: 21 activities across 374 successful completions. 5 failures excluded from estimation.

**Key risk areas**:
1. **Thin samples (N ≤ 4)**: 7 activities have ≤4 observations. Their triangular distributions are conservative approximations bounded by observed min/median/max.
2. **Human review variability**: /hw/human_review (CV=1.16, range 0.3–185s) dominates system variability. Empirical quantiles preserve this tail.
3. **Bimodal activities**: /mm/mill, /sm/transport, /wt/pick_up_and_transport have resource-specific modes captured by pooled empirical quantiles.
4. **Arrival process**: Only 12 bursts and 11 gaps observed. Empirical representations preserve all information without parametric assumptions.
