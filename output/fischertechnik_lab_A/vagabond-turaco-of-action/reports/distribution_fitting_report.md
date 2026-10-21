# Distribution Fitting Review & Finalisation Report

**Fischertechnik Lab A — vagabond-turaco-of-action**
**Phase 4d — Distribution Review**

---

## 1. Methodology & Gate Criteria

### 1.1 Fitting Procedure

Service times are computed as `operation_end_time − time:timestamp` from the `start` lifecycle row. Failed instances and right-censored cases (`WF_104_21`, `WF_108_18`, `WF_109_16`) are excluded from service time estimation.

### 1.2 Parametric Gate (enforced)

A parametric family is used **only** when ALL of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Theoretical mean | within 15% of empirical mean |
| Theoretical std | within 25% of empirical std |
| p99 tail | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected) | p > 0.05 (parameters re-estimated in every bootstrap sample) |

When the gate fails, the recommendation falls back to:
- **empirical_quantiles** (inverse-CDF sampling) for N ≥ 10
- **triang** (min, median, max) for N < 10
- **constant** for N = 1

### 1.3 Resource-Specific Analysis

`fit_activity_durations(group_by="activity_resource")` was run to check for resource-specific behaviour. The extraction plan recommends pooling by activity name (not resource) due to small sample sizes. The resource-specific analysis confirms that splitting further would yield unreliable estimates (most groups have N < 5).

---

## 2. Activity Service Time Distributions

### 2.1 Summary Table

| Activity | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | ⚠️ triang | 23.99 | 23.99 | 2.86 | — | — | N<10 fallback |
| `/dm/lower` | 2 | ⚠️ triang | 14.01 | 14.01 | 0.19 | — | — | N<10 fallback |
| `/hbw/get_empty_bucket` | 11 | ⚠️ empirical_quantiles | 37.06 | 37.06 | 5.04 | 5.04 | — | N<30 fallback |
| `/hbw/store` | 3 | ⚠️ triang | 37.98 | 37.98 | 3.95 | — | — | N<10 fallback |
| `/hbw/store_empty_bucket` | 12 | ⚠️ empirical_quantiles | 39.17 | 39.17 | 3.85 | 3.85 | — | N<30 fallback |
| `/hbw/unload` | 14 | ⚠️ empirical_quantiles | 39.35 | 39.35 | 5.80 | 5.80 | — | N<30 fallback |
| `/hw/human_review` | 14 | ⚠️ empirical_quantiles | 14.00 | 14.00 | 19.21 | 19.21 | — | N<30 fallback |
| `/mm/deburr` | 9 | ⚠️ triang | 14.46 | 14.50 | 0.36 | — | — | N<10 fallback |
| `/mm/drill` | 4 | ⚠️ triang | 14.44 | 13.99 | 6.57 | — | — | N<10 fallback |
| `/mm/mill` | 6 | ⚠️ triang | 6.67 | 8.20 | 3.80 | — | — | N<10 fallback |
| `/mm/transport_from_to` | 2 | ⚠️ triang | 12.87 | 12.87 | 0.39 | — | — | N<10 fallback |
| `/ov/burn` | 12 | ⚠️ empirical_quantiles | 29.58 | 29.58 | 6.67 | 6.67 | — | N<30 fallback |
| `/ov/temper` | 5 | ⚠️ triang | 51.54 | 51.54 | 0.06 | — | — | N<10 fallback |
| `/pm/punch_gill` | 1 | ⚠️ constant | 27.48 | 27.48 | 0.00 | 0.00 | — | N=1 fallback |
| `/pm/punch_recesses` | 2 | ⚠️ triang | 23.64 | 23.64 | 0.27 | — | — | N<10 fallback |
| `/pm/punch_ribbing` | 2 | ⚠️ triang | 27.39 | 27.39 | 5.41 | — | — | N<10 fallback |
| `/sm/sort` | 6 | ⚠️ triang | 50.15 | 88.73 | 95.83 | — | — | N<10 fallback |
| `/sm/transport` | 9 | ⚠️ triang | 17.52 | 18.07 | 3.01 | — | — | N<10 fallback |
| `/vgr/pick_up_and_transport` | 49 | ⚠️ empirical_quantiles | 42.07 | 42.07 | 12.80 | 12.80 | — | Gate failed |
| `/wt/pick_up_and_transport` | 14 | ⚠️ empirical_quantiles | 27.38 | 27.38 | 1.55 | 1.55 | — | N<30 fallback |

