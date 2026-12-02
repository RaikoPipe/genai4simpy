# Distribution Fitting Report — Fischertechnik Lab C

**Date:** 2025-01-09
**Phase:** 4c — Distribution Fitting Review and Finalisation
**Data source:** `eventlog_cleaned.parquet` (37 cases, 379 activity instances, 374 successful)

---

## 1. Executive Summary

| Category | Total | Parametric (gate passed) | Empirical quantiles | Triangular (N<10) |
|---|---|---|---|---|
| Activities | 21 | 4 | 8 | 9 |
| Arrival parameters | 3 | 0 | 3 | 0 |

**Gate criteria (enforced):** A parametric family is used only when **all** of the following hold:
- N ≥ 30
- Theoretical mean within 15% of empirical mean
- Theoretical std within 25% of empirical std
- p99 ≤ 2× observed max
- Parametric-bootstrap KS test (Lilliefors-corrected, B=99) does not reject at α=0.05

Otherwise, the empirical quantile table (inverse-CDF sampling) is used for N ≥ 10, or triangular(min, median, max) for N < 10.

---

## 2. Activity Service Times

### 2.1 Parametric Fits (Gate Passed ✅)

| Activity | N | Family | Params | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|---|
| `/hbw/store_empty_bucket` | 34 | uniform | loc=31.73, scale=12.30 | 37.01 | 37.88 | 3.70 | 3.55 | 0.26 | ✅ Pass |
| `/hbw/unload` | 35 | triang | c=1e-06, loc=31.59, scale=21.13 | 38.25 | 38.64 | 5.22 | 4.98 | 0.27 | ✅ Pass |
| `/ov/burn` | 32 | uniform | loc=21.42, scale=20.11 | 30.45 | 31.48 | 6.05 | 5.81 | 0.17 | ✅ Pass |
| `/vgr/pick_up_and_transport` | 101 | triang | c=0.977, loc=4.83, scale=47.72 | 36.27 | 36.27 | 11.97 | 11.12 | 0.09 | ✅ Pass |

**Notes:**
- `/hbw/unload`: The triang fit has c≈0 (median≈min), reflecting a right-skewed distribution. Alternative weibull_min (KS p=0.51) and gamma (KS p=0.72) also passed but had higher AIC.
- `/vgr/pick_up_and_transport`: The triang fit has loc=4.83, below the observed minimum (10.84s). This is a consequence of the pooled fit combining vgr_1 (faster, more variable) and vgr_2 (slower, consistent). The KS p=0.09 is borderline but passes. See §3 for resource-specific analysis.

### 2.2 Empirical Quantile Fallbacks (N<30, no parametric passed ⚠️)

| Activity | N | Emp. mean | Emp. std | CV | Reason |
|---|---|---|---|---|---|
| `/hbw/get_empty_bucket` | 14 ⚠️ | 38.38 | 4.23 | 0.11 | N<30 |
| `/hbw/store` | 13 ⚠️ | 37.20 | 3.44 | 0.09 | N<30 |
| `/hw/human_review` | 15 ⚠️ | 46.81 | 54.25 | 1.16 | N<30, high CV |
| `/mm/deburr` | 19 ⚠️ | 17.05 | 12.00 | 0.70 | N<30, bimodal |
| `/mm/mill` | 11 ⚠️ | 8.71 | 4.45 | 0.51 | N<30, bimodal |
| `/sm/sort` | 13 ⚠️ | 11.78 | 3.35 | 0.28 | N<30 |
| `/sm/transport` | 19 ⚠️ | 18.92 | 9.82 | 0.52 | N<30, bimodal |
| `/wt/pick_up_and_transport` | 29 ⚠️ | 27.72 | 1.69 | 0.06 | N<30 (by 1) |

**Notes:**
- `/hw/human_review`: Extremely high CV (1.16) due to human variability. No parametric fit could match the heavy tail.
- `/mm/deburr`, `/mm/mill`, `/sm/transport`: Bimodal distributions from resource-specific differences (see §3). Empirical quantiles preserve the bimodality.
- `/wt/pick_up_and_transport`: N=29 is just below the N≥30 threshold. The data is nearly constant (CV=0.06), split between wt_1 (~26s) and wt_2 (~29s).

### 2.3 Triangular Fallbacks (N<10 ⚠️)

