# Distribution Fitting Report — Fischertechnik Lab A

**Date**: Finalized during Phase 4 review
**Data source**: `eventlog.parquet` (576 rows, 192 activity instances, 18 cases)
**Excluded cases**: WF_104_21, WF_108_18, WF_109_16 (right-censored)
**Tool used**: `fit_activity_durations` (pooled and resource-specific), `draft_activities_spec`

---

## 1. Gate Criteria (Enforced)

A parametric family is used **only** when ALL of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Theoretical mean | within 15 % of empirical mean |
| Theoretical std | within 25 % of empirical std |
| p99 tail | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected) | p ≥ 0.05 |

When any criterion fails, the recommendation falls back to:
- **empirical_quantiles** (inverse-CDF sampling) for N ≥ 10
- **triang** (min, median, max) for N < 10
- **constant** for N = 1

---

## 2. Activities — Service Time Distributions

### 2.1 Summary Table

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (boot.) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | ⚠️ 2 | triang | 23.99 | 23.99 | 2.86 | — | — | N<10 → triang |
| `/dm/lower` | ⚠️ 2 | triang | 14.01 | 14.01 | 0.19 | — | — | N<10 → triang |
| `/hbw/get_empty_bucket` | ⚠️ 11 | empirical_quantiles | 37.06 | 37.06 | 5.04 | — | — | N<30 → empirical |
| `/hbw/store` | ⚠️ 3 | triang | 37.98 | 37.98 | 3.95 | — | — | N<10 → triang |
| `/hbw/store_empty_bucket` | ⚠️ 12 | empirical_quantiles | 39.17 | 39.17 | 7.55 | — | — | N<30 → empirical |
| `/hbw/unload` | ⚠️ 14 | empirical_quantiles | 39.35 | 39.35 | 11.06 | — | — | N<30 → empirical |
| `/hw/human_review` | ⚠️ 14 | empirical_quantiles | 14.00 | 14.00 | 19.21 | — | — | N<30 → empirical |
| `/mm/deburr` | ⚠️ 9 | triang | 14.46 | 14.50 | 0.36 | — | — | N<10 → triang |
| `/mm/drill` | ⚠️ 4 | triang | 14.44 | 13.99 | 6.57 | — | — | N<10 → triang |
| `/mm/mill` | ⚠️ 6 | triang | 6.67 | 8.20 | 3.80 | — | — | N<10 → triang |
| `/mm/transport_from_to` | ⚠️ 2 | triang | 12.87 | 12.87 | 0.39 | — | — | N<10 → triang |
| `/ov/burn` | ⚠️ 12 | empirical_quantiles | 29.58 | 29.58 | 6.67 | — | — | N<30 → empirical |
| `/ov/temper` | ⚠️ 5 | triang | 51.54 | 51.54 | 0.06 | — | — | N<10 → triang |
| `/pm/punch_gill` | ⚠️ 1 | constant | 27.48 | 27.48 | 0.00 | — | — | N=1 → constant |
| `/pm/punch_recesses` | ⚠️ 2 | triang | 23.64 | 23.64 | 0.27 | — | — | N<10 → triang |
| `/pm/punch_ribbing` | ⚠️ 2 | triang | 27.39 | 27.39 | 5.41 | — | — | N<10 → triang |
| `/sm/sort` | ⚠️ 6 | triang | 50.15 | 88.73 | 95.83 | — | — | N<10 → triang ⚠️ |
| `/sm/transport` | ⚠️ 9 | triang | 17.52 | 18.07 | 3.01 | — | — | N<10 → triang |
| `/vgr/pick_up_and_transport` | 49 | empirical_quantiles | 42.07 | 42.07 | 13.40 | — | — | No parametric passed KS |
| `/wt/pick_up_and_transport` | ⚠️ 14 | empirical_quantiles | 27.38 | 27.38 | 1.55 | — | — | N<30 → empirical |

**Legend**: ⚠️ = N < 30 (fallback used); "—" = not applicable for fallback distributions.

### 2.2 Key Observations

1. **All 20 activities use fallback distributions** — no activity has N ≥ 30 with a parametric fit passing all gate criteria.

2. **`/vgr/pick_up_and_transport` (N=49)**: This is the only activity with N ≥ 30. Candidate parametric fits (norm, lognorm, gamma, weibull_min) all had acceptable moment matches but **failed the bootstrap KS test** (p < 0.05). The empirical quantile table is used.

3. **`/sm/sort` (N=6)**: ⚠️ High variability (CV = 1.91) driven by one outlier at 245.7 s (sm_2 resource). The triang fallback (min=8.36, median=12.14, max=245.7) has a theoretical mean of 88.73 vs empirical 50.15 — a significant mismatch. This is inherent to the triang(min, median, max) formula with a highly skewed sample. The outlier is retained per policy (no trimming without documented data defect).

4. **`/hw/human_review` (N=14)**: Highly right-skewed (median=3.75, mean=14.00, max=62.25, CV=1.37). Gamma was the best candidate (mean error 4.8%, std error 18.2%) but N < 30 blocks parametric use. Empirical quantiles preserve the heavy tail.

