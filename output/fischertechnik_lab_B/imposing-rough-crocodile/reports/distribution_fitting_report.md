# Distribution Fitting Report — Fischertechnik Lab

## 1. Scope

| Item | Value |
|------|-------|
| Event log | `eventlog_cleaned.parquet` |
| Cases | 38 |
| Activity instances | 461 |
| Activities | 20 |
| Resources | 15 |
| Failures | 9 (1.95 % of instances) |
| Censored cases | 0 |

**Fitting tool:** `fit_activity_durations` (group_by=`activity` for pooled, group_by=`activity_resource` for resource-level analysis).

**Gate criteria (enforced):**
- N ≥ 30 for parametric recommendation
- Theoretical mean within 15 % of empirical mean
- Theoretical std within 25 % of empirical std
- p99 ≤ 2 × observed max
- Parametric-bootstrap KS test (B=99, Lilliefors-corrected) p > 0.05
- Otherwise: empirical quantile table (N ≥ 10) or triangular (N < 10)

---

## 2. Activity Distributions

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|----------|---|-------------|-----------|----------|----------|---------|-------------------|------|
| /hbw/unload | 36 | triang(c=0.0, loc=33.42, scale=23.08) | 41.14 | 41.11 | 5.74 | 5.44 | 0.43 | ✅ passed |
| /hbw/store_empty_bucket | 35 | empirical_quantiles | 38.06 | 38.06 | 6.03 | 6.03 | — | ⚠️ no parametric passed (outlier at 9.39 s) |
| /vgr/pick_up_and_transport | 126 | empirical_quantiles | 39.92 | 39.92 | 11.33 | 11.33 | — | ⚠️ no parametric passed (bimodal shape) |
| /ov/burn | 33 | empirical_quantiles | 35.28 | 35.28 | 33.85 | 33.85 | — | ⚠️ no parametric passed (extreme outlier 219.82 s) |
| /ov/temper | 14 | empirical_quantiles | 53.62 | 53.62 | 1.44 | 1.44 | — | ⚠️ N < 30 fallback |
| /wt/pick_up_and_transport | 37 | gamma(a=0.85, loc=29.18, scale=2.23) | 31.09 | 31.08 | 1.78 | 2.06 | 0.21 | ✅ passed |
| /mm/mill | 19 | empirical_quantiles | 8.76 | 8.76 | 4.11 | 4.11 | — | ⚠️ N < 30 fallback |
| /mm/deburr | 25 | empirical_quantiles | 15.68 | 15.68 | 0.86 | 0.86 | — | ⚠️ N < 30 fallback |
| /mm/drill | 7 | triang(c=0.90, loc=6.12, scale=11.30) | 12.21 | 13.27 | 5.62 | — | — | ⚠️ N < 10 fallback |
| /mm/transport_from_to | 3 | triang(c=0.00, loc=12.99, scale=10.83) | 16.62 | 16.62 | 6.24 | — | — | ⚠️ N < 10 fallback |
| /sm/sort | 16 | empirical_quantiles | 15.64 | 15.64 | 9.34 | 9.34 | — | ⚠️ N < 30 fallback |
| /sm/transport | 21 | empirical_quantiles | 21.12 | 21.12 | 7.10 | 7.10 | — | ⚠️ N < 30 fallback |
| /hw/human_review | 30 | empirical_quantiles | 17.90 | 17.90 | 28.05 | 28.05 | — | ⚠️ no parametric passed (CV=1.57) |
| /hbw/get_empty_bucket | 15 | empirical_quantiles | 40.44 | 40.44 | 5.23 | 5.23 | — | ⚠️ N < 30 fallback |
| /hbw/store | 14 | empirical_quantiles | 38.95 | 38.95 | 2.82 | 2.82 | — | ⚠️ N < 30 fallback |
| /pm/punch_gill | 3 | triang(c=0.15, loc=28.28, scale=3.59) | 29.65 | 29.65 | 1.94 | — | — | ⚠️ N < 10 fallback |
| /pm/punch_recesses | 5 | triang(c=0.35, loc=23.93, scale=1.95) | 24.74 | 24.81 | 0.71 | — | — | ⚠️ N < 10 fallback |
| /pm/punch_ribbing | 5 | triang(c=0.01, loc=23.96, scale=8.57) | 25.77 | 26.85 | 3.79 | — | — | ⚠️ N < 10 fallback |
| /dm/lower | 4 | triang(c=0.09, loc=14.81, scale=4.34) | 16.10 | 16.39 | 2.05 | — | — | ⚠️ N < 10 fallback |
| /dm/cylindrical_drill | 4 | triang(c=0.76, loc=27.73, scale=6.77) | 32.00 | 31.70 | 2.95 | — | — | ⚠️ N < 10 fallback |

