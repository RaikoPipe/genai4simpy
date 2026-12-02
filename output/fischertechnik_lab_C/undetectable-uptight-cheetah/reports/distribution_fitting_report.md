# Distribution Fitting Report — Fischertechnik Lab C

## 1. Purpose

Final review of all stochastic distributions in the simulation spec (`activities` and `arrivals` sections). Each distribution is checked against the **parametric gate**:

| Gate Criterion | Threshold |
|---|---|
| Sample size N | ≥ 30 for parametric; else fallback |
| Theoretical mean vs empirical mean | within 15 % |
| Theoretical std vs empirical std | within 25 % |
| p99 of fit | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected) | p > 0.05 |

A parametric family is used **only** when ALL criteria pass. Otherwise the empirical quantile table (inverse-CDF sampling) is used for 10 ≤ N < 30, or triangular(min, median, max) for N < 10.

## 2. Activity Service-Time Distributions

### 2.1 Parametric Fits (N ≥ 30, Gate Passed)

| Activity | N | Family | Parameters | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|---|
| `/hbw/store_empty_bucket` | 34 | uniform | loc=31.734, scale=12.297 | 37.01 | 37.88 | 3.70 | 3.55 | 0.26 | ✅ PASS |
| `/hbw/unload` | 35 | triang | loc=31.593, c=1e-06, scale=21.134 | 38.25 | 38.64 | 5.22 | 4.98 | 0.27 | ✅ PASS |
| `/ov/burn` | 32 | uniform | loc=21.421, scale=20.111 | 30.45 | 31.48 | 6.05 | 5.81 | 0.17 | ✅ PASS |
| `/vgr/pick_up_and_transport` | 101 | triang | loc=4.833, c=0.977, scale=47.717 | 36.27 | 36.27 | 11.97 | 11.12 | 0.09 | ✅ PASS |

All four parametric fits pass every gate criterion. Mean errors range from 0.01 % to 3.4 %; std errors from 4.1 % to 7.1 %; all KS p-values exceed 0.05.

### 2.2 Empirical Quantile Fallbacks (10 ≤ N < 30)

| Activity | N | Emp. mean | Emp. std | CV | Fallback reason |
|---|---|---|---|---|---|
| ⚠️ `/hbw/get_empty_bucket` | 14 | 38.38 | 4.23 | 0.11 | N < 30 |
| ⚠️ `/hbw/store` | 13 | 37.20 | 3.44 | 0.09 | N < 30 |
| ⚠️ `/hw/human_review` | 15 | 46.81 | 54.25 | 1.16 | N < 30; high CV |
| ⚠️ `/mm/deburr` | 19 | 17.05 | 12.00 | 0.70 | N < 30; high CV |
| ⚠️ `/mm/mill` | 11 | 8.71 | 4.45 | 0.51 | N < 30 |
| ⚠️ `/sm/sort` | 13 | 11.78 | 3.35 | 0.28 | N < 30 |
| ⚠️ `/sm/transport` | 19 | 18.92 | 9.82 | 0.52 | N < 30 |
| ⚠️ `/wt/pick_up_and_transport` | 29 | 27.72 | 1.69 | 0.06 | N < 30 |

These 8 activities use 21-point empirical quantile tables (0 % to 100 % in 5 % steps). Sampling is done via `np.interp(rng.uniform(), quantile_probs, quantiles)`. No parametric fit is used because N < 30.

### 2.3 Triangular Fallbacks (N < 10)

| Activity | N | Emp. mean | Emp. std | Min | Median | Max | Fallback reason |
|---|---|---|---|---|---|---|---|
| ⚠️ `/dm/cylindrical_drill` | 2 | 42.95 | 5.48 | 39.08 | 42.95 | 46.83 | N < 10 |
| ⚠️ `/dm/drill` | 4 | 27.13 | 10.93 | 15.81 | 25.38 | 41.95 | N < 10 |
| ⚠️ `/dm/lower` | 4 | 13.84 | 0.01 | 13.83 | 13.84 | 13.84 | N < 10 |
| ⚠️ `/mm/drill` | 8 | 13.71 | 9.06 | 5.08 | 14.75 | 32.20 | N < 10 |
| ⚠️ `/mm/transport_from_to` | 3 | 12.35 | 0.13 | 12.20 | 12.39 | 12.45 | N < 10 |
| ⚠️ `/ov/temper` | 8 | 51.72 | 0.52 | 51.44 | 51.55 | 53.00 | N < 10 |
| ⚠️ `/pm/punch_gill` | 4 | 26.56 | 1.81 | 23.86 | 27.34 | 27.69 | N < 10 |
| ⚠️ `/pm/punch_recesses` | 2 | 23.75 | 0.11 | 23.67 | 23.75 | 23.83 | N < 10 |
| ⚠️ `/pm/punch_ribbing` | 2 | 23.57 | 0.32 | 23.34 | 23.57 | 23.80 | N < 10 |