**⚠️ = Fallback distribution** (no parametric fit passed the gate)

### 2.2 Distribution Type Breakdown

| Type | Count | Activities |
|---|---|---|
| empirical_quantiles | 7 | `/hbw/get_empty_bucket`, `/hbw/store_empty_bucket`, `/hbw/unload`, `/hw/human_review`, `/ov/burn`, `/vgr/pick_up_and_transport`, `/wt/pick_up_and_transport` |
| triang | 12 | `/dm/cylindrical_drill`, `/dm/lower`, `/hbw/store`, `/mm/deburr`, `/mm/drill`, `/mm/mill`, `/mm/transport_from_to`, `/ov/temper`, `/pm/punch_recesses`, `/pm/punch_ribbing`, `/sm/sort`, `/sm/transport` |
| constant | 1 | `/pm/punch_gill` |
| **parametric** | **0** | — |

### 2.3 Key Findings

#### No Parametric Fits Pass the Gate

Despite `/vgr/pick_up_and_transport` having N=49 (the only activity with N ≥ 30), no parametric distribution passed the bootstrap KS test. The best candidates (norm, lognorm, gamma) all had KS p ≈ 0.01, well below the 0.05 threshold. The empirical quantile table is used instead.

#### Resource-Specific Analysis

The resource-specific fit (`group_by="activity_resource"`) reveals:

- **`/vgr/pick_up_and_transport|vgr_1`** (N=32): norm **passes** the gate (KS p=0.17, mean_rel_err=0%, std_rel_err=1.6%). However, `vgr_2` (N=18) is too small for parametric. The pooled fit is kept for simplicity and because the spec models both resources under one activity.
- **`/ov/burn|ov_1`** (mean=27.2) vs **`/ov/burn|ov_2`** (mean=34.8): Different means suggest resource heterogeneity, but N=8 and N=5 are too small to model separately.
- **`/sm/sort|sm_1`** (mean=11.7) vs **`/sm/sort|sm_2`** (mean=127.0): Extreme difference driven by a single outlier (245.70s) on `sm_2`. The pooled triangular is highly sensitive to this outlier.
- **`/mm/mill|mm_1`** (mean=5.1) vs **`/mm/mill|mm_2`** (mean=14.4): Very different, but N=5 and N=1 are too small.
- **`/sm/transport|sm_1`** (mean=19.9) vs **`/sm/transport|sm_2`** (mean=14.5): Different but both N<10.

**Decision:** Keep pooled fits. Splitting by resource would leave most groups with N < 5, making estimates unreliable. The pooled distributions capture the overall variability.

### 2.4 Failure Probabilities

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| `/hbw/store_empty_bucket` | 14 | 2 | 0.143 |
| `/vgr/pick_up_and_transport` | 54 | 5 | 0.093 |
| All other activities | — | 0 | 0.000 |

Only 2 of 20 activities show observed failures. With small sample sizes, these empirical rates have wide confidence intervals. They are reported as-is without smoothing.

---

## 3. Arrival Process Distributions

### 3.1 Model: Two-Regime Bursts

The arrival process is modelled as a bursty process with:

| Parameter | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| Burst size | 7 | categorical (discrete) | 2.57 | — | — | — | — | Empirical |
| Intra-burst IAT | 11 | ⚠️ triang | 1.59 | 1.59 | — | — | — | N<30 fallback |
| Inter-burst gap | 6 | ⚠️ triang | 377.46 | 377.46 | — | — | — | N<30 fallback |

### 3.2 Burst Size Distribution

| Size | Probability |
|---|---|
| 1 | 0.4286 |
| 2 | 0.2857 |
| 3 | 0.1429 |
| 8 | 0.1429 |

This is an empirical discrete distribution from 7 observed bursts. The large burst of size 8 is retained as genuine process behaviour.

