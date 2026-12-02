# Durations / Processing Times Report

## 1. Overview

Service times were extracted from the cleaned event log (`eventlog_cleaned.parquet`) using:

```
actual_duration = operation_end_time − time:timestamp
```

for rows where `lifecycle:transition == 'start'`. Censored/incomplete cases excluded from estimation: **WF_104_21**, **WF_108_18**, **WF_109_16**, **WF_1107_17** (per `initial_state.excluded_from_estimation`).

**Duration unit**: seconds.

## 2. Per-Activity Service Time Statistics

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| `/hbw/unload` | 13 | 40.99 | 6.02 | 0.15 | 33.80 | 53.55 | empirical_quantiles | 0.000 |
| `/hbw/store_empty_bucket` | 11 | 39.97 | 3.72 | 0.09 | 34.18 | 46.03 | empirical_quantiles | **0.154** |
| `/hbw/get_empty_bucket` | 11 | 38.84 | 5.40 | 0.14 | 32.04 | 50.01 | empirical_quantiles | 0.000 |
| `/hbw/store` | 3 | 38.69 | 3.47 | 0.09 | 35.44 | 42.34 | triang | 0.000 |
| `/ov/burn` | 12 | 30.82 | 7.09 | 0.23 | 21.44 | 43.07 | empirical_quantiles | 0.000 |
| `/ov/temper` | 5 | 53.47 | 1.13 | 0.02 | 52.57 | 55.19 | triang | 0.000 |
| `/mm/mill` | 6 | 9.25 | 4.01 | 0.43 | 6.24 | 15.60 | triang | 0.000 |
| `/mm/drill` | 4 | 15.78 | 6.78 | 0.43 | 6.15 | 22.06 | triang | 0.000 |
| `/mm/deburr` | 9 | 16.25 | 1.84 | 0.11 | 14.90 | 20.90 | triang | 0.000 |
| `/mm/transport_from_to` | 2 | 13.69 | 0.30 | 0.02 | 13.48 | 13.90 | triang | 0.000 |
| `/sm/sort` | 6 | 52.00 | 95.55 | 1.84 | 9.68 | 246.97 | triang | 0.000 |
| `/sm/transport` | 9 | 20.40 | 3.18 | 0.16 | 15.69 | 25.23 | triang | 0.000 |
| `/pm/punch_gill` | 1 | 28.27 | 0.00 | — | 28.27 | 28.27 | constant | 0.000 |
| `/pm/punch_recesses` | 2 | 33.65 | 13.30 | 0.40 | 24.24 | 43.05 | triang | 0.000 |
| `/pm/punch_ribbing` | 2 | 36.82 | 5.79 | 0.16 | 32.73 | 40.91 | triang | 0.000 |
| `/dm/lower` | 2 | 15.24 | 0.11 | 0.01 | 15.16 | 15.32 | triang | 0.000 |
| `/dm/cylindrical_drill` | 2 | 25.39 | 2.37 | 0.09 | 23.71 | 27.07 | triang | 0.000 |
| `/vgr/pick_up_and_transport` | 48 | 43.98 | 12.48 | 0.28 | 16.33 | 92.49 | empirical_quantiles | **0.094** |
| `/wt/pick_up_and_transport` | 14 | 31.09 | 2.45 | 0.08 | 26.00 | 35.60 | empirical_quantiles | 0.000 |
| `/hw/human_review` | 14 | 15.46 | 19.43 | 1.26 | 1.29 | 63.08 | empirical_quantiles | 0.000 |

**Notes:**
- N counts only successful completions (failures excluded from duration fitting per policy).
- Failure probability = failed_attempts / total_attempts (including failures).
- All distributions are written to `simulation_spec.json` section `activities`.

## 3. Failure Rates

| Activity | Total Attempts | Failed | Failure Probability |
|---|---|---|---|
| `/hbw/store_empty_bucket` | 13 | 2 | 0.1538 |
| `/vgr/pick_up_and_transport` | 53 | 5 | 0.0943 |
| All other activities | — | 0 | 0.0000 |

