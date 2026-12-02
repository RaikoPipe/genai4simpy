# Durations & Processing Times Report

## 1. Methodology

### 1.1 Duration Computation

Service durations were computed from **lifecycle transitions** (start → complete timestamps) for each `event_id`:

```
service_time = complete_timestamp − start_timestamp
```

where `lifecycle:transition = 'start'` marks the beginning and `lifecycle:transition = 'complete'` marks the end of each attempt. The `complete_service_time` column was **not** used (it includes queueing delay). The `operation_end_time` field on start rows is a planned estimate and was not used for duration estimation.

### 1.2 Data Source

- **Input**: `eventlog_cleaned.parquet` (576 rows × 19 columns)
- **Activity instances**: 192 total (184 success, 8 failure)
- **Cases**: 18 (3 right-censored, 12 incomplete interior, 3 complete)

### 1.3 Exclusions

| Excluded | Reason |
|---|---|
| WF_104_21, WF_108_18, WF_109_16 | Right-censored (cut by window end) — per `initial_state.excluded_from_estimation` |
| WF_1107_17 | Excluded from routing inference per directive |
| Failed attempts (HTTP 418/401) | Excluded from duration estimation; used only for failure rate computation |

After exclusions: **176 successful** duration observations across 20 activities.

### 1.4 Pooling Strategy

Identical machines performing the **same activity** were pooled to increase sample sizes:

| Activity | Pooled Resources |
|---|---|
| `/ov/burn` | ov_1 + ov_2 |
| `/mm/mill` | mm_1 + mm_2 |
| `/mm/deburr` | mm_1 + mm_2 |
| `/mm/drill` | mm_1 + mm_2 |
| `/sm/sort` | sm_1 + sm_2 |
| `/sm/transport` | sm_1 + sm_2 |
| `/wt/pick_up_and_transport` | wt_1 + wt_2 |
| `/vgr/pick_up_and_transport` | vgr_1 + vgr_2 |

Different activities were **never** pooled (e.g., `/mm/mill` ≠ `/mm/deburr` ≠ `/mm/drill`).

### 1.5 Distribution Fitting

Distributions were fitted using the `fit_activity_durations` tool with a three-stage gate:
1. **Parametric fit** (gamma, lognormal, weibull, norm) — accepted only if moments, tail, and bootstrap KS tests pass
2. **Empirical quantiles** — fallback when parametric fit fails the gate
3. **Triangular** — used for very small samples (N < 10) where even empirical quantiles are unreliable
4. **Constant** — for N = 1

---

## 2. Per-Activity Duration Statistics

All durations in **seconds**.

| Activity | N | Mean | Std | CV | Min | Max | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 25.39 | 2.37 | 0.094 | 23.71 | 27.07 | triang(c=0.5, loc=23.71, scale=3.36) | 0.000 |
| `/dm/lower` | 2 | 15.24 | 0.11 | 0.007 | 15.16 | 15.32 | triang(c=0.5, loc=15.16, scale=0.16) | 0.000 |
| `/hbw/get_empty_bucket` | 11 | 38.84 | 5.40 | 0.139 | 32.04 | 50.01 | empirical_quantiles | 0.000 |
| `/hbw/store` | 3 | 38.69 | 3.47 | 0.090 | 35.44 | 42.34 | triang(c=0.41, loc=35.44, scale=6.90) | 0.000 |
| `/hbw/store_empty_bucket` | 12 | 40.48 | 3.50 | 0.088 | 34.18 | 45.90 | empirical_quantiles | **0.143** |
| `/hbw/unload` | 14 | 41.32 | 6.58 | 0.161 | 33.80 | 53.55 | empirical_quantiles | 0.000 |
| `/hw/human_review` | 14 | 15.46 | 19.43 | 1.257 | 1.29 | 63.08 | empirical_quantiles | 0.000 |
| `/mm/deburr` | 9 | 16.25 | 1.84 | 0.113 | 14.90 | 20.90 | triang(c=0.12, loc=14.90, scale=6.00) | 0.000 |
| `/mm/drill` | 4 | 15.78 | 6.78 | 0.430 | 6.15 | 22.06 | triang(c=0.71, loc=6.15, scale=15.91) | 0.000 |
| `/mm/mill` | 6 | 9.25 | 4.01 | 0.434 | 6.24 | 15.60 | triang(c=0.11, loc=6.24, scale=9.36) | 0.000 |
| `/mm/transport_from_to` | 2 | 13.69 | 0.30 | 0.022 | 13.48 | 13.90 | triang(c=0.5, loc=13.48, scale=0.42) | 0.000 |
| `/ov/burn` | 12 | 30.82 | 7.13 | 0.231 | 21.44 | 43.07 | empirical_quantiles | 0.000 |
| `/ov/temper` | 5 | 53.47 | 1.13 | 0.021 | 52.57 | 55.19 | triang(c=0.12, loc=52.57, scale=2.62) | 0.000 |
| `/pm/punch_gill` | 1 | 28.27 | 0.00 | 0.000 | 28.27 | 28.27 | constant(value=28.27) | 0.000 |
| `/pm/punch_recesses` | 2 | 33.65 | 13.30 | 0.395 | 24.24 | 43.05 | triang(c=0.5, loc=24.24, scale=18.81) | 0.000 |
| `/pm/punch_ribbing` | 2 | 36.82 | 5.79 | 0.157 | 32.73 | 40.91 | triang(c=0.5, loc=32.73, scale=8.19) | 0.000 |
| `/sm/sort` | 6 | 52.00 | 95.55 | 1.837 | 9.68 | 246.97 | triang(c=0.02, loc=9.68, scale=237.29) | 0.000 |
| `/sm/transport` | 9 | 20.40 | 3.18 | 0.156 | 15.69 | 25.23 | triang(c=0.56, loc=15.69, scale=9.53) | 0.000 |
| `/vgr/pick_up_and_transport` | 49 | 44.00 | 12.70 | 0.289 | 16.33 | 92.49 | norm(loc=44.00, scale=12.44) | **0.093** |
| `/wt/pick_up_and_transport` | 14 | 31.09 | 2.45 | 0.079 | 26.00 | 35.60 | empirical_quantiles | 0.000 |

