# Durations & Processing Times Report

**Fischertechnik Lab B — Phase 3: Parameter Extraction**

---

## 1. Executive Summary

| Metric | Value |
|--------|-------|
| Total activity instances (start rows) | 461 |
| Excluded (WF_102_16 truncation) | 1 |
| Used for estimation | 452 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Observed failures | 9 (1.95% of all instances) |
| Observed retry delays | 4 |

**Duration computation:** `actual_duration = operation_end_time − time:timestamp` from `start` lifecycle rows only (service time, excludes queueing).

**Failure modeling:** Retry-on-same-resource with stochastic delay (exponential, mean=30.2s).

---

## 2. Actual vs. Planned Durations (per Activity)

| Activity | N | Actual Mean (s) | Actual Std (s) | Planned Mean (s) | Diff % |
|----------|---|----------------|----------------|-----------------|--------|
| /dm/cylindrical_drill | 4 | 30.82 | 2.65 | 47.00 | -34.4% |
| /dm/lower | 3 | 13.91 | 0.11 | 14.00 | -0.7% |
| /hbw/get_empty_bucket | 15 | 39.40 | 5.11 | 46.00 | -14.3% |
| /hbw/store | 14 | 37.73 | 2.80 | 46.00 | -18.0% |
| /hbw/store_empty_bucket | 36 | 36.98 | 5.85 | 46.97 | -21.3% |
| /hbw/unload | 37 | 37.61 | 10.71 | 52.00 | -27.7% |
| /hw/human_review | 30 | 16.74 | 27.99 | 102.00 | -83.6% |
| /mm/deburr | 25 | 14.39 | 0.61 | 14.16 | +1.6% |
| /mm/drill | 6 | 10.40 | 5.60 | 17.00 | -38.8% |
| /mm/mill | 19 | 7.61 | 4.13 | 7.37 | +3.3% |
| /mm/transport_from_to | 3 | 15.67 | 6.39 | 12.00 | +30.6% |
| /ov/burn | 32 | 34.39 | 34.34 | 222.00 | -84.5% |
| /ov/temper | 14 | 52.69 | 1.28 | 56.00 | -5.9% |
| /pm/punch_gill | 3 | 27.75 | 0.46 | 35.00 | -20.7% |
| /pm/punch_recesses | 5 | 23.35 | 0.18 | 39.00 | -40.1% |
| /pm/punch_ribbing | 5 | 24.75 | 3.70 | 39.00 | -36.5% |
| /sm/sort | 16 | 14.11 | 9.43 | 11.63 | +21.4% |
| /sm/transport | 20 | 20.14 | 7.29 | 16.95 | +18.8% |
| /vgr/pick_up_and_transport | 125 | 37.95 | 11.75 | 36.46 | +4.1% |
| /wt/pick_up_and_transport | 40 | 27.26 | 1.63 | 23.63 | +15.4% |

**Observation:** Actual durations are systematically lower than planned for most activities (operators work faster than planned). Notable exceptions: /mm/deburr (+1.6%), /mm/mill (+3.3%), /sm/sort (+21.4%), /sm/transport (+18.8%), /wt/pick_up_and_transport (+15.4%). Actual durations are used for simulation.

---

## 3. Processing Time Statistics (per Activity — Pooled)

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|---------|--------------------------|-----------|
| /dm/cylindrical_drill | 4 | 30.82 | 2.65 | 0.09 | 26.91 | 32.81 | triang (fallback, n<10) | 0.000 |
| /dm/lower | 4 | 13.93 | 0.11 | 0.01 | 13.81 | 14.03 | triang (fallback, n<10) | 0.000 |
| /hbw/get_empty_bucket | 15 | 39.40 | 5.11 | 0.13 | 33.59 | 51.72 | empirical_quantiles | 0.000 |
| /hbw/store | 14 | 37.73 | 2.80 | 0.07 | 33.77 | 42.23 | empirical_quantiles | 0.000 |
| /hbw/store_empty_bucket | 35 | 36.82 | 5.85 | 0.16 | 9.30 | 44.34 | empirical_quantiles | 0.054 |
| /hbw/unload | 36 | 39.87 | 10.61 | 0.28 | 0.02 | 52.36 | triang (n≥30 but no parametric passed) | 0.053 |
| /hw/human_review | 24 | 20.92 | 29.94 | 1.43 | 0.11 | 98.14 | empirical_quantiles | 0.000 |
| /mm/deburr | 25 | 14.39 | 0.61 | 0.04 | 13.84 | 16.45 | empirical_quantiles | 0.000 |
| /mm/drill | 7 | 11.13 | 5.46 | 0.49 | 5.28 | 15.66 | triang (fallback, n<10) | 0.000 |
| /mm/mill | 19 | 7.61 | 4.13 | 0.54 | 4.91 | 14.66 | empirical_quantiles | 0.000 |
| /mm/transport_from_to | 3 | 15.67 | 6.39 | 0.41 | 11.75 | 23.05 | triang (fallback, n<10) | 0.000 |
| /ov/burn | 33 | 34.15 | 34.34 | 1.01 | 9.25 | 218.69 | weibull_min | 0.000 |
| /ov/temper | 14 | 52.69 | 1.28 | 0.02 | 50.92 | 54.36 | empirical_quantiles | 0.000 |
| /pm/punch_gill | 3 | 27.75 | 0.46 | 0.02 | 27.45 | 28.28 | triang (fallback, n<10) | 0.000 |
| /pm/punch_recesses | 5 | 23.35 | 0.18 | 0.01 | 23.16 | 23.61 | triang (fallback, n<10) | 0.000 |
| /pm/punch_ribbing | 5 | 24.75 | 3.70 | 0.15 | 22.83 | 31.36 | triang (fallback, n<10) | 0.000 |
| /sm/sort | 16 | 14.11 | 9.43 | 0.67 | 8.73 | 47.39 | empirical_quantiles | 0.000 |
| /sm/transport | 21 | 19.87 | 7.29 | 0.37 | 14.09 | 44.47 | empirical_quantiles | 0.000 |
| /vgr/pick_up_and_transport | 126 | 37.94 | 11.75 | 0.31 | 11.03 | 55.31 | empirical_quantiles | 0.008 |
| /wt/pick_up_and_transport | 37 | 27.45 | 1.63 | 0.06 | 25.92 | 29.85 | empirical_quantiles | 0.098 |

