# Durations & Processing Times Report

## Fischertechnik Lab A — vagabond-turaco-of-action

### 1. Methodology

**Service time definition:** `operation_end_time − time:timestamp` (both from the `start` lifecycle row).

**Exclusions applied:**
- **Failed instances** (`lifecycle:state = "failure"`): excluded from service time estimation but used for empirical failure rates.
- **Right-censored cases** (`WF_104_21`, `WF_108_18`, `WF_109_16`): excluded entirely from both service time and failure rate estimation (as specified in `initial_state.excluded_from_estimation`).
- **Retried instances:** counted as separate activity instances; only the successful attempt contributes to service time.

**Grouping strategy:** Activity name only (not activity × resource). With ~10 samples per activity on average, splitting by resource would yield unreliable estimates. Identical machine types (e.g., `ov_1` vs `ov_2`) are expected to have similar service times.

**Distribution fitting gate:** Parametric fits require N ≥ 30 and must pass moment/tail checks plus a bootstrap KS test. Activities below this threshold fall back to `empirical_quantiles` (N ≥ 10) or `triang` (N < 10, bounded by min/median/max). Single observations use `constant`.

**Units:** All durations are in **seconds**.

---

### 2. Per-Activity Service Time Statistics

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Recommended Distribution | Failure Prob. |
|---|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 23.99 | 2.86 | 0.12 | 21.97 | 23.99 | 26.02 | triang | 0.000 |
| `/dm/lower` | 2 | 14.01 | 0.19 | 0.01 | 13.88 | 14.01 | 14.14 | triang | 0.000 |
| `/hbw/get_empty_bucket` | 11 | 37.06 | 5.04 | 0.14 | 30.80 | 36.22 | 48.59 | empirical_quantiles | 0.000 |
| `/hbw/store` | 3 | 37.98 | 3.95 | 0.10 | 34.64 | 36.97 | 42.34 | triang | 0.000 |
| `/hbw/store_empty_bucket` | 12 | 39.17 | 3.85 | 0.10 | 32.64 | 40.66 | 44.87 | empirical_quantiles | 0.143 |
| `/hbw/unload` | 14 | 39.35 | 5.80 | 0.15 | 32.74 | 38.43 | 52.25 | empirical_quantiles | 0.000 |
| `/hw/human_review` | 14 | 14.00 | 19.21 | 1.37 | 0.44 | 3.75 | 62.25 | empirical_quantiles | 0.000 |
| `/mm/deburr` | 9 | 14.46 | 0.36 | 0.03 | 14.05 | 14.41 | 15.05 | triang | 0.000 |
| `/mm/drill` | 4 | 14.44 | 6.57 | 0.45 | 5.28 | 15.79 | 20.91 | triang | 0.000 |
| `/mm/mill` | 6 | 6.67 | 3.80 | 0.57 | 5.05 | 5.10 | 14.44 | triang | 0.000 |
| `/mm/transport_from_to` | 2 | 12.87 | 0.39 | 0.03 | 12.59 | 12.87 | 13.14 | triang | 0.000 |
| `/ov/burn` | 12 | 29.58 | 6.67 | 0.22 | 21.42 | 31.56 | 41.78 | empirical_quantiles | 0.000 |
| `/ov/temper` | 5 | 51.54 | 0.06 | 0.00 | 51.45 | 51.55 | 51.61 | triang | 0.000 |
| `/pm/punch_gill` | 1 | 27.48 | 0.00 | — | 27.48 | 27.48 | 27.48 | constant | 0.000 |
| `/pm/punch_recesses` | 2 | 23.64 | 0.27 | 0.01 | 23.45 | 23.64 | 23.83 | triang | 0.000 |
| `/pm/punch_ribbing` | 2 | 27.39 | 5.41 | 0.20 | 23.56 | 27.39 | 31.22 | triang | 0.000 |
| `/sm/sort` | 6 | 50.15 | 95.83 | 1.91 | 8.36 | 12.14 | 245.70 | triang | 0.000 |
| `/sm/transport` | 9 | 17.52 | 3.01 | 0.17 | 14.39 | 18.25 | 21.58 | triang | 0.000 |
| `/vgr/pick_up_and_transport` | 49 | 42.07 | 12.80 | 0.30 | 13.11 | 42.79 | 88.38 | empirical_quantiles | 0.093 |
| `/wt/pick_up_and_transport` | 14 | 27.38 | 1.55 | 0.06 | 25.91 | 26.36 | 29.24 | empirical_quantiles | 0.000 |

**Totals:** 20 activities, 184 successful service time observations, 8 failures across 192 total attempts.

---

### 3. Failure Probabilities

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| `/hbw/store_empty_bucket` | 14 | 2 | 0.143 |
| `/vgr/pick_up_and_transport` | 54 | 5 | 0.093 |
| All other activities | — | 0 | 0.000 |

