# Distribution Fitting Report — Fischertechnik Lab C

## 1. Overview

This report documents the review and finalization of all service-time and arrival distributions for the Fischertechnik Lab C manufacturing simulation. All distributions are verified against the parametric gate criteria and the extraction plan.

**Data Source:** `eventlog_cleaned.parquet` (1,137 rows × 11 columns)
**Valid Duration Observations:** 374 (across 21 activities, 37 cases, 9 variants)
**Excluded:** 5 failure instances (2 `/hbw/unload`, 3 `/vgr/pick_up_and_transport`)

### Parametric Gate Criteria (enforced)

A parametric family is used **only** when ALL of the following hold:
- **N ≥ 30** (minimum sample size for parametric recommendation)
- **Theoretical mean within 15%** of empirical mean
- **Theoretical std within 25%** of empirical std
- **p99 ≤ 2 × observed max** (tail ratio check)
- **Bootstrap KS test (B=99, Lilliefors-corrected)** does not reject at α=0.05

When the gate fails, the recommendation is:
- **Empirical quantile table** (inverse-CDF sampling) for N ≥ 10
- **Triangular(min, median, max)** for N < 10

---

## 2. Activity Distributions

### 2.1 Parametric Fits (N ≥ 30, Gate Passed)

| Activity | N | Family | Emp. Mean | Fit Mean | Emp. Std | Fit Std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /hbw/store_empty_bucket | 34 | uniform | 38.23 | 38.46 | 3.68 | 3.87 | 0.72 | ✅ Pass |
| /hbw/unload | 35 | triang | 39.34 | 39.99 | 5.21 | 4.94 | 0.20 | ✅ Pass |
| /ov/burn | 32 | uniform | 31.52 | 32.72 | 6.21 | 6.01 | 0.48 | ✅ Pass |
| /vgr/pick_up_and_transport | 101 | lognorm | 38.66 | 38.66 | 13.37 | 13.30 | 0.10 | ✅ Pass |

All four parametric fits pass the gate. Mean relative errors range from 0.0% to 3.8%; std relative errors from 0.5% to 5.2%.

### 2.2 Empirical Quantile Fallbacks (10 ≤ N < 30)

| Activity | N | Emp. Mean | Emp. Std | CV | Gate |
|---|---|---|---|---|---|
| ⚠️ /hbw/get_empty_bucket | 14 | 39.72 | 4.57 | 0.12 | Fallback (N<30) |
| ⚠️ /hbw/store | 13 | 38.61 | 3.57 | 0.09 | Fallback (N<30) |
| ⚠️ /hw/human_review | 17 | 42.53 | 52.98 | 1.25 | Fallback (N<30) |
| ⚠️ /mm/deburr | 19 | 18.11 | 11.95 | 0.66 | Fallback (N<30) |
| ⚠️ /mm/mill | 11 | 9.86 | 4.78 | 0.48 | Fallback (N<30) |
| ⚠️ /sm/sort | 13 | 13.25 | 3.42 | 0.26 | Fallback (N<30) |
| ⚠️ /sm/transport | 19 | 20.33 | 9.96 | 0.49 | Fallback (N<30) |
| ⚠️ /wt/pick_up_and_transport | 29 | 31.66 | 2.37 | 0.07 | Fallback (N<30) |

All eight activities use empirical quantile tables (21 quantile points each). No parametric fit was trusted due to N < 30.

### 2.3 Triangular Fallbacks (N < 10)

