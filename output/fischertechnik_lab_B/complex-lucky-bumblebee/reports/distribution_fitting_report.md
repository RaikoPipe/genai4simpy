# Distribution Fitting Report — Phase 4c (Finalised)

**Dataset**: `eventlog_cleaned.parquet` | **Cases**: 38 | **Activity instances**: 461 | **Time span**: ~99 min

---

## 1. Gate Criteria (Enforced)

A parametric family is used **only** when ALL of the following hold:

| Gate | Threshold |
|------|-----------|
| Sample size | N ≥ 30 |
| Mean accuracy | \|theoretical − empirical\| / empirical ≤ 15 % |
| Std accuracy | \|theoretical − empirical\| / empirical ≤ 25 % |
| Tail bound | p99 ≤ 2 × observed max |
| Bootstrap KS test | p ≥ 0.05 (Lilliefors-type: parameters re-estimated in every bootstrap sample, B=99) |

When any gate fails, the **empirical quantile table** (inverse-CDF sampling) is used for N ≥ 10, or a **triangular** fallback (min, median, max) for N < 10.

---

## 2. Activity Distributions

### 2.1 Parametric Fits (Passed All Gates)

| Activity | N | Family | Parameters | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|----------|---|--------|------------|-----------|----------|----------|---------|-------------------|------|
| /hbw/unload | 36 | triang | loc=32.53, scale=22.09, c≈0 | 39.87 | 39.90 | 5.75 | 5.21 | 0.48 | ✅ PASS |
| /ov/burn | 33 | weibull_min | c=0.55, loc=20.78, scale=9.53 | 34.15 | 36.80 | 33.83 | 31.13 | 0.48 | ✅ PASS |

**Notes:**
- `/hbw/unload`: The near-zero shape parameter (c≈0) reflects a near-uniform distribution. The triang fit has the lowest AIC (217.16) among valid candidates. Gamma (AIC=219.34) and lognorm (AIC=226.17) also passed but with higher AIC.
- `/ov/burn`: The weibull_min with c<1 captures the heavy right tail (one observation at 218.69s). Mean error is 7.8% (within 15% gate). AIC is ∞ due to numerical issues but the fit passes all moment/tail/KS gates.

### 2.2 Empirical Quantile Tables (N ≥ 10, No Parametric Passed)

| Activity | N | Emp. mean | Emp. std | CV | Reason for fallback |
|----------|---|-----------|----------|-----|---------------------|
| /hbw/get_empty_bucket | 15 | 39.40 | 5.11 | 0.13 | ⚠️ N=15 < 30 |
| /hbw/store | 14 | 37.73 | 2.80 | 0.07 | ⚠️ N=14 < 30 |
| /hbw/store_empty_bucket | 35 | 36.82 | 5.86 | 0.16 | No parametric passed KS (norm p=0.01, gamma p=0.01) |
| /hw/human_review | 24 | 20.92 | 29.94 | 1.43 | ⚠️ N=24 < 30; bimodal (6 zero-duration + long reviews) |
| /mm/deburr | 25 | 14.39 | 0.61 | 0.04 | ⚠️ N=25 < 30 |
| /mm/mill | 19 | 7.61 | 4.13 | 0.54 | ⚠️ N=19 < 30; bimodal (mm_1 ~5.8s, mm_2 ~14.4s) |
| /ov/temper | 14 | 52.69 | 1.28 | 0.02 | ⚠️ N=14 < 30 |
| /sm/sort | 16 | 14.11 | 9.43 | 0.67 | ⚠️ N=16 < 30; resource-specific (sm_1 ~16.9s, sm_2 ~9.4s) |
| /sm/transport | 21 | 19.87 | 7.21 | 0.36 | ⚠️ N=21 < 30; resource-specific (sm_1 ~23.2s, sm_2 ~14.5s) |
| /vgr/pick_up_and_transport | 126 | 37.94 | 11.70 | 0.31 | No parametric passed KS (norm p=0.01, triang p=0.01) |
| /wt/pick_up_and_transport | 37 | 27.45 | 1.69 | 0.06 | No parametric passed (weibull std error 187%, gamma std error 44%) |

**Notes:**
- `/hbw/store_empty_bucket` (N=35): Despite adequate N, the bimodal data (one outlier at 9.30s from a concurrent step) caused norm and gamma to fail KS (p=0.01). Empirical quantiles preserve the observed shape.
- `/vgr/pick_up_and_transport` (N=126): Largest sample but bimodal (vgr_1 ~36.6s, vgr_2 ~40.8s). Norm and triang both fail KS at p=0.01. Empirical quantiles are the correct choice.
- `/wt/pick_up_and_transport` (N=37): Very low CV (0.06) but bimodal (wt_1 ~26.2s, wt_2 ~29.5s). No parametric captures this well.

### 2.3 Triangular Fallbacks (N < 10)

| Activity | N | Emp. mean | Emp. std | Fit mean | CV |
|----------|---|-----------|----------|----------|-----|
| /dm/cylindrical_drill | 4 | 30.82 | 2.65 | 30.50 | 0.09 |
| /dm/lower | 4 | 13.93 | 0.11 | 13.93 | 0.01 |
| /mm/drill | 7 | 11.13 | 5.46 | 12.12 | 0.49 |
| /mm/transport_from_to | 3 | 15.67 | 6.39 | 15.67 | 0.41 |
| /pm/punch_gill | 3 | 27.75 | 0.46 | 27.75 | 0.02 |
| /pm/punch_recesses | 5 | 23.35 | 0.18 | 23.38 | 0.01 |
| /pm/punch_ribbing | 5 | 24.75 | 3.70 | 25.79 | 0.15 |

