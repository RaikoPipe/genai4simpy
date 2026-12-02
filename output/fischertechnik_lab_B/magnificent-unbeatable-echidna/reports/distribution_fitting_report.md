# Distribution Fitting Report — fischertechnik_lab_B / magnificent-unbeatable-echidna

**Phase 4 — distribution review & finalisation → spec `activities` + `arrivals`**
Source: `work_files/eventlog_cleaned.parquet` (461 activity instances, 38 cases, 20 activities, 15 resources; window 2021-06-30 15:24:34 → 17:03:37 UTC). Service time = `operation_end_time` − `start`-row timestamp; 9 failed instances excluded from service-time fits (used for per-attempt failure probabilities); 6 zero-duration `/hw/human_review` instances excluded by the fitter's min-duration>0 default.

## 1. Fitting gate (restated)

A parametric family is used **only if all** hold: N ≥ 30; theoretical mean within 15 % and std within 25 % of the empirical moments; p99 ≤ 2 × observed max; non-degenerate parameters; and the parametric-bootstrap KS test (Lilliefors-type: parameters re-estimated in every bootstrap sample, B=99) does not reject at 5 %. Otherwise the **empirical quantile table** (inverse-CDF sampling) is used, or **triangular(min, median, max)** for N < 10. No fallback was replaced by a rejected parametric fit, and no distribution was replaced by its mean.

**Result: exactly one cell passed the parametric gate — `/hbw/unload` (triang, bootstrap KS p = 0.48).** All other cells use the empirical quantile table (n ≥ 10) or the triangular fallback (n < 10).

## 2. Activity service-time distributions (final)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 ⚠️ | triang (min,med,max) | 30.8172 | 30.4983 | 2.6529 | 1.2874 | n/a | ⚠️ fallback, n<10 |
| /dm/lower | 4 ⚠️ | triang (min,med,max) | 13.9337 | 13.9297 | 0.1061 | 0.0443 | n/a | ⚠️ fallback, n<10 |
| /hbw/get_empty_bucket | 15 ⚠️ | empirical_quantiles | 39.4026 | 39.4026 | 5.1100 | 5.1100 | n/a | ⚠️ fallback, n<30 |
| /hbw/store | 14 ⚠️ | empirical_quantiles | 37.7296 | 37.7296 | 2.7976 | 2.7976 | n/a | ⚠️ fallback, n<30 |
| /hbw/store_empty_bucket | 35 | empirical_quantiles (pooled) | 36.8164 | 36.8164 | 5.8628 | 5.8628 | n/a | ⚠️ fallback, gate failed (norm/gamma KS p=0.01) |
| /hbw/unload | 36 | **triang** (c=1e-06, loc=32.531, scale=22.095) | 39.8734 | 39.8959 | 5.7461 | 5.2078 | **0.48** | ✅ parametric gate passed |
| /hw/human_review | 24 ⚠️ | empirical_quantiles | 20.9192 | 20.9192 | 29.9365 | 29.9365 | n/a | ⚠️ fallback, n<30 |
| /mm/deburr | 25 ⚠️ | empirical_quantiles (pooled) | 14.3934 | 14.3934 | 0.6101 | 0.6101 | n/a | ⚠️ fallback, n<30 |
| /mm/drill | 7 ⚠️ | triang (min,med,max) | 11.1264 | 12.1237 | 5.4634 | 2.4197 | n/a | ⚠️ fallback, n<10 |
| /mm/mill | 19 ⚠️ | empirical_quantiles (pooled, fallback only) | 7.6111 | 7.6111 | 4.1345 | 4.1345 | n/a | ⚠️ fallback, n<30 |
| /mm/transport_from_to | 3 ⚠️ | triang (min,med,max) | 15.6717 | 15.6717 | 6.3906 | 2.6090 | n/a | ⚠️ fallback, n<10 |
| /ov/burn | 33 | empirical_quantiles (pooled) | 34.1506 | 34.1506 | 33.8311 | 33.8311 | n/a | ⚠️ deliberate deviation (see §5) |
| /ov/temper | 14 ⚠️ | empirical_quantiles | 52.6866 | 52.6866 | 1.2846 | 1.2846 | n/a | ⚠️ fallback, n<30 |
| /pm/punch_gill | 3 ⚠️ | triang (min,med,max) | 27.7503 | 27.7503 | 0.4632 | 0.1891 | n/a | ⚠️ fallback, n<10 |
| /pm/punch_recesses | 5 ⚠️ | triang (min,med,max) | 23.3470 | 23.3803 | 0.1832 | 0.0923 | n/a | ⚠️ fallback, n<10 |
| /pm/punch_ribbing | 5 ⚠️ | triang (min,med,max) | 24.7464 | 25.7913 | 3.7033 | 1.9702 | n/a | ⚠️ fallback, n<10 |
| /sm/sort | 16 ⚠️ | empirical_quantiles (pooled, fallback only) | 14.1144 | 14.1144 | 9.4265 | 9.4265 | n/a | ⚠️ fallback, n<30 |
| /sm/transport | 21 ⚠️ | empirical_quantiles (pooled, fallback only) | 19.8682 | 19.8682 | 7.2148 | 7.2148 | n/a | ⚠️ fallback, n<30 |
| /vgr/pick_up_and_transport | 126 | empirical_quantiles (pooled, fallback only) | 37.9448 | 37.9448 | 11.7012 | 11.7012 | n/a | ⚠️ fallback, gate failed (bimodal) |
| /wt/pick_up_and_transport | 37 | empirical_quantiles (pooled, fallback only) | 27.4511 | 27.4511 | 1.6864 | 1.6864 | n/a | ⚠️ fallback, gate failed |

