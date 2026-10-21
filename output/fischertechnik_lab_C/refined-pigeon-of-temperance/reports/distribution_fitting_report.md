# Distribution Fitting Report — Fischertechnik Lab C

**Date:** 2025-01-XX
**Source:** `fit_activity_durations` (group_by=activity, include_failures=False, min_parametric_n=30)
**Total activity instances:** 379 (after exclusions: 3 partial cases, 5 failures, 1 outlier)

---

## 1. Gate Criteria

A parametric family is used **only if ALL** of the following hold:

| Criterion | Threshold |
|-----------|-----------|
| Sample size | N ≥ 30 |
| Theoretical mean | within 15 % of empirical mean |
| Theoretical std | within 25 % of empirical std |
| p99 tail | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected, B=99) | p > 0.05 |

Otherwise the recommendation is a **bounded empirical fallback**: inverse-CDF sampling from the empirical quantile table (N ≥ 10) or triangular(min, median, max) for N < 10.

---

## 2. Activity Distributions

### 2.1 Summary Table

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|----------|---|-------------|-----------|----------|----------|---------|-------------------|------|
| /dm/cylindrical_drill | 2 | ⚠️ triang (fallback) | 42.95 | 42.95 | 5.48 | — | — | N<30 |
| /dm/drill | 4 | ⚠️ triang (fallback) | 27.13 | 27.71 | 10.93 | — | — | N<30 |
| /dm/lower | 4 | ⚠️ triang (fallback) | 13.84 | 13.84 | 0.01 | — | — | N<30 |
| /hbw/get_empty_bucket | 14 | ⚠️ empirical_quantiles | 38.38 | 38.38 | 4.23 | 4.23 | — | N<30 |
| /hbw/store | 13 | ⚠️ empirical_quantiles | 37.20 | 37.20 | 3.44 | 3.44 | — | N<30 |
| /hbw/store_empty_bucket | 34 | ✅ uniform | 37.01 | 37.88 | 3.70 | 3.55 | 0.26 | PASS |
| /hbw/unload | 35 | ✅ triang | 38.25 | 38.64 | 5.22 | 4.98 | 0.27 | PASS |
| /hw/human_review | 15 | ⚠️ empirical_quantiles | 46.81 | 46.81 | 54.25 | 54.25 | — | N<30 |
| /mm/deburr | 19 | ⚠️ empirical_quantiles | 17.05 | 17.05 | 12.00 | 12.00 | — | N<30 |
| /mm/drill | 8 | ⚠️ triang (fallback) | 13.71 | 17.34 | 9.06 | — | — | N<30 |
| /mm/mill | 11 | ⚠️ empirical_quantiles | 8.71 | 8.71 | 4.45 | 4.45 | — | N<30 |
| /mm/transport_from_to | 3 | ⚠️ triang (fallback) | 12.35 | 12.35 | 0.13 | — | — | N<30 |
| /ov/burn | 32 | ✅ uniform | 30.45 | 31.48 | 6.05 | 5.81 | 0.17 | PASS |
| /ov/temper | 8 | ⚠️ triang (fallback) | 51.72 | 51.99 | 0.52 | — | — | N<30 |
| /pm/punch_gill | 4 | ⚠️ triang (fallback) | 26.56 | 26.30 | 1.81 | — | — | N<30 |
| /pm/punch_recesses | 2 | ⚠️ triang (fallback) | 23.75 | 23.75 | 0.11 | — | — | N<30 |
| /pm/punch_ribbing | 2 | ⚠️ triang (fallback) | 23.57 | 23.57 | 0.32 | — | — | N<30 |
| /sm/sort | 13 | ⚠️ empirical_quantiles | 11.78 | 11.78 | 3.35 | 3.35 | — | N<30 |
| /sm/transport | 19 | ⚠️ empirical_quantiles | 18.92 | 18.92 | 9.82 | 9.82 | — | N<30 |
| /vgr/pick_up_and_transport | 101 | ✅ triang | 36.27 | 36.27 | 11.97 | 11.12 | 0.09 | PASS |
| /wt/pick_up_and_transport | 29 | ⚠️ empirical_quantiles | 27.72 | 27.72 | 1.69 | 1.69 | — | N<30 |

**Legend:** ✅ = parametric fit passed all gate criteria; ⚠️ = empirical fallback (N<30 or gate failed)

### 2.2 Parametric Fits (Gate Passed)

