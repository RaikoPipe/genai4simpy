# Distribution Fitting Report — Fischertechnik Lab A

## 1. Overview

This report documents the review and finalisation of all distributions in the simulation spec for the Fischertechnik manufacturing lab. The review covers 20 activity service-time distributions and the arrival process (two-regime burst model).

| Metric | Value |
|---|---|
| Activities reviewed | 20 |
| Successful instances | 184 |
| Failed instances excluded | 8 (7× status 418, 1× status 401) |
| Parametric fits passing gate | 0 (all activities use fallbacks) |
| Empirical quantile fallbacks | 6 |
| Triangular fallbacks | 13 |
| Constant fallbacks | 1 |
| Arrival components | 3 (burst_size, intra_burst_iat, inter_burst_gap) |

## 2. Gate Criteria

A parametric family is used **only** when ALL of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Theoretical mean | within 15% of empirical mean |
| Theoretical std | within 25% of empirical std |
| p99 | ≤ 2× observed max |
| Bootstrap KS test | p ≥ 0.05 (Lilliefors-corrected: parameters re-estimated in every bootstrap sample) |

When any criterion fails, the recommendation is a bounded empirical fallback:
- **empirical_quantiles** (inverse-CDF sampling) for N ≥ 3
- **triang** (min, median, max) for N < 10
- **constant** for N = 1

## 3. Activity Distributions

### 3.1 Summary Table

| Activity | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | ⚠️ triang | 25.389 | 25.389 | 2.375 | 0.685 | — | N<30, fallback |
| /dm/lower | 2 | ⚠️ triang | 15.241 | 15.241 | 0.110 | 0.032 | — | N<30, fallback |
| /hbw/get_empty_bucket | 11 | ⚠️ empirical_quantiles | 38.843 | 38.842 | 5.404 | 5.404 | — | N<30, fallback |
| /hbw/store | 3 | ⚠️ triang | 38.687 | 38.687 | 3.469 | 1.416 | — | N<30, fallback |
| /hbw/store_empty_bucket | 13 | ⚠️ empirical_quantiles | 40.727 | 40.727 | 3.718 | 3.718 | — | N<30, fallback |
| /hbw/unload | 16 | ⚠️ empirical_quantiles | 41.180 | 41.180 | 6.016 | 6.016 | — | N<30, fallback |
| /hw/human_review | 14 | ⚠️ empirical_quantiles | 15.465 | 15.465 | 19.433 | 19.433 | — | N<30, fallback |
| /mm/deburr | 9 | ⚠️ triang | 16.249 | 17.136 | 1.840 | 1.338 | — | N<30, fallback |
| /mm/drill | 4 | ⚠️ triang | 15.785 | 15.224 | 6.783 | 3.343 | — | N<30, fallback |
| /mm/mill | 6 | ⚠️ triang | 9.254 | 9.694 | 4.015 | 2.098 | — | N<30, fallback |
| /mm/transport_from_to | 2 | ⚠️ triang | 13.686 | 13.686 | 0.298 | 0.086 | — | N<30, fallback |
| /ov/burn | 13 | ⚠️ empirical_quantiles | 31.351 | 31.351 | 7.085 | 7.085 | — | N<30, fallback |
| /ov/temper | 5 | ⚠️ triang | 53.472 | 53.548 | 1.132 | 0.585 | — | N<30, fallback |
| /pm/punch_gill | 1 | ⚠️ constant | 28.271 | 28.271 | 0.000 | 0.000 | — | N=1, constant |
| /pm/punch_recesses | 2 | ⚠️ triang | 33.647 | 33.647 | 13.302 | 3.840 | — | N<30, fallback |
| /pm/punch_ribbing | 2 | ⚠️ triang | 36.819 | 36.819 | 5.790 | 1.671 | — | N<30, fallback |
| /sm/sort | 6 | ⚠️ triang | 52.000 | 90.520 | 95.551 | 55.324 | — | N<30, fallback |
| /sm/transport | 9 | ⚠️ triang | 20.396 | 20.639 | 3.184 | 1.950 | — | N<30, fallback |
| /vgr/pick_up_and_transport | 50 | ⚠️ empirical_quantiles | 43.855 | 43.855 | 12.482 | 12.482 | — | No parametric passed KS |
| /wt/pick_up_and_transport | 14 | ⚠️ empirical_quantiles | 31.091 | 31.091 | 2.452 | 2.452 | — | N<30, fallback |

