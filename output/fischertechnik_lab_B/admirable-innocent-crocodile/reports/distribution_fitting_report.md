# Distribution Fitting Report — Fischertechnik Lab B

**Phase 4 — Distribution review & finalisation**
Data: `eventlog_cleaned.parquet` (1383 rows × 12 cols, 461 activity instances, 38 cases)
Duration semantics: actual processing time = `operation_end_time − time:timestamp` on the `start` row only; planned = `planned_operation_time` (s).

## 1. Scope & estimation base

- **Processing times** fitted on **successful instances only**: the 9 failed instances and the 3 failure-terminated (censored) cases `WF_102_16`, `WF_102_17`, `WF_104_9` are excluded from the duration base (per `initial_state.excluded_from_estimation`).
- **Failure probabilities** computed on the **full attempt base of 461 instances** (all 9 failures), pooled within resource class for low-sample combos — per the extraction plan.
- **Arrival process** fitted on **all 38 cases** (two-regime burst model).
- **Retry delays** reported from the low-sample retry observations with a caveat.

## 2. Fitting gate (enforced by `fit_activity_durations`)

A **parametric** family is used **only if ALL** hold:
1. N ≥ 30
2. theoretical mean within **15 %** of the empirical mean
3. theoretical std within **25 %** of the empirical std
4. p99 ≤ 2 × observed max (tail gate)
5. non-degenerate parameters
6. **parametric-bootstrap KS test** (Lilliefors-type: parameters re-estimated in every bootstrap sample, B=99) does **not** reject at 5 %

Otherwise a **bounded empirical fallback** is used: the **empirical quantile table** (inverse-CDF sampling, `np.interp(rng.uniform(), quantile_probs, quantiles)`), or **triangular(min, median, max)** for N < 10. No distribution is replaced by its mean — variability is preserved.

## 3. Activity processing times (pooled per plan hierarchy)

| Parameter (activity) | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | ⚠️ triang | 30.817 | 30.498 | 2.653 | — | n/a | ⚠️ N<30 fallback |
| /dm/lower | 3 | ⚠️ triang | 13.906 | 13.906 | 0.111 | — | n/a | ⚠️ N<30 fallback |
| /hbw/get_empty_bucket | 15 | ⚠️ empirical_quantiles | 39.403 | 39.403 | 5.110 | 5.110 | n/a | ⚠️ N<30 fallback |
| /hbw/store | 14 | ⚠️ empirical_quantiles | 37.730 | 37.730 | 2.798 | 2.798 | n/a | ⚠️ N<30 fallback |
| /hbw/store_empty_bucket | 34 | ⚠️ empirical_quantiles | 36.840 | 36.840 | 5.949 | 5.949 | n/a | ⚠️ gate-fail fallback |
| /hbw/unload | 35 | **gamma** (a=0.8537, loc=32.531, scale=7.0727) | 39.763 | 38.569 | 5.791 | 6.535 | **0.30** | ✅ PASS |
| /hw/human_review | 24 | ⚠️ empirical_quantiles | 20.919 | 20.919 | 29.937 | 29.937 | n/a | ⚠️ N<30 fallback |
| /mm/deburr | 25 | ⚠️ empirical_quantiles | 14.393 | 14.393 | 0.610 | 0.610 | n/a | ⚠️ N<30 fallback |
| /mm/drill | 6 | ⚠️ triang | 10.400 | 10.434 | 5.603 | — | n/a | ⚠️ N<30 fallback |
| /mm/mill | 19 | ⚠️ empirical_quantiles | 7.611 | 7.611 | 4.134 | 4.134 | n/a | ⚠️ N<30 fallback |
| /mm/transport_from_to | 3 | ⚠️ triang | 15.672 | 15.672 | 6.391 | — | n/a | ⚠️ N<30 fallback |
| /ov/burn | 32 | ⚠️ empirical_quantiles | 34.389 | 34.389 | 34.344 | 34.344 | n/a | ⚠️ gate-fail fallback |
| /ov/temper | 14 | ⚠️ empirical_quantiles | 52.687 | 52.687 | 1.285 | 1.285 | n/a | ⚠️ N<30 fallback |
| /pm/punch_gill | 3 | ⚠️ triang | 27.750 | 27.750 | 0.463 | — | n/a | ⚠️ N<30 fallback |
| /pm/punch_recesses | 5 | ⚠️ triang | 23.347 | 23.380 | 0.183 | — | n/a | ⚠️ N<30 fallback |
| /pm/punch_ribbing | 5 | ⚠️ triang | 24.746 | 25.791 | 3.703 | — | n/a | ⚠️ N<30 fallback |
| /sm/sort | 16 | ⚠️ empirical_quantiles | 14.114 | 14.114 | 9.426 | 9.426 | n/a | ⚠️ N<30 fallback |
| /sm/transport | 20 | ⚠️ empirical_quantiles | 20.140 | 20.140 | 7.291 | 7.291 | n/a | ⚠️ N<30 fallback |
| /vgr/pick_up_and_transport | 125 | ⚠️ empirical_quantiles | 37.954 | 37.954 | 11.748 | 11.748 | n/a | ⚠️ gate-fail fallback |
| /wt/pick_up_and_transport | 36 | ⚠️ empirical_quantiles | 27.393 | 27.393 | 1.673 | 1.673 | n/a | ⚠️ gate-fail fallback |