**Notes:**
- Failure probabilities are computed as `failures / total_attempts` after excluding censored cases.
- `/hbw/store_empty_bucket` and `/vgr/pick_up_and_transport` are the only activities with observed failures.
- Failures correspond to precondition-not-met (HTTP 418) or unauthorized (HTTP 401) responses.
- With small sample sizes, these empirical rates have wide confidence intervals. They are reported as-is without smoothing.

---

### 4. Distribution Recommendations

#### 4.1 Empirical Quantile Distributions (N ≥ 10)

Six activities use empirical quantile tables (inverse-CDF sampling):

| Activity | N | Reason |
|---|---|---|
| `/hbw/get_empty_bucket` | 11 | N < 30; no parametric fit passed gate |
| `/hbw/store_empty_bucket` | 12 | N < 30; no parametric fit passed gate |
| `/hbw/unload` | 14 | N < 30; no parametric fit passed gate |
| `/hw/human_review` | 14 | N < 30; highly skewed (CV = 1.37) |
| `/ov/burn` | 12 | N < 30; no parametric fit passed gate |
| `/vgr/pick_up_and_transport` | 49 | N ≥ 30 but no parametric fit passed bootstrap KS test |
| `/wt/pick_up_and_transport` | 14 | N < 30; no parametric fit passed gate |

#### 4.2 Triangular Fallbacks (N < 10)

Twelve activities use triangular distributions bounded by (min, median, max):

| Activity | N | Mean (s) | Note |
|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 23.99 | Very low variability (CV = 0.12) |
| `/dm/lower` | 2 | 14.01 | Near-constant (CV = 0.01) |
| `/hbw/store` | 3 | 37.98 | Low variability (CV = 0.10) |
| `/mm/deburr` | 9 | 14.46 | Near-constant (CV = 0.03) |
| `/mm/drill` | 4 | 14.44 | Moderate variability (CV = 0.45) |
| `/mm/mill` | 6 | 6.67 | Right-skewed (CV = 0.57) |
| `/mm/transport_from_to` | 2 | 12.87 | Near-constant (CV = 0.03) |
| `/ov/temper` | 5 | 51.54 | Near-constant (CV = 0.00) |
| `/pm/punch_recesses` | 2 | 23.64 | Near-constant (CV = 0.01) |
| `/pm/punch_ribbing` | 2 | 27.39 | Moderate variability (CV = 0.20) |
| `/sm/sort` | 6 | 50.15 | Extreme variability (CV = 1.91) — outlier at 245.70 s |
| `/sm/transport` | 9 | 17.52 | Low variability (CV = 0.17) |

#### 4.3 Constant (N = 1)

| Activity | N | Value (s) |
|---|---|---|
| `/pm/punch_gill` | 1 | 27.48 |

---

### 5. Flagged Outliers (Retained)

The following observations are flagged as statistical outliers but **retained** as genuine process variability:

| Activity | Value (s) | Flag Reason |
|---|---|---|
| `/sm/sort` | 245.70 | Extreme value (Tukey far fence); median = 12.14, IQR-based upper fence ≈ 100 s |
| `/hw/human_review` | 62.25 | High value relative to median (3.75 s); CV = 1.37 indicates heavy right tail |
| `/vgr/pick_up_and_transport` | 88.38 | Upper tail observation; median = 42.79, consistent with right-skewed transport times |
| `/mm/mill` | 14.44 | Upper tail; median = 5.10, right-skewed distribution |

**Rationale for retention:** These values represent genuine process variability (e.g., sorting delays, human review variability, transport delays). No data-quality defect was identified. Removing them would underestimate tail risk in the simulation.

---

### 6. Data Quality Notes

1. **Small sample sizes:** 12 of 20 activities have N < 10. Triangular fallbacks are used for these, which preserve min/median/max but may not capture the true distribution shape.
2. **Right-censored cases:** 3 cases (`WF_104_21`, `WF_108_18`, `WF_109_16`) were excluded from estimation. Their activity instances may have truncated service times.
3. **`/sm/sort` extreme variability:** CV = 1.91 with a single outlier at 245.70 s. This activity has only 6 samples; the triangular fit is highly sensitive to this outlier. The simulation should be monitored for unrealistic sort times.
4. **`/hw/human_review` heavy right tail:** CV = 1.37, median = 3.75 s but max = 62.25 s. The empirical quantile table captures this skew well.
5. **`/ov/temper` near-constant:** CV = 0.001, essentially deterministic at ~51.5 s. This is consistent with a fixed heating/cooling cycle.
6. **Failure rates:** Only 2 of 20 activities show failures. With small N, these rates should be interpreted cautiously. The simulation models failures as Bernoulli trials with the reported probabilities.

---

### 7. Source

All statistics and distribution parameters were computed by `fit_activity_durations` (group_by=activity, include_failures=false) and written to the simulation spec via `draft_activities_spec`. Censored cases were excluded per `initial_state.excluded_from_estimation`.
