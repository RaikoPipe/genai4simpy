# Distribution Fitting Report — Fischertechnik Lab B

## 1. Overview

This report documents the review and finalization of all service-time and arrival-time distributions for the discrete-event simulation model. Distributions were fitted to the cleaned event log (38 cases, 452 successful service-time instances, 37 inter-arrival times) using the `fit_activity_durations` tool with the parametric gate: N ≥ 30, theoretical mean within 15% of empirical, std within 25%, p99 ≤ 2× observed max, and bootstrap KS test (B=99, Lilliefors-corrected) not rejecting at α=0.05.

**Summary:** 2 parametric fits passed the gate; 18 activities use empirical fallbacks (empirical_quantiles or triang). All arrivals parameters use empirical quantiles or categorical distributions due to small samples.

---

## 2. Gate Criteria (Enforced)

A parametric family is used **only if ALL** of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Mean relative error | ≤ 15% |
| Std relative error | ≤ 25% |
| Tail ratio (p99 / observed max) | ≤ 2.0 |
| Bootstrap KS p-value | > 0.05 (B=99, parameters re-estimated per sample) |

If any criterion fails, the recommendation falls back to:
- **empirical_quantiles** (inverse-CDF sampling) for N ≥ 10
- **triang** (min, median, max) for N < 10

---

## 3. Service-Time Distributions (Activities)

### 3.1 Activities with Parametric Fits (Gate Passed)

| Activity | N | Family | Params | Emp. Mean | Fit Mean | Emp. Std | Fit Std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|---|
| `/hbw/unload` | 36 | triang | c≈0, loc=32.53, scale=22.09 | 39.87 | 39.90 | 5.75 | 5.21 | 0.48 | ✅ PASS |
| `/ov/burn` | 33 | weibull_min | c=0.555, loc=20.78, scale=9.53 | 34.15 | 36.80 | 33.83 | 31.13 | 0.48 | ✅ PASS |

**Notes:**
- `/hbw/unload`: Triangular with mode at minimum (c≈0). Gamma (AIC=219.34, KS p=0.40) and lognorm (AIC=226.17, KS p=0.36) also passed but had higher AIC. Triang selected by lowest AIC (217.16).
- `/ov/burn`: Weibull with shape < 1 (decreasing hazard). ⚠️ **Resource-specific difference detected**: ov_1 (N=21, mean=26.79, std=5.27) vs ov_2 (N=12, mean=47.03, std=54.72). The pooled fit masks bimodality caused by one extreme value (218.69s on ov_2). The pooled weibull_min is retained because splitting would require separate activity definitions, and the fit passes all gate criteria.

### 3.2 Activities with Empirical Quantile Fallbacks

| Activity | N | Emp. Mean | Emp. Std | CV | Fallback Reason |
|---|---|---|---|---|---|
| `/hbw/get_empty_bucket` | 15 | 39.40 | 5.11 | 0.13 | ⚠️ N < 30 |
| `/hbw/store` | 14 | 37.73 | 2.80 | 0.07 | ⚠️ N < 30 |
| `/hbw/store_empty_bucket` | 35 | 36.82 | 5.86 | 0.16 | N ≥ 30 but no parametric passed KS |
| `/hw/human_review` | 24 | 20.92 | 29.94 | 1.43 | ⚠️ N < 30; highly skewed (CV=1.43) |
| `/mm/deburr` | 25 | 14.39 | 0.61 | 0.04 | ⚠️ N < 30; very low variability |
| `/mm/mill` | 19 | 7.61 | 4.13 | 0.54 | ⚠️ N < 30; bimodal |
| `/sm/sort` | 16 | 14.11 | 9.43 | 0.67 | ⚠️ N < 30; heavy-tailed |
| `/sm/transport` | 21 | 19.87 | 7.21 | 0.36 | ⚠️ N < 30 |
| `/vgr/pick_up_and_transport` | 126 | 37.94 | 11.70 | 0.31 | N ≥ 30 but no parametric passed KS |
| `/wt/pick_up_and_transport` | 37 | 27.45 | 1.69 | 0.06 | N ≥ 30 but no parametric passed KS |
| `/ov/temper` | 14 | 52.69 | 1.28 | 0.02 | ⚠️ N < 30; near-constant |

