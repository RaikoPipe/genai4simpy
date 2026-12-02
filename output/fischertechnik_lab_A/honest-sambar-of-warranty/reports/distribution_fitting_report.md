# Distribution Fitting Review Report — Fischertechnik Lab A

## 1. Overview

| Attribute | Value |
|-----------|-------|
| Source | `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases) |
| Successful instances used | 184 (8 failures excluded from service times) |
| Right-censored cases excluded | 4 (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) |
| Activities reviewed | 20 |
| Arrival model | two_regime_bursts |
| Fitting gate | N ≥ 30, mean within 15 %, std within 25 %, p99 ≤ 2×max, bootstrap KS p ≥ 0.05 |

**Fitting gate (enforced):** A parametric family is used only when N ≥ 30, the theoretical mean is within 15 % and std within 25 % of the empirical moments, p99 ≤ 2 × observed max, and the parametric-bootstrap KS test (Lilliefors-type: parameters re-estimated in every bootstrap sample) does not reject at α = 0.05. Otherwise the empirical quantile table is used (N ≥ 10) or triangular(min, median, max) for N < 10. No distribution is replaced by its mean — variability is preserved.

---

## 2. Service Time Distributions

### 2.1 Activities with N ≥ 10 (empirical_quantiles fallback)

| Activity | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p (bootstrap) | Gate |
|----------|---|------------|---------------|-------------|-------------|------------|-----------------|------|
| `/vgr/pick_up_and_transport` | 48 | empirical_quantiles | 43.98 | 43.98 | 14.07 | 14.07 | N/A | ⚠️ No parametric passed gate (N≥30 but KS rejected for norm, gamma, lognorm) |
| `/hw/human_review` | 14 | empirical_quantiles | 15.46 | 15.46 | 19.43 | 19.43 | N/A | ⚠️ N < 30; fallback |
| `/wt/pick_up_and_transport` | 14 | empirical_quantiles | 31.09 | 31.09 | 2.56 | 2.56 | N/A | ⚠️ N < 30; fallback |
| `/hbw/unload` | 13 | empirical_quantiles | 40.99 | 40.99 | 6.17 | 6.17 | N/A | ⚠️ N < 30; fallback |
| `/ov/burn` | 12 | empirical_quantiles | 30.82 | 30.82 | 6.58 | 6.58 | N/A | ⚠️ N < 30; fallback |
| `/hbw/store_empty_bucket` | 11 | empirical_quantiles | 39.97 | 39.97 | 3.64 | 3.64 | N/A | ⚠️ N < 30; fallback |
| `/hbw/get_empty_bucket` | 11 | empirical_quantiles | 38.84 | 38.84 | 5.40 | 5.40 | N/A | ⚠️ N < 30; fallback |

**Notes:**
- `/vgr/pick_up_and_transport` is the only activity with N ≥ 30. The pooled distribution (vgr_1 + vgr_2) is bimodal (first transport vs subsequent), causing all parametric fits to fail the bootstrap KS test. The vgr_1 sub-population (N=32) passed a norm fit (KS p=0.22), but the pooled empirical quantiles are retained to preserve the bimodal structure.
- All other activities with N ≥ 10 use empirical quantile tables because N < 30.

### 2.2 Activities with 3 ≤ N < 10 (triangular fallback)

| Activity | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p (bootstrap) | Gate |
|----------|---|------------|---------------|-------------|-------------|------------|-----------------|------|
| `/mm/deburr` | 9 | triang | 16.25 | 17.14 | 1.88 | — | N/A | ⚠️ N < 30; triang fallback |
| `/sm/transport` | 9 | triang | 20.40 | 20.64 | 3.18 | — | N/A | ⚠️ N < 30; triang fallback |
| `/mm/mill` | 6 | triang | 9.25 | 9.69 | 4.01 | — | N/A | ⚠️ N < 30; triang fallback |
| `/sm/sort` | 6 | triang | 52.00 | 90.52 | 95.55 | — | N/A | ⚠️⚠️ N < 30; triang fallback; mean mismatch (74 %) |
| `/ov/temper` | 5 | triang | 53.47 | 53.55 | 1.13 | — | N/A | ⚠️ N < 30; triang fallback |
| `/mm/drill` | 4 | triang | 15.78 | 15.22 | 6.78 | — | N/A | ⚠️ N < 30; triang fallback |
| `/hbw/store` | 3 | triang | 38.69 | 38.69 | 3.47 | — | N/A | ⚠️ N < 30; triang fallback |

**Notes:**
- `/sm/sort` has a severe mean mismatch: the triangular(min=9.68, median=14.91, max=246.97) yields a theoretical mean of 90.52 s vs empirical 52.00 s. This is driven by 2 extreme sm_2 observations (128 s, 247 s) among 6 total. The pooled distribution is heavily skewed. **Flag for modeling-stage review** — consider separating sm_1 (N=4, mean=13.8 s) and sm_2 (N=2, mean=128.3 s) if resource-specific behavior is needed.
- `/mm/deburr` and `/sm/transport` have acceptable mean errors (< 6 %) for triangular fallbacks.

### 2.3 Activities with N ≤ 2 (triangular or constant fallback)

| Activity | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p (bootstrap) | Gate |
|----------|---|------------|---------------|-------------|-------------|------------|-----------------|------|
| `/dm/cylindrical_drill` | 2 | triang | 25.39 | 25.39 | 2.37 | — | N/A | ⚠️ N < 10; triang fallback |
| `/dm/lower` | 2 | triang | 15.24 | 15.24 | 0.11 | — | N/A | ⚠️ N < 10; triang fallback |
| `/mm/transport_from_to` | 2 | triang | 13.69 | 13.69 | 0.30 | — | N/A | ⚠️ N < 10; triang fallback |
| `/pm/punch_recesses` | 2 | triang | 33.65 | 33.65 | 13.30 | — | N/A | ⚠️ N < 10; triang fallback |
| `/pm/punch_ribbing` | 2 | triang | 36.82 | 36.82 | 5.79 | — | N/A | ⚠️ N < 10; triang fallback |
| `/pm/punch_gill` | 1 | constant | 28.27 | 28.27 | 0.00 | 0.00 | N/A | ⚠️ N = 1; constant fallback |

**Notes:**
- All N ≤ 2 activities use triangular(min, median, max) or constant fallbacks. These are variant-specific activities that appear only once or twice in the observation window.
- Consider using planned durations (`planned_operation_time`) as fallback at modeling stage for these activities.

---

## 3. Failure Rates

| Activity | Total Attempts | Failures | Failure Probability |
|----------|---------------|----------|---------------------|
| `/vgr/pick_up_and_transport` | 53 | 5 | 0.0943 |
| `/hbw/store_empty_bucket` | 13 | 2 | 0.1538 |
| All other activities | — | 0 | 0.0000 |

**Notes:**
- 8 total failures across all activities (HTTP 418/401). All modeled as retryable (`on_failure: "retry"`).
- `/hbw/unload` had 1 failure (HTTP 401) from a censored case (WF_108_18); excluded from estimation.
- Per-activity rates are sparse; activities with 0 observed failures are flagged as "no observed failures" rather than "zero failure rate".

---

## 4. Arrival Process

| Component | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | Gate |
|-----------|---|------------|---------------|-------------|-------------|------------|------|
| Burst size | 5 | categorical [1,2,8] p=[0.4,0.4,0.2] | 2.8 | 2.8 | — | — | ⚠️ N=5; empirical |
| Intra-burst IAT | 9 | triang | 1.11 | 1.11 | 0.61 | — | ⚠️ N < 30; triang fallback |
| Inter-burst gap | 4 | triang | 472.61 | 472.61 | 299.00 | — | ⚠️ N=4; triang fallback |

**Notes:**
- The two_regime_bursts model is appropriate: CV = 1.86 >> 1, gap-to-burst ratio = 427.4.
- Burst sizes: [8, 1, 1, 2, 2]. The first burst of 8 cases is part of the observed distribution.
- Very small sample sizes (N=4 gaps, N=5 bursts) limit precision. Triangular distributions capture the observed range and central tendency without strong distributional assumptions.
- **Flag for review:** The inter-burst gap distribution (N=4) is particularly uncertain.

---

## 5. Resource-Specific Behavior (Pooling Verification)

### 5.1 Activities with notable resource differences

| Activity | Resource | N | Mean (s) | Std (s) | CV |
|----------|----------|---|----------|---------|-----|
| `/sm/sort` | sm_1 | 4 | 13.84 | 2.55 | 0.18 |
| `/sm/sort` | sm_2 | 2 | 128.32 | 167.79 | 1.31 |
| `/ov/burn` | ov_1 | 8 | 28.60 | 6.63 | 0.23 |
| `/ov/burn` | ov_2 | 5 | 35.76 | 5.85 | 0.16 |
| `/mm/mill` | mm_1 | 5 | 7.99 | 2.84 | 0.36 |
| `/mm/mill` | mm_2 | 1 | 15.60 | 0.00 | — |
| `/vgr/pick_up_and_transport` | vgr_1 | 32 | 44.97 | 15.30 | 0.34 |
| `/vgr/pick_up_and_transport` | vgr_2 | 18 | 41.87 | 3.97 | 0.09 |

**Decision:** Pooled distributions are retained for all activities. The resource-specific differences are either due to small N (ov/burn, mm/mill) or are captured by the pooled empirical quantiles (vgr/pick_up_and_transport). The `/sm/sort` discrepancy (sm_1 vs sm_2) is flagged for modeling-stage review.

---

## 6. Summary of Corrections

**No corrections were needed.** The spec sections `activities` and `arrivals` were verified against fresh `fit_activity_durations` results and found to be consistent. All distributions:

1. Have `source` and `n` properly set ✅
2. Use valid families (triang, empirical_quantiles, constant, categorical) ✅
3. Have theoretical means consistent with empirical means (within expected tolerance for fallbacks) ✅
4. Comply with the fitting gate (no parametric fits for N < 30; empirical quantiles for 10 ≤ N < 30; triangular for N < 10) ✅
5. Preserve variability (no distributions replaced by means) ✅

### Flags for Modeling Stage

1. **`/sm/sort`**: Triangular fallback mean (90.5 s) differs significantly from empirical mean (52.0 s) due to 2 extreme sm_2 observations. Consider resource-specific modeling.
2. **`/vgr/pick_up_and_transport`**: Pooled distribution is bimodal (vgr_1 vs vgr_2). The vgr_1 sub-population (N=32) passed a norm fit, but the pooled empirical quantiles are retained.
3. **Sparse activities (N ≤ 2)**: 6 activities use triangular/constant fallbacks. Consider planned durations at modeling stage.
4. **Arrival process**: Very small N (4 gaps, 5 bursts) limits precision of inter-burst gap and burst size distributions.
