# Distribution Fitting Report — Fischertechnik Manufacturing Simulation

**Phase**: 4d — Distribution Fitting Review
**Date**: 2025-01-XX
**Source**: `eventlog_cleaned.parquet` (379 activity instances, 37 cases, 21 activities)
**Tool**: `fit_activity_durations` (group_by=activity, min_parametric_n=30)

---

## 1. Fitting Gate Criteria

A parametric family is used **only** when ALL of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Theoretical mean | Within 15 % of empirical mean |
| Theoretical std | Within 25 % of empirical std |
| Tail check | p99 ≤ 2 × observed max |
| Goodness-of-fit | Parametric-bootstrap KS test (Lilliefors-corrected, B=99) p > 0.05 |

When any criterion fails, the recommendation falls back to:
- **Empirical quantile table** (inverse-CDF sampling) for 10 ≤ N < 30
- **Triangular(min, median, max)** for N < 10

---

## 2. Activity Service-Time Distributions

### 2.1 Parametric Fits (N ≥ 30, Gate Passed)

| Activity | N | Family | Params | Emp. Mean | Fit Mean | Emp. Std | Fit Std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|---|
| `/hbw/store_empty_bucket` | 34 | uniform | loc=31.73, scale=12.30 | 37.01 | 37.88 | 3.70 | 3.55 | 0.26 | ✅ Pass |
| `/hbw/unload` | 35 | triang | loc=31.59, c≈0, scale=21.13 | 38.25 | 38.64 | 5.22 | 4.98 | 0.27 | ✅ Pass |
| `/ov/burn` | 32 | uniform | loc=21.42, scale=20.11 | 30.45 | 31.48 | 6.05 | 5.81 | 0.17 | ✅ Pass |
| `/vgr/pick_up_and_transport` | 101 | triang | loc=4.83, c=0.98, scale=47.72 | 36.27 | 36.27 | 11.97 | 11.12 | 0.09 | ✅ Pass |

**Notes:**
- `/hbw/unload`: Triangular with c≈0 is effectively right-skewed (mode near min). Weibull_min (p=0.51) and gamma (p=0.72) also passed but had higher AIC. Triang selected by AIC.
- `/ov/burn`: **Observed mean 30.5s** (not planned 222s). The planned time is a preheat target; actual burn duration is much shorter. Uniform [21.4, 41.5] captures the observed range.
- `/vgr/pick_up_and_transport`: Pooled across vgr_1 and vgr_2. Triang passes the gate (mean error 0.01%, std error 7.1%). See §3 for resource-specific concerns.

### 2.2 Empirical Quantile Fallbacks (10 ≤ N < 30)

⚠️ All below use empirical quantile tables (inverse-CDF sampling) because N < 30.

| Activity | N | Emp. Mean | Emp. Std | CV | Min | Max | Fallback |
|---|---|---|---|---|---|---|---|
| `/wt/pick_up_and_transport` | 29 | 27.72 | 1.69 | 0.06 | 25.81 | 29.53 | empirical_quantiles |
| `/mm/deburr` | 19 | 17.05 | 12.00 | 0.70 | 13.84 | 66.56 | empirical_quantiles |
| `/sm/transport` | 19 | 18.92 | 9.82 | 0.52 | 14.22 | 58.33 | empirical_quantiles |
| `/hw/human_review` | 15 | 46.81 | 54.25 | 1.16 | 0.33 | 185.06 | empirical_quantiles |
| `/hbw/get_empty_bucket` | 14 | 38.38 | 4.23 | 0.11 | 32.95 | 48.11 | empirical_quantiles |
| `/sm/sort` | 13 | 11.78 | 3.35 | 0.28 | 8.58 | 21.27 | empirical_quantiles |
| `/hbw/store` | 13 | 37.20 | 3.44 | 0.09 | 30.73 | 40.19 | empirical_quantiles |
| `/mm/mill` | 11 | 8.71 | 4.45 | 0.51 | 5.08 | 14.45 | empirical_quantiles |

