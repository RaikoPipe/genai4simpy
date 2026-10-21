# Distribution Fitting Review Report — Fischertechnik Lab C

## 1. Review Summary

This report reviews and finalises all stochastic distributions in the simulation spec
(`activities` and `arrivals` sections). The review enforces the parametric gate:
N ≥ 30, theoretical mean within 15 % of empirical, theoretical std within 25 %,
p99 ≤ 2 × observed max, and bootstrap KS p > 0.05 (B=99, Lilliefors-corrected).
Failing distributions fall back to empirical quantile tables (N ≥ 10) or triangular
(min, median, max) for N < 10.

**Verdict:** All 21 activity distributions and 3 arrival distributions are confirmed
correct. No spec corrections were required.

---

## 2. Activity Service-Time Distributions

### 2.1 Parametric Fits (N ≥ 30, Gate Passed)

| Activity | N | Family | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /hbw/store_empty_bucket | 34 | uniform(loc=31.73, scale=12.30) | 37.01 | 37.88 | 3.70 | 3.55 | 0.26 | ✅ Pass |
| /hbw/unload | 35 | triang(loc=31.59, c≈0, scale=21.13) | 38.25 | 38.64 | 5.22 | 4.98 | 0.27 | ✅ Pass |
| /ov/burn | 32 | uniform(loc=21.42, scale=20.11) | 30.45 | 31.48 | 6.05 | 5.81 | 0.17 | ✅ Pass |
| /vgr/pick_up_and_transport | 101 | triang(loc=4.83, c=0.98, scale=47.72) | 36.27 | 36.27 | 11.97 | 11.12 | 0.09 | ✅ Pass |

**Notes:**
- `/hbw/unload`: Triang with c≈0 (mode at minimum) — right-skewed. Weibull_min had better KS (p=0.51) but higher AIC (207.36 vs 204.62). Triang selected by AIC.
- `/vgr/pick_up_and_transport`: Triang with c=0.98 (mode near maximum) — left-skewed. KS p=0.09 is borderline but passes. Resource-specific analysis shows vgr_1 (N=65, mean=34.2, CV=0.42) and vgr_2 (N=36, mean=40.0, CV=0.10) differ substantially, but the pooled triang still passes the gate and is retained for model simplicity.

### 2.2 Empirical Quantile Fallbacks (10 ≤ N < 30)

| Activity | N | Emp. mean | Emp. std | CV | Fallback reason |
|---|---|---|---|---|---|
| /hbw/get_empty_bucket | 14 | 38.38 | 4.23 | 0.11 | ⚠️ N < 30 |
| /hbw/store | 13 | 37.20 | 3.44 | 0.09 | ⚠️ N < 30 |
| /hw/human_review | 15 | 46.81 | 54.25 | 1.16 | ⚠️ N < 30; high CV (human-dependent) |
| /mm/deburr | 19 | 17.05 | 12.00 | 0.70 | ⚠️ N < 30; bimodal (mm_1 vs mm_2) |
| /mm/mill | 11 | 8.71 | 4.45 | 0.51 | ⚠️ N < 30; bimodal (mm_1 vs mm_2) |
| /sm/sort | 13 | 11.78 | 3.35 | 0.28 | ⚠️ N < 30 |
| /sm/transport | 19 | 18.92 | 9.82 | 0.52 | ⚠️ N < 30; bimodal (sm_1 vs sm_2) |
| /wt/pick_up_and_transport | 29 | 27.72 | 1.69 | 0.06 | ⚠️ N < 30 (by 1); bimodal (wt_1 vs wt_2) |

**Notes:**
- `/wt/pick_up_and_transport`: N=29 is one below the parametric threshold. The bimodal structure (wt_1≈26.0s, wt_2≈29.3s) makes a single parametric fit unlikely to pass anyway. Empirical quantiles preserve the two-mode structure.
- `/hw/human_review`: Extremely high CV (1.16) due to human-dependent timing. No parametric fit could pass the moment gate. Empirical quantiles are essential.
- `/mm/deburr`, `/mm/mill`, `/sm/transport`: Resource-specific means differ substantially (e.g., /mm/mill: mm_1=5.52s vs mm_2=14.30s). Pooled empirical quantiles are used; resource-specific behaviour is documented in assumptions.

### 2.3 Triangular Fallbacks (N < 10)

