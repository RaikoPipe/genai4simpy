# Distribution Fitting Report — Fischertechnik Lab A

## 1. Gate Criteria

A parametric family is used **only** when ALL of the following hold:

| Criterion | Threshold |
|-----------|-----------|
| Sample size | N ≥ 30 |
| Mean match | \|fit mean − emp mean\| / emp mean ≤ 15 % |
| Std match | \|fit std − emp std\| / emp std ≤ 25 % |
| Tail bound | p99 ≤ 2 × observed max |
| Bootstrap KS | p > 0.05 (Lilliefors-corrected: params re-estimated per bootstrap) |

When any criterion fails, the recommendation falls back to a **triangular** distribution (min, median, max). Triangular is also used for N < 10.

---

## 2. Activity Service Times

### 2.1 Parametric Fits (N ≥ 30 — Passed Gate)

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | p99 ≤ 2×max | Gate |
|----------|---|-------------|-----------|----------|----------|---------|-------------|------|
| /vgr/pick_up_and_transport | 53 | gamma(a=11.66, scale=3.74) | 43.56 | 43.56 | 12.77 | 12.76 | ✓ | **PASS** |

Only one activity meets the N ≥ 30 threshold. The pooled gamma fit passes all moment and tail checks.

### 2.2 Triangular Fallbacks (10 ≤ N < 30 — Gate Failed: N < 30)

Six activities had parametric fits in the prior spec but are replaced with triangular fallbacks because N < 30:

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | Gate |
|----------|---|-------------|-----------|----------|----------|---------|------|
| ⚠️ /hbw/get_empty_bucket | 11 | triang(loc=32.04, c=0.316, scale=17.97) | 38.84 | 39.92 | 5.40 | — | N < 30 |
| ⚠️ /hbw/store_empty_bucket | 13 | triang(loc=34.18, c=0.239, scale=30.98) | 42.04 | 46.98 | 7.66 | — | N < 30 |
| ⚠️ /hbw/unload | 13 | triang(loc=33.80, c=0.305, scale=19.75) | 40.99 | 42.39 | 6.58 | — | N < 30 |
| ⚠️ /hw/human_review | 14 | triang(loc=1.29, c=0.055, scale=61.80) | 15.46 | 23.01 | 19.43 | — | N < 30 |
| ⚠️ /ov/burn | 12 | triang(loc=21.44, c=0.426, scale=21.63) | 30.82 | 31.72 | 7.13 | — | N < 30 |
| ⚠️ /wt/pick_up_and_transport | 14 | triang(loc=26.00, c=0.467, scale=9.60) | 31.09 | 30.69 | 2.45 | — | N < 30 |

**Notes on fallback quality:**
- `/hbw/store_empty_bucket`: Triangular mean (46.98) is 11.8% above empirical (42.04) due to the right-skewed data (max=65.16). The triangular overestimates the tail.
- `/hw/human_review`: Triangular mean (23.01) is 48.8% above empirical (15.46). The data is extremely right-skewed (CV=1.26, median=4.67 vs mean=15.46). The triangular is a poor fit but is the best available fallback for N < 30.
- All other triangular fallbacks have mean errors < 12%.