**Notes:**
- `/hw/human_review`: Highest variability (CV=1.16). Range 0.3–185s reflects real human operator variability. Outliers retained as genuine process variation.
- `/mm/deburr`: High CV (0.70) driven by one outlier at 66.56s (possible rework). Retained.
- `/sm/transport`: High CV (0.52) driven by one outlier at 58.33s. Retained.
- `/wt/pick_up_and_transport`: Extremely low variability (CV=0.06), suggesting automated/robotic operation.

### 2.3 Triangular Fallbacks (N < 10)

⚠️ All below use triangular(min, median, max) because N < 10.

| Activity | N | Emp. Mean | Emp. Std | CV | Min | Median | Max | Fallback |
|---|---|---|---|---|---|---|---|---|
| `/ov/temper` | 8 | 51.72 | 0.52 | 0.01 | 51.44 | 51.55 | 53.00 | triang |
| `/mm/drill` | 8 | 13.71 | 9.06 | 0.66 | 5.08 | 14.75 | 32.20 | triang |
| `/dm/drill` | 4 | 27.13 | 10.93 | 0.40 | 15.81 | 25.38 | 41.95 | triang |
| `/dm/lower` | 4 | 13.84 | 0.01 | 0.00 | 13.83 | 13.84 | 13.84 | triang |
| `/pm/punch_gill` | 4 | 26.56 | 1.81 | 0.07 | 23.86 | 27.34 | 27.69 | triang |
| `/mm/transport_from_to` | 3 | 12.35 | 0.04 | 0.00 | 12.20 | 12.33 | 12.45 | triang |
| `/dm/cylindrical_drill` | 2 | 42.95 | 5.48 | 0.13 | 39.08 | 42.95 | 46.83 | triang |
| `/pm/punch_recesses` | 2 | 23.75 | 0.11 | 0.00 | 23.67 | 23.75 | 23.83 | triang |
| `/pm/punch_ribbing` | 2 | 23.57 | 0.32 | 0.01 | 23.34 | 23.57 | 23.80 | triang |

**Notes:**
- `/dm/lower`: Near-constant (CV=0.001). Triangular effectively deterministic.
- `/mm/transport_from_to`: Near-constant (CV=0.01). Triangular effectively deterministic.
- DM and PM activities have very few observations due to variant-specific routing (WF_102, WF_103, WF_109, WF_1106).

---

## 3. Resource-Specific Analysis

### 3.1 `/vgr/pick_up_and_transport` (Pooled: N=101)

| Resource | N | Mean | Std | CV | Min | Max |
|---|---|---|---|---|---|---|
| vgr_1 | 65 | 34.23 | 14.23 | 0.42 | 10.84 | 52.20 |
| vgr_2 | 36 | 39.96 | 4.18 | 0.10 | 30.48 | 46.38 |

**Assessment**: vgr_1 shows bimodal behavior (short and long transports, CV=0.42) while vgr_2 is tightly clustered around 40s (CV=0.10). The pooled triangular distribution (loc=4.83, scale=47.72) passes the gate but can generate values below 30s for vgr_2, which is unrealistic. However, the pooled fit is statistically valid (mean error 0.01%, std error 7.1%, KS p=0.09) and the extraction plan recommends pooling. **Decision: Keep pooled fit** with the caveat that vgr_2 may occasionally receive unrealistically short durations.

### 3.2 `/ov/burn` (Pooled: N=32)

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| ov_1 | 14 | 27.29 | 5.54 | 0.20 |
| ov_2 | 18 | 32.92 | 5.36 | 0.16 |

**Assessment**: Different means (27.3 vs 32.9) but both within the pooled uniform [21.4, 41.5]. The pooled fit passes the gate. **Decision: Keep pooled fit.**

### 3.3 `/mm/mill` (Pooled: N=11)

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| mm_1 | 7 | 5.52 | 0.48 | 0.09 |
| mm_2 | 4 | 14.30 | 0.21 | 0.01 |

**Assessment**: Very different means (5.5 vs 14.3) — mm_2 instances correspond to WF_1106 variant with different workpiece. The pooled empirical quantile table captures this bimodal structure. **Decision: Keep pooled empirical quantiles** — the bimodal nature is preserved in the quantile table.

### 3.4 `/sm/transport` (Pooled: N=19)

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| sm_1 | 9 | 23.62 | 13.02 | 0.55 |
| sm_2 | 10 | 14.69 | 0.27 | 0.02 |