| Activity | N | Min | Median | Max | Emp. Mean | Gate |
|---|---|---|---|---|---|---|
| ⚠️ /dm/cylindrical_drill | 2 | 39.98 | 44.05 | 48.13 | 44.05 | Fallback (N<10) |
| ⚠️ /dm/drill | 4 | 16.62 | 26.14 | 42.74 | 27.91 | Fallback (N<10) |
| ⚠️ /dm/lower | 4 | 14.74 | 14.90 | 15.21 | 14.94 | Fallback (N<10) |
| ⚠️ /mm/drill | 8 | 6.16 | 15.94 | 33.74 | 14.91 | Fallback (N<10) |
| ⚠️ /mm/transport_from_to | 3 | 13.07 | 13.13 | 16.33 | 14.18 | Fallback (N<10) |
| ⚠️ /ov/temper | 8 | 52.30 | 52.41 | 59.66 | 53.69 | Fallback (N<10) |
| ⚠️ /pm/punch_gill | 4 | 25.10 | 27.82 | 28.52 | 27.32 | Fallback (N<10) |
| ⚠️ /pm/punch_recesses | 2 | 24.62 | 24.70 | 24.79 | 24.70 | Fallback (N<10) |
| ⚠️ /pm/punch_ribbing | 2 | 24.21 | 24.43 | 24.65 | 24.43 | Fallback (N<10) |

All nine activities use triangular distributions bounded by (min, median, max). These are low-confidence estimates.

### 2.4 Failure Probabilities

| Activity | Attempts | Failures | Failure Rate |
|---|---|---|---|
| /hbw/unload | 37 | 2 | 5.41% |
| /vgr/pick_up_and_transport | 104 | 3 | 2.88% |

All other activities have 0% failure rate.

---

## 3. Arrival Process Distributions

### 3.1 Model: two_regime_bursts

| Parameter | N | Family | Emp. Mean | Gate |
|---|---|---|---|---|
| burst_size | 12 | categorical {1,2,3,5,9} | 3.08 | ✅ (discrete) |
| ⚠️ intra_burst_iat | 25 | empirical_quantiles | 1.97 | Fallback (N<30) |
| ⚠️ inter_burst_gap | 11 | empirical_quantiles | 418.83 | Fallback (N<30) |

**Burst size distribution:** Cat(1:0.333, 2:0.250, 3:0.083, 5:0.250, 9:0.083)

Both IAT distributions use empirical quantile tables due to N < 30. The inter-burst gap has particularly low N (11), limiting statistical confidence.

### 3.2 Justification for two_regime_bursts

- Overall IAT CV = 2.04 (highly bimodal)
- Gap-to-burst ratio = 212×
- Log separation score = 0.888
- Median IAT (1.64s) ≈ within-burst spacing; Mean IAT (129.3s) pulled by long gaps

---

## 4. Resource-Specific Behavior Analysis

The extraction plan specifies pooling resources within each class. However, resource-specific analysis reveals notable differences for some activities:

### 4.1 Significant Resource Differences (Flagged)

| Activity | Resource | N | Mean | Std | CV |
|---|---|---|---|---|---|
| /mm/mill | mm_1 | 7 | 6.43 | 0.38 | 0.06 |
| /mm/mill | mm_2 | 4 | 15.86 | 0.72 | 0.05 |
| /sm/transport | sm_1 | 9 | 25.04 | 13.25 | 0.53 |
| /sm/transport | sm_2 | 10 | 16.09 | 0.54 | 0.03 |
| /vgr/pick_up_and_transport | vgr_1 | 65 | 37.29 | 16.20 | 0.43 |
| /vgr/pick_up_and_transport | vgr_2 | 36 | 41.12 | 4.55 | 0.11 |
| /ov/burn | ov_1 | 14 | 28.45 | 5.87 | 0.21 |
| /ov/burn | ov_2 | 18 | 33.90 | 5.50 | 0.16 |
| /wt/pick_up_and_transport | wt_1 | 14 | 29.58 | 1.13 | 0.04 |
| /wt/pick_up_and_transport | wt_2 | 15 | 33.60 | 1.29 | 0.04 |

