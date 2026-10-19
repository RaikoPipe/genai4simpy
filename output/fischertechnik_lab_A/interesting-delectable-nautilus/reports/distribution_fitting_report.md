# Distribution Fitting Report — Fischertechnik Lab A

## 1. Overview

This report documents the final review of all service-time and arrival-time distributions for the Fischertechnik Lab A simulation. All distributions are verified against the fitting gate criteria:

**Gate criteria (enforced):**
- Parametric fit used only when **N ≥ 30**, theoretical mean within **15%** and std within **25%** of empirical moments, **p99 ≤ 2× observed max**, and the **parametric-bootstrap KS test** (Lilliefors-corrected, B=99) does not reject at α=0.05.
- Otherwise: **empirical_quantiles** (inverse-CDF) for N ≥ 10, **triang(min, median, max)** for N < 10, **constant** for N=1.
- No distribution is replaced by its mean — variability is preserved.

**Data scope:** 14 usable cases (18 total − 4 right-censored exclusions: WF_104_21, WF_108_18, WF_109_16, WF_1107_17). Failed attempts excluded from duration estimation; used only for failure-rate estimation.

---

## 2. Activity Service Times

### 2.1 Summary Table

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 ⚠️ | triang | 23.99 | 23.99 | 2.86 | — | N/A | fallback (N<10) |
| `/dm/lower` | 2 ⚠️ | triang | 14.01 | 14.01 | 0.19 | — | N/A | fallback (N<10) |
| `/hbw/get_empty_bucket` | 11 ⚠️ | empirical_quantiles | 37.06 | 37.06 | 5.04 | 5.04 | N/A | fallback (N<30) |
| `/hbw/store` | 3 ⚠️ | triang | 37.98 | 37.98 | 3.95 | — | N/A | fallback (N<10) |
| `/hbw/store_empty_bucket` | 13 ⚠️ | empirical_quantiles | 39.43 | 39.43 | 3.85 | 3.85 | N/A | fallback (N<30) |
| `/hbw/unload` | 16 ⚠️ | empirical_quantiles | 39.29 | 39.29 | 5.80 | 5.80 | N/A | fallback (N<30) |
| `/hw/human_review` | 14 ⚠️ | empirical_quantiles | 14.00 | 14.00 | 19.21 | 19.21 | N/A | fallback (N<30) |
| `/mm/deburr` | 9 ⚠️ | triang | 14.46 | 14.50 | 0.36 | — | N/A | fallback (N<10) |
| `/mm/drill` | 4 ⚠️ | triang | 14.44 | 13.99 | 6.57 | — | N/A | fallback (N<10) |
| `/mm/mill` | 6 ⚠️ | triang | 6.67 | 8.20 | 3.80 | — | N/A | fallback (N<10) |
| `/mm/transport_from_to` | 2 ⚠️ | triang | 12.87 | 12.87 | 0.39 | — | N/A | fallback (N<10) |
| `/ov/burn` | 13 ⚠️ | empirical_quantiles | 30.14 | 30.14 | 6.67 | 6.67 | N/A | fallback (N<30) |
| `/ov/temper` | 5 ⚠️ | triang | 51.54 | 51.54 | 0.06 | — | N/A | fallback (N<10) |
| `/pm/punch_gill` | 1 ⚠️ | constant | 27.48 | 27.48 | 0.00 | 0.00 | N/A | fallback (N=1) |
| `/pm/punch_recesses` | 2 ⚠️ | triang | 23.64 | 23.64 | 0.27 | — | N/A | fallback (N<10) |
| `/pm/punch_ribbing` | 2 ⚠️ | triang | 27.39 | 27.39 | 5.41 | — | N/A | fallback (N<10) |
| `/sm/sort` | 6 ⚠️ | triang | 50.15 | 88.73 | 95.83 | — | N/A | fallback (N<10) |
| `/sm/transport` | 9 ⚠️ | triang | 17.52 | 18.07 | 3.01 | — | N/A | fallback (N<10) |
| `/vgr/pick_up_and_transport` (vgr_1) | 32 | **norm(μ=42.64, σ=15.56)** | 42.64 | 42.64 | 15.81 | 15.56 | **0.17** | ✅ PASSED |
| `/vgr/pick_up_and_transport` (vgr_2) | 18 ⚠️ | empirical_quantiles | 40.76 | 40.76 | 3.73 | 3.73 | N/A | fallback (N<30) |
| `/wt/pick_up_and_transport` | 14 ⚠️ | empirical_quantiles | 27.38 | 27.38 | 1.55 | 1.55 | N/A | fallback (N<30) |

