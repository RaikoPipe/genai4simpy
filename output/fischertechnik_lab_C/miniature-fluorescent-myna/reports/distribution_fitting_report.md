# Distribution Fitting Review Report — Miniature Fluorescent Myna (Fischertechnik Lab C)

**Phase:** 4d — Distribution Fitting Review
**Date:** 2025-01-XX
**Data source:** `eventlog_cleaned.parquet` (1,137 events, 379 activity instances, 37 cases, 21 activities)
**Exclusions:** 5 failure instances, `/hbw/unload` 0.03s outlier (data error)
**WF_104 rework-loop:** Included in same activity pools (same physical operations)

---

## 1. Gate Criteria (Enforced)

A parametric family is used **only** when ALL of the following hold:

| Gate | Threshold |
|------|-----------|
| Sample size | N ≥ 30 |
| Mean accuracy | \|theoretical − empirical\| / empirical ≤ 15 % |
| Std accuracy | \|theoretical − empirical\| / empirical ≤ 25 % |
| Tail bound | p99 ≤ 2 × observed max |
| Goodness-of-fit | Parametric-bootstrap KS test (Lilliefors-corrected, B=99) p > 0.05 |

When any gate fails: **empirical quantile table** (inverse-CDF sampling) for N ≥ 10, **triangular(min, median, max)** for N < 10.

---

## 2. Activity Duration Distributions

### 2.1 Parametric Fits (N ≥ 30, All Gates Passed)

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|----------|---|------------|-----------|----------|----------|---------|-------------------|------|
| `/hbw/store_empty_bucket` | 34 | uniform(loc=31.75, scale=13.41) | 38.23 | 38.46 | 3.68 | 3.87 | 0.72 | ✅ PASS |
| `/hbw/unload` | 35 | triang(loc=30.76, c=0.21, scale=22.92) | 39.34 | 39.99 | 5.21 | 4.94 | 0.20 | ✅ PASS |
| `/ov/burn` | 32 | uniform(loc=22.32, scale=20.81) | 31.52 | 32.72 | 6.21 | 6.01 | 0.48 | ✅ PASS |
| `/vgr/pick_up_and_transport` | 101 | lognorm(s=0.0097, loc=-1330.46, scale=1369.05) | 38.66 | 38.66 | 13.37 | 13.30 | 0.10 | ✅ PASS |

**Notes:**
- `/ov/burn`: Uses actual observed mean (~31s), NOT planned duration (222s). Uniform fit captures the 22–43s range.
- `/vgr/pick_up_and_transport`: Best-sampled activity (N=101). Lognormal fit is excellent (mean error 0%, std error 0.5%). See §3 for resource heterogeneity discussion.

### 2.2 Empirical Quantile Fallbacks (10 ≤ N < 30)

| Activity | N | Emp. mean | Emp. std | CV | Gate |
|----------|---|-----------|----------|-----|------|
| ⚠️ `/hbw/get_empty_bucket` | 14 | 39.72 | 4.57 | 0.115 | ⚠️ N<30 |
| ⚠️ `/hbw/store` | 13 | 38.61 | 3.57 | 0.092 | ⚠️ N<30 |
| ⚠️ `/hw/human_review` | 17 | 42.53 | 52.98 | 1.246 | ⚠️ N<30, high CV |
| ⚠️ `/mm/deburr` | 19 | 18.11 | 11.95 | 0.660 | ⚠️ N<30 |
| ⚠️ `/mm/mill` | 11 | 9.86 | 4.78 | 0.485 | ⚠️ N<30 |
| ⚠️ `/sm/sort` | 13 | 13.25 | 3.42 | 0.258 | ⚠️ N<30 |
| ⚠️ `/sm/transport` | 19 | 20.33 | 9.96 | 0.490 | ⚠️ N<30 |
| ⚠️ `/wt/pick_up_and_transport` | 29 | 31.66 | 2.37 | 0.075 | ⚠️ N<30 |

All 8 activities use empirical quantile tables (21 quantiles each) to preserve observed mean, spread, and range. No parametric fit was trusted at N < 30 per gate policy.

### 2.3 Triangular Fallbacks (N < 10)