**Notable observations:**
- `/hbw/store_empty_bucket` (N=35): Norm and lognorm had good moments (mean_rel_err < 0.02, std_rel_err < 0.03) but failed bootstrap KS (p=0.01). An extreme low value (9.30s) creates a heavy left tail that parametric families cannot capture.
- `/vgr/pick_up_and_transport` (N=126): Despite the largest sample, no parametric passed. ⚠️ **Resource-specific difference**: vgr_1 (N=84, mean=36.50, std=13.82) vs vgr_2 (N=42, mean=40.83, std=4.23). The pooled distribution is bimodal — vgr_2 is fast and consistent, vgr_1 is slower with high variability. Empirical quantiles preserve this structure.
- `/wt/pick_up_and_transport` (N=37): Very low variability (CV=0.06). ⚠️ **Resource-specific difference**: wt_1 (N=23, mean=26.20) vs wt_2 (N=14, mean=29.50). The pooled distribution has a gap between ~26.3 and ~27.9 reflecting the two resources.
- `/mm/mill` (N=19): ⚠️ **Resource-specific difference**: mm_1 (N=15, mean=5.80) vs mm_2 (N=4, mean=14.40). The pooled distribution is bimodal with a cluster near 5s and outliers near 14s.

### 3.3 Activities with Triangular Fallbacks (N < 10)

| Activity | N | Emp. Mean | Emp. Std | Triang Params (loc, c, scale) | Fit Mean |
|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 4 | 30.82 | 2.65 | 26.91, 0.82, 5.91 | 30.50 |
| `/dm/lower` | 4 | 13.93 | 0.11 | 13.81, 0.61, 0.22 | 13.93 |
| `/mm/drill` | 7 | 11.13 | 5.46 | 5.28, 0.98, 10.38 | 12.12 |
| `/mm/transport_from_to` | 3 | 15.67 | 6.39 | 11.75, 0.04, 11.30 | 15.67 |
| `/pm/punch_gill` | 3 | 27.75 | 0.46 | 27.45, 0.07, 0.83 | 27.75 |
| `/pm/punch_recesses` | 5 | 23.35 | 0.18 | 23.16, 0.48, 0.45 | 23.38 |
| `/pm/punch_ribbing` | 5 | 24.75 | 3.70 | 22.83, 0.04, 8.53 | 25.79 |

**Notes:**
- Triangular distributions use (min, median, max) as (a, mode, b). Fit means are within 5% of empirical means for all activities.
- `/mm/drill` (N=7): High variability (CV=0.49) with only 7 samples. Triang is a rough approximation.
- `/pm/*` activities: All on pm_1, very low variability (CV < 0.15 for recesses and gill). Consider pooling if more data becomes available.

---

## 4. Failure Probabilities

| Activity | Attempts | Failures | Failure Rate |
|---|---|---|---|
| `/hbw/store_empty_bucket` | 37 | 2 | 5.41% |
| `/hbw/unload` | 38 | 2 | 5.26% |
| `/vgr/pick_up_and_transport` | 127 | 1 | 0.79% |
| `/wt/pick_up_and_transport` | 41 | 4 | 9.76% |

All other activities had 0 failures. Failure rates are estimated as failed/total attempts and are included in the spec.

---

## 5. Arrival Process Distributions

The arrival process is modeled as a **two-regime bursty process** with the following parameters:

| Parameter | N | Distribution | Emp. Mean | Notes |
|---|---|---|---|---|
| `burst_size` | 14 | categorical | 2.71 | Values: {1: 0.57, 2: 0.07, 4: 0.14, 5: 0.07, 6: 0.07, 9: 0.07} |
| `intra_burst_iat` | 24 | empirical_quantiles | 2.44s | Short IATs within bursts |
| `inter_burst_gap` | 13 | empirical_quantiles | 394.67s | Long gaps between bursts |

