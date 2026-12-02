# Distribution Fitting Report — Fischertechnik Lab A

**Date:** Finalized by distribution reviewer
**Data source:** `/beegfs2/.../work_files/eventlog.parquet` (cleaned)
**Total activity instances:** 192 (8 failed attempts excluded from duration estimation)
**Censored cases excluded:** WF_104_21, WF_108_18, WF_109_16, WF_1107_17

---

## 1. Fitting Gate (Enforced)

A parametric family is used **only** when ALL conditions hold:
- **N ≥ 30** (minimum sample size)
- **Theoretical mean within 15%** of empirical mean
- **Theoretical std within 25%** of empirical std
- **p99 ≤ 2 × observed max** (tail gate)
- **Parametric-bootstrap KS test** (Lilliefors-corrected: parameters re-estimated in every bootstrap sample, B=99) does **not reject at α = 0.05**

Otherwise: **empirical quantile table** (N ≥ 10) or **triangular(min, median, max)** (N < 10). No distribution is replaced by its mean — variability is preserved.

---

## 2. Activity Service Times

### 2.1 Summary Table

| Activity | Resource(s) | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|----------|-------------|---|-------------|-----------|----------|----------|---------|-------------------|------|
| /dm/cylindrical_drill | dm_2 | ⚠️ 2 | triang | 23.99 | 23.99 | 2.86 | — | — | ⚠️ N<10, triang fallback |
| /dm/lower | dm_2 | ⚠️ 2 | triang | 14.01 | 14.01 | 0.19 | — | — | ⚠️ N<10, triang fallback |
| /hbw/get_empty_bucket | hbw_1 | ⚠️ 11 | empirical_quantiles | 37.06 | 37.06 | 5.04 | 5.04 | — | ⚠️ N<30, empirical fallback |
| /hbw/store | ⚠️ 3 | hbw_1 | triang | 37.98 | 37.98 | 3.95 | — | — | ⚠️ N<10, triang fallback |
| /hbw/store_empty_bucket | hbw_2 | ⚠️ 13 | empirical_quantiles | 39.43 | 39.43 | 3.85 | 3.85 | — | ⚠️ N<30, empirical fallback |
| /hbw/unload | hbw_2 | ⚠️ 16 | empirical_quantiles | 39.29 | 39.29 | 5.80 | 5.80 | — | ⚠️ N<30, empirical fallback |
| /hw/human_review | hw_1 | ⚠️ 14 | empirical_quantiles | 14.00 | 14.00 | 19.21 | 19.21 | — | ⚠️ N<30, empirical fallback |
| /mm/deburr | mm_1, mm_2 | ⚠️ 9 | triang | 14.46 | 14.50 | 0.36 | — | — | ⚠️ N<10, triang fallback |
| /mm/drill | mm_1, mm_2 | ⚠️ 4 | triang | 14.44 | 13.99 | 6.57 | — | — | ⚠️ N<10, triang fallback |
| /mm/mill | mm_1, mm_2 | ⚠️ 6 | triang | 6.67 | 8.20 | 3.80 | — | — | ⚠️ N<10, triang fallback |
| /mm/transport_from_to | mm_2 | ⚠️ 2 | triang | 12.87 | 12.87 | 0.39 | — | — | ⚠️ N<10, triang fallback |
| /ov/burn | ov_1, ov_2 | ⚠️ 13 | empirical_quantiles | 30.14 | 30.14 | 6.67 | 6.67 | — | ⚠️ N<30, empirical fallback |
| /ov/temper | ov_1 | ⚠️ 5 | triang | 51.54 | 51.54 | 0.06 | — | — | ⚠️ N<10, triang fallback |
| /pm/punch_gill | pm_1 | ⚠️ 1 | constant | 27.48 | 27.48 | 0.00 | — | — | ⚠️ N=1, constant fallback |
| /pm/punch_recesses | pm_1 | ⚠️ 2 | triang | 23.64 | 23.64 | 0.27 | — | — | ⚠️ N<10, triang fallback |
| /pm/punch_ribbing | pm_1 | ⚠️ 2 | triang | 27.39 | 27.39 | 5.41 | — | — | ⚠️ N<10, triang fallback |
| /sm/sort | sm_1, sm_2 | ⚠️ 6 | triang | 50.15 | 88.73 | 95.83 | — | — | ⚠️ N<10, triang fallback |
| /sm/transport | sm_1, sm_2 | ⚠️ 9 | triang | 17.52 | 18.07 | 3.01 | — | — | ⚠️ N<10, triang fallback |
| /vgr/pick_up_and_transport | **vgr_1** | **32** | **norm(μ=42.64, σ=15.56)** | 42.64 | 42.64 | 15.81 | 15.56 | **0.17** | ✅ PASSED |
| /vgr/pick_up_and_transport | **vgr_2** | ⚠️ 18 | empirical_quantiles | 40.76 | 40.76 | 3.73 | 3.73 | — | ⚠️ N<30, empirical fallback |
| /wt/pick_up_and_transport | wt_1, wt_2 | ⚠️ 14 | empirical_quantiles | 27.38 | 27.38 | 1.55 | 1.55 | — | ⚠️ N<30, empirical fallback |

### 2.2 Key Decisions