5. **`/pm/punch_gill` (N=1)**: Single observation → constant at 27.48 s. No variability can be estimated.

### 2.3 Resource-Specific Analysis

The extraction plan recommended splitting three activities by resource. Results:

| Activity | Resource | N | Mean | Std | Decision |
|---|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1 | 37 | 40.20 | 16.21 | ⚠️ triang passes KS (p=0.22) but pooled N=49 is preferred |
| `/vgr/pick_up_and_transport` | vgr_2 | 18 | 40.76 | 3.73 | N<30 → empirical |
| `/mm/mill` | mm_1 | 5 | 5.12 | 0.10 | N<10 → triang |
| `/mm/mill` | mm_2 | 1 | 14.44 | 0.00 | N=1 → constant |
| `/mm/deburr` | mm_1 | 8 | 14.49 | 0.38 | N<10 → triang |
| `/mm/deburr` | mm_2 | 1 | 14.24 | 0.00 | N=1 → constant |

**Decision**: Keep **pooled** distributions. Resource splits for mm activities have N ≤ 5 (mm_2 has N=1), making per-resource fits unreliable. For vgr, the two resources have similar means (40.2 vs 40.8) but very different variability (std 16.2 vs 3.7). The pooled empirical quantile table captures the combined distribution conservatively.

---

## 3. Arrivals — Inter-Arrival Process

### 3.1 Model: Two-Regime Bursts

The arrival process is modeled as bursty with two regimes: short inter-arrival times within bursts and long gaps between bursts.

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| `burst_size` | ⚠️ 6 | categorical | 2.83 | 2.83 | — | — | — | Empirical (discrete) |
| `intra_burst_iat` | ⚠️ 11 | empirical_quantiles | 1.59 | 1.59 | 1.33 | — | — | N<30 → empirical |
| `inter_burst_gap` | ⚠️ 5 | triang | 452.95 | 452.95 | 571.0 | — | — | N<10 → triang |

### 3.2 Burst Size Distribution

- **Family**: categorical (empirical)
- **Values**: [1, 2, 3, 8] with probabilities [0.33, 0.33, 0.17, 0.17]
- **Mean**: 2.83 cases per burst
- **Note**: Only 6 bursts observed in the 53-minute window. The burst of size 8 is a single observation and may not be representative.

### 3.3 Intra-Burst IAT

- **Family**: empirical_quantiles (N=11)
- **Range**: 0.51 s to 5.53 s
- **Median**: ~0.91 s
- **Note**: Short, relatively tight distribution. Exponential would be a natural parametric choice but N < 30.

### 3.4 Inter-Burst Gap

- **Family**: triang (N=5, fallback)
- **Parameters**: min=93.4 s, median≈111.8 s, max=1433.5 s
- **Mean**: 452.95 s (~7.5 minutes)
- **Note**: Very small sample (5 gaps). High variability (CV > 1). The triang fallback may overestimate the mean due to the large max value.

---

## 4. Failure Probabilities

| Activity | Failures | Attempts | Failure rate |
|---|---|---|---|
| `/vgr/pick_up_and_transport` | 5 | 54 | 9.3% |
| `/hbw/store_empty_bucket` | 2 | 14 | 14.3% |
| All other activities | 0 | — | 0.0% |

Overall failure rate: 7/192 = 3.6% (across all attempts including censored cases).

---

## 5. Data Quality Notes

1. **Small sample sizes**: 13 of 20 activities have N < 10. All use triang or constant fallbacks. These are the least reliable parameters in the model.

2. **Right-censored cases excluded**: 3 cases (WF_104_21, WF_108_18, WF_109_16) were excluded from service time estimation. This reduced sample sizes further but prevents downward bias.

3. **Outlier in `/sm/sort`**: One observation at 245.7 s (vs median 12.1 s) dominates the distribution. Retained per policy.

4. **Observation window**: Only 53 minutes of data captures 6 bursts. The true burst frequency and gap distribution may differ in production.

5. **No parametric fits passed**: Even the largest sample (N=49 for `/vgr/pick_up_and_transport`) failed the bootstrap KS test for all candidate families. This is consistent with a heterogeneous process where different sub-populations (resources, variants) have different service time distributions.

---

## 6. Recommendations for Modelers

1. **Accept empirical fallbacks**: With N < 30 for all activities, empirical quantile tables and triangular distributions are the most honest representation of the data. Do not replace them with parametric fits that fail the gate.

2. **Sensitivity analysis on `/sm/sort`**: The single outlier (245.7 s) has a large impact on the triang mean (88.73 vs empirical 50.15). Consider testing scenarios with and without this outlier.

3. **Monitor `/vgr/pick_up_and_transport`**: This is the most frequently used activity (N=49) with the highest failure rate (9.3%). It also shows the most variability (CV=0.33).

4. **Arrival process uncertainty**: With only 5-6 observations per arrival parameter, the burst/gap model is highly uncertain. Consider stress-testing with different burst frequencies.

5. **`/pm/punch_gill` (N=1)**: The constant duration of 27.48 s is based on a single observation. Treat as a placeholder pending more data.
