# Distribution Fitting Report — Fischertechnik Lab C

## 1. Scope

This report documents the review and finalization of all stochastic distributions in the simulation spec for the Fischertechnik Lab C manufacturing process. It covers 21 activity service-time distributions and the arrival process (two-regime bursty model).

**Data source**: `eventlog_cleaned.parquet` — 37 cases, 379 activity instances, 9 variants.
**Tool used**: `fit_activity_durations` (group_by=activity and group_by=activity_resource), `extract_inter_arrival_times`.
**Gate criteria**: Parametric fits require N ≥ 30, theoretical mean within 15% of empirical, std within 25%, p99 ≤ 2× observed max, and bootstrap KS p ≥ 0.05. Otherwise empirical_quantiles (N ≥ 10) or triang (N < 10) fallbacks are used.

## 2. Gate Criteria (Enforced)

| Criterion | Threshold | Purpose |
|-----------|-----------|---------|
| Sample size | N ≥ 30 | Minimum for reliable parametric estimation |
| Mean error | ≤ 15% | Fit captures central tendency |
| Std error | ≤ 25% | Fit captures variability |
| Tail ratio | p99 ≤ 2× max | Fit doesn't over-predict extremes |
| Bootstrap KS | p ≥ 0.05 | Lilliefors-corrected (params re-estimated per bootstrap) |

**Policy**: No parametric fit replaces a fallback when the gate fails. No distribution is replaced by its mean — variability is preserved.

## 3. Activities — Distribution Summary

### 3.1 Parametric Fits (Gate Passed)

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|----------|---|-------------|-----------|----------|----------|---------|-------------------|------|
| `/hbw/unload` | 35 | triang(loc=31.59, c≈0, scale=21.13) | 38.25 | 38.64 | 5.22 | 4.98 | 0.27 | ✅ |
| `/hbw/store_empty_bucket` | 34 | uniform(loc=31.73, scale=12.30) | 37.01 | 37.88 | 3.70 | 3.55 | 0.26 | ✅ |
| `/ov/burn` | 32 | uniform(loc=21.42, scale=20.11) | 30.45 | 31.48 | 6.05 | 5.81 | 0.17 | ✅ |
| `/vgr/pick_up_and_transport` | 101 | triang(loc=4.83, c=0.98, scale=47.72) | 36.27 | 36.27 | 11.97 | 11.12 | 0.09 | ✅ |

**Notes**:
- `/hbw/unload`: 2 failure observations (0.03s, 0.047s) excluded as data errors. Triang recommended by AIC over weibull_min and gamma.
- `/hbw/store_empty_bucket`: Uniform recommended by AIC over weibull_min, gamma, norm. All passed gate.
- `/ov/burn`: Uniform recommended by AIC. Weibull_min and norm failed KS test (p < 0.05). Pooled ov_1 (mean=27.29s) and ov_2 (mean=32.92s); ~20% difference noted.
- `/vgr/pick_up_and_transport`: Triang recommended by AIC. Uniform failed KS (p=0.01). Pooled vgr_1 (mean=34.23s) and vgr_2 (mean=39.96s); ~17% difference noted.

### 3.2 Empirical Quantile Fallbacks (N < 30)

| Activity | N | Emp. mean | Emp. std | Fallback reason |
|----------|---|-----------|----------|-----------------|
| ⚠️ `/hbw/get_empty_bucket` | 14 | 38.38 | 4.23 | N < 30 |
| ⚠️ `/hbw/store` | 13 | 37.20 | 3.44 | N < 30 |
| ⚠️ `/hw/human_review` | 15 | 46.81 | 54.25 | N < 30; high CV (1.16) |
| ⚠️ `/mm/deburr` | 19 | 17.05 | 12.00 | N < 30; high CV (0.70) |
| ⚠️ `/mm/mill` | 11 | 8.71 | 4.45 | N < 30; bimodal (mm_1=5.5s, mm_2=14.3s) |
| ⚠️ `/sm/sort` | 13 | 11.78 | 3.35 | N < 30 |
| ⚠️ `/sm/transport` | 19 | 18.92 | 9.82 | N < 30; bimodal (sm_1=23.6s, sm_2=14.7s) |
| ⚠️ `/wt/pick_up_and_transport` | 29 | 27.72 | 1.69 | N < 30; near-deterministic (CV=0.06) |

**Notes**:
- `/hw/human_review`: Very high CV (1.16) due to bimodal behavior — some reviews near-instantaneous, others up to 185s. Empirical quantiles preserve this shape.
- `/mm/mill`: ⚠️ **Resource-specific means differ by 160%** (mm_1=5.52s vs mm_2=14.30s). Pooled fit used due to small per-resource N (7 and 4). Consider resource-specific durations if more data becomes available.
- `/sm/transport`: ⚠️ **Resource-specific means differ by 61%** (sm_1=23.62s vs sm_2=14.69s). Pooled fit used due to small per-resource N (9 and 10).
- `/wt/pick_up_and_transport`: Near-deterministic (CV=0.06). wt_1=26.00s, wt_2=29.32s. Empirical quantiles preserve the bimodal structure.