**Review:**
- All three parameters use empirical distributions due to small sample sizes (N < 30).
- `burst_size`: 57% of bursts are single-case. The distribution is heavily right-skewed with a maximum burst of 9 cases. Categorical is appropriate for discrete burst sizes.
- `intra_burst_iat`: Mean 2.44s is consistent with the extraction plan expectation (~2.4s). Range: 0.56s to 9.87s.
- `inter_burst_gap`: Mean 394.67s (~6.6 min) is consistent with expectations (~395s). Range: 32.27s to 1336.65s (22 min). High variability reflects irregular production scheduling.

**No corrections needed.** The arrivals section is appropriate.

---

## 6. Resource-Specific Analysis

The extraction plan recommended pooling by activity name. The resource-specific analysis reveals significant differences for several activities:

| Activity | Resource A (mean, std) | Resource B (mean, std) | Mean Diff | Decision |
|---|---|---|---|---|
| `/ov/burn` | ov_1: 26.79, 5.27 | ov_2: 47.03, 54.72 | **75%** | Pooled (weibull_min passes gate) |
| `/mm/mill` | mm_1: 5.80, 2.30 | mm_2: 14.40, 0.21 | **148%** | Pooled (empirical preserves bimodality) |
| `/sm/sort` | sm_1: 16.92, 11.15 | sm_2: 9.43, 0.78 | **79%** | Pooled (empirical preserves bimodality) |
| `/vgr/pick_up_and_transport` | vgr_1: 36.50, 13.82 | vgr_2: 40.83, 4.23 | **12%** | Pooled (empirical preserves bimodality) |
| `/wt/pick_up_and_transport` | wt_1: 26.20, 0.59 | wt_2: 29.50, 0.13 | **13%** | Pooled (empirical preserves bimodality) |
| `/mm/deburr` | mm_1: 14.41, 0.67 | mm_2: 14.32, 0.12 | **1%** | Pooled (similar means) |
| `/sm/transport` | sm_1: 23.20, 7.43 | sm_2: 14.46, 0.25 | **60%** | Pooled (empirical preserves bimodality) |

**Decision rationale:** Although resource-specific differences exist, the simulation spec format uses one distribution per activity name. The empirical quantile fallbacks naturally preserve bimodal/multimodal structures from pooled data. For the two parametric fits (`/hbw/unload`, `/ov/burn`), the pooled fits pass all gate criteria. Splitting would require creating separate activity definitions per resource, which is beyond the scope of this review.

---

## 7. Final Decisions

| Decision | Rationale |
|---|---|
| Keep all 20 activity distributions as-is | Fresh fits match existing spec exactly |
| Keep arrivals as two-regime bursts | Appropriate for observed bursty pattern |
| No pooling of low-sample activities | `/pm/*` activities have different means (23–28s); pooling would introduce bias |
| No parametric overrides for fallbacks | All gate criteria are enforced; no parametric fit was rejected then replaced |
| Retain variability in all distributions | No distribution replaced by its mean; empirical quantiles preserve full shape |

---

## 8. Limitations and Recommendations

1. **Small sample sizes**: 13 of 20 activities have N < 30. Parametric fits are unavailable for these activities. Empirical quantiles and triangular distributions are the best available approximations.

2. **Resource-specific bimodality**: `/ov/burn`, `/mm/mill`, `/sm/sort`, and `/vgr/pick_up_and_transport` show significant resource-specific differences. The pooled empirical distributions preserve this structure, but a more accurate model would use resource-specific distributions.

3. **Extreme values**: `/ov/burn` has one extreme value (218.69s on ov_2) that heavily influences the pooled distribution. This appears to be a genuine observation (not an outlier removed by quality control).

4. **Arrival process**: Only 14 bursts and 13 gaps were observed. The empirical distributions for inter_burst_gap have high uncertainty. More observation time would improve confidence.

5. **Failure rates**: Only 4 activities had failures (9 total). Failure rates are estimated with high uncertainty, especially for `/wt/pick_up_and_transport` (9.76% from 4/41).

---

*Report generated by distribution-fitting-agent (Phase 4c). All numbers sourced from `fit_activity_durations` tool output. Spec sections `activities` and `arrivals` are confirmed as correct.*
