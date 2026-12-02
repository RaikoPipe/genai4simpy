# Durations & Processing Times Report

## 1. Methodology

- **Duration computation**: `actual_duration = operation_end_time − time:timestamp` (start-transition events only). This yields pure service time, excluding queueing delay.
- **Exclusions**:
  - 8 failed attempts (HTTP 401/418) excluded from duration estimation; failure rates computed from total attempts including retries.
  - Right-censored cases excluded: WF_104_21, WF_108_18, WF_109_16, WF_1107_17.
  - Only completed activity instances (with both start and complete transitions) included.
- **Grouping**: By activity name (pooling across resources), except `/vgr/pick_up_and_transport` which is split by VGR resource (vgr_1 vs vgr_2) due to different route profiles.
- **Distribution fitting gate**: Parametric fits require N ≥ 30 and must pass moment/tail gate + bootstrap KS test. Below threshold: empirical quantiles (N ≥ 10) or triangular fallback (N < 10).

## 2. Service Time Summary Table

All durations in **seconds**.

| Activity | Resource(s) | N | Mean | Std | CV | Min | Max | Recommended Distribution | Failure Rate |
|----------|-------------|---|------|-----|----|-----|-----|--------------------------|--------------|
| /dm/cylindrical_drill | dm_2 | 2 | 23.99 | 2.86 | 0.12 | 21.97 | 26.02 | triang(min, median, max) | 0.0% |
| /dm/lower | dm_2 | 2 | 14.01 | 0.19 | 0.01 | 13.88 | 14.14 | triang(min, median, max) | 0.0% |
| /hbw/get_empty_bucket | hbw_1 | 11 | 37.06 | 5.04 | 0.14 | 30.80 | 48.59 | empirical_quantiles | 0.0% |
| /hbw/store | hbw_1 | 3 | 37.98 | 3.95 | 0.10 | 34.64 | 42.34 | triang(min, median, max) | 0.0% |
| /hbw/store_empty_bucket | hbw_2 | 11 | 38.65 | 3.85 | 0.10 | 32.64 | 44.80 | empirical_quantiles | **15.4%** |
| /hbw/unload | hbw_2 | 13 | 38.95 | 5.80 | 0.15 | 32.74 | 52.25 | empirical_quantiles | **5.9%** |
| /hw/human_review | hw_1 | 14 | 14.00 | 19.21 | 1.37 | 0.44 | 62.25 | empirical_quantiles | 0.0% |
| /mm/deburr | mm_1, mm_2 | 9 | 14.46 | 0.36 | 0.03 | 14.05 | 15.05 | triang(min, median, max) | 0.0% |
| /mm/drill | mm_1, mm_2 | 4 | 14.44 | 6.57 | 0.45 | 5.28 | 20.91 | triang(min, median, max) | 0.0% |
| /mm/mill | mm_1, mm_2 | 6 | 6.67 | 3.80 | 0.57 | 5.05 | 14.44 | triang(min, median, max) | 0.0% |
| /mm/transport_from_to | mm_2 | 2 | 12.87 | 0.39 | 0.03 | 12.59 | 13.14 | triang(min, median, max) | 0.0% |
| /ov/burn | ov_1, ov_2 | 12 | 29.58 | 6.67 | 0.22 | 21.42 | 41.78 | empirical_quantiles | 0.0% |
| /ov/temper | ov_1 | 5 | 51.54 | 0.06 | 0.00 | 51.45 | 51.61 | triang(min, median, max) | 0.0% |
| /pm/punch_gill | pm_1 | 1 | 27.48 | 0.00 | — | 27.48 | 27.48 | constant | 0.0% |
| /pm/punch_recesses | pm_1 | 2 | 23.64 | 0.27 | 0.01 | 23.45 | 23.83 | triang(min, median, max) | 0.0% |
| /pm/punch_ribbing | pm_1 | 2 | 27.39 | 5.41 | 0.20 | 23.56 | 31.22 | triang(min, median, max) | 0.0% |
| /sm/sort | sm_1, sm_2 | 6 | 50.15 | 95.83 | 1.91 | 8.36 | 245.70 | triang(min, median, max) | 0.0% |
| /sm/transport | sm_1, sm_2 | 9 | 17.52 | 3.01 | 0.17 | 14.39 | 21.58 | triang(min, median, max) | 0.0% |
| /vgr/pick_up_and_transport | **vgr_1** | 32 | 42.64 | 15.81 | 0.37 | 13.11 | 88.38 | **norm(μ=42.64, σ=15.56)** | **13.5%** |
| /vgr/pick_up_and_transport | **vgr_2** | 18 | 40.76 | 3.73 | 0.09 | 35.73 | 45.30 | empirical_quantiles | 0.0% |
| /wt/pick_up_and_transport | wt_1, wt_2 | 14 | 27.38 | 1.55 | 0.06 | 25.91 | 29.24 | empirical_quantiles | 0.0% |

