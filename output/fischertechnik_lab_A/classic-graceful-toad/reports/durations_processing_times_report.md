# Durations & Processing Times Report

## 1. Overview

This report documents the extraction of service (processing) times for all 20 distinct activities observed in the Fischertechnik Lab A manufacturing event log. Service times are computed as `operation_end_time − time:timestamp` from the 'start' lifecycle row of each activity instance.

**Data source:** `eventlog_cleaned.parquet`
**Unit:** seconds
**Failures included:** Yes (8 failed activity instances across 4 error types)
**Censored cases:** WF_104_21, WF_108_18, WF_109_16 — only completed activities before truncation are included
**Early-exit cases:** 12 cases included for all activities they reached

## 2. Service Time Statistics by Activity

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 23.99 | 2.86 | 0.12 | 21.97 | 26.02 | triang(min=21.97, c=0.5, max=26.02) | 0.000 |
| /dm/lower | 2 | 14.01 | 0.19 | 0.01 | 13.88 | 14.14 | triang(min=13.88, c=0.5, max=14.14) | 0.000 |
| /hbw/get_empty_bucket | 11 | 37.06 | 5.04 | 0.14 | 30.80 | 48.59 | empirical_quantiles | 0.000 |
| /hbw/store | 3 | 37.98 | 3.95 | 0.10 | 34.64 | 42.34 | triang(min=34.64, c=0.30, max=42.34) | 0.000 |
| /hbw/store_empty_bucket | 15 | 41.09 | 7.55 | 0.18 | 32.64 | 65.14 | empirical_quantiles | 0.133 |
| /hbw/unload | 17 | 36.98 | 11.06 | 0.30 | 0.02 | 52.25 | empirical_quantiles | 0.059 |
| /hw/human_review | 14 | 14.00 | 19.21 | 1.37 | 0.44 | 62.25 | empirical_quantiles | 0.000 |
| /mm/deburr | 9 | 14.46 | 0.36 | 0.03 | 14.05 | 15.05 | triang(min=14.05, c=0.36, max=15.05) | 0.000 |
| /mm/drill | 4 | 14.44 | 6.57 | 0.45 | 5.28 | 20.91 | triang(min=5.28, c=0.67, max=20.91) | 0.000 |
| /mm/mill | 6 | 6.67 | 3.80 | 0.57 | 5.05 | 14.44 | triang(min=5.05, c=0.01, max=14.44) | 0.000 |
| /mm/transport_from_to | 2 | 12.87 | 0.39 | 0.03 | 12.59 | 13.14 | triang(min=12.59, c=0.5, max=13.14) | 0.000 |
| /ov/burn | 13 | 30.14 | 6.67 | 0.22 | 21.42 | 41.78 | empirical_quantiles | 0.000 |
| /ov/temper | 5 | 51.54 | 0.06 | 0.00 | 51.45 | 51.61 | triang(min=51.45, c=0.59, max=51.61) | 0.000 |
| /pm/punch_gill | 1 | 27.48 | 0.00 | — | 27.48 | 27.48 | constant(27.48) | 0.000 |
| /pm/punch_recesses | 2 | 23.64 | 0.27 | 0.01 | 23.45 | 23.83 | triang(min=23.45, c=0.5, max=23.83) | 0.000 |
| /pm/punch_ribbing | 2 | 27.39 | 5.41 | 0.20 | 23.56 | 31.22 | triang(min=23.56, c=0.5, max=31.22) | 0.000 |
| /sm/sort | 6 | 50.15 | 95.83 | 1.91 | 8.36 | 245.70 | triang(min=8.36, c=0.02, max=245.70) | 0.000 |
| /sm/transport | 9 | 17.52 | 3.01 | 0.17 | 14.39 | 21.58 | triang(min=14.39, c=0.54, max=21.58) | 0.000 |
| /vgr/pick_up_and_transport | 55 | 40.39 | 13.40 | 0.33 | 13.11 | 88.38 | empirical_quantiles | 0.091 |
| /wt/pick_up_and_transport | 14 | 27.38 | 1.55 | 0.06 | 25.91 | 29.24 | empirical_quantiles | 0.000 |

## 3. Distribution Fitting Summary