---

## 3. Failure Rates

8 failure events were observed across the full dataset (HTTP 418 or 401). After excluding censored cases (WF_108_18), 7 failures remain:

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| `/hbw/store_empty_bucket` | 14 | 2 | 0.1429 |
| `/vgr/pick_up_and_transport` | 54 | 5 | 0.0926 |
| All other activities | — | 0 | 0.0000 |

**Failure details:**

| event_id | Case | Activity | Resource | HTTP Code |
|---|---|---|---|---|
| 2473 | WF_103_29 | /hbw/store_empty_bucket | hbw_2 | 418 |
| 2575 | WF_105_22 | /hbw/store_empty_bucket | hbw_2 | 418 |
| 2513 | WF_103_29 | /vgr/pick_up_and_transport | vgr_1 | 418 |
| 2536 | WF_104_20 | /vgr/pick_up_and_transport | vgr_1 | 418 |
| 2541 | WF_1106_21 | /vgr/pick_up_and_transport | vgr_1 | 418 |
| 2587 | WF_109_15 | /vgr/pick_up_and_transport | vgr_1 | 418 |
| 2604 | WF_103_30 | /vgr/pick_up_and_transport | vgr_1 | 418 |
| 2645 | WF_108_18 | /hbw/unload | hbw_2 | 401 |

Note: event_id 2645 (WF_108_18, /hbw/unload, 401) is excluded from estimation because WF_108_18 is a right-censored case.

---

## 4. Flagged Outliers (Retained)

### 4.1 `/sm/sort` — Extreme Value (event_id 2542, WF_108_17)

- **Duration**: 246.97 s (vs. other 5 observations: 9.68–15.46 s)
- **Tukey far fence (k=3)**: Upper fence = 28.13 s; this value exceeds the fence by a large margin
- **Investigation**: The planned_operation_time was 11 s. The actual service completed successfully (HTTP 200). The `complete_service_time` field shows 248.67 s. No data defect was identified — the sorting machine (sm_2) appears to have experienced a genuine long processing time, possibly due to workpiece variability or machine state.
- **Decision**: **Retained** as real variability. The simulation must reproduce this tail behavior. The triangular fit (c=0.02, scale=237.29) captures the extreme right tail.

### 4.2 `/hw/human_review` — High Variability

- **CV**: 1.257 (very high coefficient of variation)
- **Range**: 1.29 s to 63.08 s
- **Investigation**: Human review times are inherently variable — some reviews are quick visual checks, others involve detailed inspection. No data defect identified.
- **Decision**: **Retained**. Empirical quantiles used to preserve the full distribution shape.

---

## 5. Small-Sample Activities

Several activities have very few observations (N ≤ 5), limiting distribution fit confidence:

| Activity | N | Fit Method | Confidence |
|---|---|---|---|
| `/pm/punch_gill` | 1 | constant | LOW — single observation |
| `/dm/cylindrical_drill` | 2 | triangular | LOW — two observations |
| `/dm/lower` | 2 | triangular | LOW — two observations |
| `/mm/transport_from_to` | 2 | triangular | LOW — two observations |
| `/pm/punch_recesses` | 2 | triangular | LOW — two observations |
| `/pm/punch_ribbing` | 2 | triangular | LOW — two observations |
| `/ov/temper` | 5 | triangular | MEDIUM — five observations |
| `/mm/drill` | 4 | triangular | LOW — four observations |
| `/mm/mill` | 6 | triangular | MEDIUM — six observations |
| `/sm/sort` | 6 | triangular | MEDIUM — six observations (one extreme outlier) |

---

## 6. Pooling Verification

The `draft_activities_spec` tool correctly pooled identical machines for the same activity:

- `/ov/burn`: 12 observations from ov_1 (8) + ov_2 (4) ✓
- `/mm/mill`: 6 observations from mm_1 (4) + mm_2 (2) ✓
- `/mm/deburr`: 9 observations from mm_1 (7) + mm_2 (2) ✓
- `/mm/drill`: 4 observations from mm_1 (2) + mm_2 (2) ✓
- `/sm/sort`: 6 observations from sm_1 (4) + sm_2 (2) ✓
- `/sm/transport`: 9 observations from sm_1 (5) + sm_2 (4) ✓
- `/wt/pick_up_and_transport`: 14 observations from wt_1 (7) + wt_2 (7) ✓
- `/vgr/pick_up_and_transport`: 54 total (49 success + 5 failures) from vgr_1 + vgr_2 ✓

---

## 7. Summary

- **20 activities** fitted with service-time distributions
- **176 successful** duration observations used for estimation
- **7 failures** (after censoring exclusions) used for failure rate computation
- **2 activities** with non-zero failure rates: `/hbw/store_empty_bucket` (14.3%) and `/vgr/pick_up_and_transport` (9.3%)
- **1 extreme outlier** flagged and retained in `/sm/sort`
- **10 activities** with N ≤ 6 (low confidence fits)
- All distributions written to `simulation_spec.json` section `activities`