| Activity | N | Emp. mean | Emp. std | Min | Median | Max | Gate |
|----------|---|-----------|----------|-----|--------|-----|------|
| ⚠️ `/dm/cylindrical_drill` | 2 | 44.05 | 5.77 | 39.98 | 44.05 | 48.13 | ⚠️ N<10 |
| ⚠️ `/dm/drill` | 4 | 27.91 | 10.94 | 16.62 | 26.14 | 42.74 | ⚠️ N<10 |
| ⚠️ `/dm/lower` | 4 | 14.94 | 0.24 | 14.74 | 14.90 | 15.21 | ⚠️ N<10 |
| ⚠️ `/mm/drill` | 8 | 14.91 | 9.17 | 6.16 | 15.94 | 33.74 | ⚠️ N<10 |
| ⚠️ `/mm/transport_from_to` | 3 | 14.18 | 1.87 | 13.07 | 13.13 | 16.33 | ⚠️ N<10 |
| ⚠️ `/ov/temper` | 8 | 53.69 | 2.66 | 52.30 | 52.41 | 59.66 | ⚠️ N<10 |
| ⚠️ `/pm/punch_gill` | 4 | 27.32 | 1.57 | 25.10 | 27.82 | 28.52 | ⚠️ N<10 |
| ⚠️ `/pm/punch_recesses` | 2 | 24.70 | 0.12 | 24.62 | 24.70 | 24.79 | ⚠️ N<10 |
| ⚠️ `/pm/punch_ribbing` | 2 | 24.43 | 0.31 | 24.21 | 24.43 | 24.65 | ⚠️ N<10 |

All 9 activities use triangular distributions bounded by observed (min, median, max). Three activities have only N=2 observations and are flagged for potential review if additional data becomes available.

---

## 3. Resource-Specific Heterogeneity Analysis

The extraction plan specifies pooling by activity name (not activity × resource) because resources within a class are identical machines on parallel tracks. However, the resource-specific analysis reveals notable heterogeneity for some activities:

### 3.1 `/mm/mill` — Significant Heterogeneity ⚠️

| Resource | N | Mean (s) | Std (s) | CV |
|----------|---|----------|---------|-----|
| mm_1 | 7 | 6.43 | 0.38 | 0.059 |
| mm_2 | 4 | 15.86 | 0.72 | 0.045 |
| **Pooled** | 11 | 9.86 | 4.78 | 0.485 |

**Finding:** mm_1 and mm_2 have very different means (6.43s vs 15.86s, a 147% difference). Both have very low CV within each resource, suggesting the difference is systematic (e.g., different tooling, fixture, or part orientation). The pooled empirical quantile table preserves the overall distribution but may not accurately represent either resource individually.

**Decision:** Keep pooled distribution per extraction plan policy. The empirical quantile table preserves the overall mean and spread. This is a known limitation; if resource-specific accuracy is critical, consider splitting into separate activities.

### 3.2 `/sm/transport` — Significant Heterogeneity ⚠️

| Resource | N | Mean (s) | Std (s) | CV |
|----------|---|----------|---------|-----|
| sm_1 | 9 | 25.04 | 13.25 | 0.529 |
| sm_2 | 10 | 16.09 | 0.54 | 0.033 |
| **Pooled** | 19 | 20.33 | 9.96 | 0.490 |

**Finding:** sm_1 has high variability (CV=0.53) and a higher mean (25.04s), while sm_2 is very tight (CV=0.03) at 16.09s. The pooled distribution masks this difference.

**Decision:** Keep pooled distribution per extraction plan policy. The empirical quantile table preserves the overall distribution.

### 3.3 `/vgr/pick_up_and_transport` — Moderate Heterogeneity

| Resource | N | Mean (s) | Std (s) | CV |
|----------|---|----------|---------|-----|
| vgr_1 | 65 | 37.29 | 16.20 | 0.434 |
| vgr_2 | 36 | 41.12 | 4.55 | 0.111 |
| **Pooled** | 101 | 38.66 | 13.37 | 0.346 |

**Finding:** vgr_1 is highly variable (CV=0.43, lognormal), while vgr_2 is tight (CV=0.11, triangular). The pooled lognormal fit passes all gates (mean error 0%, std error 0.5%, KS p=0.10).

**Decision:** Keep pooled lognormal fit. The fit is statistically valid and the pooled distribution is a reasonable approximation for simulation purposes.

### 3.4 `/ov/burn` — Minor Heterogeneity

| Resource | N | Mean (s) | Std (s) | CV |
|----------|---|----------|---------|-----|
| ov_1 | 14 | 28.45 | 5.87 | 0.206 |
| ov_2 | 18 | 33.90 | 5.50 | 0.162 |
| **Pooled** | 32 | 31.52 | 6.21 | 0.197 |

**Finding:** ov_1 mean is 19% lower than ov_2. The pooled uniform fit has mean error 3.8% (within 15% gate).

**Decision:** Keep pooled uniform fit. The difference is within acceptable bounds.

### 3.5 `/wt/pick_up_and_transport` — Minor Heterogeneity

| Resource | N | Mean (s) | Std (s) | CV |
|----------|---|----------|---------|-----|
| wt_1 | 14 | 29.58 | 1.13 | 0.038 |
| wt_2 | 15 | 33.60 | 1.29 | 0.038 |
| **Pooled** | 29 | 31.66 | 2.37 | 0.075 |