**Legend:** ⚠️ = N < 30 (fallback distribution used). ✅ = parametric fit passed all gate criteria.

### 2.2 Corrections Applied During Review

| Activity | Issue | Correction |
|---|---|---|
| `/hbw/store_empty_bucket` | n=11 (stale), failure_p=0.1538 | Updated to n=13, failure_p=0.1333 (2/15 attempts) |
| `/hbw/unload` | n=13 (stale), quantiles from older fit | Updated to n=16 with fresh quantiles |
| `/ov/burn` | n=12 (stale), quantiles from older fit | Updated to n=13 with fresh quantiles |
| `/vgr/pick_up_and_transport` (vgr_2) | n=16 (stale), quantiles from older fit | Updated to n=18 with fresh quantiles |

### 2.3 Resource-Specific Grouping Decisions

| Activity | Decision | Rationale |
|---|---|---|
| `/vgr/pick_up_and_transport` | **Split**: vgr_1 vs vgr_2 | vgr_1: diverse routes (CV=0.37, N=32); vgr_2: single hbw_2 route (CV=0.09, N=18). Clearly different distributions. |
| `/mm/deburr` | Pooled (mm_1 + mm_2) | mm_1: N=8, mean=14.49; mm_2: N=1, mean=14.24. Consistent means; pooling justified. |
| `/mm/drill` | Pooled (mm_1 + mm_2) | mm_1: N=1 (20.91s); mm_2: N=3 (mean=12.29s). Sparse but pooled per plan. ⚠️ Flagged for review. |
| `/mm/mill` | Pooled (mm_1 + mm_2) | mm_1: N=5 (mean=5.12s); mm_2: N=1 (14.44s). Large difference but too sparse to split. ⚠️ Flagged for review. |
| `/ov/burn` | Pooled (ov_1 + ov_2) | ov_1: N=8 (mean=27.20s); ov_2: N=5 (mean=34.85s). Moderate difference; pooled per plan. |
| `/sm/sort` | Pooled (sm_1 + sm_2) | sm_1: N=4 (mean=11.70s); sm_2: N=2 (mean=127.03s). Extreme difference due to sm_2 outlier (245.70s). Kept pooled but flagged. |
| `/sm/transport` | Pooled (sm_1 + sm_2) | sm_1: N=5 (mean=19.92s); sm_2: N=4 (mean=14.53s). Moderate difference; pooled per plan. |
| `/wt/pick_up_and_transport` | Pooled (wt_1 + wt_2) | wt_1: N=8 (mean=26.09s); wt_2: N=6 (mean=29.09s). Small difference; pooled per plan. |

### 2.4 Failure Probabilities

| Activity | Resource | Attempts | Failures | Failure Rate |
|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1 | 37 | 5 | **13.51%** |
| `/hbw/store_empty_bucket` | hbw_2 | 15 | 2 | **13.33%** |
| All other activities | — | — | 0 | 0.00% |

**Note:** Only 8 total failures in the log. Failure rates have low statistical power and should be treated as indicative.

---

## 3. Arrival Process

### 3.1 Model: Two-Regime Bursts

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| Initial burst size | 1 | constant(8) | 8.0 | 8.0 | — | — | N/A | deterministic |
| Steady-state burst size | 5 ⚠️ | categorical{1,2,3} | 1.8 | 1.8 | — | — | N/A | empirical |
| Intra-burst IAT | 9 ⚠️ | triang | 1.11 | 1.11 | 0.61 | — | N/A | fallback (N<10) |
| Inter-burst gap | 4 ⚠️ | triang | 472.61 | 472.61 | 299.00 | — | N/A | fallback (N<10) |

### 3.2 Corrections Applied

| Parameter | Issue | Correction |
|---|---|---|
| `burst_size` | Included initial burst of 8 in steady-state distribution | Separated: initial_burst=8 (constant); steady-state burst_size = categorical{1,2,3} with probs {0.4, 0.4, 0.2} |
| `initial_burst` | Missing from spec | Added as constant(8) with same intra-burst IAT distribution |

### 3.3 Steady-State Burst Decomposition

After removing the initial burst of 8 cases, the remaining 6 cases form 5 bursts:
- Burst sizes: [1, 1, 2, 2, 3] → categorical distribution {1: 0.4, 2: 0.4, 3: 0.2}
- 4 inter-burst gaps: [139.11, 395.67, 555.67, 799.96] s → triang(139.11, 475.69, 799.96)
- 9 intra-burst IATs: [0.51–2.36] s → triang(0.51, 0.90, 2.36)