Fit mean/std for empirical-quantile rows equal the empirical values by construction (the table is the sample's own CDF; no in-sample goodness-of-fit test is meaningful). Fit mean/std for triangular rows are the analytic triangular moments.

## 3. Per-resource cells (`duration_by_resource`, authoritative where present)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /vgr/pick_up_and_transport \| vgr_1 | 84 | empirical_quantiles | 36.5033 | 36.5033 | 13.8229 | 13.8229 | n/a | ⚠️ fallback, gate failed (bimodal 11–21 s / 38–55 s) |
| /vgr/pick_up_and_transport \| vgr_2 | 42 | empirical_quantiles | 40.8278 | 40.8278 | 4.2253 | 4.2253 | n/a | ⚠️ fallback, gate failed |
| /wt/pick_up_and_transport \| wt_1 | 23 ⚠️ | empirical_quantiles | 26.2049 | 26.2049 | 0.5942 | 0.5942 | n/a | ⚠️ fallback, n<30 |
| /wt/pick_up_and_transport \| wt_2 | 14 ⚠️ | empirical_quantiles | 29.4984 | 29.4984 | 0.1275 | 0.1275 | n/a | ⚠️ fallback, n<30 |
| /ov/burn \| ov_1 | 21 ⚠️ | empirical_quantiles | 26.7901 | 26.7901 | 5.2730 | 5.2730 | n/a | ⚠️ fallback, n<30 |
| /ov/burn \| ov_2 | 12 ⚠️ | empirical_quantiles | 47.0314 | 47.0314 | 54.7230 | 54.7230 | n/a | ⚠️ fallback, n<30 (218.7 s outlier kept) |
| /sm/transport \| sm_1 | 13 ⚠️ | empirical_quantiles | 23.1979 | 23.1979 | 7.4290 | 7.4290 | n/a | ⚠️ fallback, n<30 |
| /sm/transport \| sm_2 | 8 ⚠️ | triang (min,med,max) | 14.4574 | 14.4557 | 0.2529 | 0.1503 | n/a | ⚠️ fallback, n<10 |
| /sm/sort \| sm_1 | 10 ⚠️ | empirical_quantiles | 16.9230 | 16.9230 | 11.1529 | 11.1529 | n/a | ⚠️ fallback, n<30 |
| /sm/sort \| sm_2 | 6 ⚠️ | triang (min,med,max) | 9.4335 | 9.4848 | 0.7805 | 0.3395 | n/a | ⚠️ fallback, n<10 |
| /mm/mill \| mm_1 | 15 ⚠️ | empirical_quantiles | 5.8001 | 5.8001 | 2.2975 | 2.2975 | n/a | ⚠️ fallback, n<30 |
| /mm/mill \| mm_2 | 4 ⚠️ | triang (min,med,max) | 14.4020 | 14.4138 | 0.2067 | 0.0908 | n/a | ⚠️ fallback, n<10 |

## 4. Arrival process (final)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| burst_size | 14 ⚠️ | categorical: values [1,2,4,5,6,9], probs [0.5714, 0.0714, 0.1429, 0.0714, 0.0714, 0.0714] | 2.714 | 2.714 | 2.32 | 2.32 | n/a | ⚠️ n<30; exact empirical distribution (categorical) |
| intra_burst_iat | 24 ⚠️ | empirical_quantiles (0.563 → 9.873 s) | 2.4435 | 2.4435 | 2.381 | 2.381 | n/a | ⚠️ fallback, n<30 |
| inter_burst_gap | 13 ⚠️ | empirical_quantiles (32.27 → 1336.65 s) | 394.6721 | 394.6721 | 357.469 | 357.469 | n/a | ⚠️ fallback, n<30, heavy right tail (max ≈ 3.4× mean) |

Model: `two_regime_bursts` (open process; no WIP cap, no completion trigger). Variant mix verified: the empirical mix of the 38 releases matches spec `variants` probabilities exactly (max deviation 0.0); variant assignment is independent of burst membership, so `variants` is unchanged.

## 5. Review decisions (autonomous mode)

1. **All spec distributions verified verbatim against `fit_activity_durations` (activity and activity_resource groupings) and the inter-arrival extraction.** Every `source` and `n` field is set; every family is valid; every recommended mean is consistent with the empirical mean (empirical-quantile rows match by construction; the only parametric row, /hbw/unload, has mean rel. err. 0.06 %).
2. **`/mm/mill` un-pooled (spec change).** The durations agent had pooled mm_1 (n=15, mean 5.8 s) and mm_2 (n=4, mean 14.4 s) because mm_2 had n<5. The machines differ 2.5× and the variant routings bind the step to a concrete machine, so the pooled table would assign a 14 s draw to mm_1 with p≈0.21 and a 5 s draw to mm_2 with p≈0.79 — wrong on both machines. Final: `duration_by_resource` with mm_1 = empirical quantiles (n=15) and mm_2 = triang(min, median, max) fallback (n=4); the pooled table is kept only as fallback.
3. **`/ov/burn` pooled table kept despite a gate-passing parametric fit (documented deviation).** The pooled weibull_min passed the gate (KS p=0.48, mean rel. err. 7.8 %), but the two ovens differ strongly (ov_1 26.8 s vs ov_2 47.0 s, CV 1.16) and the per-resource tables are authoritative. The pooled table is only a fallback, so the empirical quantile table (which reproduces both modes and the 218.7 s outlier) is retained over a parametric approximation of a mixture.
4. **Small-sample final treatment (n < 5 cells).** Pooled to activity level and fitted with the **triangular(min, median, max) fallback** — not constant-at-mean, which would erase the observed spread (e.g. /dm/cylindrical_drill CV 0.086, /pm/punch_ribbing CV 0.15). Affected: /hbw/store_empty_bucket|hbw_1 (n=1), /mm/deburr|mm_2 (n=4, machines statistically indistinguishable: 14.41 vs 14.32 s), /mm/transport_from_to (n=3), /pm/punch_gill (n=3), /dm/cylindrical_drill (n=4), /dm/lower (n=4), /mm/drill (n=7, single machine). The two n=1 cells are absorbed into their pooled activity tables, so no constant distribution appears in the final spec.
5. **Sanity check vs `planned_operation_time`.** The cleaned log's `planned_operation_time` column is entirely empty; values were joined back from the raw `eventlog.parquet` (all 452 fitted instances matched). Per-activity observed/planned mean ratios: 18 of 20 activities within [0.63, 1.39]; per-instance ratio median 1.004 (p5 0.099, p95 1.368). Two deviations investigated, **not** corrected:
   - `/hw/human_review` (ratio 0.18; median 3.5 s vs 102 s nominal): operator-driven green-button step; 6 of 30 instances are 0.0 s auto-approvals. The fitted distribution (median 5.6 s, heavy tail to 98 s) is the correct representation of operator behaviour.
   - `/ov/burn` (ratio 0.16; median 29.5 s vs 222 s nominal): the burn terminates when the target is reached; the 222 s nominal is a worst-case bound, not an expected duration.
   No order-of-magnitude mismatch in any fitted distribution.
6. **Outliers kept (real variability, no data-defect removals):** /ov/burn|ov_2 218.7 s & 121.2 s burns; /hbw/store_empty_bucket 9.3 s; /vgr|vgr_1 bimodality; /hw/human_review 0.0 s instances (excluded only by the fitter's min-duration>0 default, documented).
7. **Arrivals:** empirical quantile tables kept for both time processes (n=13, 24 < 30; gap distribution heavy-tailed, non-exponential) and the exact categorical for burst sizes (n=14). No parametric substitution is supported by the samples.

## 6. Failure probabilities (per attempt, unchanged)

| Activity | failed / attempts | p_failure |
|---|---|---|
| /wt/pick_up_and_transport | 4 / 41 | 0.0976 (wt_1 4/27 = 0.1481, wt_2 0/14) |
| /hbw/store_empty_bucket | 2 / 37 | 0.0541 |
| /hbw/unload | 2 / 38 | 0.0526 |
| /vgr/pick_up_and_transport | 1 / 127 | 0.0079 (vgr_1 1/85 = 0.0118, vgr_2 0/42) |
| all other 16 activities | 0 | 0 |

All activities use `on_failure: retry` (retries appear as new instances in the log).

**Spec changes made in this review:** (a) `/mm/mill` `duration_by_resource` added (mm_1 empirical quantiles, mm_2 triang fallback); (b) `assumptions` updated with the final small-sample treatment, the /ov/burn deviation rationale, the planned-time sanity-check outcome, and the arrivals finalisation. No other distribution was altered.