### Fitting Methodology
- **Parametric gate:** Moments/tail check + bootstrap KS test (α=0.05)
- **Minimum N for parametric:** 30
- **Fallback hierarchy:** empirical_quantiles (N ≥ 10) → triang (N < 10) → constant (N = 1)

### Results by Category

**Empirical quantiles (N ≥ 10, no parametric fit passed gate):**
- `/hbw/get_empty_bucket` (N=11): No parametric fit passed moment/tail gate
- `/hbw/store_empty_bucket` (N=15): No parametric fit passed moment/tail gate
- `/hbw/unload` (N=17): No parametric fit passed moment/tail gate
- `/hw/human_review` (N=14): No parametric fit passed moment/tail gate (high CV=1.37)
- `/ov/burn` (N=13): No parametric fit passed moment/tail gate
- `/vgr/pick_up_and_transport` (N=55): Only activity with N ≥ 30; norm, lognorm, gamma all failed bootstrap KS (p < 0.05)
- `/wt/pick_up_and_transport` (N=14): No parametric fit passed moment/tail gate

**Triangular fallback (N < 10):**
- `/dm/cylindrical_drill` (N=2), `/dm/lower` (N=2), `/hbw/store` (N=3), `/mm/deburr` (N=9), `/mm/drill` (N=4), `/mm/mill` (N=6), `/mm/transport_from_to` (N=2), `/ov/temper` (N=5), `/pm/punch_recesses` (N=2), `/pm/punch_ribbing` (N=2), `/sm/sort` (N=6), `/sm/transport` (N=9)

**Constant (N = 1):**
- `/pm/punch_gill` (N=1): Single observation, treated as constant

## 4. Failure Analysis

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| /hbw/store_empty_bucket | 15 | 2 | 13.3% |
| /hbw/unload | 17 | 1 | 5.9% |
| /vgr/pick_up_and_transport | 55 | 5 | 9.1% |

**Total failed instances:** 8 across 3 activities (error types: 418, 401, ValueError). Failed instances are **included** in service time estimation to avoid selection bias.

## 5. Flagged Outliers (Retained)

The following observations show extreme values but are **retained** as they represent real process variability:

| Activity | Value (s) | Reason |
|---|---|---|
| /hbw/unload | 0.016 | Near-zero duration; likely a very fast unload or data artifact. Retained as observed. |
| /sm/sort | 245.70 | Extreme upper value (CV=1.91). Retained as real variability in sorting times. |
| /hw/human_review | 62.25 | High upper value (CV=1.37). Retained as real variability in review times. |
| /vgr/pick_up_and_transport | 88.38 | Upper tail value. Retained as real transport variability. |
| /hbw/store_empty_bucket | 65.14 | Upper tail value. Retained as real variability. |

**No data-defect removals were performed.** All observations are treated as valid process data.

## 6. Censored Cases

Three cases were right-censored by the observation window end:
- **WF_104_21**: Excluded from estimation for activities after truncation point
- **WF_108_18**: Excluded from estimation for activities after truncation point
- **WF_109_16**: Excluded from estimation for activities after truncation point

Completed activities from these cases (before truncation) **are included** in the statistics above.

## 7. Assumptions

1. **Service times are pooled by activity name** across all resources. No resource-specific service time differences are modeled, given small sample sizes per resource-activity combination.
2. **Failed instances are included** in service time estimation. Their durations may differ from successful runs, but exclusion would introduce selection bias.
3. **Right-censored cases contribute partial data** — only completed activities before the window end are used.
4. **Low-sample activities (N < 10)** use triangular distributions bounded by observed min/median/max. These are low-confidence estimates.
5. **/sm/sort** has extreme variability (CV=1.91, max=245.7s). This may reflect operator-dependent sorting times or process interruptions. The triangular fallback poorly captures this tail; empirical quantiles would be preferred but N=6 is too small.
6. **/hw/human_review** has high variability (CV=1.37) with a right-skewed distribution. Empirical quantiles preserve this shape.

## 8. Spec Section Written

The `activities` section of `simulation_spec.json` has been written with 20 activity entries, each containing:
- `name`: Activity identifier
- `eligible_resources`: Resource(s) from the variant definitions
- `duration`: Recommended distribution with parameters, mean, sample size, and source
- `failure_probability`: Observed failure rate (failed / total attempts)
- `on_failure`: "retry" (all activities)