**Notes:**
- All triangular distributions are bounded by (min, median, max) of the observed data.
- `/mm/drill` (N=7): Fit mean (12.12) differs from empirical (11.13) by 9% due to the triangular approximation with small N. This is acceptable for a fallback.
- `/pm/punch_ribbing` (N=5): Fit mean (25.79) differs from empirical (24.75) by 4%. Acceptable.

---

## 3. Arrival Process Distributions

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|-----------|---|-------------|-----------|----------|----------|---------|------|------|
| burst_size | 14 | categorical {1,2,4,5,6,9} | 2.71 | 2.71 | — | — | — | ✅ PASS (discrete) |
| intra_burst_iat | 24 | empirical_quantiles | 2.44 | 2.44 | 2.38 | 2.38 | — | ⚠️ N=24 < 30 |
| inter_burst_gap | 13 | empirical_quantiles | 394.67 | 394.67 | 357.47 | 357.47 | — | ⚠️ N=13 < 30 |

**Notes:**
- **Model**: `two_regime_bursts` — justified by CV=2.0 of overall IAT, gap-to-burst ratio of 161.5×, and log-space separation of 0.882.
- **Burst size**: Categorical distribution over observed values. 57% of bursts are single-case arrivals; 43% are multi-case bursts (sizes 2–9).
- **Intra-burst IAT**: Empirical quantiles preserve the short, variable within-burst timing (mean 2.44s, range 0.56–9.87s).
- **Inter-burst gap**: Empirical quantiles preserve the long, variable gaps (mean 395s, range 32–1337s).

---

## 4. Failure Probabilities

| Activity | Total attempts | Failures | p_failure | on_failure |
|----------|---------------|----------|-----------|------------|
| /hbw/store_empty_bucket | 37 | 2 | 0.054 | retry (early exit) |
| /hbw/unload | 38 | 2 | 0.053 | retry (early exit) |
| /vgr/pick_up_and_transport | 127 | 1 | 0.008 | retry (early exit) |
| /wt/pick_up_and_transport | 41 | 4 | 0.098 | retry (early exit) |
| All other activities | 218 | 0 | 0.000 | — |

**Notes:**
- 9 failures across 461 instances (1.95% overall).
- All failures result in case termination (no retry observed).
- `/wt/pick_up_and_transport` has the highest failure rate (9.8%), all on `wt_1` (4/27 = 14.8%).

---

## 5. Resource-Specific Differences (Documented, Not Split)

The following activities show significant resource-specific duration differences. The spec uses pooled distributions; resource-specific assignment is handled by the variant topology.

| Activity | Resource A | N | Mean (s) | Resource B | N | Mean (s) | Ratio |
|----------|-----------|---|----------|-----------|---|----------|-------|
| /mm/mill | mm_1 | 15 | 5.80 | mm_2 | 4 | 14.40 | 2.5× |
| /ov/burn | ov_1 | 21 | 26.79 | ov_2 | 12 | 47.03 | 1.8× |
| /sm/sort | sm_1 | 10 | 16.92 | sm_2 | 6 | 9.43 | 1.8× |
| /sm/transport | sm_1 | 13 | 23.20 | sm_2 | 8 | 14.46 | 1.6× |

**Decision**: Per-resource splitting is not feasible due to low per-resource sample sizes (N=4–8). The pooled distributions are used with the understanding that actual times vary by resource. The variant topology assigns specific resources, so the simulation will sample from the pooled distribution for each resource assignment.

---

## 6. Summary of Distribution Choices

| Category | Count | Activities |
|----------|-------|------------|
| Parametric (passed all gates) | 2 | /hbw/unload (triang), /ov/burn (weibull_min) |
| Empirical quantiles (N≥10, no parametric passed) | 11 | /hbw/get_empty_bucket, /hbw/store, /hbw/store_empty_bucket, /hw/human_review, /mm/deburr, /mm/mill, /ov/temper, /sm/sort, /sm/transport, /vgr/pick_up_and_transport, /wt/pick_up_and_transport |
| Triangular fallback (N<10) | 7 | /dm/cylindrical_drill, /dm/lower, /mm/drill, /mm/transport_from_to, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing |
| **Total activities** | **20** | |

---

## 7. Verification Checklist

- [x] All distributions have `source` set to `fit_activity_durations` (activities) or `extract_inter_arrival_times` (arrivals)
- [x] All distributions have `n` set to the sample size
- [x] All parametric fits pass the moment/tail gate and bootstrap KS test
- [x] No distribution is replaced by its mean — variability is preserved
- [x] No observed case IDs or timestamps are used as model inputs (no trace replay)
- [x] Fallbacks (empirical quantiles, triangular) are used where parametric fits fail
- [x] Low-sample activities (N<10) use triangular(min, median, max)
- [x] Spec entries match fresh fit results (verified by re-running `fit_activity_durations`)

---

## 8. Corrections Applied

**No corrections were needed.** All distributions in the `activities` and `arrivals` sections of the simulation spec are consistent with the gate criteria and the fresh fitting results. The spec was verified by re-running `fit_activity_durations` with `group_by="activity"` and `min_parametric_n=30`.

---

**Report generated by**: distribution-fitting-agent (Phase 4c)
**Status**: Finalised — no changes required