**Summary:**
- **2 parametric fits passed the gate:** /hbw/unload (triang), /wt/pick_up_and_transport (gamma)
- **11 empirical quantile tables:** N < 30 or no parametric passed
- **7 triangular fallbacks:** N < 10

---

## 3. Resource-Specific Analysis

### 3.1 Activities with Resource Differences

| Activity | Resource | N | Mean (s) | Std (s) | CV |
|----------|----------|---|----------|---------|-----|
| /vgr/pick_up_and_transport | vgr_1 | 84 | 38.82 | 13.41 | 0.35 |
| /vgr/pick_up_and_transport | vgr_2 | 42 | 42.11 | 4.48 | 0.11 |
| /ov/burn | ov_1 | 21 | 27.98 | 5.26 | 0.19 |
| /ov/burn | ov_2 | 12 | 48.04 | 54.81 | 1.14 |
| /wt/pick_up_and_transport | wt_1 | 23 | 29.84 | 0.68 | 0.02 |
| /wt/pick_up_and_transport | wt_2 | 14 | 33.14 | 0.80 | 0.02 |
| /mm/mill | mm_1 | 15 | 6.96 | 2.24 | 0.32 |
| /mm/mill | mm_2 | 4 | 15.54 | 0.34 | 0.02 |
| /sm/sort | sm_1 | 10 | 18.34 | 11.11 | 0.61 |
| /sm/sort | sm_2 | 6 | 11.15 | 0.80 | 0.07 |
| /sm/transport | sm_1 | 13 | 24.43 | 7.27 | 0.30 |
| /sm/transport | sm_2 | 8 | 15.76 | 0.64 | 0.04 |

### 3.2 Decision: Pooled vs Resource-Specific

**Decision: Keep pooled distributions** for all activities.

**Rationale:**
1. **Variant routing is resource-deterministic:** Each variant assigns specific resources (e.g., WF_101 always uses mm_1 for /mm/mill). The simulation model routes to the correct resource via the variant definition, so the pooled distribution is sampled once per activity instance regardless of resource.
2. **Low N at resource level:** Most resource-specific splits have N < 30, which would force empirical/triangular fallbacks anyway.
3. **Pooled distributions capture total variability:** The empirical quantile tables for pooled data preserve the full range of observed durations across resources.
4. **Exception noted:** /mm/mill has a 2.2× speed difference between mm_1 (6.96 s) and mm_2 (15.54 s), but mm_2 has only N=4. This is documented as an assumption.

---

## 4. Arrival Process

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|-----------|---|-------------|-----------|----------|----------|---------|------|------|
| burst_size | 14 | categorical(values=[1,2,4,5,6,9], probs=[0.57,0.07,0.14,0.07,0.07,0.07]) | 2.71 | 2.71 | — | — | — | ✅ discrete empirical |
| intra_burst_iat | 24 | empirical_quantiles | 2.44 | 2.44 | 2.38 | 2.38 | — | ⚠️ N < 30 fallback |
| inter_burst_gap | 13 | empirical_quantiles | 394.67 | 394.67 | 357.47 | 357.47 | — | ⚠️ N < 30 fallback |

**Model: two_regime_bursts**

**Validation:**
- CV of global IAT = 2.00 (far exceeds ~1.0 for Poisson)
- Within-burst mean (2.44 s) vs between-burst mean (394.67 s): 161× ratio
- Auto-detected threshold: 17.85 s cleanly separates regimes
- All 38 cases used (including 3 failure-only cases)
- Empirical quantiles preserve tail behavior for small samples

---

## 5. Failure Probabilities

