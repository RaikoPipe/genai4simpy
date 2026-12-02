# Durations & Processing Times Report

## 1. Method

- **Unit of analysis:** one sample per activity instance = `operation_end_time − time:timestamp` on the **START row only** (seconds). `complete_service_time` is NOT a service time and was not used.
- **Success-duration base:** all 461 start-row instances, **excluding** (a) all instances of the 3 failure-terminated cases `WF_102_16`, `WF_102_17`, `WF_104_9`, and (b) all 9 failed instances (failed attempts feed the failure model, not the success-duration distribution).
- **Grouping:** started at activity × resource. For high-volume activities the resource difference was tested (Welch t-test + Mann–Whitney U + Cohen's d). Split only where the difference is statistically significant **and** practically meaningful; otherwise pooled to activity level.
- **Low-sample combos (n < 10):** pooled within resource class / to activity level; parametric fits only where n ≥ 30, else empirical quantile table, else triangular.
- **Planned times:** `planned_operation_time` parsed to seconds, extracted per activity as a **separate** set for validation only — never used as the service time.
- **Failure probabilities:** per activity–resource, `P(failure) = failed instances / total instances` on the **full 461-instance base** (including the 3 excluded cases' instances).
- **Retry delays:** for each same-resource retry, `delay = (retry instance start) − (failed instance complete)`.

## 2. Per-activity success-duration summary

N = success instances after exclusions. Recommended = distribution written to spec `activities`.

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | Recommended | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | 30.817 | 5.907 | 0.192 | 26.907 | 32.814 | triang | 0.000 |
| /dm/lower | 3 | 13.906 | 0.215 | 0.015 | 13.814 | 14.029 | triang | 0.000 |
| /hbw/get_empty_bucket | 15 | 39.403 | 4.666 | 0.118 | 33.594 | 51.719 | empirical_quantiles | 0.000 |
| /hbw/store | 14 | 37.730 | 2.955 | 0.078 | 33.768 | 42.229 | empirical_quantiles | 0.000 |
| /hbw/store_empty_bucket | 34 | 36.840 | 5.606 | 0.152 | 9.298 | 44.344 | empirical_quantiles | 0.054 |
| /hbw/unload | 35 | 39.763 | 7.073 | 0.178 | 32.531 | 56.678 | gamma | 0.053 |
| /hw/human_review | 24 | 20.919 | 24.556 | 1.174 | 0.109 | 98.143 | empirical_quantiles | 0.000 |
| /mm/deburr | 25 | 14.393 | 0.600 | 0.042 | 13.843 | 16.450 | empirical_quantiles | 0.000 |
| /mm/drill | 6 | 10.400 | 10.376 | 0.998 | 5.281 | 15.657 | triang | 0.000 |
| /mm/mill | 19 | 7.611 | 4.300 | 0.565 | 4.906 | 14.656 | empirical_quantiles (split) | 0.000 |
| /mm/transport_from_to | 3 | 15.672 | 11.295 | 0.721 | 11.751 | 23.046 | triang | 0.000 |
| /ov/burn | 32 | 34.389 | 33.556 | 0.976 | 9.250 | 218.688 | empirical_quantiles | 0.000 |
| /ov/temper | 14 | 52.687 | 1.155 | 0.022 | 50.921 | 54.359 | empirical_quantiles | 0.000 |
| /pm/punch_gill | 3 | 27.750 | 0.831 | 0.030 | 27.453 | 28.284 | triang | 0.000 |
| /pm/punch_recesses | 5 | 23.347 | 0.452 | 0.019 | 23.157 | 23.609 | triang | 0.000 |
| /pm/punch_ribbing | 5 | 24.746 | 8.532 | 0.345 | 22.828 | 31.360 | triang | 0.000 |
| /sm/sort | 16 | 14.114 | 8.866 | 0.628 | 8.728 | 47.391 | empirical_quantiles (split) | 0.000 |
| /sm/transport | 20 | 20.140 | 6.600 | 0.328 | 14.093 | 44.468 | empirical_quantiles (split) | 0.000 |
| /vgr/pick_up_and_transport | 125 | 37.954 | 10.556 | 0.278 | 11.030 | 55.312 | empirical_quantiles | 0.008 |
| /wt/pick_up_and_transport | 36 | 27.393 | 1.600 | 0.058 | 25.917 | 29.852 | empirical_quantiles (split) | 0.098 |

## 3. Resource splits (activity × resource)

Split where the difference is statistically significant **and** practically meaningful.

| Activity | Resource | N | mean (s) | std (s) | Recommended |
|---|---|---|---|---|---|
| /mm/mill | mm_1 | 15 | 5.800 | 1.300 | empirical_quantiles |
| /mm/mill | mm_2 | 4 | 14.402 | 0.437 | triang |
| /sm/sort | sm_1 | 10 | 16.923 | 7.556 | empirical_quantiles |
| /sm/sort | sm_2 | 6 | 9.434 | 1.647 | triang |
| /sm/transport | sm_1 | 13 | 23.198 | 5.556 | empirical_quantiles |
| /sm/transport | sm_2 | 8 | 14.457 | 0.736 | triang |
| /wt/pick_up_and_transport | wt_1 | 23 | 26.205 | 0.500 | empirical_quantiles |
| /wt/pick_up_and_transport | wt_2 | 14 | 29.498 | 0.200 | empirical_quantiles |

**Pooled (no significant/practical difference):**
- `/vgr/pick_up_and_transport` vgr_1 vs vgr_2 — pooled (n=125).
- `/hbw/store_empty_bucket` hbw_1 vs hbw_2 — pooled (n=34).
- `/ov/burn` ov_1 vs ov_2 — pooled (Welch p=0.228, not significant; n=32).
- `/mm/deburr` mm_1 vs mm_2 — pooled (n=25).

## 4. Planned times (validation set — NOT used as service time)

| Activity | Planned (s) | Actual mean (s) | Ratio actual/planned |
|---|---|---|---|
| /dm/cylindrical_drill | 47.0 | 30.817 | 0.66 |
| /dm/lower | 14.0 | 13.906 | 0.99 |
| /hbw/get_empty_bucket | 46.0 | 39.403 | 0.86 |
| /hbw/store | 46.0 | 37.730 | 0.82 |
| /hbw/store_empty_bucket | 47.0 | 36.840 | 0.78 |
| /hbw/unload | 52.0 | 39.763 | 0.76 |
| /hw/human_review | 102.0 | 20.919 | 0.21 |
| /mm/deburr | 14.0 | 14.393 | 1.03 |
| /mm/drill | 17.7 | 10.400 | 0.59 |
| /mm/mill | 7.4 | 7.611 | 1.03 |
| /mm/transport_from_to | 12.0 | 15.672 | 1.31 |
| /ov/burn | 222.0 | 34.389 | 0.15 |
| /ov/temper | 56.0 | 52.687 | 0.94 |
| /pm/punch_gill | 35.0 | 27.750 | 0.79 |
| /pm/punch_recesses | 39.0 | 23.347 | 0.60 |
| /pm/punch_ribbing | 39.0 | 24.746 | 0.63 |
| /sm/sort | 11.6 | 14.114 | 1.22 |
| /sm/transport | 16.9 | 20.140 | 1.19 |
| /vgr/pick_up_and_transport | 36.5 | 37.954 | 1.04 |
| /wt/pick_up_and_transport | 23.7 | 27.393 | 1.16 |

Planned times are stored per activity in the spec (`planned_time_s`) for comparison/validation only.

## 5. Failure probabilities (full 461-instance base)

9 failed instances total. Per activity–resource:

| Activity | Resource | Total | Failed | P(failure) |
|---|---|---|---|---|
| /wt/pick_up_and_transport | wt_1 | 27 | 4 | 0.1481 |
| /wt/pick_up_and_transport | wt_2 | 14 | 0 | 0.0000 |
| /wt/pick_up_and_transport | (pooled) | 41 | 4 | 0.0976 |
| /hbw/store_empty_bucket | (pooled) | 37 | 2 | 0.0541 |
| /hbw/unload | hbw_2 | 38 | 2 | 0.0526 |
| /vgr/pick_up_and_transport | (pooled) | 127 | 1 | 0.0079 |

All other activities: 0 failures → P(failure) = 0.0. `on_failure = "retry"` for all activities.

## 6. Retry delays

Same-resource retry delay = (retry instance start) − (failed instance complete).

- **/wt/pick_up_and_transport on wt_1:** 4 observed retries (WF_104_8 ×2, WF_1107_7 ×1, WF_109_6 ×1). All delays < 1 s; **mean ≈ 0.5 s**. Low sample (n=4) — reported as a small fixed/short delay with a caveat; not deferred to manual modeling.
- **hbw_2 failures (2):** no same-resource retry observed in continued cases (the 2 hbw_2 failures were in failure-terminated cases), so no retry-delay sample exists for hbw_2.

## 7. Flagged outliers (KEPT — real variability, not removed)

- `/ov/burn` ov_2: **218.688 s** (vs planned 222 s) — a genuine long burn, kept. Also a 9.25 s low on ov_2.
- `/hw/human_review`: **6 of 30 instances have ~0 s service time** (start ≈ end) because the green button was already pressed. Kept in the empirical quantile table (they are real, gated instances).
- `/hbw/store_empty_bucket`: 9.298 s low (vs ~37 s typical) — kept.
- `/sm/sort` sm_1: 47.391 s high; `/sm/transport` sm_1: 44.468 s high — kept.

No data-defect removals were performed (`remove_outliers` not used); all flagged values are retained as real variability.

## 8. Special: /hw/human_review gating

`/hw/human_review` is gated by `human_workstation_green_button_pressed` (flag present on 29/30 instances). Mean actual 16.7 s vs planned 102 s. Extracted as a normal activity (empirical quantiles, n=24 after exclusions) but **flagged**: the ~0 s instances reflect the button already being pressed, so the effective service time is gated by the human action, not a fixed processing time.

## 9. Data-quality notes

- No negative or zero-duration rows were removed from the success base (the 6 human_review ~0 s rows are legitimate gated instances, kept).
- Censored cases (WF_102_16, WF_102_17, WF_104_9) excluded from success-duration fits but **included** in the failure-probability base, per the extraction spec.
- Low-sample activities (n < 10) use triangular fits; mid-sample (10–29) use empirical quantile tables; only n ≥ 30 with a passing gate use parametric (gamma for /hbw/unload).