**Finding:** Both resources have very low CV (~0.04). The mean difference (29.58 vs 33.60) is 13.6%, but both are tightly distributed.

**Decision:** Keep pooled empirical quantile table. The pooled distribution is a reasonable approximation.

---

## 4. Arrival Process

### 4.1 Model: Two-Regime Bursts

| Component | Distribution | N | Emp. mean | Gate |
|-----------|-------------|---|-----------|------|
| `burst_size` | categorical(values=[1,2,3,5,9], probs=[0.333,0.250,0.083,0.250,0.083]) | 12 | 3.08 | ⚠️ N<30 |
| `intra_burst_iat` | empirical_quantiles | 25 | 1.97s | ⚠️ N<30 |
| `inter_burst_gap` | empirical_quantiles | 11 | 418.83s | ⚠️ N<30 |

**Rationale:**
- Overall IAT CV = 2.04 (far exceeds renewal threshold)
- Gap-to-burst ratio = 212× (clearly separated regimes)
- Log separation = 0.888 (well-separated)
- 12 bursts of mean size 3.08, spaced ~419s apart
- Intra-burst spacing ~2s

All three components use empirical/categorical representations due to small sample sizes (N < 30). This is appropriate — parametric fitting would be unreliable with such few observations.

### 4.2 Corrections Applied

- `burst_size` values corrected from floats (1.0, 2.0, ...) to integers (1, 2, ...) to match the categorical distribution schema for discrete burst sizes.

---

## 5. Failure Probabilities

| Activity | Total Attempts | Failures | Failure Probability |
|----------|---------------|----------|---------------------|
| `/hbw/unload` | 37 | 2 | 0.054 (5.4%) |
| `/vgr/pick_up_and_transport` | 104 | 3 | 0.029 (2.9%) |
| All other activities | — | 0 | 0.000 |

Failed instances are excluded from duration estimation. Failure probabilities are recorded in the spec for simulation of retry/abort behavior.

---

## 6. Summary

| Category | Count | Details |
|----------|-------|---------|
| **Parametric fits (all gates passed)** | 4 | uniform (2), triang (1), lognorm (1) |
| **Empirical quantile fallbacks** | 8 | 10 ≤ N < 30 |
| **Triangular fallbacks** | 9 | N < 10 (including 3 with N=2) |
| **Total activities** | 21 | — |
| **Arrival model** | 1 | two_regime_bursts (3 components) |
| **Activities with failures** | 2 | `/hbw/unload` (5.4%), `/vgr/pick_up_and_transport` (2.9%) |

### 6.1 Key Observations

1. **All parametric fits pass gate criteria:** The 4 activities with N ≥ 30 all have valid parametric fits with mean error < 4%, std error < 6%, and KS p > 0.05.

2. **Resource heterogeneity is a known limitation:** `/mm/mill` and `/sm/transport` show significant resource-specific differences. The pooled distributions are kept per extraction plan policy but should be monitored for simulation accuracy.

3. **Low-sample activities are conservatively handled:** 9 activities with N < 10 use triangular distributions bounded by observed (min, median, max). Three activities have only N=2 observations.

4. **Arrival process is well-characterized:** The two-regime burst model captures the bimodal arrival pattern (CV=2.04). Empirical representations are used for all components due to small sample sizes.

5. **No distribution replaced by its mean:** All distributions preserve variability, as required by the simulation policy.

### 6.2 Recommendations for Future Data Collection

- Prioritize additional observations for `/mm/mill` (N=11) and `/sm/transport` (N=19) to enable parametric fitting and to resolve resource-specific heterogeneity.
- The three N=2 activities (`/dm/cylindrical_drill`, `/pm/punch_recesses`, `/pm/punch_ribbing`) would benefit from even a few more observations to move from triangular to empirical quantile representations.

---

## 7. Verification Checklist

- [x] All distributions have `source` and `n` set
- [x] All parametric families are valid (uniform, triang, lognorm)
- [x] All parametric fits pass moment/tail gate + bootstrap KS test
- [x] No distribution replaced by its mean (variability preserved)
- [x] Empirical quantile tables used for 10 ≤ N < 30
- [x] Triangular fallbacks used for N < 10
- [x] Failure probabilities recorded for activities with failures
- [x] `/ov/burn` uses observed mean (~31s), not planned (222s)
- [x] `/hbw/unload` 0.03s outlier excluded
- [x] WF_104 rework-loop included in same activity pools
- [x] Arrival model uses two-regime bursts with empirical representations
- [x] No observed case IDs or timestamps in spec (no trace replay)