#### /hbw/store_empty_bucket (N=34)
- **Family:** uniform(loc=31.734, scale=12.297)
- Empirical: mean=37.01, std=3.70 | Fit: mean=37.88, std=3.55
- Mean rel. err: 2.4 %, Std rel. err: 4.1 %, KS p=0.26
- **Verdict:** PASS — uniform is appropriate for this tightly bounded process

#### /hbw/unload (N=35)
- **Family:** triang(loc=31.59, c≈0, scale=21.13) — near-degenerate (mode at min)
- Empirical: mean=38.25, std=5.22 | Fit: mean=38.64, std=4.98
- Mean rel. err: 1.0 %, Std rel. err: 4.6 %, KS p=0.27
- **Verdict:** PASS — right-skewed distribution well captured by near-degenerate triangle
- **Correction applied:** Updated n=35 (was 34), failure_probability=0.0541 (was 0.0)

#### /ov/burn (N=32)
- **Family:** uniform(loc=21.421, scale=20.111)
- Empirical: mean=30.45, std=6.05 | Fit: mean=31.48, std=5.81
- Mean rel. err: 3.4 %, Std rel. err: 4.1 %, KS p=0.17
- **Verdict:** PASS — observed mean ~31s (NOT planned 222s), consistent with extraction plan

#### /vgr/pick_up_and_transport (N=101)
- **Family:** triang(loc=4.83, c=0.977, scale=47.72) — near-degenerate (mode near max)
- Empirical: mean=36.27, std=11.97 | Fit: mean=36.27, std=11.12
- Mean rel. err: 0.01 %, Std rel. err: 7.1 %, KS p=0.09
- **Verdict:** PASS — highest volume activity, well-sampled
- **Note:** failure_probability=0.0288 (3/104 attempts)

### 2.3 Empirical Fallbacks (N < 30)

| Activity | N | Fallback type | Reason |
|----------|---|---------------|--------|
| /dm/cylindrical_drill | 2 | triang(min, median, max) | Very low N |
| /dm/drill | 4 | triang(min, median, max) | Very low N |
| /dm/lower | 4 | triang(min, median, max) | Very low N; near-constant (std=0.008) |
| /hbw/get_empty_bucket | 14 | empirical_quantiles | N<30 |
| /hbw/store | 13 | empirical_quantiles | N<30 |
| /hw/human_review | 15 | empirical_quantiles | N<30; high CV (1.16) |
| /mm/deburr | 19 | empirical_quantiles | N<30; outlier at 66.6s |
| /mm/drill | 8 | triang(min, median, max) | Very low N |
| /mm/mill | 11 | empirical_quantiles | N<30; bimodal (mm_1 vs mm_2) |
| /mm/transport_from_to | 3 | triang(min, median, max) | Very low N |
| /ov/temper | 8 | triang(min, median, max) | Very low N; near-constant |
| /pm/punch_gill | 4 | triang(min, median, max) | Very low N |
| /pm/punch_recesses | 2 | triang(min, median, max) | Very low N |
| /pm/punch_ribbing | 2 | triang(min, median, max) | Very low N |
| /sm/sort | 13 | empirical_quantiles | N<30 |
| /sm/transport | 19 | empirical_quantiles | N<30; bimodal (sm_1 vs sm_2) |
| /wt/pick_up_and_transport | 29 | empirical_quantiles | N<30 (just below threshold); bimodal (wt_1 vs wt_2) |

---

## 3. Resource-Specific Analysis

The extraction plan recommends pooling resources within a class. The `activity_resource` fit reveals significant heterogeneity for several activities:

### 3.1 Significant Resource Differences

| Activity | Resource | N | Mean | Std | Difference |
|----------|----------|---|------|-----|------------|
| /vgr/pick_up_and_transport | vgr_1 | 65 | 34.23 | 14.23 | — |
| | vgr_2 | 36 | 39.96 | 4.18 | **Different profiles** |
| /ov/burn | ov_1 | 14 | 27.29 | 5.54 | — |
| | ov_2 | 18 | 32.92 | 5.36 | **~20 % mean difference** |
| /mm/mill | mm_1 | 7 | 5.52 | 0.48 | — |
| | mm_2 | 4 | 14.30 | 0.21 | **3× mean difference** |
| /wt/pick_up_and_transport | wt_1 | 14 | 26.00 | 0.08 | — |
| | wt_2 | 15 | 29.32 | 0.13 | **~13 % mean difference** |
| /sm/transport | sm_1 | 9 | 23.62 | 13.02 | — |
| | sm_2 | 10 | 14.69 | 0.27 | **60 % mean difference** |
| /sm/sort | sm_1 | 6 | 12.52 | 0.98 | — |
| | sm_2 | 7 | 11.14 | 4.54 | Different profiles |
| /mm/deburr | mm_1 | 14 | 18.08 | 13.97 | — |
| | mm_2 | 5 | 14.19 | 0.09 | Different profiles |