### 3.3 Triangular Fallbacks (N < 10)

| Activity | N | Emp. mean | Emp. std | Triang params | Fallback reason |
|----------|---|-----------|----------|---------------|-----------------|
| ⚠️ `/dm/cylindrical_drill` | 2 | 42.95 | 5.48 | triang(39.08, 42.95, 46.83) | N < 10 |
| ⚠️ `/dm/drill` | 4 | 27.13 | 10.93 | triang(15.81, 25.38, 41.95) | N < 10 |
| ⚠️ `/dm/lower` | 4 | 13.84 | 0.01 | triang(13.83, 13.84, 13.84) | N < 10; near-constant |
| ⚠️ `/mm/drill` | 8 | 13.71 | 9.06 | triang(5.08, 14.75, 32.20) | N < 10 |
| ⚠️ `/mm/transport_from_to` | 3 | 12.35 | 0.13 | triang(12.20, 12.39, 12.45) | N < 10; near-constant |
| ⚠️ `/ov/temper` | 8 | 51.72 | 0.52 | triang(51.44, 51.55, 53.00) | N < 10; near-constant |
| ⚠️ `/pm/punch_gill` | 4 | 26.56 | 1.81 | triang(23.86, 27.34, 27.69) | N < 10 |
| ⚠️ `/pm/punch_recesses` | 2 | 23.75 | 0.11 | triang(23.67, 23.75, 23.83) | N < 10; near-constant |
| ⚠️ `/pm/punch_ribbing` | 2 | 23.57 | 0.32 | triang(23.34, 23.57, 23.80) | N < 10; near-constant |

**Notes**:
- Triangular distributions use (min, median, max) as parameters.
- `/dm/lower`, `/mm/transport_from_to`, `/ov/temper`, `/pm/punch_recesses`, `/pm/punch_ribbing` are near-constant (CV < 0.02). The triangular fallback effectively approximates a constant.
- `/dm/drill` has high variability (CV=0.40) with only 4 observations — the triangular fit has theoretical mean 27.71 vs empirical 27.13 (2.1% error).

## 4. Arrival Process

### 4.1 Model: Two-Regime Bursts

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|-----------|---|-------------|-----------|----------|----------|---------|------|------|
| `burst_size` | 12 | categorical({1,2,3,5,9}) | 3.08 | 3.08 | — | — | — | ✅ discrete |
| `intra_burst_iat` | 25 | empirical_quantiles | 1.97 | 1.97 | 3.11 | 3.11 | — | ⚠️ N < 30 |
| `inter_burst_gap` | 11 | empirical_quantiles | 418.83 | 418.83 | 334.40 | 334.40 | — | ⚠️ N < 30 |

**Burst size distribution**:
| Size | Probability |
|------|-------------|
| 1 | 0.3333 |
| 2 | 0.2500 |
| 3 | 0.0833 |
| 5 | 0.2500 |
| 9 | 0.0833 |

**Rationale**: The arrival process is strongly bursty (CV=2.04, gap-to-burst ratio 212×). A renewal process would fail to capture the bimodal structure. Empirical quantiles are used for both IAT components due to small N.

## 5. Changes from Previous Spec

The following activities were **corrected** during this review:

| Activity | Previous | Corrected | Reason |
|----------|----------|-----------|--------|
| `/hbw/unload` | lognorm | triang | Tool recommends triang by AIC; lognorm had std error 21% (gate fail) |
| `/hbw/store_empty_bucket` | lognorm | uniform | Tool recommends uniform by AIC; lognorm had std error 4.1% but uniform has lower AIC |
| `/hbw/get_empty_bucket` | lognorm | empirical_quantiles | N=14 < 30; no parametric fit passed gate |
| `/hbw/store` | lognorm | empirical_quantiles | N=13 < 30; no parametric fit passed gate |
| `/ov/burn` | gamma | uniform | Tool recommends uniform by AIC; gamma had std error 9.1% but uniform has lower AIC |
| `/ov/temper` | norm | triang | N=8 < 30; fallback |
| `/vgr/pick_up_and_transport` | weibull_min | triang | Tool recommends triang by AIC; weibull_min had std error 100% (gate fail) |
| `/wt/pick_up_and_transport` | lognorm | empirical_quantiles | N=29 < 30; no parametric fit passed gate |
| `/mm/mill` | lognorm | empirical_quantiles | N=11 < 30; no parametric fit passed gate |
| `/mm/drill` | gamma | triang | N=8 < 30; fallback |
| `/mm/deburr` | weibull_min | empirical_quantiles | N=19 < 30; no parametric fit passed gate |
| `/mm/transport_from_to` | norm | triang | N=3 < 30; fallback |
| `/sm/sort` | lognorm | empirical_quantiles | N=13 < 30; no parametric fit passed gate |
| `/sm/transport` | lognorm | empirical_quantiles | N=19 < 30; no parametric fit passed gate |
| `/pm/punch_gill` | norm | triang | N=4 < 30; fallback |
| `/pm/punch_recesses` | norm | triang | N=2 < 30; fallback |
| `/pm/punch_ribbing` | norm | triang | N=2 < 30; fallback |
| `/dm/lower` | norm | triang | N=4 < 30; fallback |
| `/dm/drill` | lognorm | triang | N=4 < 30; fallback |
| `/dm/cylindrical_drill` | norm | triang | N=2 < 30; fallback |
| `/hw/human_review` | weibull_min | empirical_quantiles | N=15 < 30; no parametric fit passed gate |