---

## 4. Gate Summary

### 4.1 Parametric Fits

Only **1 of 21** activity distributions received a parametric fit:

| Activity | Family | N | Mean err | Std err | KS p-value | Gate |
|---|---|---|---|---|---|---|
| `/vgr/pick_up_and_transport` (vgr_1) | norm | 32 | 0.0% | 1.6% | 0.17 | ✅ PASSED |

All other activities (20/21) use fallback distributions due to N < 30.

### 4.2 Fallback Distribution Breakdown

| Fallback Type | Count | Activities |
|---|---|---|
| empirical_quantiles | 7 | hbw/get_empty_bucket, hbw/store_empty_bucket, hbw/unload, hw/human_review, ov/burn, vgr_2, wt/pick_up_and_transport |
| triang | 12 | dm/cylindrical_drill, dm/lower, hbw/store, mm/deburr, mm/drill, mm/mill, mm/transport_from_to, ov/temper, pm/punch_recesses, pm/punch_ribbing, sm/sort, sm/transport |
| constant | 1 | pm/punch_gill (N=1) |
| norm (parametric) | 1 | vgr_1 (N=32, passed gate) |

---

## 5. Flagged Items for Modeling Review

### 5.1 Critical Flags

| # | Item | Concern | Recommendation |
|---|---|---|---|
| 1 | `/sm/sort` | Extreme variability (CV=1.91). sm_2 has one observation at 245.70s vs sm_1 range 8.58–13.95s. Triang fit mean (88.73s) is far from empirical mean (50.15s) due to median skew. | Consider splitting by resource if more data becomes available. Current triang may overestimate typical sort times. |
| 2 | `/mm/mill` | mm_2 single observation (14.44s) is 3× mm_1 mean (5.12s). Pooled triang mean (8.20s) overestimates mm_1 typical time. | Flag for revisit with more data. May need resource-specific distributions. |
| 3 | `/mm/drill` | mm_1 single observation (20.91s) vs mm_2 mean (12.29s). Pooled triang may not represent either resource well. | Flag for revisit with more data. |
| 4 | `/hw/human_review` | Very high CV (1.37). Median=3.75s but mean=14.00s due to long-tail observations (62.25s). | Empirical quantiles preserve the tail. Acceptable but monitor simulation behavior. |

### 5.2 Sparse Data Flags (N ≤ 3)

| Activity | N | Distribution | Concern |
|---|---|---|---|
| `/pm/punch_gill` | 1 | constant | Single observation; no variability captured |
| `/dm/cylindrical_drill` | 2 | triang | Very sparse; triang based on 2 points |
| `/dm/lower` | 2 | triang | Very sparse; near-constant (CV=0.01) |
| `/mm/transport_from_to` | 2 | triang | Very sparse; near-constant (CV=0.03) |
| `/pm/punch_recesses` | 2 | triang | Very sparse; near-constant (CV=0.01) |
| `/pm/punch_ribbing` | 2 | triang | Very sparse; moderate spread (CV=0.20) |
| `/hbw/store` | 3 | triang | Sparse but reasonable spread (CV=0.10) |

### 5.3 Arrival Process Flags

| Parameter | N | Concern |
|---|---|---|
| Inter-burst gap | 4 | Very sparse; triang may not capture true gap distribution |
| Intra-burst IAT | 9 | Sparse but reasonable for triang fit |
| Burst size | 5 | Small sample; categorical distribution may shift with more data |

---

## 6. Data Quality

- **No outliers removed.** All observations retained as real process variability.
- **4 censored cases excluded** from all estimation (WF_104_21, WF_108_18, WF_109_16, WF_1107_17).
- **8 failures** excluded from duration estimation; used for failure-rate computation only.
- **No trace replay:** All distributions are fitted from empirical data, not from observed timestamps.

---

## 7. Conclusion

The distribution fitting review confirms that:

1. **1 parametric fit** (vgr_1 norm) passes all gate criteria (N≥30, moments within tolerance, KS p=0.17).
2. **20 fallback distributions** are appropriate given the sparse data (N<30 for all).
3. **empirical_quantiles** (7 activities) preserve full observed variability for N≥10.
4. **triang** (12 activities) provides bounded fallback for N<10 using (min, median, max).
5. **1 constant** (pm/punch_gill) for N=1.
6. **Arrival model** corrected: initial burst of 8 separated from steady-state bursts.

The spec `activities` and `arrivals` sections have been updated with corrected sample sizes and quantile tables. All flagged items are documented for modeling-stage review.