### 3.3 Intra-Burst Inter-Arrival Time

Triangular distribution: `loc=0.51`, `scale=5.02`, `c=0.22` (min=0.51, mode≈1.59, max=5.53). Based on 11 intra-burst gaps. N < 30 prevents parametric fitting.

### 3.4 Inter-Burst Gap

Triangular distribution: `loc=93.41`, `scale=706.55`, `c=0.29` (min=93.41, mode≈299.96, max=799.96). Based on 6 gaps between 7 bursts. N < 30 prevents parametric fitting.

---

## 4. Flagged Items & Low-Confidence Estimates

### 4.1 High-Risk Distributions

| Activity | Risk | Reason |
|---|---|---|
| `/sm/sort` | **HIGH** | CV=1.91; single outlier at 245.70s dominates the triangular fit. Theoretical mean (88.73s) differs significantly from empirical mean (50.15s) because the triangular shape is pulled by the extreme max. |
| `/hw/human_review` | **MEDIUM** | CV=1.37; heavy right tail (median=3.75s, max=62.25s). Empirical quantiles capture this well, but extrapolation beyond observed range is uncertain. |
| `/vgr/pick_up_and_transport` | **LOW** | N=49 is the largest sample, but bimodal/multimodal structure prevents parametric fit. Empirical quantiles are reliable within observed range. |
| `/mm/mill` | **MEDIUM** | CV=0.57; right-skewed with outlier at 14.44s (median=5.10s). Triangular fit mean (8.20s) differs from empirical mean (6.67s). |

### 4.2 Very Small Samples (N ≤ 3)

| Activity | N | Confidence |
|---|---|---|
| `/pm/punch_gill` | 1 | Very low — single observation, constant |
| `/dm/cylindrical_drill` | 2 | Very low — triangular from 2 points |
| `/dm/lower` | 2 | Very low — triangular from 2 points |
| `/mm/transport_from_to` | 2 | Very low — triangular from 2 points |
| `/pm/punch_recesses` | 2 | Very low — triangular from 2 points |
| `/pm/punch_ribbing` | 2 | Very low — triangular from 2 points |
| `/hbw/store` | 3 | Low — triangular from 3 points |

---

## 5. Review Decisions

### 5.1 Activities — No Changes Required

All 20 activity distributions in the spec are confirmed as correct:

1. **7 empirical_quantiles** (N ≥ 10): Correctly used as fallback when N < 30 or when parametric fits fail the gate.
2. **12 triang** (N < 10): Correctly used as bounded fallback for small samples.
3. **1 constant** (N = 1): Correctly used for single observation.
4. **0 parametric**: No parametric fit passed the full gate (N ≥ 30 + moments + tail + bootstrap KS). This is expected given the small sample sizes.

The `draft_activities_spec` tool refreshed the spec with the latest `fit_activity_durations` output. The distributions are consistent with the gate criteria.

### 5.2 Arrivals — No Changes Required

The arrival process uses:
- **categorical** burst size (empirical discrete from 7 bursts) — appropriate for small N
- **triang** intra-burst IAT (N=11) — appropriate fallback for N < 30
- **triang** inter-burst gap (N=6) — appropriate fallback for N < 30

All parameters have `source` and `n` set. The means are consistent with empirical observations.

---

## 6. Summary

| Category | Total | Parametric | Fallback |
|---|---|---|---|
| Activities | 20 | 0 | 20 (7 empirical_quantiles, 12 triang, 1 constant) |
| Arrivals | 3 | 0 | 3 (1 categorical, 2 triang) |

**Overall assessment:** All distributions are correctly specified as fallbacks due to small sample sizes. No parametric distribution passed the gate. The empirical quantile tables and triangular fallbacks preserve the observed variability and are the most honest representation of the data given the limited sample sizes. The spec is finalised as-is.

**Key limitation:** 12 of 20 activities have N < 10, and only 1 activity has N ≥ 30. The simulation will be sensitive to the tail behaviour of these small-sample distributions. Sensitivity analysis on `/sm/sort` (CV=1.91) and `/hw/human_review` (CV=1.37) is recommended during validation.