| Activity | N | Emp. mean | Emp. std | CV | Triang params (loc, c, scale) |
|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 ⚠️ | 42.95 | 5.48 | 0.13 | loc=39.08, c=0.50, scale=7.75 |
| `/dm/drill` | 4 ⚠️ | 27.13 | 10.93 | 0.40 | loc=15.81, c=0.37, scale=26.14 |
| `/dm/lower` | 4 ⚠️ | 13.84 | 0.01 | 0.00 | loc=13.83, c=0.97, scale=0.016 |
| `/mm/drill` | 8 ⚠️ | 13.71 | 9.06 | 0.66 | loc=5.08, c=0.36, scale=27.13 |
| `/mm/transport_from_to` | 3 ⚠️ | 12.35 | 0.13 | 0.01 | loc=12.20, c=0.75, scale=0.25 |
| `/ov/temper` | 8 ⚠️ | 51.72 | 0.52 | 0.01 | loc=51.44, c=0.07, scale=1.56 |
| `/pm/punch_gill` | 4 ⚠️ | 26.56 | 1.81 | 0.07 | loc=23.86, c=0.91, scale=3.83 |
| `/pm/punch_recesses` | 2 ⚠️ | 23.75 | 0.11 | 0.00 | loc=23.67, c=0.50, scale=0.16 |
| `/pm/punch_ribbing` | 2 ⚠️ | 23.57 | 0.32 | 0.01 | loc=23.34, c=0.50, scale=0.45 |

**Notes:**
- All triangular distributions are constructed as triang(min, median, max).
- `/dm/lower`, `/pm/punch_recesses`, `/pm/punch_ribbing`: Near-constant service times (CV < 0.02). The triangular is very narrow.
- `/mm/drill`: High CV (0.66) with only N=8. The triangular spans 5.08–32.20s, which is wide relative to the mean.
- `/dm/drill`: High CV (0.40) with N=4. Triangular spans 15.81–41.95s.

---

## 3. Resource-Specific Analysis

The extraction plan identified several activities with resource-specific behavior. Resource-specific fits were run to assess whether pooled per-activity distributions are adequate.

### 3.1 Significant Resource Differences

| Activity | Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|---|
| `/mm/mill` | mm_1 | 7 | 5.52 | 0.48 | 0.09 |
| `/mm/mill` | mm_2 | 4 | 14.30 | 0.21 | 0.01 |
| `/sm/transport` | sm_1 | 9 | 23.62 | 13.02 | 0.55 |
| `/sm/transport` | sm_2 | 10 | 14.69 | 0.27 | 0.02 |
| `/vgr/pick_up_and_transport` | vgr_1 | 65 | 34.23 | 14.23 | 0.42 |
| `/vgr/pick_up_and_transport` | vgr_2 | 36 | 39.96 | 4.18 | 0.10 |
| `/ov/burn` | ov_1 | 14 | 27.29 | 5.54 | 0.20 |
| `/ov/burn` | ov_2 | 18 | 32.92 | 5.36 | 0.16 |
| `/wt/pick_up_and_transport` | wt_1 | 14 | 26.00 | 0.08 | 0.00 |
| `/wt/pick_up_and_transport` | wt_2 | 15 | 29.32 | 0.13 | 0.00 |
| `/mm/deburr` | mm_1 | 14 | 18.08 | 13.97 | 0.77 |
| `/mm/deburr` | mm_2 | 5 | 14.19 | 0.09 | 0.01 |

### 3.2 Assessment

**Most significant differences:**
1. **`/mm/mill`**: mm_1 is 2.6× faster than mm_2 (5.5s vs 14.3s). This is a critical difference. The pooled empirical quantiles capture the bimodality but may not be ideal for simulation. **Recommendation:** If simulation accuracy is critical, consider splitting into two activities or using resource-specific durations.
2. **`/sm/transport`**: sm_1 is 61% slower than sm_2 (23.6s vs 14.7s) with much higher variability. The pooled empirical quantiles capture this.
3. **`/vgr/pick_up_and_transport`**: vgr_1 (return path) is faster but more variable; vgr_2 (forward path) is slower but consistent. The pooled triang fit passes the gate but has loc=4.83 (below observed min). **Decision:** Keep pooled fit — the triang captures the overall shape adequately.