**Distribution selection policy:**
- n ≥ 30: parametric fit attempted (moments + tail + bootstrap KS gate). If no fit passes, empirical quantiles used.
- 10 ≤ n < 30: empirical quantiles (parametric fits not trusted at this sample size).
- n < 10: triangular fallback bounded by observed (min, median, max).

---

## 4. Activity-Resource Level Durations

### 4.1 Significant Resource Differences (>10% mean difference)

| Activity | Resource | N | Mean (s) | Std (s) | CV |
|----------|----------|---|----------|---------|-----|
| /ov/burn | ov_1 | 21 | 26.79 | 5.27 | 0.20 |
| /ov/burn | ov_2 | 12 | 47.03 | 54.72 | 1.16 |
| /mm/mill | mm_1 | 15 | 5.80 | 2.30 | 0.40 |
| /mm/mill | mm_2 | 4 | 14.40 | 0.21 | 0.01 |
| /sm/sort | sm_1 | 10 | 16.92 | 11.15 | 0.66 |
| /sm/sort | sm_2 | 6 | 9.43 | 0.78 | 0.08 |
| /sm/transport | sm_1 | 13 | 23.20 | 7.43 | 0.32 |
| /sm/transport | sm_2 | 8 | 14.46 | 0.25 | 0.02 |
| /vgr/pick_up_and_transport | vgr_1 | 85 | 36.62 | 13.78 | 0.38 |
| /vgr/pick_up_and_transport | vgr_2 | 42 | 40.83 | 4.23 | 0.10 |
| /wt/pick_up_and_transport | wt_1 | 27 | 26.19 | 0.55 | 0.02 |
| /wt/pick_up_and_transport | wt_2 | 14 | 29.50 | 0.13 | 0.00 |

**Notes:**
- **/ov/burn:** ov_2 has extreme variability (CV=1.16) driven by one outlier at 218.69s. ov_1 is stable (CV=0.20). The 75% mean difference is real but pooled distribution used for simulation simplicity.
- **/mm/mill:** mm_1 is fast (~5.8s) while mm_2 is slow (~14.4s). This reflects different milling operations on different machines. Pooled distribution captures both modes.
- **/sm/sort:** sm_1 has high variability (CV=0.66) vs sm_2 (CV=0.08). Pooled distribution used.
- **/sm/transport:** sm_1 is variable (CV=0.32) vs sm_2 (CV=0.02). Pooled distribution used.
- **/vgr/pick_up_and_transport:** 11.5% difference between vgr_1 and vgr_2. Kept pooled per splitting criteria.
- **/wt/pick_up_and_transport:** 12.6% difference between wt_1 and wt_2. Kept pooled for stability.

### 4.2 Low-Sample Activity-Resource Combinations (n < 5)

| Activity | Resource | N | Mean (s) | Distribution |
|----------|----------|---|----------|--------------|
| /hbw/store_empty_bucket | hbw_1 | 1 | 37.30 | constant |
| /mm/transport_from_to | mm_1 | 1 | 23.05 | constant |
| /mm/transport_from_to | mm_2 | 2 | 11.98 | triang |

These low-sample combos are pooled within their activity for the simulation spec.

---

## 5. Failure Analysis

### 5.1 Observed Failures (9 total)