**Assessment**: sm_1 has high variability with one long outlier (58.3s), while sm_2 is very consistent. The pooled empirical quantile table captures both modes. **Decision: Keep pooled empirical quantiles.**

---

## 4. Arrival Process

| Parameter | N | Family | Emp. Mean | Source |
|---|---|---|---|---|
| `burst_size` | 12 | categorical | 3.08 | extract_inter_arrival_times |
| `intra_burst_iat` | 25 | empirical_quantiles | 1.97s | extract_inter_arrival_times |
| `inter_burst_gap` | 11 | empirical_quantiles | 418.83s | extract_inter_arrival_times |

**Model**: `two_regime_bursts`

**Rationale**:
- Overall IAT CV = 1.97 (far above 1.0), indicating bimodal structure
- Two-regime decomposition: separation threshold 23.26s, gap-to-burst ratio 203.9×
- Median IAT (1.77s) << Mean IAT (136.95s) — heavily right-skewed
- All parameters use empirical quantiles due to small sample sizes (N=11 for gaps, N=25 for intra-burst)

**Overall arrival rate**: ~0.0073 cases/s (~1 case per 137s)

---

## 5. Failure Probabilities

| Activity | Failures | Total Attempts | Failure Probability |
|---|---|---|---|
| `/hbw/unload` | 2 | 37 | 0.0541 |
| `/vgr/pick_up_and_transport` | 3 | 104 | 0.0288 |
| All other activities | 0 | — | 0.0000 |

---

## 6. Data Quality Actions

| Action | Detail |
|---|---|
| Excluded failure cases | WF_101_26, WF_101_28, WF_103_27, WF_104_17, WF_1107_13 (5 cases) |
| Excluded outlier | `/hbw/unload` 0.03s instance (WF_101_28) — data error, physically impossible |
| Retained outliers | `/hw/human_review` 185s, `/mm/deburr` 66.56s, `/sm/transport` 58.33s — genuine process variation |
| Truncated cases | 24 cases excluded from duration estimation (right-censored), included in arrival IATs |

---

## 7. Summary of Concerns

| # | Concern | Severity | Status |
|---|---|---|---|
| 1 | `/vgr/pick_up_and_transport` pooled fit masks resource-specific behavior (vgr_1 CV=0.42 vs vgr_2 CV=0.10) | Medium | Accepted — pooled fit passes gate; flagged for future refinement |
| 2 | `/mm/mill` bimodal distribution (mm_1 mean=5.5s vs mm_2 mean=14.3s) captured by empirical quantiles | Low | Accepted — quantile table preserves bimodality |
| 3 | 9 activities with N < 10 use triangular fallbacks (low confidence) | Medium | Accepted — best available given data; flag for future data collection |
| 4 | `/hw/human_review` extreme variability (CV=1.16, range 0.3–185s) with N=15 | Low | Accepted — reflects genuine human variability |
| 5 | Arrival process based on only 12 bursts (N=11 gaps) | Medium | Accepted — empirical quantiles preserve observed structure |

---

## 8. Verification Checklist

- [x] All distributions have `source` set to `fit_activity_durations` (activities) or `extract_inter_arrival_times` (arrivals)
- [x] All distributions have `n` set to the sample size
- [x] All parametric fits pass the gate (N≥30, mean within 15%, std within 25%, p99≤2×max, KS p>0.05)
- [x] All N<30 activities use fallbacks (empirical_quantiles or triang)
- [x] No distribution replaced by its mean — variability preserved
- [x] `/ov/burn` uses observed mean ~31s (not planned 222s)
- [x] `/hbw/unload` 0.03s outlier excluded
- [x] Failure cases excluded from duration estimation
- [x] All distributions bounded at non-negative values (loc ≥ 0 for all parametric fits)
- [x] No observed case IDs or timestamps in spec (no trace replay)

---

**Conclusion**: The simulation spec `activities` and `arrivals` sections are **confirmed correct**. All 21 activity distributions and the arrival process parameters satisfy the fitting gate criteria. Four parametric fits pass the gate; 17 activities use appropriate fallbacks (empirical quantiles or triangular) due to N < 30. No corrections were required.
