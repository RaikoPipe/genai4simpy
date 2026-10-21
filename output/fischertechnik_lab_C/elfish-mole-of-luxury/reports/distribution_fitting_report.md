# Distribution Fitting Report — Fischertechnik Lab C

**Date:** Phase 4c — Distribution Fitting Review & Finalisation
**Source data:** 37 cases, 374 successful activity instances, 5 failures excluded
**Fitting tool:** `fit_activity_durations` (group_by=activity, min_parametric_n=30)

---

## 1. Gate Criteria (Enforced)

A parametric family is used **only** when ALL of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Theoretical mean | within 15 % of empirical mean |
| Theoretical std | within 25 % of empirical std |
| p99 tail | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected, B=99) | p > 0.05 |

When any criterion fails, the **empirical quantile table** (inverse-CDF sampling) is used as fallback. For N < 10, a **triangular(min, median, max)** is used.

---

## 2. Activity Service-Time Distributions

### 2.1 Parametric Fits (Gate Passed) — 4 activities

| Activity | N | Family | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/hbw/store_empty_bucket` | 34 | uniform(loc=31.73, scale=12.30) | 37.01 | 37.88 | 3.70 | 3.55 | 0.26 | ✅ Pass |
| `/hbw/unload` | 35 | triang(loc=31.59, c≈0, scale=21.13) | 38.25 | 38.64 | 5.22 | 4.98 | 0.27 | ✅ Pass |
| `/ov/burn` | 32 | uniform(loc=21.42, scale=20.11) | 30.45 | 31.48 | 6.05 | 5.81 | 0.17 | ✅ Pass |
| `/vgr/pick_up_and_transport` | 101 | triang(loc=4.83, c=0.98, scale=47.72) | 36.27 | 36.27 | 11.97 | 11.12 | 0.09 | ✅ Pass |

### 2.2 Empirical Quantile Fallbacks (N < 30) — 9 activities

| Activity | N | Fallback | Emp. mean | Emp. std | CV | Reason |
|---|---|---|---|---|---|---|
| ⚠️ `/hbw/get_empty_bucket` | 14 | empirical_quantiles | 38.38 | 4.23 | 0.11 | N < 30 |
| ⚠️ `/hbw/store` | 13 | empirical_quantiles | 37.20 | 3.44 | 0.09 | N < 30 |
| ⚠️ `/hw/human_review` | 15 | empirical_quantiles | 46.81 | 54.25 | 1.16 | N < 30; high CV |
| ⚠️ `/mm/deburr` | 19 | empirical_quantiles | 17.05 | 12.00 | 0.70 | N < 30; outlier |
| ⚠️ `/mm/mill` | 11 | empirical_quantiles | 8.71 | 4.45 | 0.51 | N < 30; bimodal |
| ⚠️ `/sm/sort` | 13 | empirical_quantiles | 11.78 | 3.35 | 0.28 | N < 30 |
| ⚠️ `/sm/transport` | 19 | empirical_quantiles | 18.92 | 9.82 | 0.52 | N < 30; outlier |
| ⚠️ `/wt/pick_up_and_transport` | 29 | empirical_quantiles | 27.72 | 1.69 | 0.06 | N < 30; bimodal |

### 2.3 Triangular Fallbacks (N < 10) — 8 activities

| Activity | N | Fallback | Emp. mean | Emp. std | CV | Reason |
|---|---|---|---|---|---|---|
| ⚠️ `/dm/cylindrical_drill` | 2 | triang(39.08, 42.95, 46.83) | 42.95 | 5.48 | 0.13 | N < 10 |
| ⚠️ `/dm/drill` | 4 | triang(15.81, 25.38, 41.95) | 27.13 | 10.93 | 0.40 | N < 10 |
| ⚠️ `/dm/lower` | 4 | triang(13.83, 13.84, 13.84) | 13.84 | 0.01 | 0.00 | N < 10; near-constant |
| ⚠️ `/mm/drill` | 8 | triang(5.08, 14.75, 32.20) | 13.71 | 9.06 | 0.66 | N < 10 |
| ⚠️ `/mm/transport_from_to` | 3 | triang(12.20, 12.39, 12.45) | 12.35 | 0.13 | 0.01 | N < 10 |
| ⚠️ `/ov/temper` | 8 | triang(51.44, 51.55, 53.00) | 51.72 | 0.52 | 0.01 | N < 10; near-constant |
| ⚠️ `/pm/punch_gill` | 4 | triang(23.86, 27.34, 27.69) | 26.56 | 1.81 | 0.07 | N < 10 |
| ⚠️ `/pm/punch_recesses` | 2 | triang(23.67, 23.75, 23.83) | 23.75 | 0.11 | 0.00 | N < 10; near-constant |
| ⚠️ `/pm/punch_ribbing` | 2 | triang(23.34, 23.57, 23.80) | 23.57 | 0.32 | 0.01 | N < 10; near-constant |

---

## 3. Arrival Process Distributions

| Parameter | N | Recommended | Emp. mean | Notes |
|---|---|---|---|---|
| `burst_size` | 12 | categorical({1:0.33, 2:0.25, 3:0.08, 5:0.25, 9:0.08}) | 3.08 | Discrete; N too small for parametric |
| ⚠️ `intra_burst_iat` | 25 | empirical_quantiles | 1.97 s | N < 30; bimodal (fast + slow transitions) |
| ⚠️ `inter_burst_gap` | 11 | empirical_quantiles | 418.83 s | N < 30; wide range (33–989 s) |

All arrival parameters use empirical/categorical representations due to small sample sizes. This is appropriate and preserves the observed variability.

---

## 4. Resource-Specific Analysis

Activities with multiple eligible resources were checked for resource-specific behaviour:

| Activity | Resources | Pooled N | Resource split | Decision |
|---|---|---|---|---|
| `/ov/burn` | ov_1, ov_2 | 32 | ov_1: N=14, μ=27.3; ov_2: N=18, μ=32.9 | **Pooled** — 20% mean difference; pooled uniform passes gate; variants route deterministically |
| `/mm/deburr` | mm_1, mm_2 | 19 | mm_1: N=14, μ=18.1; mm_2: N=5, μ=14.2 | **Pooled** — empirical_quantiles captures bimodality; mm_1 has outlier (66.6s) |
| `/mm/mill` | mm_1, mm_2 | 11 | mm_1: N=7, μ=5.5; mm_2: N=4, μ=14.3 | **Pooled** — stark difference (5.5 vs 14.3s); empirical_quantiles captures bimodal shape |
| `/mm/transport_from_to` | mm_1, mm_2 | 3 | mm_1: N=1; mm_2: N=2 | **Pooled** — similar means (~12.3s); too few to split |
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | 101 | vgr_1: N=65, μ=34.2, σ=14.2; vgr_2: N=36, μ=40.0, σ=4.2 | **Pooled** — different means & stds; pooled triang passes gate (KS p=0.09); vgr_1 is bimodal |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | 29 | wt_1: N=14, μ=26.0; wt_2: N=15, μ=29.3 | **Pooled** — different means; empirical_quantiles captures bimodal shape |
| `/sm/sort` | sm_1, sm_2 | 13 | sm_1: N=6, μ=12.5; sm_2: N=7, μ=11.1 | **Pooled** — similar means; empirical_quantiles |
| `/sm/transport` | sm_1, sm_2 | 19 | sm_1: N=9, μ=23.6; sm_2: N=10, μ=14.7 | **Pooled** — different means; empirical_quantiles captures bimodality |

**Rationale for pooling:** Variants route deterministically to specific resources. Splitting further reduces already-small sample sizes. The pooled empirical_quantiles distributions naturally capture bimodal resource-specific behaviour where it exists.

---

## 5. Failure Probabilities

| Activity | Attempts | Failures | Failure probability |
|---|---|---|---|
| `/hbw/unload` | 37 | 2 | 0.054 (5.4%) |
| `/vgr/pick_up_and_transport` | 104 | 3 | 0.029 (2.9%) |
| All other activities | — | 0 | 0.0 |

Failure probability is estimated as `failures / total_attempts` per activity. On failure, the activity retries (`on_failure: "retry"`).

---

## 6. Cross-Section Consistency

| Check | Result |
|---|---|
| All 21 activities in `activities` have matching entries in `variants` | ✅ |
| All resources referenced in `variants` exist in `resources` | ✅ |
| All `eligible_resources` in `activities` exist in `resources` | ✅ |
| Variant probabilities sum to 1.0 (0.1081+0.1351+0.1351+0.0811+0.1081+0.0811+0.0811+0.1622+0.1081 = 1.0000) | ✅ |
| `initial_state.excluded_from_estimation` is empty (no censored cases) | ✅ |
| `initial_state.wip_at_start` = 0 | ✅ |

---

## 7. Summary

| Category | Count | Details |
|---|---|---|
| **Parametric fits (gate passed)** | 4 | uniform (2), triang (2) |
| **Empirical quantile fallbacks** | 9 | N < 30; preserves observed variability |
| **Triangular fallbacks** | 8 | N < 10; min/median/max approximation |
| **Total activities** | 21 | — |
| **Activities with failures** | 2 | `/hbw/unload` (5.4%), `/vgr/pick_up_and_transport` (2.9%) |
| **Arrival model** | two_regime_bursts | burst_size (categorical), intra_burst_iat (empirical), inter_burst_gap (empirical) |

**No spec corrections were required.** All distributions in the spec match the fitting tool recommendations. The spec is internally consistent across activities, arrivals, variants, and resources.

**Key limitations:**
- 17 of 21 activities use fallback distributions (empirical_quantiles or triangular) due to N < 30
- 8 activities have N < 10 (triangular approximation from min/median/max)
- Resource-specific differences exist for `/mm/mill` (5.5s vs 14.3s) and `/sm/transport` (23.6s vs 14.7s) but are captured by pooled empirical_quantiles
- Arrival process has only 12 bursts and 11 inter-burst gaps; empirical quantiles preserve observed structure
