# Distribution Fitting Report — Fischertechnik Lab B

## 1. Overview

This report documents the final distribution choices for all service-time and arrival-process parameters in the simulation spec. Distributions were fitted using `fit_activity_durations` (service times, grouped by activity name, excluding failures) and `extract_inter_arrival_times` (arrival process).

**Gate criteria (enforced):** A parametric family is used only when **all** of the following hold:
- N ≥ 30
- Theoretical mean within 15 % of empirical mean
- Theoretical std within 25 % of empirical std
- p99 ≤ 2 × observed max
- Parametric-bootstrap KS test (Lilliefors-type, parameters re-estimated in every bootstrap sample, B=99) does not reject at α = 0.05

When the gate is not passed, the recommendation falls back to:
- **Empirical quantile table** (inverse-CDF sampling) for 10 ≤ N < 30 or N ≥ 30 with no passing parametric fit
- **Triangular(min, median, max)** for N < 10

---

## 2. Activity Service-Time Distributions

| Activity | N | Recommended | Family | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|----------|---|-------------|--------|-----------|----------|----------|---------|-------------------|------|
| /dm/cylindrical_drill | ⚠️ 4 | triang | triang | 30.82 | 30.50 | 2.65 | — | — | N<10 → triang |
| /dm/lower | ⚠️ 4 | triang | triang | 13.93 | 13.93 | 0.11 | — | — | N<10 → triang |
| /hbw/get_empty_bucket | ⚠️ 15 | empirical_quantiles | — | 39.40 | 39.40 | 5.11 | 5.11 | — | N<30 → empirical |
| /hbw/store | ⚠️ 14 | empirical_quantiles | — | 37.73 | 37.73 | 2.80 | 2.80 | — | N<30 → empirical |
| /hbw/store_empty_bucket | 35 | empirical_quantiles | — | 36.82 | 36.82 | 5.86 | 5.86 | — | No parametric passed |
| /hbw/unload | 36 | **triang** | triang | 39.87 | 39.90 | 5.75 | 5.21 | 0.48 | ✅ PASS |
| /hw/human_review | ⚠️ 24 | empirical_quantiles | — | 20.92 | 20.92 | 29.94 | 29.94 | — | N<30 → empirical |
| /mm/deburr | ⚠️ 25 | empirical_quantiles | — | 14.39 | 14.39 | 0.61 | 0.61 | — | N<30 → empirical |
| /mm/drill | ⚠️ 7 | triang | triang | 11.13 | 12.12 | 5.46 | — | — | N<10 → triang |
| /mm/mill | ⚠️ 19 | empirical_quantiles | — | 7.61 | 7.61 | 4.13 | 4.13 | — | N<30 → empirical |
| /mm/transport_from_to | ⚠️ 3 | triang | triang | 15.67 | 15.67 | 6.39 | — | — | N<10 → triang |
| /ov/burn | 33 | **weibull_min** | weibull_min | 34.15 | 36.80 | 33.83 | 31.13 | 0.48 | ✅ PASS |
| /ov/temper | ⚠️ 14 | empirical_quantiles | — | 52.69 | 52.69 | 1.28 | 1.28 | — | N<30 → empirical |
| /pm/punch_gill | ⚠️ 3 | triang | triang | 27.75 | 27.75 | 0.46 | — | — | N<10 → triang |
| /pm/punch_recesses | ⚠️ 5 | triang | triang | 23.35 | 23.38 | 0.18 | — | — | N<10 → triang |
| /pm/punch_ribbing | ⚠️ 5 | triang | triang | 24.75 | 25.79 | 3.70 | — | — | N<10 → triang |
| /sm/sort | ⚠️ 16 | empirical_quantiles | — | 14.11 | 14.11 | 9.43 | 9.43 | — | N<30 → empirical |
| /sm/transport | ⚠️ 21 | empirical_quantiles | — | 19.87 | 19.87 | 7.21 | 7.21 | — | N<30 → empirical |
| /vgr/pick_up_and_transport | 126 | empirical_quantiles | — | 37.94 | 37.94 | 11.70 | 11.70 | — | No parametric passed |
| /wt/pick_up_and_transport | 37 | empirical_quantiles | — | 27.45 | 27.45 | 1.69 | 1.69 | — | No parametric passed |

**Summary:**
- **2 parametric fits passed the gate:** `/hbw/unload` (triang, KS p=0.48) and `/ov/burn` (weibull_min, KS p=0.48)
- **12 empirical quantile tables** (N ≥ 10 but < 30, or N ≥ 30 with no passing parametric fit)
- **7 triangular fallbacks** (N < 10)

### Corrections Applied

| Activity | Before | After | Reason |
|----------|--------|-------|--------|
| /hbw/unload | empirical_quantiles (n=38, incl. failures) | triang (n=36, excl. failures) | Fresh fit excluding failures found triang passes gate (KS p=0.48, mean_rel_err=0.06%, std_rel_err=9.4%) |

### Low-Sample Activities (N < 10)

Five activities have very few instances and use triangular(min, median, max) as fallback:

| Activity | N | min | median | max | Empirical mean | Triangular mean |
|----------|---|-----|--------|-----|----------------|-----------------|
| /dm/cylindrical_drill | 4 | 26.91 | 31.77 | 32.81 | 30.82 | 30.50 |
| /dm/lower | 4 | 13.81 | 13.95 | 14.03 | 13.93 | 13.93 |
| /mm/drill | 7 | 5.28 | 15.43 | 15.66 | 11.13 | 12.12 |
| /mm/transport_from_to | 3 | 11.75 | 12.22 | 23.05 | 15.67 | 15.67 |
| /pm/punch_gill | 3 | 27.45 | 27.51 | 28.28 | 27.75 | 27.75 |
| /pm/punch_recesses | 5 | 23.16 | 23.38 | 23.61 | 23.35 | 23.38 |
| /pm/punch_ribbing | 5 | 22.83 | 23.19 | 31.36 | 24.75 | 25.79 |

⚠️ These are low-confidence estimates. The triangular approximation is the best available given the small sample sizes.

---

## 3. Failure Probabilities

| Activity | Failures | Attempts | Failure probability |
|----------|----------|----------|---------------------|
| /hbw/store_empty_bucket | 2 | 37 | 0.0541 |
| /hbw/unload | 2 | 38 | 0.0526 |
| /vgr/pick_up_and_transport | 1 | 127 | 0.0079 |
| /wt/pick_up_and_transport | 4 | 41 | 0.0976 |
| All others | 0 | — | 0.0 |

**Total:** 9 failures across 461 attempts (1.95 % overall). All failures use `on_failure: "retry"`.

---

## 4. Arrival Process

Model: **two_regime_bursts** (14 bursts, 38 cases over ~99 minutes)

| Parameter | N | Recommended | Family | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|-----------|---|-------------|--------|-----------|----------|----------|---------|------|------|
| burst_size | ⚠️ 14 | categorical | categorical | 2.71 | 2.71 | — | — | — | Discrete empirical |
| intra_burst_iat | ⚠️ 24 | empirical_quantiles | — | 2.44 | 2.44 | — | — | — | N<30 → empirical |
| inter_burst_gap | ⚠️ 13 | empirical_quantiles | — | 394.67 | 394.67 | — | — | — | N<30 → empirical |

**Burst size distribution (categorical):**

| Size | Probability |
|------|-------------|
| 1 | 0.5714 |
| 2 | 0.0714 |
| 4 | 0.1429 |
| 5 | 0.0714 |
| 6 | 0.0714 |
| 9 | 0.0714 |

⚠️ All arrival parameters use empirical fallbacks due to small sample sizes (N < 30). The burst_size is a discrete categorical distribution derived from observed burst sizes.

---

## 5. Validation Summary

### Gate Enforcement

The gate criteria were strictly enforced:

1. **N ≥ 30:** Only 4 activities met this threshold (`/hbw/store_empty_bucket` n=35, `/hbw/unload` n=36, `/ov/burn` n=33, `/vgr/pick_up_and_transport` n=126, `/wt/pick_up_and_transport` n=37). Of these, only `/hbw/unload` and `/ov/burn` had parametric fits passing all gate checks.

2. **Moment/tail checks:** For `/ov/burn`, mean_rel_err = 7.75% (< 15%), std_rel_err = 7.97% (< 25%), tail_ratio = 0.78 (< 2.0). For `/hbw/unload`, mean_rel_err = 0.06%, std_rel_err = 9.37%, tail_ratio = 1.00.

3. **Bootstrap KS test:** Both passing fits have KS p = 0.48 (well above α = 0.05).

4. **Activities that failed the gate despite N ≥ 30:**
   - `/hbw/store_empty_bucket` (n=35): norm and gamma had KS p = 0.01 (rejected); lognorm had null p-value
   - `/vgr/pick_up_and_transport` (n=126): triang and uniform had KS p = 0.01 (rejected); weibull_min and norm had null p-values
   - `/wt/pick_up_and_transport` (n=37): all candidates had null p-values (rejected)

### Spec Corrections

| Section | Change | Justification |
|---------|--------|---------------|
| activities → /hbw/unload | empirical_quantiles → triang (n=36) | Fresh fit excluding failures found triang passes all gate criteria (KS p=0.48) |
| arrivals → burst_size | values [1.0, 2.0, ...] → [1, 2, ...] | Burst sizes are integers; corrected to integer type |

### Assumptions

1. Service times are grouped by activity name (not activity × resource) — no evidence of resource-specific performance differences.
2. Failures are excluded from service-time fitting (include_failures=False) to avoid biasing duration estimates.
3. Early-exit cases are included for their completed activity instances (not censored).
4. The arrival process is modelled as two-regime bursts, not a single renewal process.
5. Low-sample activities (N < 10) use triangular(min, median, max) as the best available approximation.

---

## 6. Final Distribution Counts

| Category | Parametric (gate pass) | Empirical quantiles | Triangular (N<10) |
|----------|----------------------|---------------------|-------------------|
| Activities | 2 | 12 | 7 |
| Arrivals | 1 (categorical) | 2 | 0 |
| **Total** | **3** | **14** | **7** |

**Report finalized.** All distributions in the simulation spec have been verified against the gate criteria. Two corrections were applied during review.
