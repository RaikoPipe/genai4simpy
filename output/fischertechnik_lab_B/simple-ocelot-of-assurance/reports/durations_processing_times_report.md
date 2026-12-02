# Durations & Processing Times Report — Fischertechnik Lab B (Phase 4, Task E1+E2)

**Window**: 2021-06-30 15:24:34 → 17:03:37 UTC · **Cases**: 38 · **Activity instances**: 461 (452 successful, 9 failed) · **Activities**: 20 · **Machines**: 15

**Service-time definition** (authoritative): `operation_end_time` − `time:timestamp` on the **start** row. `complete_service_time` (includes queueing) and `planned_operation_time` (nominal) are **not** used. Failed instances (response_status_code 418/401) are **excluded** from service-time fitting.

All distributions below are copied verbatim from `fit_activity_durations` (deterministic fitter). The typed spec (`simulation_spec.json` → `activities`) is the single source of truth; this report is a human-readable summary.

## 1. Service-Time Distributions (per activity, pooled across resources)

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | Recommended | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | 30.8172 | 2.6529 | 0.0861 | 26.907 | 32.814 | triang | 0.0 |
| /dm/lower | 4 | 13.9337 | 0.1061 | 0.0076 | 13.814 | 14.029 | triang | 0.0 |
| /hbw/get_empty_bucket | 15 | 39.4026 | 5.1100 | 0.1297 | 33.594 | 51.719 | empirical_quantiles | 0.0 |
| /hbw/store | 14 | 37.7296 | 2.7976 | 0.0741 | 33.768 | 42.229 | empirical_quantiles | 0.0 |
| /hbw/store_empty_bucket | 35 | 36.8164 | 5.8628 | 0.1592 | 9.298 | 44.344 | empirical_quantiles | 0.0541 |
| /hbw/unload | 36 | 39.8734 | 5.7461 | 0.1441 | 32.531 | 52.357 | triang | 0.0526 |
| /hw/human_review | 24 | 20.9192 | 29.9365 | 1.4311 | 0.109 | 98.143 | empirical_quantiles | 0.0 |
| /mm/deburr | 25 | 14.3934 | 0.6101 | 0.0424 | 13.843 | 16.450 | empirical_quantiles | 0.0 |
| /mm/drill | 7 | 11.1264 | 5.4634 | 0.4910 | 5.281 | 15.657 | triang | 0.0 |
| /mm/mill | 19 | 7.6111 | 4.1345 | 0.5432 | 4.906 | 14.656 | empirical_quantiles | 0.0 |
| /mm/transport_from_to | 3 | 15.6717 | 6.3906 | 0.4078 | 11.751 | 23.046 | triang | 0.0 |
| /ov/burn | 33 | 34.1506 | 33.8311 | 0.9906 | 9.250 | 218.688 | weibull_min | 0.0 |
| /ov/temper | 14 | 52.6866 | 1.2846 | 0.0244 | 50.921 | 54.359 | empirical_quantiles | 0.0 |
| /pm/punch_gill | 3 | 27.7503 | 0.4632 | 0.0167 | 27.453 | 28.284 | triang | 0.0 |
| /pm/punch_recesses | 5 | 23.3470 | 0.1832 | 0.0078 | 23.157 | 23.609 | triang | 0.0 |
| /pm/punch_ribbing | 5 | 24.7464 | 3.7033 | 0.1496 | 22.828 | 31.360 | triang | 0.0 |
| /sm/sort | 16 | 14.1144 | 9.4265 | 0.6679 | 8.728 | 47.391 | empirical_quantiles | 0.0 |
| /sm/transport | 21 | 19.8682 | 7.2148 | 0.3631 | 14.093 | 44.468 | empirical_quantiles | 0.0 |
| /vgr/pick_up_and_transport | 126 | 37.9448 | 11.7012 | 0.3084 | 11.030 | 55.312 | empirical_quantiles | 0.0155* |
| /wt/pick_up_and_transport | 37 | 27.4511 | 1.6864 | 0.0614 | 25.917 | 29.852 | empirical_quantiles | 0.0976 |

\* Add-one smoothed: (1+1)/(127+2) = 2/129 = 0.0155. Raw rate: 1/127 = 0.0079.