### 2.3 Triangular Fallbacks (N < 10)

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | Gate |
|----------|---|-------------|-----------|----------|----------|---------|------|
| ⚠️ /dm/cylindrical_drill | 2 | triang(loc=23.71, c=0.5, scale=3.36) | 25.39 | 25.39 | 2.37 | — | N < 10 |
| ⚠️ /dm/lower | 2 | triang(loc=15.16, c=0.5, scale=0.16) | 15.24 | 15.24 | 0.11 | — | N < 10 |
| ⚠️ /hbw/store | 3 | triang(loc=35.44, c=0.41, scale=6.90) | 38.69 | 38.69 | 3.47 | — | N < 10 |
| ⚠️ /mm/deburr | 9 | triang(loc=14.90, c=0.119, scale=6.00) | 16.25 | 16.25 | 1.84 | — | N < 10 |
| ⚠️ /mm/drill | 4 | triang(loc=6.15, c=0.711, scale=15.91) | 15.78 | 15.78 | 6.78 | — | N < 10 |
| ⚠️ /mm/mill | 6 | triang(loc=6.24, c=0.107, scale=9.36) | 9.25 | 9.25 | 4.01 | — | N < 10 |
| ⚠️ /mm/transport_from_to | 2 | triang(loc=13.47, c=0.502, scale=0.43) | 13.69 | 13.69 | 0.30 | — | N < 10 |
| ⚠️ /ov/temper | 5 | triang(loc=52.57, c=0.119, scale=2.62) | 53.47 | 53.47 | 1.13 | — | N < 10 |
| ⚠️ /pm/punch_gill | 1 | triang(loc=28.27, c=0.5, scale=0.001) | 28.27 | 28.27 | — | — | N < 10 |
| ⚠️ /pm/punch_recesses | 2 | triang(loc=24.24, c=0.5, scale=18.81) | 33.65 | 33.65 | 13.30 | — | N < 10 |
| ⚠️ /pm/punch_ribbing | 2 | triang(loc=32.73, c=0.5, scale=8.18) | 36.82 | 36.82 | 5.79 | — | N < 10 |
| ⚠️ /sm/sort | 6 | triang(loc=9.68, c=0.022, scale=237.29) | 52.00 | 52.00 | 95.55 | — | N < 10 |
| ⚠️ /sm/transport | 9 | triang(loc=15.69, c=0.556, scale=9.54) | 20.40 | 20.40 | 3.18 | — | N < 10 |

**Notes:**
- `/sm/sort`: Extreme outlier (246.97s) inflates the triangular scale to 237.29. CV = 1.84. Retained as real variability.
- `/pm/punch_gill`: Single observation (N=1). Near-deterministic triangular.

---

## 3. Failure Rates

| Activity | Failures | Total Attempts | Failure Rate | 95% CI (Wilson) |
|----------|----------|----------------|--------------|-----------------|
| /hbw/store_empty_bucket | 2 | 13 | 0.1538 | [2.0%, 42.1%] |
| /vgr/pick_up_and_transport | 5 | 53 | 0.0943 | [3.2%, 21.2%] |
| All other activities | 0 | 117 | 0.0000 | — |

**Verification:**
- The `/hbw/unload` failure (event 2645, case WF_108_18) is excluded because WF_108_18 is in the censored cases list. After exclusion, `/hbw/unload` has 0 failures in 13 attempts. ✓
- All 5 VGR failures occurred on `vgr_1` (0 on `vgr_2`). The pooled rate of 9.4% is used.
- Activities with zero failures are flagged as "insufficient data" — not confirmed zero-failure.

---

## 4. Arrival Process

**Model:** `two_regime_bursts`

### 4.1 Burst Size

| Parameter | Value | N | Source |
|-----------|-------|---|--------|
| Family | categorical | — | — |
| Values | [1, 2, 8] | — | — |
| Probs | [0.4, 0.4, 0.2] | — | — |
| Empirical mean | 2.8 | 5 | extract_inter_arrival_times |

**Verification:** Burst sizes observed: [8, 1, 1, 2, 2]. Counts: {1: 2, 2: 2, 8: 1}. Probs: [0.4, 0.4, 0.2]. ✓

### 4.2 Intra-Burst IAT

| Parameter | Value | N | Source |
|-----------|-------|---|--------|
| Family | triang | — | — |
| loc | 0.510 | — | — |
| c | 0.209 | — | — |
| scale | 1.849 | — | — |
| Empirical mean | 1.11 s | 9 | extract_inter_arrival_times |
| Triangular mean | 1.25 s | — | — |
| Empirical std | 0.61 s | — | — |
| Triangular std | 0.40 s | — | — |