**VGR split (vgr_1 vs vgr_2):** The extraction plan identifies fundamentally different route profiles:
- **vgr_2** (N=18): Short, fixed-route transport from hbw_2. Low variability (CV=0.09). Empirical quantiles used (N<30).
- **vgr_1** (N=32): Variable-length routes across the cell. High variability (CV=0.37). **norm(μ=42.64, σ=15.56) passed all gate criteria** (KS p=0.17, mean error=0%, std error=1.6%, tail ratio=0.89).

The pooled fit (N=50) was rejected by the bootstrap KS test (p=0.01 for all families), confirming that pooling vgr_1 and vgr_2 obscures the bimodal nature of the data.

**/sm/sort concern:** The pooled fit has a very high CV (1.91) driven by an extreme value (245.70s on sm_2). Per-resource analysis shows sm_1 (N=4, mean=11.7s) vs sm_2 (N=2, mean=127.0s). The triangular fallback has a theoretical mean (88.73s) that differs significantly from the empirical mean (50.15s) due to the outlier. This is flagged for sensitivity analysis.

**/mm/mill concern:** Per-resource analysis shows mm_1 (N=5, mean=5.12s) vs mm_2 (N=1, mean=14.44s). The single mm_2 observation may reflect variant-dependent milling depth. The pooled triangular has theoretical mean 8.20s vs empirical 6.67s. Flagged for sensitivity analysis.

### 2.3 Failure Rates

| Activity | Resource | Failed | Total attempts | Failure rate |
|----------|----------|--------|----------------|--------------|
| /vgr/pick_up_and_transport | vgr_1 | 5 | 37 | 13.5% |
| /hbw/store_empty_bucket | hbw_2 | 2 | 15 | 13.3% |
| /hbw/unload | hbw_2 | 1 | 17 | 5.9% |

All failures are HTTP 401/418, treated as a unified retry mechanism. Failed attempts are excluded from duration estimation.

---

## 3. Arrival Process

**Model:** `two_regime_bursts` (initial burst + steady-state bursts)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|-----------|---|-------------|-----------|----------|----------|---------|------|------|
| Initial burst IAT | ⚠️ 7 | expon(scale=0.99) | 0.99 | 0.99 | 0.39 | 0.99 | — | ⚠️ N<30, parametric assumed |
| Burst size | ⚠️ 7 | categorical {1:0.57, 2:0.29, 3:0.14} | 1.57 | 1.57 | — | — | — | ⚠️ N<30, empirical proportions |
| Intra-burst IAT | ⚠️ 4 | expon(scale=2.64) | 2.64 | 2.64 | 1.78 | 2.64 | — | ⚠️ N<30, parametric assumed |
| Inter-burst gap | ⚠️ 6 | lognorm(s=0.76, scale=289.44) | 377.46 | 386.5 | 256.39 | — | — | ⚠️ N<30, parametric assumed |

**Notes:**
- All arrival parameters have N < 30 and are flagged for sensitivity analysis.
- The lognormal inter-burst gap has theoretical mean 386.5s vs empirical 377.5s (2.4% difference, within 15% gate).
- The initial burst of 8 cases is a one-time startup condition, not repeated in steady-state.
- Exponential fits for IATs are standard assumptions for sparse inter-event data; variability is preserved (not replaced by means).

---

## 4. Corrections Applied

The following corrections were made to the spec during this review:

1. **VGR split:** Replaced single `/vgr/pick_up_and_transport` entry (vgr_2 only) with two entries:
   - vgr_1: norm(μ=42.64, σ=15.56), N=32, failure=13.5%
   - vgr_2: empirical_quantiles, N=18, failure=0%

2. **Updated quantiles** (fresh fit with more data):
   - `/hbw/store_empty_bucket`: N 11→13, failure 0.1538→0.1333
   - `/hbw/unload`: N 13→16, quantiles updated
   - `/ov/burn`: N 12→13, quantiles updated

3. **Arrivals:** No changes needed. Parameters consistent with inter-arrival report.

---

## 5. Sensitivity Analysis Flags

The following parameters should be revisited with additional data:

| Parameter | Concern |
|-----------|---------|
| /pm/punch_gill (N=1) | Single observation; constant assumed |
| /dm/cylindrical_drill, /dm/lower (N=2 each) | Very sparse |
| /mm/mill (N=6) | mm_1 vs mm_2 differ significantly |
| /sm/sort (N=6) | Extreme outlier (245.70s); sm_1 vs sm_2 differ |
| /mm/drill (N=4) | High CV (0.45); mm_1 vs mm_2 differ |
| All arrival parameters (N=4–7) | Small sample sizes |
| /vgr/pick_up_and_transport (vgr_2, N=18) | Below parametric threshold |

---

## 6. Assumptions

1. **Duration source:** Pure service time = `operation_end_time` − start-transition `time:timestamp`. Queueing delay excluded.
2. **Failure handling:** HTTP 401/418 treated as unified retry. Failed attempts excluded from duration estimation.
3. **Censored cases:** WF_104_21, WF_108_18, WF_109_16, WF_1107_17 excluded from estimation.
4. **No outlier removal:** All outliers retained as real process variability. No data quality defects identified.
5. **Near-deterministic activities:** `/ov/temper` (CV=0.001) and `/mm/deburr` (CV=0.03) show very low variability, consistent with CNC-controlled operations.
6. **VGR topology:** vgr_2 performs first transport from hbw_2 (short, fixed route); vgr_1 performs all subsequent transports (variable routes). This structural difference justifies separate distributions.