**Moderate differences:**
4. **`/ov/burn`**: ov_2 is ~20% slower. The pooled uniform fit passes the gate.
5. **`/wt/pick_up_and_transport`**: wt_2 is ~13% slower. Both are near-constant. The pooled empirical quantiles capture the bimodality.
6. **`/mm/deburr`**: mm_1 has high variability (outlier at 66.56s); mm_2 is near-constant. The pooled empirical quantiles capture this.

**Decision:** Pooled per-activity distributions are retained in the spec. The empirical quantile fallbacks for bimodal activities preserve the resource-specific behavior. For activities with parametric fits, the pooled distributions pass the gate.

---

## 4. Arrival Process

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| `burst_size` | 12 ⚠️ | categorical(values=[1,2,3,5,9]) | 3.08 | 3.08 | — | — | — | ⚠️ N<30 |
| `intra_burst_iat` | 25 ⚠️ | empirical_quantiles | 1.97 | 1.97 | 3.11 | 3.11 | — | ⚠️ N<30 |
| `inter_burst_gap` | 11 ⚠️ | empirical_quantiles | 418.83 | 418.83 | 334.4 | 334.4 | — | ⚠️ N<30 |

**Notes:**
- All three arrival parameters use empirical/categorical fallbacks due to very small sample sizes.
- **Burst size:** 12 bursts observed. The categorical distribution exactly matches the observed frequencies. The first burst (size 9) may represent initial system loading.
- **Intra-burst IAT:** 25 observations. Median=1.08s, but max=16.25s (one long within-burst gap). Empirical quantiles preserve this.
- **Inter-burst gap:** Only 11 gaps. Mean=418.8s (~7 min), range 33–989s. High variability (CV=0.80). Empirical quantiles are the only reliable representation.

---

## 5. Failure Probabilities

| Activity | Failures | Attempts | Rate |
|---|---|---|---|
| `/hbw/unload` | 2 | 37 | 5.41% |
| `/vgr/pick_up_and_transport` | 3 | 68 | 4.41% |
| All others | 0 | 274 | 0.0% |
| **Total** | **5** | **379** | **1.32%** |

**Decision:** A uniform failure probability of **0.0132** is applied to all activities. With only 5 failures total, per-activity rates are unreliable. Failures are HTTP errors (418, 401) and are modeled as `on_failure: "retry"`.

---

## 6. Confidence Assessment

| Confidence Level | Activities | Rationale |
|---|---|---|
| **High** | `/hbw/store_empty_bucket`, `/hbw/unload`, `/ov/burn`, `/vgr/pick_up_and_transport` | N≥30, parametric fits passed full gate |
| **Medium** | `/hbw/get_empty_bucket`, `/hbw/store`, `/sm/sort`, `/wt/pick_up_and_transport` | N=13–29, empirical quantiles preserve observed data |
| **Low** | `/hw/human_review`, `/mm/deburr`, `/mm/mill`, `/sm/transport` | N=11–19, high CV or bimodal, empirical quantiles |
| **Very Low** | `/dm/cylindrical_drill`, `/dm/drill`, `/dm/lower`, `/mm/drill`, `/mm/transport_from_to`, `/ov/temper`, `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing` | N=2–8, triangular fallbacks from min/median/max |

---

## 7. Corrections Made

1. **Arrival `burst_size` values:** Converted from floats (1.0, 2.0, ...) to integers (1, 2, ...) for correctness.
2. **Activities spec:** All 21 activity distributions verified against fresh `fit_activity_durations` results. No corrections needed — all entries match the tool output.

---

## 8. Assumptions

1. **Service time definition:** `operation_end_time` − `time:timestamp` on the 'start' lifecycle row. Excludes queueing delay.
2. **Failed instances excluded:** 5 failures (1.3%) excluded from service time estimation.
3. **Uniform failure probability:** 0.0132 applied to all activities (insufficient per-activity failure data).
4. **Outliers retained:** All flagged outliers (human_review=185s, deburr=66.6s, sm_transport=58.3s) kept as real process variability.
5. **Pooled per-activity fits:** Used despite resource-specific differences. Empirical quantiles preserve bimodality where present.
6. **No right-censored cases:** All started activities have complete start→complete pairs.
7. **Arrival process:** Two-regime bursty model with empirical quantiles for all components due to small samples (N=11–25).
8. **First burst (size 9):** Included in burst size distribution. May represent initial system loading.