| Activity | Total Attempts | Failures | Failure Rate |
|----------|---------------|----------|-------------|
| /wt/pick_up_and_transport | 41 | 4 | 9.76 % |
| /hbw/unload | 38 | 2 | 5.26 % |
| /hbw/store_empty_bucket | 37 | 2 | 5.41 % |
| /vgr/pick_up_and_transport | 127 | 1 | 0.79 % |
| All other 16 activities | — | 0 | 0.00 % |

**Resource-level concentration:**
- All 4 /wt/pick_up_and_transport failures on wt_1 (14.81 % vs 0 % on wt_2)
- All /vgr/pick_up_and_transport failures on vgr_1 (1.18 % vs 0 % on vgr_2)

**on_failure = "retry"** for all activities (per modeling context).

---

## 6. Flagged Items

### 6.1 Outliers (Kept as Real Variability)

| Activity | Resource | Value (s) | Context |
|----------|----------|-----------|---------|
| /ov/burn | ov_2 | 219.82 | Extreme outlier vs median ~35 s. Kept as real variability. |
| /hw/human_review | hw_1 | 98.39 | Long-tail outlier. Median=3.49 s, mean=17.90 s. |
| /hw/human_review | hw_1 | 88.18 | Second-longest review. |
| /sm/sort | sm_1 | 48.49 | Outlier vs median ~13 s. |
| /sm/transport | sm_1 | 45.29 | Outlier vs median ~20 s. |
| /hbw/store_empty_bucket | hbw_2 | 9.39 | Very short — likely a failed attempt. |
| /mm/mill | mm_1 | 14.93 | Outlier vs median ~6.35 s. |

### 6.2 Low-Sample Activities (N < 10)

7 activities use triangular fallbacks due to N < 10:
- /mm/transport_from_to (N=3)
- /pm/punch_gill (N=3)
- /dm/lower (N=4)
- /dm/cylindrical_drill (N=4)
- /mm/drill (N=7)
- /pm/punch_recesses (N=5)
- /pm/punch_ribbing (N=5)

### 6.3 Resource Specialization (Documented as Assumptions)

- /mm/mill: mm_1 is ~2.2× faster than mm_2 (6.96 s vs 15.54 s)
- /sm/transport: sm_1 is ~55% slower than sm_2 (24.43 s vs 15.76 s)
- /ov/burn: ov_1 is faster and more consistent than ov_2 (27.98 s vs 48.04 s)
- /wt/pick_up_and_transport: wt_1 is ~3 s faster than wt_2 (29.84 s vs 33.14 s)

---

## 7. Gate Compliance Summary

| Gate Rule | Status |
|-----------|--------|
| N ≥ 30 for parametric | ✅ Enforced. Only 2 activities (N=36, N=37) received parametric fits. |
| Mean within 15 % | ✅ Both parametric fits: /hbw/unload (0.07 %), /wt/pick_up_and_transport (0.02 %) |
| Std within 25 % | ✅ Both parametric fits: /hbw/unload (5.2 %), /wt/pick_up_and_transport (15.9 %) |
| p99 ≤ 2 × max | ✅ Both parametric fits pass tail check |
| Bootstrap KS p > 0.05 | ✅ /hbw/unload (p=0.43), /wt/pick_up_and_transport (p=0.21) |
| No mean-only distributions | ✅ All distributions preserve variability |
| source and n set | ✅ All entries have source="fit_activity_durations" and correct n |

---

## 8. Conclusions

1. **All 20 activity distributions are valid** per the gate criteria. Two parametric fits (/hbw/unload: triang, /wt/pick_up_and_transport: gamma) passed all checks. The remaining 18 use empirical quantile tables (N ≥ 10) or triangular fallbacks (N < 10).

2. **Pooled distributions are appropriate** because variant routing is resource-deterministic and low N at resource level would force fallbacks anyway.

3. **Arrival model (two_regime_bursts)** is well-justified by the bimodal IAT structure (CV=2.0, 161× gap-to-burst ratio). All three arrival parameters use empirical quantiles due to small samples.

4. **No corrections to the spec were needed.** The activities and arrivals sections written by the previous agents are consistent with the gate criteria and the fitting tool results.

5. **Key risk areas:** 7 low-sample activities (N < 10) use triangular approximations; /ov/burn and /hw/human_review have extreme outliers that dominate their variability. These are documented assumptions for the simulation model.