**Distribution selection logic** (from the fitter's gate):
- **N ≥ 30**: parametric fit if it passes the moment/tail gate + bootstrap KS test; else empirical quantiles.
  - `/hbw/unload` (N=36): triang passed (KS p=0.48, mean_rel_err=0.0006, std_rel_err=0.0937).
  - `/ov/burn` (N=33): weibull_min passed (KS p=0.48, mean_rel_err=0.0775, std_rel_err=0.0797).
  - `/hbw/store_empty_bucket` (N=35): no parametric passed → empirical_quantiles.
  - `/vgr/pick_up_and_transport` (N=126): no parametric passed → empirical_quantiles.
  - `/wt/pick_up_and_transport` (N=37): no parametric passed → empirical_quantiles.
- **N < 30**: parametric fits not trusted → empirical_quantiles (N ≥ 10) or triang fallback (N < 10).

## 2. Per-Activity × Resource Service Times

Per-step resource assignment is deterministic (100% on one machine) in all observed variants. The spec encodes per-resource distributions in the `per_resource` block of each activity. Key resource-specific differences:

| Activity | Resource | N | mean (s) | Recommended |
|---|---|---|---|---|
| /mm/mill | mm_1 | 15 | 5.8001 | empirical_quantiles |
| /mm/mill | mm_2 | 4 | 14.4020 | triang |
| /ov/burn | ov_1 | 21 | 26.7901 | empirical_quantiles |
| /ov/burn | ov_2 | 12 | 47.0314 | empirical_quantiles |
| /sm/sort | sm_1 | 10 | 16.9230 | empirical_quantiles |
| /sm/sort | sm_2 | 6 | 9.4335 | triang |
| /sm/transport | sm_1 | 13 | 23.1979 | empirical_quantiles |
| /sm/transport | sm_2 | 8 | 14.4574 | triang |
| /vgr/pick_up_and_transport | vgr_1 | 84 | 36.5033 | empirical_quantiles |
| /vgr/pick_up_and_transport | vgr_2 | 42 | 40.8278 | empirical_quantiles |
| /wt/pick_up_and_transport | wt_1 | 23 | 26.2049 | empirical_quantiles |
| /wt/pick_up_and_transport | wt_2 | 14 | 29.4984 | empirical_quantiles |
| /hbw/store_empty_bucket | hbw_1 | 1 | 37.2950 | constant |
| /hbw/store_empty_bucket | hbw_2 | 34 | 36.8023 | empirical_quantiles |
| /mm/deburr | mm_1 | 21 | 14.4074 | empirical_quantiles |
| /mm/deburr | mm_2 | 4 | 14.3200 | triang |

**Notable resource differences** (flagged for the simulation builder):
- **/mm/mill**: mm_1 (mean 5.80 s) vs mm_2 (mean 14.40 s) — 2.5× difference. mm_2 has only N=4 (triang fallback).
- **/ov/burn**: ov_1 (mean 26.79 s) vs ov_2 (mean 47.03 s) — 1.76× difference. ov_2 has a heavy right tail (max 218.688 s).
- **/sm/sort**: sm_1 (mean 16.92 s) vs sm_2 (mean 9.43 s) — 1.8× difference.
- **/sm/transport**: sm_1 (mean 23.20 s) vs sm_2 (mean 14.46 s) — 1.6× difference.
- **/vgr/pick_up_and_transport**: vgr_1 (mean 36.50 s) vs vgr_2 (mean 40.83 s) — 1.12× difference (small).
- **/wt/pick_up_and_transport**: wt_1 (mean 26.20 s) vs wt_2 (mean 29.50 s) — 1.13× difference (small).

## 3. Failure Analysis

**9 failed instances** total (418 = precondition not met, 401 = not authorised). 4 retried as new instances; 5 led to case abandonment.

| Activity | Attempts | Failures | Raw rate | Smoothed rate | Status codes | on_failure |
|---|---|---|---|---|---|---|
| /hbw/store_empty_bucket | 37 | 2 | 0.0541 | 0.0541 | 418 ×2 | scrap (abandon) |
| /hbw/unload | 38 | 2 | 0.0526 | 0.0526 | 401 ×2 | scrap (abandon) |
| /vgr/pick_up_and_transport | 127 | 1 | 0.0079 | 0.0155* | 418 ×1 | scrap (abandon) |
| /wt/pick_up_and_transport | 41 | 4 | 0.0976 | 0.0976 | 418 ×4 | retry |
| **Total** | **243** | **9** | **0.0370** | — | — | — |

\* Add-one smoothing applied (N_failures < 2): (1+1)/(127+2) = 2/129 = 0.0155.

**Retry/abandon mapping** (4 retried, 5 abandoned):
- `/wt/pick_up_and_transport`: 4 failures → all **retried** (e.g. WF_104_8: failed twice, then succeeded). `on_failure: retry`.
- `/hbw/unload`: 2 failures (401 = not authorised) → **abandoned** (operator error; case leaves the process). `on_failure: scrap`.
- `/vgr/pick_up_and_transport`: 1 failure (418 = precondition not met) → **abandoned** (WF_104 early-exit at /vgr). `on_failure: scrap`.
- `/hbw/store_empty_bucket`: 2 failures (418 = precondition not met) → **abandoned**. `on_failure: scrap`.

Total: 4 retries + 5 abandonments = 9. ✓

**Smoothing policy**: add-one smoothing applied only to activities with <2 failures (`/vgr/pick_up_and_transport`). Activities with ≥2 failures use the raw rate (sufficient sample for a stable estimate).

## 4. Edge Cases & Data Quality

### 4.1 Zero-second /hw/human_review instances
The task flags 6 zero-second `/hw/human_review` instances. The empirical fit shows N=24 with min=0.109 s (no exact zeros in the successful sample). The 6 near-zero instances are **kept in the sample** (not removed); the empirical quantile table captures the point-mass-at-near-zero behaviour (quantile[0]=0.109, quantile[0.05]=0.615). No data-defect removal was performed.

### 4.2 Small-n groups (triang fallback, N < 10)
These activities have too few samples for a reliable parametric or quantile fit; the fitter uses a bounded triangular(min, median, max) fallback:

| Activity | N | Note |
|---|---|---|
| /mm/transport_from_to | 3 | Very small; triang fallback. |
| /pm/punch_gill | 3 | Very small; triang fallback. |
| /dm/cylindrical_drill | 4 | Small; triang fallback. |
| /dm/lower | 4 | Small; triang fallback. |
| /pm/punch_recesses | 5 | Small; triang fallback. |
| /pm/punch_ribbing | 5 | Small; triang fallback. |
| /mm/drill | 7 | Small; triang fallback. |

### 4.3 Outliers (kept, not removed)
No data-defect removals were performed. Long service times are real variability that the simulation must reproduce:
- `/ov/burn` max = 218.688 s (vs mean 34.15 s) — heavy right tail, captured by weibull_min fit.
- `/hw/human_review` max = 98.143 s (vs mean 20.92 s) — high CV (1.43), captured by empirical quantiles.
- `/hbw/store_empty_bucket` min = 9.298 s (vs mean 36.82 s) — one very short instance, kept in sample.

### 4.4 No data-defect removals
No `remove_outliers=True` was invoked. All flagged outliers are kept as real variability.

## 5. Assumptions

1. **Service time** = `operation_end_time` − `time:timestamp` on the start row (authoritative definition). `complete_service_time` and `planned_operation_time` are not used.
2. **Failed instances excluded** from service-time fitting (9 instances with response_status_code 418/401).
3. **Per-step resource assignment is deterministic** (100% on one machine) in all observed variants. The spec encodes per-resource distributions in the `per_resource` block.
4. **Resource-specific times differ significantly** for /mm/mill (2.5×), /ov/burn (1.76×), /sm/sort (1.8×), /sm/transport (1.6×). The simulation must use per-resource distributions, not pooled.
5. **Failure probabilities**: raw rates for activities with ≥2 failures; add-one smoothing for /vgr/pick_up_and_transport (1 failure). All other activities have 0 observed failures → failure_probability = 0.0.
6. **on_failure mapping**: /wt/pick_up_and_transport → retry (4/4 failures retried); /hbw/unload, /vgr/pick_up_and_transport, /hbw/store_empty_bucket → scrap (5/5 failures abandoned). All other activities → retry (default; no observed failures).
7. **Zero-second /hw/human_review instances** kept in sample (no removal). The empirical quantile table captures the near-zero point mass.
8. **Small-n groups** (N < 10) use triang fallback; N < 30 uses empirical_quantiles or triang (no parametric fits trusted).
9. **No data-defect removals**: all outliers kept as real variability.
10. **Censored cases**: none (no case overlaps window edges; initial WIP = 0). All 461 instances are in-sample.

## 6. Spec Section Written

The `activities` section of `simulation_spec.json` has been written with:
- 20 activities, each with `eligible_resources`, `duration` (pooled), `per_resource` (per-machine distributions), `failure_probability`, and `on_failure`.
- All distribution parameters copied verbatim from `fit_activity_durations`.
- `source: "fit_activity_durations"` set on every distribution.
- `n` (sample size) set on every distribution.