Failures are modeled as **retryable** (`on_failure: "retry"`). Both HTTP 418 (precondition) and HTTP 401 (authentication) failures are treated as a unified retry mechanism. One `event_id` = one attempt.

## 4. Resource-Specific Analysis (VGR Transport)

Per the extraction plan, VGR transport times were analyzed by resource:

| Resource | N | Mean (s) | Std (s) | CV | Recommended |
|---|---|---|---|---|---|
| `vgr_1` | 32 | 44.97 | 15.30 | 0.34 | norm(μ=44.97, σ=15.06) — passed bootstrap KS |
| `vgr_2` | 18 | 41.87 | 3.97 | 0.09 | empirical_quantiles |

**Observation**: vgr_1 shows substantially higher variability (CV=0.34 vs 0.09) and a wider range (16.33–92.49s vs 36.05–46.37s). The pooled distribution (empirical_quantiles, n=48) is used in the spec. **Flag for revisit at modeling stage**: consider splitting into per-resource distributions if travel distances differ systematically.

## 5. Flagged Outliers (Kept)

The following observations are flagged as statistical outliers but **retained** as genuine process variability:

| Activity | Resource | Duration (s) | Reason |
|---|---|---|---|
| `/sm/sort` | sm_2 | 246.97 | Extreme value (CV=1.84 for pooled group). Retained — may reflect real sorting complexity. |
| `/hw/human_review` | hw_1 | 63.08 | High tail value (CV=1.26). Retained — human review times are inherently variable. |
| `/vgr/pick_up_and_transport` | vgr_1 | 92.49 | Long transport. Retained — may reflect longer travel distances. |

No data-defect outlier removals were performed.

## 6. Small Sample Warnings

The following activities have **N < 10** observations. Their distributions are triangular fallbacks (min, median, max) and should be reviewed manually:

| Activity | N | Distribution |
|---|---|---|
| `/pm/punch_gill` | 1 | constant (single observation) |
| `/mm/transport_from_to` | 2 | triang |
| `/dm/lower` | 2 | triang |
| `/dm/cylindrical_drill` | 2 | triang |
| `/pm/punch_recesses` | 2 | triang |
| `/pm/punch_ribbing` | 2 | triang |
| `/hbw/store` | 3 | triang |
| `/mm/drill` | 4 | triang |
| `/ov/temper` | 5 | triang |
| `/mm/mill` | 6 | triang |
| `/sm/sort` | 6 | triang |

## 7. Pooling Strategy Applied

Per the extraction plan, observations were pooled across same-class machines:

- `/ov/burn`: pooled ov_1 + ov_2 (n=12)
- `/mm/mill`: pooled mm_1 + mm_2 (n=6)
- `/mm/drill`: pooled mm_1 + mm_2 (n=4)
- `/mm/deburr`: pooled mm_1 + mm_2 (n=9)
- `/sm/sort`: pooled sm_1 + sm_2 (n=6)
- `/sm/transport`: pooled sm_1 + sm_2 (n=9)
- `/vgr/pick_up_and_transport`: pooled vgr_1 + vgr_2 (n=48)
- `/wt/pick_up_and_transport`: pooled wt_1 + wt_2 (n=14)

No pooling was done across different activities.

## 8. Distribution Fitting Methodology

- **Parametric fits** (gamma, lognorm, norm, weibull, uniform) were tested against moment/tail gates and bootstrap KS (B=99). Only accepted if N ≥ 30 and all gates passed.
- **Empirical quantiles** used for N ≥ 10 when no parametric fit passed.
- **Triangular fallback** (min, median, max) used for N < 10.
- **Constant** used for N = 1.

Source tool: `fit_activity_durations` (group_by="activity", exclude_case_ids from `initial_state.excluded_from_estimation`).