| Case | Activity | Resource | Failure Type |
|------|----------|----------|--------------|
| WF_102_15 | /hbw/store_empty_bucket | hbw_2 | complete→failure |
| WF_104_8 | /hbw/store_empty_bucket | hbw_2 | complete→failure |
| WF_104_8 | /wt/pick_up_and_transport | wt_1 | complete→failure |
| WF_104_8 | /wt/pick_up_and_transport | wt_1 | complete→failure (2nd attempt) |
| WF_104_9 | /hbw/unload | hbw_2 | complete→failure |
| WF_102_16 | /vgr/pick_up_and_transport | vgr_1 | complete→failure (excluded case) |
| WF_102_17 | /hbw/unload | hbw_2 | complete→failure |
| WF_109_6 | /wt/pick_up_and_transport | wt_1 | complete→failure |
| WF_1107_7 | /wt/pick_up_and_transport | wt_1 | complete→failure |

### 5.2 Failure Probabilities (per Activity)

| Activity | Attempts | Failures | Failure Probability |
|----------|----------|----------|-------------------|
| /hbw/unload | 38 | 2 | 5.26% |
| /hbw/store_empty_bucket | 37 | 2 | 5.41% |
| /wt/pick_up_and_transport | 41 | 5 | 12.20% |
| /vgr/pick_up_and_transport | 127 | 1 | 0.79% |
| All other activities | — | 0 | 0.00% |

**Note:** /wt/pick_up_and_transport has the highest failure rate (12.2%), concentrated on wt_1 (4/27=14.8%). All 5 failures on wt_1, 0 on wt_2.

### 5.3 Failure Probabilities (per Resource Class)

| Resource Class | Total Attempts | Failures | Failure Rate |
|---------------|---------------|----------|-------------|
| hbw | 75 | 4 | 5.33% |
| wt | 41 | 5 | 12.20% |
| vgr | 127 | 1 | 0.79% |
| All others | 209 | 0 | 0.00% |

---

## 6. Retry Delay Analysis

### 6.1 Observed Retry Delays

4 retry delays were identified (time between failure end and next start of same activity+resource+case):

| Case | Activity | Resource | Retry Delay (s) |
|------|----------|----------|----------------|
| WF_104_8 | /wt/pick_up_and_transport | wt_1 | 11.92 |
| WF_104_8 | /wt/pick_up_and_transport | wt_1 | 71.76 |
| WF_109_6 | /wt/pick_up_and_transport | wt_1 | 15.82 |
| WF_1107_7 | /wt/pick_up_and_transport | wt_1 | 21.23 |

**Statistics:**
- Count: 4
- Mean: 30.2s
- Std: 28.0s
- Min: 11.9s
- Max: 71.8s

**Modeling:** Due to sparse data (n=4), retry delay is modeled as **exponential with mean 30.2s**. All observed retries are for /wt/pick_up_and_transport on wt_1.

### 6.2 Failures Without Observed Retries

5 failures had no subsequent retry in the log (case terminated or early exit):
- WF_102_15 /hbw/store_empty_bucket hbw_2
- WF_104_8 /hbw/store_empty_bucket hbw_2
- WF_104_9 /hbw/unload hbw_2
- WF_102_16 /vgr/pick_up_and_transport vgr_1 (excluded case)
- WF_102_17 /hbw/unload hbw_2

These represent cases where the failure led to early termination rather than retry.

---

## 7. Outlier Flags (Kept — Real Variability)

The following observations are flagged as statistical outliers (Tukey far fences, k=3) but are **kept** as they represent real factory variability:

| Activity | Resource | Value (s) | Group Mean (s) | Reason |
|----------|----------|-----------|----------------|--------|
| /ov/burn | ov_2 | 218.69 | 47.03 | Extreme burn time; kept as real variability |
| /hbw/unload | hbw_2 | 0.02 | 37.78 | Near-zero; possible sensor issue but kept |
| /hw/human_review | hw_1 | 98.14 | 20.92 | Long review; kept as real variability |
| /sm/sort | sm_1 | 47.39 | 16.92 | Long sort; kept as real variability |
| /sm/transport | sm_1 | 44.47 | 23.20 | Long transport; kept as real variability |
| /mm/mill | mm_1 | 14.05 | 5.80 | Long mill; kept as real variability |

---

## 8. Spec Activities Section

The `activities` section of the simulation spec has been written with:
- 20 activities, each with eligible resources, duration distribution, and failure probability
- Distribution families: triang (n<10 fallback), empirical_quantiles (10≤n<30 or no parametric passed), weibull_min (/ov/burn)
- Failure probabilities: /hbw/unload (5.3%), /hbw/store_empty_bucket (5.4%), /wt/pick_up_and_transport (9.8%), /vgr/pick_up_and_transport (0.8%)
- All activities set to `on_failure: "retry"`

---

## 9. Data Quality Notes

1. **WF_102_16 excluded:** Single-event truncation artifact with no recovery events.
2. **No data-defect removals:** All outliers kept as real variability. No `remove_outliers` applied.
3. **Planned vs actual discrepancy:** Systematic difference between planned and actual durations (actual typically 15-85% of planned). Actual durations used for simulation as they reflect real operator performance.
4. **Retry delay sparsity:** Only 4 retry delays observed, all for /wt/pick_up_and_transport on wt_1. Exponential model with mean 30.2s is a best-effort estimate.