Notes:
- For **empirical_quantiles**, Fit mean/std equal the empirical values by construction (the table is the sample's own CDF); no in-sample KS test is reported (it would be trivially passed).
- For **triang** fallbacks the tool reports only the theoretical mean; the fit std is not reported (marked "—").
- **`/hbw/unload`** is the only activity whose parametric fit cleared every gate (gamma, bootstrap KS p=0.30, mean within 3.0 %, std within 12.8 %, tail ratio 1.20).

### 3.1 Per-resource splits (where the plan requires resource-specific behaviour)

The primary `duration` is the pooled activity-level fit; `duration_by_resource` carries the finer per-resource distributions for routing.

| Activity | Resource | N | Recommended | Emp. mean |
|---|---|---|---|---|
| /mm/mill | mm_1 | 15 | ⚠️ empirical_quantiles | 5.800 |
| /mm/mill | mm_2 | 4 | ⚠️ triang | 14.402 |
| /sm/sort | sm_1 | 10 | ⚠️ empirical_quantiles | 16.923 |
| /sm/sort | sm_2 | 6 | ⚠️ triang | 9.434 |
| /sm/transport | sm_1 | 13 | ⚠️ empirical_quantiles | 23.198 |
| /sm/transport | sm_2 | 8 | ⚠️ triang | 14.457 |
| /wt/pick_up_and_transport | wt_1 | 23 | ⚠️ empirical_quantiles | 26.205 |
| /wt/pick_up_and_transport | wt_2 | 14 | ⚠️ empirical_quantiles | 29.498 |

All per-resource splits are low-sample (N<30) and therefore use bounded empirical fallbacks. `/wt` shows a clear resource split (wt_1 ≈ 26.2 s vs wt_2 ≈ 29.5 s), so the per-resource tables are retained.

## 4. Failure probabilities (full 461-instance base)

| Activity | Resource(s) | Attempts (full base) | Failures | Failure prob |
|---|---|---|---|---|
| /hbw/store_empty_bucket | hbw_1, hbw_2 (pooled) | 37 | 2 | **0.0541** |
| /hbw/unload | hbw_2 | 38 | 2 | **0.0526** |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 (pooled) | 127 | 1 | **0.0079** |
| /wt/pick_up_and_transport | wt_1, wt_2 (pooled) | 41 | 4 | **0.0976** |
| /wt/pick_up_and_transport | wt_1 (per-resource) | 27 | 4 | 0.1481 |
| /wt/pick_up_and_transport | wt_2 (per-resource) | 14 | 0 | 0.0 |

All other activities: 0 failures → `failure_probability = 0.0`. Total failures = 2+2+1+4 = **9** ✓. `on_failure = "retry"` for all.

> Note: the `fit_activity_durations` tool reports failure probabilities on the *reduced* base (censored cases excluded, e.g. unload 0/35). The spec correctly uses the **full 461 base** per the extraction plan, so the spec values (0.0526, 0.0541, 0.0079, 0.0976) are retained.

## 5. Arrival process (two-regime burst model, all 38 cases)

| Parameter | N | Recommended | Emp. mean | Notes |
|---|---|---|---|---|
| burst_size | 14 | categorical {1,2,4,5,6,9} | 2.714 | probs [0.5714, 0.0714, 0.1429, 0.0714, 0.0714, 0.0714]; 14×2.714 = 38 cases ✓ |
| intra_burst_iat | 24 | ⚠️ empirical_quantiles | 2.444 | n = 38−14 = 24 ✓; range 0.56–9.87 s |
| inter_burst_gap | 13 | ⚠️ empirical_quantiles | 394.672 | n = 14−1 = 13 ✓; range 32.3–1336.6 s (long gaps kept — part of the arrival process) |

Both IAT distributions are low-sample (N<30) → bounded empirical quantile fallbacks. The long inter-burst gaps are **not** trimmed (they are genuine structure of the arrival process).

## 6. Retry delays (low sample — caveat)

- Observed on `/wt/pick_up_and_transport` (wt_1): **4** same-resource retries (WF_104_8 ×2, WF_1107_7 ×1, WF_109_6 ×1), all **< 1 s**.
- Reported as `retry_delay_s = {mean: 0.5, n: 4}` with a caveat: **low sample — use as a small fixed/short delay**, not a fitted distribution.

## 7. Flagged poor fits & caveats

- **Only 1/20** activities yielded a gate-passing parametric fit (`/hbw/unload`, gamma). This is expected: most activities have N<30, and the four N≥30 activities (`/hbw/store_empty_bucket`, `/ov/burn`, `/vgr/pick_up_and_transport`, `/wt/pick_up_and_transport`) have **bimodal / heavy-tailed** shapes (e.g. `/ov/burn` has a 218.7 s outlier and a 9.25 s low; `/vgr` is right-skewed) that no single parametric family in the candidate set (norm, expon, lognorm, gamma, weibull_min, uniform, triang) could capture within the moment/tail/bootstrap-KS gates. The **empirical quantile table** is the correct, variability-preserving fallback for these.
- **`/ov/burn`** 218.7 s outlier and **`/hw/human_review`** 6 near-zero (0 s) service times (button already pressed) are **kept** as real variability (no documented data defect → no `remove_outliers`).
- **`/hw/human_review`** is gated by `human_workstation_green_button_pressed` (flag present on 29/30 instances); mean 20.9 s vs planned 102 s — the large gap is behavioural, not a fitting artefact.
- **Low-sample (N<10)** activities use triangular(min, median, max): `/dm/cylindrical_drill` (4), `/dm/lower` (3), `/mm/drill` (6), `/mm/transport_from_to` (3), `/pm/punch_gill` (3), `/pm/punch_recesses` (5), `/pm/punch_ribbing` (5).
- **Pooling decisions**: durations pooled at activity level per the hierarchy (activity × resource → resource class → activity); per-resource tables retained only where the plan flags resource-specific behaviour (`/mm/mill`, `/sm/sort`, `/sm/transport`, `/wt`). Failure probabilities pooled within resource class for low-sample combos.

## 8. Conclusion

All 20 activity processing-time distributions, the 4 failure probabilities, the two-regime arrival model, and the retry-delay caveat in the spec `activities`/`arrivals` sections were **verified against the `fit_activity_durations` tool output and the extraction plan and confirmed correct** — families, parameters, quantile tables, means, `n`, and `source` all match. **No numeric changes were required**; the spec is finalised as drafted. The planned-time comparison set (`planned_time_s`) is left untouched.