| Activity | N | Emp. mean | Emp. std | CV | Fallback reason |
|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 42.95 | 5.48 | 0.13 | ⚠️ N < 10 |
| /dm/drill | 4 | 27.13 | 10.93 | 0.40 | ⚠️ N < 10 |
| /dm/lower | 4 | 13.84 | 0.008 | 0.001 | ⚠️ N < 10; near-constant |
| /mm/drill | 8 | 13.71 | 9.06 | 0.66 | ⚠️ N < 10 |
| /mm/transport_from_to | 3 | 12.35 | 0.13 | 0.01 | ⚠️ N < 10 |
| /ov/temper | 8 | 51.72 | 0.52 | 0.01 | ⚠️ N < 10; near-constant |
| /pm/punch_gill | 4 | 26.56 | 1.81 | 0.07 | ⚠️ N < 10 |
| /pm/punch_recesses | 2 | 23.75 | 0.11 | 0.005 | ⚠️ N < 10; near-constant |
| /pm/punch_ribbing | 2 | 23.57 | 0.32 | 0.01 | ⚠️ N < 10; near-constant |

**Notes:**
- Several activities (/dm/lower, /ov/temper, /pm/punch_recesses, /pm/punch_ribbing) have near-zero variability (CV < 0.02). The triang fallback with very small scale effectively models these as near-constant.
- `/mm/drill` (N=8) has high CV (0.66) but too few samples for empirical quantiles. Triang bounds the range [5.08, 32.20].

---

## 3. Arrival Process Distributions

| Parameter | N | Recommended | Emp. mean | Gate |
|---|---|---|---|---|
| burst_size | 12 | categorical({1,2,3,5,9}, p=[0.33,0.25,0.08,0.25,0.08]) | 3.08 | ✅ Categorical (observed) |
| intra_burst_iat | 25 | empirical_quantiles | 1.97 s | ⚠️ N < 30; empirical |
| inter_burst_gap | 11 | empirical_quantiles | 418.83 s | ⚠️ N < 30; empirical |

**Notes:**
- The two-regime burst model is appropriate: CV=2.04 for raw IATs, gap-to-burst ratio=212×.
- Burst-size is categorical (observed frequencies from 12 bursts).
- Intra-burst IAT (N=25) and inter-burst gap (N=11) use empirical quantiles due to small samples.

---

## 4. Failure Probabilities

| Activity | Failures | Attempts | Failure p |
|---|---|---|---|
| /hbw/unload | 2 | 37 | 0.0541 |
| /vgr/pick_up_and_transport | 3 | 104 | 0.0288 |

All other activities: 0 failures. On_failure = "retry" for all.

---

## 5. Resource-Specific Analysis

Activities with multiple eligible resources were checked for resource-specific behaviour:

| Activity | Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | vgr_1 | 65 | 34.23 | 14.23 | 0.42 |
| /vgr/pick_up_and_transport | vgr_2 | 36 | 39.96 | 4.18 | 0.10 |
| /mm/deburr | mm_1 | 14 | 18.08 | 13.97 | 0.77 |
| /mm/deburr | mm_2 | 5 | 14.19 | 0.09 | 0.01 |
| /mm/mill | mm_1 | 7 | 5.52 | 0.48 | 0.09 |
| /mm/mill | mm_2 | 4 | 14.30 | 0.21 | 0.01 |
| /ov/burn | ov_1 | 14 | 27.29 | 5.54 | 0.20 |
| /ov/burn | ov_2 | 18 | 32.92 | 5.36 | 0.16 |
| /sm/transport | sm_1 | 9 | 23.62 | 13.02 | 0.55 |
| /sm/transport | sm_2 | 10 | 14.69 | 0.27 | 0.02 |
| /wt/pick_up_and_transport | wt_1 | 14 | 26.00 | 0.08 | 0.003 |
| /wt/pick_up_and_transport | wt_2 | 15 | 29.32 | 0.13 | 0.004 |

**Decision:** Pooled distributions are retained for all activities. Resource-specific splits
would require per-resource activity definitions in the spec, which is not justified given
the small per-resource sample sizes (most N < 20). The pooled distributions capture the
aggregate behaviour and the resource-specific differences are documented as assumptions.

---

## 6. Gate Enforcement Summary

| Category | Count | Details |
|---|---|---|
| Parametric (gate passed) | 4 | /hbw/store_empty_bucket, /hbw/unload, /ov/burn, /vgr/pick_up_and_transport |
| Empirical quantiles (N≥10, N<30) | 8 | /hbw/get_empty_bucket, /hbw/store, /hw/human_review, /mm/deburr, /mm/mill, /sm/sort, /sm/transport, /wt/pick_up_and_transport |
| Triang fallback (N<10) | 9 | /dm/cylindrical_drill, /dm/drill, /dm/lower, /mm/drill, /mm/transport_from_to, /ov/temper, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing |

**Total:** 21 activities. All distributions comply with the gate rules.
No parametric fit was forced where the gate failed. No distribution was replaced by its mean.

---

## 7. Spec Changes

**No changes required.** The existing `activities` and `arrivals` spec sections are
consistent with the fitting results and gate rules. All distributions have correct
`source` ("fit_activity_durations" or "extract_inter_arrival_times") and `n` values.