**Note:** Triangular mean error = 12.6%. Acceptable for N < 10 fallback.

### 4.3 Inter-Burst Gap

| Parameter | Value | N | Source |
|-----------|-------|---|--------|
| Family | triang | — | — |
| loc | 139.11 | — | — |
| c | 0.509 | — | — |
| scale | 660.85 | — | — |
| Empirical mean | 472.61 s | 4 | extract_inter_arrival_times |
| Triangular mean | 471.58 s | — | — |
| Empirical std | 299.00 s | — | — |
| Triangular std | 134.90 s | — | — |

**Note:** Triangular std underestimates empirical std by 54.9% (299 vs 135). This is expected for N=4 with high variability. The mean match is good (0.2% error). ⚠️

---

## 5. Corrections Applied

The following corrections were made to the simulation spec:

### Activities (6 changes)

| Activity | Before | After | Reason |
|----------|--------|-------|--------|
| /hbw/get_empty_bucket | lognorm(s=0.128, scale=38.52) | triang(loc=32.04, c=0.316, scale=17.97) | N=11 < 30 |
| /hbw/store_empty_bucket | lognorm(s=0.152, scale=41.51) | triang(loc=34.18, c=0.239, scale=30.98) | N=13 < 30 |
| /hbw/unload | gamma(a=44.74, scale=0.916) | triang(loc=33.80, c=0.305, scale=19.75) | N=13 < 30 |
| /hw/human_review | gamma(a=0.858, scale=18.02) | triang(loc=1.29, c=0.055, scale=61.80) | N=14 < 30 |
| /ov/burn | gamma(a=20.44, scale=1.508) | triang(loc=21.44, c=0.426, scale=21.63) | N=12 < 30 |
| /wt/pick_up_and_transport | gamma(a=171.29, scale=0.182) | triang(loc=26.00, c=0.467, scale=9.60) | N=14 < 30 |

### Arrivals

No changes. The arrival process parameters are consistent with the data.

---

## 6. VGR Pooling Assessment

The extraction plan flags VGR transport pooling for revisit. Assessment:

| Metric | vgr_1 (N=37) | vgr_2 (N=16) | Pooled (N=53) |
|--------|--------------|--------------|---------------|
| Mean | 44.23 s | 42.01 s | 43.56 s |
| Std | 15.08 s | 3.95 s | 12.77 s |
| Min | 16.33 s | 36.05 s | 16.33 s |
| Max | 92.49 s | 46.37 s | 92.49 s |

- **Mann-Whitney U test**: p = 0.274 (fail to reject equal medians)
- **KS test**: p = 0.006 (reject equal distributions)
- **Levene test**: p = 0.004 (reject equal variances)

The distributions differ in shape (vgr_2 is much tighter), but means are close (5% difference). The pooled gamma passes the gate. **Decision: Keep pooled fit** but flag for sensitivity analysis. The vgr_2-only transports (first transport from hbw_2) are shorter and less variable; vgr_1 handles all subsequent transports with more distance variability.

---

## 7. Summary

| Category | Count | Status |
|----------|-------|--------|
| Parametric fits (N ≥ 30, passed gate) | 1 | ✓ /vgr/pick_up_and_transport |
| Triangular fallbacks (10 ≤ N < 30) | 6 | ⚠️ Gate failed: N < 30 |
| Triangular fallbacks (N < 10) | 13 | ⚠️ Sparse data |
| Failure rates > 0 | 2 | ✓ Verified |
| Arrival process | 3 params | ✓ Verified |

**Overall assessment:** The spec is now gate-compliant. Only 1 of 20 activities has a parametric fit (N=53). The remaining 19 use triangular fallbacks due to sparse data (N < 30). The arrival process uses a two-regime burst model with triangular fallbacks for both intra-burst IAT (N=9) and inter-burst gap (N=4). All failure rates are verified against the cleaned event log.