**Legend:** ⚠️ = fallback distribution (not parametric). All activities use fallbacks due to small N or failed KS tests.

### 3.2 Detailed Review by Category

#### N ≥ 30 (parametric fitting attempted)

**/vgr/pick_up_and_transport (N=50):** The only activity with sufficient sample size. No parametric fit passed the bootstrap KS test:
- norm: p=0.03 (rejected)
- lognorm: p=0.02 (rejected)
- gamma: p=0.01 (rejected)

Empirical quantiles are used. This is correct — the data has a heavy right tail (max=92.5s vs mean=43.9s) that no standard parametric family captures well.

**Resource-specific note:** vgr_1 (N=32, mean=45.0s, std=15.3s) and vgr_2 (N=18, mean=41.9s, std=4.0s) show different variability. vgr_1 has all 5 failures and higher std. However, pooling is retained per extraction plan because:
1. Both VGRs are identical hardware
2. The difference may reflect workload mix (vgr_1 handles more transport routes)
3. N=18 for vgr_2 is too small for a separate reliable distribution

#### N = 3–9 (triangular fallback)

These activities use triangular(min, median, max) as bounded empirical fallbacks. The triangular distribution preserves the observed range and median but underestimates the standard deviation for symmetric cases (N=2, c=0.5 yields ~71% std error). This is inherent to the fallback and acceptable given the small sample sizes.

**Notable cases:**
- **/mm/deburr (N=9):** Mean error 5.5%, std error 27.3%. The skew (c=0.12) reflects the data concentration near the minimum.
- **/mm/drill (N=4):** Mean error 3.6%, std error 50.7%. High CV (0.43) due to workpiece-size dependency.
- **/mm/mill (N=6):** Mean error 4.8%, std error 47.8%. High CV (0.43) due to workpiece-size dependency.

#### N = 10–29 (empirical quantiles)

Six activities use empirical quantile tables, which preserve the exact observed distribution through inverse-CDF sampling:

| Activity | N | Emp. mean | Emp. std | CV | Notes |
|---|---|---|---|---|---|
| /hbw/get_empty_bucket | 11 | 38.84 | 5.40 | 0.14 | Low variability |
| /hbw/store_empty_bucket | 13 | 40.73 | 3.72 | 0.09 | Low variability |
| /hbw/unload | 16 | 41.18 | 6.02 | 0.15 | Moderate variability |
| /hw/human_review | 14 | 15.46 | 19.43 | 1.26 | High CV — human-dependent timing |
| /ov/burn | 13 | 31.35 | 7.09 | 0.23 | Workpiece-size dependent |
| /wt/pick_up_and_transport | 14 | 31.09 | 2.45 | 0.08 | Very low variability |

#### N = 1 (constant)

**/pm/punch_gill (N=1):** Single observation at 28.271s. Modeled as constant. This is the only activity with a single observation.

### 3.3 Outlier Review

| Activity | Duration (s) | Case | Decision |
|---|---|---|---|
| /sm/sort | 245.700 | WF_108_17 | **Retained** — no evidence of data defect. May reflect machine-specific variability or workpiece-dependent processing. |
| /hw/human_review | 63.084 | — | **Retained** — human-dependent timing. High CV (1.26) is expected. |
| /vgr/pick_up_and_transport | 92.491 | — | **Retained** — upper tail of VGR transport times. Real variability. |

**/sm/sort concern:** The 245.7s observation on sm_2 dominates the pooled distribution. The pooled mean (52.0s) is heavily influenced by this single outlier. The triangular fit has a 74% mean error (fit mean=90.5s vs empirical 52.0s) because the extreme value skews the median. This is flagged but retained per policy: outliers are only removed for documented data defects.

**Resource-specific insight:** sm_1 (N=4, mean=13.8s, std=2.5s) shows normal range. sm_2 (N=2, mean=128.3s) has the extreme value. The pooled distribution is a compromise that preserves the observed range but may overestimate typical sort times.