**Key observations:**
- **`/mm/mill`:** mm_1 mean (6.4s) is 2.5× faster than mm_2 (15.9s). This is a significant difference likely reflecting different milling operations on different machines.
- **`/sm/transport`:** sm_1 mean (25.0s) is 1.6× slower than sm_2 (16.1s), with much higher CV (0.53 vs 0.03).
- **`/vgr/pick_up_and_transport`:** vgr_1 has much higher variability (CV=0.43) than vgr_2 (CV=0.11), and vgr_1 accounts for all 3 failures.
- **`/ov/burn`:** ov_1 mean (28.5s) is ~16% faster than ov_2 (33.9s).
- **`/wt/pick_up_and_transport`:** wt_1 mean (29.6s) is ~12% faster than wt_2 (33.6s).

**Decision:** Pooled distributions are retained as specified in the extraction plan. The resource-specific differences are documented for awareness but do not override the pooling strategy. The pooled fits capture the aggregate behavior observed in the data.

### 4.2 No Significant Resource Differences

| Activity | Resources | Notes |
|---|---|---|
| /hbw/get_empty_bucket | hbw_1 only | Single resource |
| /hbw/store | hbw_1 only | Single resource |
| /hbw/store_empty_bucket | hbw_2 only | Single resource |
| /hbw/unload | hbw_2 only | Single resource |
| /dm/* | dm_2 only | Single resource |
| /hw/human_review | hw_1 only | Single resource |
| /ov/temper | ov_1 only | Single resource |
| /pm/* | pm_1 only | Single resource |

---

## 5. Special Cases

### 5.1 /ov/burn: Actual vs Planned Duration
- **Actual observed mean:** 31.52s (uniform, range 22.3–43.1s)
- **Planned duration:** 222s (system target)
- **Decision:** Use actual observed duration. The planned duration is a system target that does not reflect actual oven behavior.

### 5.2 /hw/human_review: High Variability
- **CV = 1.25** — extremely high coefficient of variation
- Range: 0.83s to 186.44s (224× ratio)
- Empirical quantile table preserves the full observed distribution including the long tail

### 5.3 /vgr/pick_up_and_transport: Largest Sample
- **N = 101** — most observed activity (appears in all variants)
- Fitted as lognormal with excellent fit (KS p=0.10, mean rel. err = 0.0%)
- Failure rate: 2.9% (3 failures out of 104 attempts)

---

## 6. Low-Confidence Activities (N ≤ 4)

| Activity | N | Confidence | Notes |
|---|---|---|---|
| /dm/cylindrical_drill | 2 | **Low** | Only WF_1106 variant; very narrow range |
| /pm/punch_recesses | 2 | **Low** | Only WF_103 variant; very narrow range |
| /pm/punch_ribbing | 2 | **Low** | Only WF_109 variant; very narrow range |
| /mm/transport_from_to | 3 | **Low** | WF_106/WF_107 variants only |
| /dm/drill | 4 | **Low** | WF_102/WF_108 variants |
| /dm/lower | 4 | **Low** | WF_102 variant only; very low CV (0.016) |
| /pm/punch_gill | 4 | **Low** | WF_104/WF_107 variants; low CV (0.058) |

These distributions should be validated with additional data when available.

---

## 7. Summary

| Category | Count | Details |
|---|---|---|
| Total activities | 21 | |
| Parametric fits (N≥30, gate passed) | 4 | uniform (2), triang (1), lognorm (1) |
| Empirical quantile fallbacks (10≤N<30) | 8 | ⚠️ N<30 |
| Triangular fallbacks (N<10) | 9 | ⚠️ Low confidence |
| Activities with failures | 2 | /hbw/unload (5.4%), /vgr/pick_up_and_transport (2.9%) |
| Arrival model | two_regime_bursts | 12 bursts, 25 intra-burst IATs, 11 inter-burst gaps |

**Corrections applied:**
- Burst size values corrected from floats (1.0, 2.0, ...) to integers (1, 2, ...) in arrivals spec.

**All distributions verified against fit_activity_durations with min_parametric_n=30. No distribution is replaced by its mean — variability is preserved in all cases.**