## 3. VGR Resource-Specific Analysis

`/vgr/pick_up_and_transport` is split into two resource-specific entries:

| Resource | N | Mean | Std | CV | Min | Max | Distribution | Failure Rate |
|----------|---|------|-----|----|-----|-----|--------------|--------------|
| vgr_1 | 32 | 42.64 | 15.81 | 0.37 | 13.11 | 88.38 | norm(μ=42.64, σ=15.56) | 13.5% (5/37) |
| vgr_2 | 18 | 40.76 | 3.73 | 0.09 | 35.73 | 45.30 | empirical_quantiles | 0.0% (0/18) |

**Rationale**: vgr_2 performs short, fixed-route transports from hbw_2 (low variability, CV=0.09). vgr_1 handles variable-length routes across the cell (high variability, CV=0.37). The norm distribution passed the bootstrap KS test for vgr_1 (p=0.17, B=99).

## 4. Failure Rates

8 total failures observed (HTTP 401/418), treated as a unified retry mechanism:

| Activity | Resource | Failed Attempts | Total Attempts | Failure Rate |
|----------|----------|----------------|----------------|--------------|
| /vgr/pick_up_and_transport | vgr_1 | 5 | 37 | 13.5% |
| /hbw/store_empty_bucket | hbw_2 | 2 | 13 | 15.4% |
| /hbw/unload | hbw_2 | 1 | 17 | 5.9% (excluded — from censored case) |

**Note**: The /hbw/unload failure was from a censored case and excluded from the spec. The spec records failure rates only for activities with failures in non-censored data:
- `/vgr/pick_up_and_transport` (vgr_1): **13.5%**
- `/hbw/store_empty_bucket`: **15.4%**

## 5. Flagged Outliers (Retained)

Outliers were detected using Tukey far fences (k=3) but **retained** as they represent real process variability:

| Activity | Flagged Values | Reason Retained |
|----------|---------------|-----------------|
| /hw/human_review | 41.53s, 52.84s, 62.25s | High CV (1.37) reflects variable review complexity; not data errors |
| /sm/sort | 245.70s | Extreme value from sm_2; may reflect machine-specific variability. Flag for sensitivity analysis. |
| /vgr/pick_up_and_transport (vgr_1) | 88.38s | Long route; real variability in transport distances |
| /mm/mill | 14.44s (mm_2) | Single observation on mm_2 differs from mm_1 cluster (~5.1s). May reflect variant-dependent milling depth. |

## 6. Sparse Data Activities (N < 10)

The following activities have very few observations and are flagged for sensitivity analysis:

| Activity | N | Distribution | Concern |
|----------|---|--------------|---------|
| /dm/cylindrical_drill | 2 | triang | Very sparse; single observation per case |
| /dm/lower | 2 | triang | Very sparse; low variability observed |
| /hbw/store | 3 | triang | Sparse; moderate variability |
| /mm/drill | 4 | triang | Moderate variability (CV=0.45) |
| /mm/mill | 6 | triang | High variability (CV=0.57); mm_1 vs mm_2 differ |
| /mm/transport_from_to | 2 | triang | Only in WF_1106 variant |
| /ov/temper | 5 | triang | Near-constant (CV=0.001); essentially deterministic |
| /pm/punch_gill | 1 | constant | Single observation; constant assumed |
| /pm/punch_recesses | 2 | triang | Very sparse |
| /pm/punch_ribbing | 2 | triang | Sparse; moderate variability |
| /sm/sort | 6 | triang | Extreme outlier (245.70s) inflates mean |

## 7. Distribution Fitting Details

### Parametric Fits (N ≥ 30, passed gate)

| Activity | Distribution | Parameters | KS p-value | AIC |
|----------|-------------|------------|------------|-----|
| /vgr/pick_up_and_transport (vgr_1) | norm | μ=42.64, σ=15.56 | 0.17 | 270.46 |

### Empirical Quantiles (10 ≤ N < 30, no parametric fit passed)

| Activity | N | Mean | Std |
|----------|---|------|-----|
| /hbw/get_empty_bucket | 11 | 37.06 | 5.04 |
| /hbw/store_empty_bucket | 11 | 38.65 | 3.85 |
| /hbw/unload | 13 | 38.95 | 5.80 |
| /hw/human_review | 14 | 14.00 | 19.21 |
| /ov/burn | 12 | 29.58 | 6.67 |
| /wt/pick_up_and_transport | 14 | 27.38 | 1.55 |
| /vgr/pick_up_and_transport (vgr_2) | 18 | 40.76 | 3.73 |

### Triangular Fallback (N < 10)

| Activity | N | Min | Median | Max |
|----------|---|-----|--------|-----|
| /dm/cylindrical_drill | 2 | 21.97 | 23.99 | 26.02 |
| /dm/lower | 2 | 13.88 | 14.01 | 14.14 |
| /hbw/store | 3 | 34.64 | 36.97 | 42.34 |
| /mm/deburr | 9 | 14.05 | 14.41 | 15.05 |
| /mm/drill | 4 | 5.28 | 15.79 | 20.91 |
| /mm/mill | 6 | 5.05 | 5.10 | 14.44 |
| /mm/transport_from_to | 2 | 12.59 | 12.87 | 13.14 |
| /ov/temper | 5 | 51.45 | 51.55 | 51.61 |
| /pm/punch_recesses | 2 | 23.45 | 23.64 | 23.83 |
| /pm/punch_ribbing | 2 | 23.56 | 27.39 | 31.22 |
| /sm/sort | 6 | 8.36 | 12.14 | 245.70 |
| /sm/transport | 9 | 14.39 | 18.25 | 21.58 |

### Constant (N = 1)

| Activity | N | Value |
|----------|---|-------|
| /pm/punch_gill | 1 | 27.48 |

## 8. Assumptions & Notes

1. **VGR split**: `/vgr/pick_up_and_transport` modeled separately for vgr_1 and vgr_2 due to fundamentally different route profiles.
2. **Duration source**: Pure service time computed from start-transition timestamps; queueing delay excluded.
3. **Failure handling**: HTTP 401/418 treated as unified retry mechanism. Failed attempts excluded from duration estimation but used for failure rate computation.
4. **Censored cases**: WF_104_21, WF_108_18, WF_109_16, WF_1107_17 excluded entirely from estimation.
5. **Sparse data**: Many activities have N < 10. Triangular distributions used as bounded empirical fallback. Flag for sensitivity analysis at modeling stage.
6. **No data-defect removals**: All outliers retained as real process variability. No sensor glitches or data quality defects identified.
7. **Near-deterministic activities**: `/ov/temper` (CV=0.001) and `/mm/deburr` (CV=0.03) show very low variability, consistent with CNC-controlled operations.
8. **High-variability activities**: `/hw/human_review` (CV=1.37) and `/sm/sort` (CV=1.91) show high variability, consistent with human-dependent and machine-dependent processes respectively.