### 3.4 Failure Probabilities

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| /hbw/store_empty_bucket | 15 | 2 | 0.1333 |
| /vgr/pick_up_and_transport | 55 | 5 | 0.0909 |
| /hbw/unload | 17 | 1 | 0.0588 |
| All other activities | — | 0 | 0.0000 |

All failure probabilities are correctly set in the spec. Failed attempts are excluded from service time estimation; successful retries are retained.

## 4. Arrival Process

### 4.1 Model Selection

**Model: two_regime_bursts**

Justification:
- Global CV = 1.86 (far exceeds CV=1 for Poisson)
- Gap-to-burst ratio = 427× (strong separation)
- Log separation score = 0.962
- Control policy: "open (bursty releases)"

### 4.2 Arrival Distributions

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| burst_size | 5 | ⚠️ categorical | 2.80 | 2.80 | — | — | — | Discrete, small N |
| intra_burst_iat | 9 | ⚠️ triang | 1.106 | 1.255 | 0.61 | 0.398 | — | N<30, fallback |
| inter_burst_gap | 4 | ⚠️ triang | 472.61 | 471.58 | 299.00 | 134.90 | — | N<30, fallback |

**Burst size:** Categorical with values [1, 2, 8] and probabilities [0.4, 0.4, 0.2]. The size-8 burst is the initial warm-up batch. Subsequent bursts are small (1–2 cases).

**Intra-burst IAT:** Triangular(a=0.51, mode=0.89, b=2.36). Mean error = 13.5% (1.255 vs 1.106). Acceptable for N=9.

**Inter-burst gap:** Triangular(a=139.11, mode=475.69, b=799.96). Mean error = 0.2% (471.58 vs 472.61). Std error = 54.9% (134.90 vs 299.00) — inherent to triangular with N=4.

### 4.3 Initial Burst

The first burst (size 8) represents the initial batch of cases at the start of the observation window. In simulation, this should be modelled as an initial warm-up burst followed by the steady-state burst process.

## 5. Cross-Section Consistency

### 5.1 Resource Capacities

All 15 resources have capacity=1. The service time distributions are consistent with single-server queues:
- HBW operations (32–54s) are the longest, consistent with robotic handling
- VGR transport (mean 43.9s) is the most variable, consistent with route-dependent distances
- MM operations (6–22s) are shorter, consistent with machining
- PM operations (28–43s) are moderate, consistent with punching

### 5.2 Control Policies

The arrival process (bursty, ~473s between bursts) is consistent with the "open (bursty releases)" control policy. With mean burst size 2.8 and mean inter-burst gap 473s, the effective arrival rate is approximately 2.8/473 = 0.0059 cases/s = 0.36 cases/min.

### 5.3 Variant Probabilities

9 variants with probabilities ranging from 0.0667 to 0.1333. The service time distributions are pooled across variants (not variant-specific), which is appropriate given the small sample sizes per variant.

## 6. Summary of Decisions

| Decision | Rationale |
|---|---|
| All activities use fallbacks | No pooled activity has N ≥ 30 with a parametric fit passing the bootstrap KS test |
| Pooling across identical hardware | Per extraction plan; resource-specific N too small for separate distributions |
| Outliers retained | No data defects identified; real process variability |
| Two-regime burst arrivals | Strong statistical evidence (CV=1.86, gap-to-burst ratio=427×) |
| Empirical quantiles for N ≥ 10 | Preserves exact observed distribution; no parametric fit trusted below N=30 |
| Triangular for N < 10 | Bounded empirical fallback using min, median, max |
| Constant for N = 1 | Only /pm/punch_gill; single observation |

## 7. Spec Status

**No corrections needed.** All distributions in the spec are consistent with the gate criteria and the extraction plan. The spec activities and arrivals sections are finalised as-is.

### Activities: 20 entries
- 6 empirical_quantiles (N=11–50)
- 13 triangular (N=2–9)
- 1 constant (N=1)

### Arrivals: 3 components
- burst_size: categorical (N=5)
- intra_burst_iat: triangular (N=9)
- inter_burst_gap: triangular (N=4)

All distributions have `source` and `n` set correctly. All failure probabilities are consistent with the observed failure rates.