### 3.2 Decision: Keep Pooled Fits

Despite resource-specific differences, **pooled fits are retained** for the following reasons:

1. **Variant routing is resource-specific:** The `variants` section assigns specific resources to each step (e.g., WF_101 always uses mm_1 for /mm/mill). The simulation will route to the correct resource.
2. **Low per-resource N:** Splitting further reduces sample sizes below usable thresholds (e.g., /mm/mill|mm_2 has N=4).
3. **Empirical quantiles preserve bimodality:** For activities with empirical_quantiles (e.g., /mm/mill, /wt/pick_up_and_transport, /sm/transport), the pooled quantile table captures the bimodal structure from both resources.
4. **Pooled parametric fits pass gate:** For /vgr/pick_up_and_transport and /ov/burn, the pooled fits pass all gate criteria despite resource differences.

**Recommendation for future data collection:** If more data becomes available, consider separate resource-specific distributions for /mm/mill, /sm/transport, and /wt/pick_up_and_transport where the resource means differ by >20%.

---

## 4. Arrival Process

| Parameter | N | Recommended | Emp. mean | Fit mean | Gate |
|-----------|---|-------------|-----------|----------|------|
| burst_size | 12 | categorical (values=[1,2,3,5,9]) | 3.08 | 3.08 | Discrete |
| intra_burst_iat | 25 | ⚠️ empirical_quantiles | 1.97 | 1.97 | N<30 |
| inter_burst_gap | 11 | ⚠️ empirical_quantiles | 418.83 | 418.83 | N<30 |

**Model:** two_regime_bursts (12 bursts detected in ~91 min window)

- **burst_size:** Categorical distribution over observed burst sizes. Probabilities: {1: 0.333, 2: 0.25, 3: 0.083, 5: 0.25, 9: 0.083}.
- **intra_burst_iat:** Empirical quantiles (N=25, mean=1.97s). Most intra-burst intervals are <2s, with a long tail up to 16.2s.
- **inter_burst_gap:** Empirical quantiles (N=11, mean=418.8s). Wide range from 33s to 989s, reflecting variable production scheduling.

**Verdict:** All arrival parameters use empirical/categorical representations appropriate for low-N data. No parametric fit attempted due to N<30 for all components.

---

## 5. Spec Corrections Applied

| Activity | Field | Old Value | New Value | Reason |
|----------|-------|-----------|-----------|--------|
| /hbw/unload | n | 34 | 35 | Fresh fit includes one additional valid instance |
| /hbw/unload | failure_probability | 0.0 | 0.0541 | 2/37 attempts were failures (API errors) |

---

## 6. Summary Statistics

| Category | Count |
|----------|-------|
| Total activities | 21 |
| Parametric fits (gate passed) | 4 |
| Empirical quantile fallbacks | 10 |
| Triangular fallbacks (N<10) | 7 |
| Activities with N<10 | 9 |
| Activities with N<30 | 17 |
| Activities with failure_probability > 0 | 2 (/hbw/unload: 5.4%, /vgr/pick_up_and_transport: 2.9%) |

---

## 7. Limitations & Recommendations

1. **Low sample sizes:** 17 of 21 activities have N<30, relying on empirical fallbacks. This is inherent to the ~91 min observation window with 37 workpieces.
2. **Resource heterogeneity:** Several activities show significant resource-specific behavior. Pooled fits are retained but may mask important differences.
3. **Near-constant activities:** /dm/lower (std=0.008s), /ov/temper (std=0.52s) are nearly deterministic. Triangular fallbacks with tiny scales are appropriate.
4. **Outliers preserved:** /mm/deburr (66.6s), /sm/transport (58.3s) contain outliers that are part of the observed process variability and are retained in empirical quantiles.
5. **Arrival process:** Only 12 bursts and 11 inter-burst gaps observed. The empirical quantile tables for arrival parameters should be re-estimated with more data.

---

*Report generated by distribution-fitting-agent (Phase 4c). All numbers copied verbatim from `fit_activity_durations` tool output.*
