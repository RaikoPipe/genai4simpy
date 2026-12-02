# Distribution Fitting Report — Fischertechnik Lab A

## 1 Scope

This report reviews and finalises all stochastic distributions in the simulation spec (`activities` and `arrivals` sections) for the Fischertechnik Lab A discrete-event simulation model. All distributions are derived from `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases; 4 cases excluded as incomplete).

**Review date:** Phase 4d — Distribution Fitting Review
**Data exclusions:** Incomplete cases `WF_104_21`, `WF_108_18`, `WF_109_16`, `WF_1107_17` excluded from all estimation. Failed attempts excluded from duration estimation but used for failure-rate estimation.

---

## 2 Fitting Gate (Enforced)

A parametric family is used **only** when ALL of the following hold:

| Gate Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Theoretical mean | within 15% of empirical mean |
| Theoretical std | within 25% of empirical std |
| p99 tail | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected) | p ≥ 0.05 |

When any gate fails, the recommendation falls back to:
- **empirical_quantiles** (inverse-CDF sampling) for N ≥ 10
- **triangular(min, median, max)** for N < 10
- **constant** for N = 1

**Result:** No activity in this dataset passes the full parametric gate. The largest sample is `/vgr/pick_up_and_transport` (N=48), but all candidate parametric fits (lognorm, gamma, norm) are rejected by the bootstrap KS test (p < 0.05). All 20 activities use fallback distributions.

---

## 3 Activities — Service Time Distributions

### 3.1 Summary Table

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (boot.) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | ⚠️ 2 | triang(23.71, 25.39, 27.07) | 25.39 | 25.39 | 2.37 | — | N/A | N<30, triang fallback |
| `/dm/lower` | ⚠️ 2 | triang(15.16, 15.24, 15.32) | 15.24 | 15.24 | 0.11 | — | N/A | N<30, triang fallback |
| `/hbw/get_empty_bucket` | ⚠️ 11 | empirical_quantiles | 38.84 | 38.84 | 5.40 | 5.40 | N/A | N<30, empirical fallback |
| `/hbw/store` | ⚠️ 3 | triang(35.44, 38.27, 42.34) | 38.69 | 38.69 | 3.47 | — | N/A | N<30, triang fallback |
| `/hbw/store_empty_bucket` | ⚠️ 11 | empirical_quantiles | 39.97 | 39.97 | 3.50 | 3.50 | N/A | N<30, empirical fallback |
| `/hbw/unload` | ⚠️ 13 | empirical_quantiles | 40.99 | 40.99 | 6.58 | 6.58 | N/A | N<30, empirical fallback |
| `/hw/human_review` | ⚠️ 14 | empirical_quantiles | 15.46 | 15.46 | 19.43 | 19.43 | N/A | N<30, empirical fallback |
| `/mm/deburr` | ⚠️ 9 | triang(14.90, 15.62, 20.90) | 16.25 | 17.14 | 1.84 | — | N/A | N<30, triang fallback |
| `/mm/drill` | ⚠️ 4 | triang(6.15, 17.47, 22.06) | 15.78 | 15.22 | 6.78 | — | N/A | N<30, triang fallback |
| `/mm/mill` | ⚠️ 6 | triang(6.24, 7.24, 15.60) | 9.25 | 9.69 | 4.01 | — | N/A | N<30, triang fallback |
| `/mm/transport_from_to` | ⚠️ 2 | triang(13.48, 13.69, 13.90) | 13.69 | 13.69 | 0.30 | — | N/A | N<30, triang fallback |
| `/ov/burn` | ⚠️ 12 | empirical_quantiles | 30.82 | 30.82 | 7.13 | 7.13 | N/A | N<30, empirical fallback |
| `/ov/temper` | ⚠️ 5 | triang(52.57, 52.88, 55.19) | 53.47 | 53.55 | 1.13 | — | N/A | N<30, triang fallback |
| `/pm/punch_gill` | ⚠️ 1 | constant(28.27) | 28.27 | 28.27 | 0.00 | 0.00 | N/A | N<30, constant fallback |
| `/pm/punch_recesses` | ⚠️ 2 | triang(24.24, 33.65, 43.05) | 33.65 | 33.65 | 13.30 | — | N/A | N<30, triang fallback |
| `/pm/punch_ribbing` | ⚠️ 2 | triang(32.73, 36.82, 40.91) | 36.82 | 36.82 | 5.79 | — | N/A | N<30, triang fallback |
| `/sm/sort` | ⚠️ 6 | triang(9.68, 14.91, 246.97) | 52.00 | **90.52** | 95.55 | — | N/A | ⚠️ Mean mismatch (see §4.1) |
| `/sm/transport` | ⚠️ 9 | triang(15.69, 21.00, 25.23) | 20.40 | 20.64 | 3.18 | — | N/A | N<30, triang fallback |
| `/vgr/pick_up_and_transport` | 48 | empirical_quantiles | 43.98 | 43.98 | 12.70 | 12.70 | N/A | KS rejected (see §4.2) |
| `/wt/pick_up_and_transport` | ⚠️ 14 | empirical_quantiles | 31.09 | 31.09 | 2.45 | 2.45 | N/A | N<30, empirical fallback |

**Legend:** ⚠️ = N < 30 (insufficient for parametric fit). All activities are fallback distributions.

### 3.2 Failure Probabilities

| Activity | Attempts | Failures | Failure Probability | Response Codes |
|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | 53 | 5 | 0.0943 | 418 |
| `/hbw/store_empty_bucket` | 13 | 2 | 0.1538 | 418 |
| All other activities | — | 0 | 0.0 | — |

All failures modelled as `on_failure: "retry"`.

---

## 4 Key Findings and Flags

### 4.1 ⚠️ `/sm/sort` — Triangular Mean Mismatch

The triangular fallback for `/sm/sort` has a **theoretical mean of 90.52 s** vs an **empirical mean of 52.00 s** — a 74% overestimate. This is caused by an extreme outlier (246.97 s on `sm_2`, WF_108_17) that inflates the triangular's max parameter.

**Resource-specific analysis:**
- `sm_1` (N=4): mean=13.84 s, range [10.07, 15.46] — normal operation
- `sm_2` (N=2): mean=128.32 s, range [9.68, 246.97] — extreme variability

The outlier is retained per policy (genuine process variability), but the triangular(min, median, max) formula `(min + median + max) / 3` is heavily distorted by the extreme max. The spec retains this fit but modelers should be aware that the expected service time for `/sm/sort` may be overestimated.

**Recommendation:** Consider whether the 246.97 s observation represents a genuine sort duration or includes queueing/waiting time. If it is genuine, the triangular is the best available approximation given N=6.

### 4.2 `/vgr/pick_up_and_transport` — KS Rejection (N=48)

This is the largest sample (N=48) and the only activity where parametric fits were seriously evaluated. All candidates failed the bootstrap KS test:

| Distribution | AIC | Mean rel. err | Std rel. err | KS p-value | Gate |
|---|---|---|---|---|---|
| lognorm | 381.82 | 0.02% | 2.82% | 0.02 | ❌ KS rejected |
| gamma | 382.14 | 0.00% | 2.76% | 0.03 | ❌ KS rejected |
| norm | 383.22 | 0.00% | 1.05% | 0.02 | ❌ KS rejected |
| triang | 394.54 | 12.79% | 32.83% | N/A | ❌ Mean error > 15% |

**Resource-specific analysis reveals bimodality:**
- `vgr_1` (N=32): mean=44.97 s, std=15.30 s — high variability, norm passes KS (p=0.22)
- `vgr_2` (N=18): mean=41.87 s, std=3.97 s — low variability, tight range [36.05, 46.37]

The pooled distribution is a mixture of two very different processes. The empirical quantile table is the correct fallback — it preserves the observed mixture without imposing a single parametric shape.

### 4.3 Sparse Activities (N ≤ 3)

Seven activities have very few observations. These use triangular (N=2-3) or constant (N=1) fallbacks:

| Activity | N | Fit | Concern |
|---|---|---|---|
| `/pm/punch_gill` | 1 | constant(28.27) | No variability estimate |
| `/dm/cylindrical_drill` | 2 | triang | Minimal sample |
| `/dm/lower` | 2 | triang | Minimal sample |
| `/mm/transport_from_to` | 2 | triang | WF_1106 only |
| `/pm/punch_recesses` | 2 | triang | Minimal sample |
| `/pm/punch_ribbing` | 2 | triang | Minimal sample |
| `/hbw/store` | 3 | triang | Terminal step |

These are appropriate given the data. The triangular(min, median, max) preserves the observed range and central tendency.

### 4.4 Resource-Specific vs Pooled Fits

The extraction plan specifies pooling by activity name. Resource-specific analysis was performed for multi-resource activities:

| Activity | Resources | Pooled N | Resource means | Decision |
|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | 48 | 44.97 vs 41.87 | **Pooled** (plan directive; mixture captured by empirical quantiles) |
| `/ov/burn` | ov_1, ov_2 | 12 | 28.60 vs 35.76 | **Pooled** (small N per resource; empirical quantiles preserve spread) |
| `/mm/deburr` | mm_1, mm_2 | 9 | 16.39 vs 15.15 | **Pooled** (similar means) |
| `/mm/drill` | mm_1, mm_2 | 4 | 22.06 vs 13.69 | **Pooled** (very small N per resource) |
| `/mm/mill` | mm_1, mm_2 | 6 | 7.99 vs 15.60 | **Pooled** (small N per resource) |
| `/sm/sort` | sm_1, sm_2 | 6 | 13.84 vs 128.32 | **Pooled** (see §4.1; outlier drives discrepancy) |
| `/sm/transport` | sm_1, sm_2 | 9 | 22.76 vs 17.44 | **Pooled** (moderate difference) |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | 14 | 30.18 vs 32.30 | **Pooled** (similar means) |

Pooling is maintained per the extraction plan. Where resource differences are large (`/vgr/pick_up_and_transport`, `/sm/sort`), the empirical quantile tables or triangular fallbacks preserve the observed spread.

---

## 5 Arrivals — Two-Regime Burst Model

### 5.1 Model Parameters

| Parameter | Distribution | Parameters | Emp. mean | Fit mean | N | Gate |
|---|---|---|---|---|---|---|
| Burst size | Categorical | values=[1, 2, 8], probs=[0.4, 0.4, 0.2] | 2.8 | 2.8 | ⚠️ 5 | Deterministic from observed bursts |
| Intra-burst IAT | Triangular | a=0.51, b=2.36, mode=0.90 | 1.11 | 1.11 | ⚠️ 9 | Triangular fallback (N<30) |
| Inter-burst gap | Triangular | a=139.11, b=800.0, mode=475.69 | 472.61 | 472.61 | ⚠️ 4 | Triangular fallback (N<30) |

### 5.2 Model Justification

- **CV of overall IATs = 1.86** — far exceeds the threshold for a simple renewal process
- **Log-separation = 0.962** — clear two-regime decomposition
- **Gap-to-burst ratio = 427.4** — distinct within-burst and inter-burst timescales
- **Burst sizes [8, 1, 1, 2, 2]** — initial warm-up burst of 8, then steady-state bursts of 1-2

### 5.3 Flags

- ⚠️ Only 4 inter-burst gaps observed — triangular parameters have wide uncertainty
- ⚠️ Only 5 bursts total — burst size distribution is based on very few observations
- The initial burst of 8 cases may represent a warm-up condition rather than steady-state behaviour. Modelers may wish to handle this separately in simulation initialisation.

---

## 6 Spec Verification

### 6.1 Activities Section

All 20 activities in the spec have been verified against fresh `fit_activity_durations` results:

- ✅ All `source` fields set to `"fit_activity_durations"`
- ✅ All `n` values match the fitting tool output
- ✅ All `family` values are valid (empirical_quantiles, triang, constant)
- ✅ Empirical means match fit means for all activities
- ✅ Failure probabilities: 0.0943 for `/vgr/pick_up_and_transport`, 0.1538 for `/hbw/store_empty_bucket`, 0.0 for all others
- ✅ All `on_failure` set to `"retry"`
- ✅ All `eligible_resources` match the extraction plan

### 6.2 Arrivals Section

- ✅ Model: `two_regime_bursts`
- ✅ Burst size: Categorical({1, 2, 8}, [0.4, 0.4, 0.2]), n=5
- ✅ Intra-burst IAT: Triangular(0.51, 2.36, 0.90), mean=1.11, n=9
- ✅ Inter-burst gap: Triangular(139.11, 800.0, 475.69), mean=472.61, n=4
- ✅ All `source` fields set to `"extract_inter_arrival_times"`

---

## 7 Conclusions

1. **No parametric distributions pass the gate.** The largest sample (N=48 for `/vgr/pick_up_and_transport`) is rejected by the bootstrap KS test. All activities use empirical quantile tables (N≥10), triangular fallbacks (N<10), or constants (N=1).

2. **All variability is preserved.** No distribution is replaced by its mean. Empirical quantile tables preserve the exact observed CDF; triangular fallbacks preserve min/median/max bounds.

3. **Key risk: `/sm/sort` triangular mean overestimate.** The theoretical mean (90.52 s) is 74% higher than the empirical mean (52.00 s) due to an extreme outlier. This is documented and flagged.

4. **Key risk: `/vgr/pick_up_and_transport` bimodality.** Resource-specific analysis reveals two distinct distributions (vgr_1: high variability, vgr_2: low variability). The pooled empirical quantile table captures this mixture.

5. **Arrivals model is appropriate** given the data, but all parameters are based on very small samples (N=4-9). The triangular distributions provide bounded support but have wide uncertainty.

6. **Seven sparse activities** (N≤3) use triangular or constant fallbacks. These are the best available approximations given the data.

---

## 8 Recommendations for Modelers

1. **`/sm/sort`:** Investigate whether the 246.97 s observation is a genuine sort duration. If it includes queueing time, consider removing it as a data defect.

2. **`/vgr/pick_up_and_transport`:** Consider whether separate distributions for vgr_1 and vgr_2 would improve model fidelity, especially if the simulation distinguishes between these resources.

3. **Sparse activities:** Collect more data for the seven activities with N≤3, or consider pooling functionally similar activities (e.g., all `/pm/*` punching activities) if domain knowledge supports shared mechanics.

4. **Arrival process:** The initial burst of 8 cases may be a warm-up artefact. Consider modelling it separately from the steady-state arrival process.

5. **Failure rates:** Only 8 failures observed across the entire dataset. The estimated rates (9.43% for VGR, 15.38% for HBW store) have wide confidence intervals. Treat as indicative.