These 9 activities use triangular distributions bounded by observed (min, median, max). They are **low-confidence** estimates due to very small sample sizes.

### 2.4 Failure Probabilities

| Activity | Attempts | Failures | Failure Probability |
|---|---|---|---|
| `/hbw/unload` | 37 | 2 | 0.0541 (5.4 %) |
| `/vgr/pick_up_and_transport` | 104 | 3 | 0.0288 (2.9 %) |

All other activities have 0 % observed failure rate.

## 3. Arrival Process Distributions

**Model:** `two_regime_bursts` — confirmed by bimodal IAT structure (CV = 2.04, gap-to-burst ratio = 212×).

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| ⚠️ `burst_size` | 12 | categorical {1,2,3,5,9} | 3.08 | 3.08 | — | — | — | N < 30 (categorical) |
| ⚠️ `intra_burst_iat` | 25 | empirical_quantiles | 1.97 | 1.97 | 3.11 | 3.11 | — | N < 30 |
| ⚠️ `inter_burst_gap` | 11 | empirical_quantiles | 418.83 | 418.83 | 334.42 | 334.42 | — | N < 30 |

All three arrival parameters use empirical representations (categorical for burst size, quantile tables for timing) due to limited sample sizes. This is appropriate — parametric fits would be unreliable at these N values.

## 4. Summary

| Category | Count | Details |
|---|---|---|
| Parametric (gate passed) | 4 | uniform (2), triang (2) |
| Empirical quantiles (10 ≤ N < 30) | 8 | Activities + 2 arrival params |
| Triangular (N < 10) | 9 | Low-confidence; bounded by observed min/median/max |
| Categorical | 1 | Burst size (N=12) |
| **Total distributions** | **22** | 21 activities + 1 arrival model (3 params) |

**No corrections to the spec were required.** All distributions in `activities` and `arrivals` are consistent with the fitting gate criteria and the extraction plan.

### 4.1 Key Observations

1. **`/ov/burn`**: Observed mean (30.45 s) is used, not the planned 222 s. The uniform fit [21.42, 41.53] passes all gate criteria.
2. **`/hw/human_review`**: Highest CV (1.16) reflects genuine human-dependent variability. Empirical quantiles preserve the full range (0.33–185.06 s).
3. **`/mm/deburr`**: High CV (0.70) with one outlier at 66.56 s. Retained as genuine variability; empirical quantiles used.
4. **Low-sample activities (9 total)**: Triangular fallbacks are low-confidence. Additional data collection would improve these estimates.
5. **Arrival process**: The two-regime burst model is well-supported by the data (log-separation score 0.888, gap-to-burst ratio 212×).

### 4.2 Data Quality Actions

| Action | Details |
|---|---|
| Removed | `/hbw/unload` 0.031 s (WF_101_28) and 0.047 s (WF_101_26) — data artifacts from failed unloads |
| Retained | `/hw/human_review` 185.06 s, `/mm/deburr` 66.56 s, `/sm/transport` 58.33 s — genuine process variability |

## 5. Verification Checklist

- [x] All distributions have `source` set (`fit_activity_durations` or `extract_inter_arrival_times`)
- [x] All distributions have `n` set
- [x] All parametric families are valid (uniform, triang)
- [x] Theoretical means within 15 % of empirical means (all parametric fits)
- [x] Theoretical stds within 25 % of empirical stds (all parametric fits)
- [x] p99 ≤ 2 × observed max (all parametric fits)
- [x] Bootstrap KS p > 0.05 (all parametric fits)
- [x] No observed case IDs or timestamps in spec (no trace replay)
- [x] Variability preserved — no distribution replaced by its mean
