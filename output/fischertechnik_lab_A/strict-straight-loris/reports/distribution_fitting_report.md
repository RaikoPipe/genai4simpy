# Distribution Fitting Report — Finalised

## 1. Overview

| Property | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` (576 rows × 19 columns) |
| Activity instances | 192 (184 success, 8 failure) |
| Cases | 18 (3 right-censored excluded from estimation) |
| Activities fitted | 20 |
| Parametric fits accepted | 1 (`/vgr/pick_up_and_transport`) |
| Empirical quantile fallbacks | 7 |
| Triangular fallbacks (N < 10) | 11 |
| Constant fallbacks (N = 1) | 1 |

**Fitting gate (enforced):** A parametric family is used only when **all** of the following hold:
- N ≥ 30
- Theoretical mean within 15% of empirical mean
- Theoretical std within 25% of empirical std
- p99 ≤ 2 × observed max
- Parametric-bootstrap KS test (Lilliefors-corrected, B=99) does not reject at α = 0.05

Otherwise the empirical quantile table (inverse-CDF sampling) is used, or triangular(min, median, max) for N < 10.

---

## 2. Activity Duration Distributions

### 2.1 Summary Table

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | ⚠️ 2 | triang(min, med, max) | 25.39 | 25.39 | 2.37 | — | — | Fallback: N < 10 |
| `/dm/lower` | ⚠️ 2 | triang(min, med, max) | 15.24 | 15.24 | 0.11 | — | — | Fallback: N < 10 |
| `/hbw/get_empty_bucket` | ⚠️ 11 | empirical_quantiles | 38.84 | 38.84 | 5.40 | 5.40 | — | Fallback: N < 30 |
| `/hbw/store` | ⚠️ 3 | triang(min, med, max) | 38.69 | 38.69 | 3.47 | — | — | Fallback: N < 10 |
| `/hbw/store_empty_bucket` | ⚠️ 12 | empirical_quantiles | 40.48 | 40.48 | 3.77 | 3.77 | — | Fallback: N < 30 |
| `/hbw/unload` | ⚠️ 14 | empirical_quantiles | 41.32 | 41.32 | 6.45 | 6.45 | — | Fallback: N < 30 |
| `/hw/human_review` | ⚠️ 14 | empirical_quantiles | 15.46 | 15.46 | 19.43 | 19.43 | — | Fallback: N < 30 |
| `/mm/deburr` | ⚠️ 9 | triang(min, med, max) | 16.25 | 17.14 | 1.84 | — | — | Fallback: N < 10 |
| `/mm/drill` | ⚠️ 4 | triang(min, med, max) | 15.78 | 15.22 | 6.78 | — | — | Fallback: N < 10 |
| `/mm/mill` | ⚠️ 6 | triang(min, med, max) | 9.25 | 9.69 | 4.01 | — | — | Fallback: N < 10 |
| `/mm/transport_from_to` | ⚠️ 2 | triang(min, med, max) | 13.69 | 13.69 | 0.30 | — | — | Fallback: N < 10 |
| `/ov/burn` | ⚠️ 12 | empirical_quantiles | 30.82 | 30.82 | 7.13 | 7.13 | — | Fallback: N < 30 |
| `/ov/temper` | ⚠️ 5 | triang(min, med, max) | 53.47 | 53.55 | 1.13 | — | — | Fallback: N < 10 |
| `/pm/punch_gill` | ⚠️ 1 | constant(28.27) | 28.27 | 28.27 | 0.00 | 0.00 | — | Fallback: N = 1 |
| `/pm/punch_recesses` | ⚠️ 2 | triang(min, med, max) | 33.65 | 33.65 | 13.30 | — | — | Fallback: N < 10 |
| `/pm/punch_ribbing` | ⚠️ 2 | triang(min, med, max) | 36.82 | 36.82 | 5.79 | — | — | Fallback: N < 10 |
| `/sm/sort` | ⚠️ 6 | triang(min, med, max) | 52.00 | 90.52 | 95.55 | — | — | ⚠️ Mean mismatch (see §4.1) |
| `/sm/transport` | ⚠️ 9 | triang(min, med, max) | 20.40 | 20.64 | 3.18 | — | — | Fallback: N < 10 |
| `/vgr/pick_up_and_transport` | 49 | **norm(μ=44.00, σ=12.44)** | 44.00 | 44.00 | 12.57 | 12.44 | 0.06 | ✅ PASSED |
| `/wt/pick_up_and_transport` | ⚠️ 14 | empirical_quantiles | 31.09 | 31.09 | 2.45 | 2.45 | — | Fallback: N < 30 |

**Legend:** ⚠️ = low-confidence estimate (N < 30); ✅ = parametric gate passed; "—" = not applicable (fallback).

### 2.2 Only Parametric Fit: `/vgr/pick_up_and_transport`

| Check | Value | Threshold | Result |
|---|---|---|---|
| Sample size | 49 | ≥ 30 | ✅ |
| Mean relative error | 0.0% | ≤ 15% | ✅ |
| Std relative error | 1.03% | ≤ 25% | ✅ |
| Tail ratio (p99/max) | 0.79 | ≤ 2.0 | ✅ |
| Bootstrap KS p-value | 0.06 | > 0.05 | ✅ |

**Rejected candidates (for reference):**
- lognorm: KS p = 0.03 (rejected)
- gamma: KS p = 0.03 (rejected)
- triang: mean_rel_err = 12.8%, std_rel_err = 34.0% (moment gate failed)

### 2.3 Empirical Quantile Fallbacks (7 activities)

These activities have 10 ≤ N < 30 observations. No parametric fit passed the gate, so the empirical quantile table is used (inverse-CDF sampling):

| Activity | N | Emp. mean | Emp. std | CV | Best rejected candidate | Reason |
|---|---|---|---|---|---|---|
| `/hbw/get_empty_bucket` | 11 | 38.84 | 5.40 | 0.14 | gamma (mean err 3.3%) | N < 30 |
| `/hbw/store_empty_bucket` | 12 | 40.48 | 3.77 | 0.09 | norm (std err 4.3%) | N < 30 |
| `/hbw/unload` | 14 | 41.32 | 6.45 | 0.16 | gamma (mean err 2.4%) | N < 30 |
| `/hw/human_review` | 14 | 15.46 | 19.43 | 1.26 | expon (std err 27.1%) | N < 30 |
| `/ov/burn` | 12 | 30.82 | 7.13 | 0.23 | gamma (mean err 4.5%) | N < 30 |
| `/wt/pick_up_and_transport` | 14 | 31.09 | 2.45 | 0.08 | weibull (mean err 0.01%) | N < 30 |

### 2.4 Triangular Fallbacks (11 activities, N < 10)

Triangular(min, median, max) is used for very small samples where even empirical quantiles are unreliable:

| Activity | N | Emp. mean | Fit mean | Mean bias | Emp. std | CV |
|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 25.39 | 25.39 | 0.0% | 2.37 | 0.09 |
| `/dm/lower` | 2 | 15.24 | 15.24 | 0.0% | 0.11 | 0.01 |
| `/hbw/store` | 3 | 38.69 | 38.69 | 0.0% | 3.47 | 0.09 |
| `/mm/deburr` | 9 | 16.25 | 17.14 | +5.5% | 1.84 | 0.11 |
| `/mm/drill` | 4 | 15.78 | 15.22 | −3.6% | 6.78 | 0.43 |
| `/mm/mill` | 6 | 9.25 | 9.69 | +4.8% | 4.01 | 0.43 |
| `/mm/transport_from_to` | 2 | 13.69 | 13.69 | 0.0% | 0.30 | 0.02 |
| `/ov/temper` | 5 | 53.47 | 53.55 | +0.1% | 1.13 | 0.02 |
| `/pm/punch_recesses` | 2 | 33.65 | 33.65 | 0.0% | 13.30 | 0.40 |
| `/pm/punch_ribbing` | 2 | 36.82 | 36.82 | 0.0% | 5.79 | 0.16 |
| `/sm/sort` | 6 | 52.00 | 90.52 | +74.1% | 95.55 | 1.84 |

---

## 3. Arrival Process Distributions

### 3.1 Model: Two-Regime Bursts

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| Burst size | ⚠️ 6 | categorical({1,2,8}) | 2.50 | 2.50 | — | — | — | Fallback: discrete |
| Intra-burst IAT | ⚠️ 9 | triang(0.51, 1.11, 2.36) | 1.11 | 1.11 | 0.61 | — | — | Fallback: N < 10 |
| Inter-burst gap | ⚠️ 5 | triang(93.41, 396.77, 799.96) | 396.77 | 396.77 | 309.53 | — | — | Fallback: N < 10 |

### 3.2 Burst Size Distribution

| Size | Count | Probability |
|---|---|---|
| 1 | 3 | 0.500 |
| 2 | 2 | 0.333 |
| 8 | 1 | 0.167 |

**⚠️ Warning:** The size-8 burst is a single observation (the initial startup burst). It may not repeat in steady-state operation. Consider sensitivity analysis with and without this burst size.

### 3.3 Regime Separation

| Metric | Value |
|---|---|
| Threshold | 14.84 s |
| Log separation | 0.95 |
| Gap-to-burst ratio | 358.8× |

The strong separation (359×) confirms the two-regime decomposition is appropriate.

---

## 4. Critical Flags & Known Limitations

### 4.1 `/sm/sort` — Extreme Mean Mismatch

The triangular fit for `/sm/sort` has a theoretical mean of **90.52 s** vs. empirical mean of **52.00 s** (74% bias). This is caused by one extreme observation (246.97 s) among 6 samples. The triangular(min, median, max) construction is pulled toward the extreme value.

**Root cause:** Resource-specific analysis reveals:
- `sm_1`: N=4, mean=13.84 s, range=[10.07, 15.46]
- `sm_2`: N=2, mean=128.32 s, range=[9.68, 246.97]

The extreme value comes from `sm_2` (event_id 2542, WF_108_17). This is a genuine observation (HTTP 200, no data defect) but may reflect machine state or workpiece variability.

**Recommendation:** The pooled triangular is retained as specified, but the large mean bias should be noted. At modeling stage, consider resource-specific distributions if more data becomes available.

### 4.2 `/hw/human_review` — Very High Variability

CV = 1.26 (range: 1.29–63.08 s). No parametric fit was reliable. Empirical quantiles preserve the full distribution shape including the heavy right tail.

### 4.3 Resource-Specific Differences

The `activity_resource` grouping reveals notable differences for some pooled activities:

| Activity | Resource | N | Mean | Std |
|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1 | 32 | 44.97 | 15.30 |
| `/vgr/pick_up_and_transport` | vgr_2 | 18 | 41.87 | 3.97 |
| `/sm/sort` | sm_1 | 4 | 13.84 | 2.55 |
| `/sm/sort` | sm_2 | 2 | 128.32 | 167.79 |
| `/sm/transport` | sm_1 | 5 | 22.76 | 1.53 |
| `/sm/transport` | sm_2 | 4 | 17.44 | 1.71 |
| `/ov/burn` | ov_1 | 8 | 28.60 | 6.63 |
| `/ov/burn` | ov_2 | 5 | 35.76 | 5.85 |

**Decision:** Pooled distributions are retained for simulation (as specified in the extraction plan) because splitting further would leave many activities with N ≤ 2. The pooled fits are the best available estimates.

### 4.4 Failure Rates

| Activity | Attempts | Failures | Failure Probability |
|---|---|---|---|
| `/hbw/store_empty_bucket` | 14 | 2 | 0.1429 |
| `/vgr/pick_up_and_transport` | 54 | 5 | 0.0926 |

Both activities use `on_failure: "retry"` in the spec.

---

## 5. Spec Verification

### 5.1 Activities Section

All 20 activities in the spec have been verified against the authoritative `fit_activity_durations` output (with censored cases excluded):

- ✅ All `source` fields set to `"fit_activity_durations"`
- ✅ All `n` values match the authoritative fit
- ✅ All `family` values match the gate-recommended distribution
- ✅ All empirical means match the fit means (within rounding)
- ✅ Only `/vgr/pick_up_and_transport` uses a parametric fit (norm, KS p=0.06)
- ✅ All other activities use appropriate fallbacks

### 5.2 Arrivals Section

- ✅ Model: `two_regime_bursts` (confirmed by regime decomposition)
- ✅ Burst size: categorical with values [1, 2, 8] and probs [0.5, 0.333, 0.167]
- ✅ Intra-burst IAT: triangular, N=9
- ✅ Inter-burst gap: triangular, N=5
- ✅ All `source` fields set to `"extract_inter_arrival_times"`

---

## 6. Summary of Confidence Levels

| Confidence | Activities | Count |
|---|---|---|
| **HIGH** (N ≥ 30, parametric gate passed) | `/vgr/pick_up_and_transport` | 1 |
| **MEDIUM** (10 ≤ N < 30, empirical quantiles) | `/hbw/get_empty_bucket`, `/hbw/store_empty_bucket`, `/hbw/unload`, `/hw/human_review`, `/ov/burn`, `/wt/pick_up_and_transport` | 6 |
| **LOW** (N < 10, triangular fallback) | `/dm/cylindrical_drill`, `/dm/lower`, `/hbw/store`, `/mm/deburr`, `/mm/drill`, `/mm/mill`, `/mm/transport_from_to`, `/ov/temper`, `/pm/punch_recesses`, `/pm/punch_ribbing`, `/sm/sort`, `/sm/transport` | 11 |
| **VERY LOW** (N = 1, constant) | `/pm/punch_gill` | 1 |

**Overall assessment:** The simulation model is data-constrained. Only 1 of 20 activities has a statistically validated parametric distribution. The remaining 19 activities use empirical or triangular fallbacks due to small sample sizes (N < 30). This is inherent to the dataset (18 cases, 20 activities) and should be acknowledged in any sensitivity analysis.

---

*Report generated by distribution-fitting-agent. All numbers copied verbatim from `fit_activity_durations` tool output. No manual adjustments made.*