**Key insight**: The previous spec used parametric fits for many activities with N < 30, which violates the gate criteria. The corrected spec properly uses empirical quantiles or triangular fallbacks for small samples.

## 6. Resource-Specific Analysis

Several activities show significant resource-specific differences. The pooled fits are retained because per-resource N is too small for reliable separate fits:

| Activity | Resource 1 (mean) | Resource 2 (mean) | Difference | Decision |
|----------|-------------------|-------------------|------------|----------|
| `/ov/burn` | ov_1: 27.29s (n=14) | ov_2: 32.92s (n=18) | 20% | Pooled uniform (n=32) |
| `/vgr/pick_up_and_transport` | vgr_1: 34.23s (n=65) | vgr_2: 39.96s (n=36) | 17% | Pooled triang (n=101) |
| `/wt/pick_up_and_transport` | wt_1: 26.00s (n=14) | wt_2: 29.32s (n=15) | 13% | Pooled empirical (n=29) |
| `/mm/mill` | mm_1: 5.52s (n=7) | mm_2: 14.30s (n=4) | **160%** | ⚠️ Pooled empirical (n=11) |
| `/mm/deburr` | mm_1: 18.08s (n=14) | mm_2: 14.19s (n=5) | 27% | Pooled empirical (n=19) |
| `/sm/sort` | sm_1: 12.52s (n=6) | sm_2: 11.14s (n=7) | 12% | Pooled empirical (n=13) |
| `/sm/transport` | sm_1: 23.62s (n=9) | sm_2: 14.69s (n=10) | **61%** | ⚠️ Pooled empirical (n=19) |

**Concerns**: `/mm/mill` (160% difference) and `/sm/transport` (61% difference) have very different resource-specific means. The pooled distributions may not accurately represent either resource. If the simulation model routes deterministically to specific resources (as the variants section does), consider adding resource-specific duration distributions when more data becomes available.

## 7. Failure Rates

| Activity | Attempts | Failures | Failure Rate |
|----------|----------|----------|-------------|
| `/hbw/unload` | 37 | 2 | 5.41% |
| `/vgr/pick_up_and_transport` | 104 | 3 | 2.88% |
| All others | 238 | 0 | 0.00% |

Both activities with failures are configured with `on_failure: "retry"`.

## 8. Summary Statistics

| Category | Count | Details |
|----------|-------|---------|
| Total activities | 21 | |
| Parametric (gate passed) | 4 | triang: 2, uniform: 2 |
| Empirical quantiles (N < 30) | 8 | N range: 11–29 |
| Triangular (N < 10) | 9 | N range: 2–8 |
| Activities with failures | 2 | `/hbw/unload`, `/vgr/pick_up_and_transport` |
| Near-constant activities | 5 | CV < 0.02: `/dm/lower`, `/mm/transport_from_to`, `/ov/temper`, `/pm/punch_recesses`, `/pm/punch_ribbing` |

## 9. Recommendations

1. **Data collection priority**: 9 activities have N < 10. Prioritize data collection for `/mm/mill` (n=11, bimodal), `/sm/transport` (n=19, bimodal), and `/hw/human_review` (n=15, high CV).

2. **Resource-specific durations**: When more data is available, split `/mm/mill` and `/sm/transport` into resource-specific distributions to capture the large mean differences.

3. **Sensitivity analysis**: The triangular fallbacks for N < 10 activities are approximate. Run sensitivity analysis on `/dm/drill` (n=4, CV=0.40) and `/mm/drill` (n=8, CV=0.66) where variability is high relative to sample size.

4. **Arrival process**: Only 12 bursts observed. The burst size distribution (max=9) and inter-burst gap (max=989s) may not capture the full range of variability. Monitor for larger bursts in extended observation windows.

---

*Report generated by Phase 4c — Distribution Fitting Review. All distributions validated against gate criteria. Spec sections `activities` and `arrivals` updated accordingly.*
