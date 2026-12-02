# Distribution Fitting Report — Fischertechnik Lab B (Phase 4 finalisation)

**Scope:** review and finalisation of every distribution in spec `activities` (20 service times, 4 failure probabilities, 1 retry delay) and spec `arrivals` (burst size, intra-burst IAT, inter-burst gap).
**Verification method:** all `fit_activity_durations` results re-run (group_by = `activity` and `activity_resource`) and compared verbatim against the spec; arrivals re-derived independently from the 38 case release timestamps in `eventlog_cleaned.parquet`.

## 1. Fitting gate (restated)

A parametric family is used **only if all** hold: N ≥ 30; theoretical mean within 15 % and std within 25 % of the empirical moments; p99 ≤ 2 × observed max; non-degenerate parameters; and the parametric-bootstrap KS test (parameters re-estimated in every bootstrap sample, Lilliefors-type, B=99) does not reject at 5 %. Otherwise the bounded empirical quantile table (inverse-CDF sampling) is used, or triangular(min, median, max) for N < 10. No fallback was replaced by a rejected parametric fit and no distribution was replaced by its mean.

## 2. Service times (successful instances only; failed attempts kept separate)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 ⚠️ | triang (26.907, 31.774, 32.814) | 30.8172 | 30.4983 | 2.6529 | 1.2874 | n/a | N<10 → triang fallback |
| /dm/lower | 4 ⚠️ | triang (13.814, 13.946, 14.029) | 13.9337 | 13.9297 | 0.1061 | 0.0443 | n/a | N<10 → triang fallback |
| /hbw/get_empty_bucket | 15 ⚠️ | empirical_quantiles | 39.4026 | 39.4026 | 5.1100 | 5.1100 | n/a (in-sample) | N<30 → quantile fallback |
| /hbw/store | 14 ⚠️ | empirical_quantiles | 37.7296 | 37.7296 | 2.7976 | 2.7976 | n/a (in-sample) | N<30 → quantile fallback |
| /hbw/store_empty_bucket | 35 | empirical_quantiles | 36.8164 | 36.8164 | 5.8628 | 5.8628 | n/a (in-sample) | parametric rejected (norm/gamma KS p=0.01) → quantile fallback |
| /hbw/unload | 36 | triang (c=1e-06, loc=32.530974, scale=22.094764) | 39.8734 | 39.8959 | 5.7461 | 5.2078 | 0.48 | **PASS** (mean err 0.06 %, std err 9.4 %) |
| /hw/human_review | 24 ⚠️ | empirical_quantiles | 20.9192 | 20.9192 | 29.9365 | 29.9365 | n/a (in-sample) | N<30 → quantile fallback |
| /mm/deburr | 25 ⚠️ | empirical_quantiles | 14.3934 | 14.3934 | 0.6101 | 0.6101 | n/a (in-sample) | N<30 → quantile fallback |
| /mm/drill | 7 ⚠️ | triang (5.281, 15.433, 15.657) | 11.1264 | 12.1237 | 5.4634 | 2.4197 | n/a | N<10 → triang fallback |
| /mm/mill | 19 ⚠️ | empirical_quantiles | 7.6111 | 7.6111 | 4.1345 | 4.1345 | n/a (in-sample) | N<30 → quantile fallback |
| /mm/transport_from_to | 3 ⚠️ | triang (11.751, 12.218, 23.046) | 15.6717 | 15.6717 | 6.3906 | 2.6090 | n/a | N<10 → triang fallback |
| /ov/burn | 33 | weibull_min (c=0.554599, loc=20.781, scale=9.52938) | 34.1506 | 36.7987 | 33.8311 | 31.1334 | 0.48 | **PASS** (mean err 7.8 %, std err 8.0 %) |
| /ov/temper | 14 ⚠️ | empirical_quantiles | 52.6866 | 52.6866 | 1.2846 | 1.2846 | n/a (in-sample) | N<30 → quantile fallback |
| /pm/punch_gill | 3 ⚠️ | triang (27.453, 27.514, 28.284) | 27.7503 | 27.7503 | 0.4632 | 0.1891 | n/a | N<10 → triang fallback |
| /pm/punch_recesses | 5 ⚠️ | triang (23.157, 23.375, 23.609) | 23.3470 | 23.3803 | 0.1832 | 0.0923 | n/a | N<10 → triang fallback |
| /pm/punch_ribbing | 5 ⚠️ | triang (22.828, 23.186, 31.360) | 24.7464 | 25.7913 | 3.7033 | 1.9702 | n/a | N<10 → triang fallback |
| /sm/sort | 16 ⚠️ | empirical_quantiles | 14.1144 | 14.1144 | 9.4265 | 9.4265 | n/a (in-sample) | N<30 → quantile fallback |
| /sm/transport | 21 ⚠️ | empirical_quantiles | 19.8682 | 19.8682 | 7.2148 | 7.2148 | n/a (in-sample) | N<30 → quantile fallback |
| /vgr/pick_up_and_transport | 126 | empirical_quantiles | 37.9448 | 37.9448 | 11.7012 | 11.7012 | n/a (in-sample) | parametric rejected (triang/uniform/norm KS p=0.01) → quantile fallback |
| /wt/pick_up_and_transport | 37 | empirical_quantiles | 27.4511 | 27.4511 | 1.6864 | 1.6864 | n/a (in-sample) | parametric rejected (weibull/lognorm/gamma/uniform fail moment or KS gate) → quantile fallback |

Notes:
- For `empirical_quantiles` the fit mean/std equal the empirical ones by construction (the table is the sample's own CDF); no in-sample KS test is meaningful.
- For `triang` fallbacks the fit mean/std are the triangular moments of (min, median, max); they differ from the empirical moments because N < 10 makes the sample moments unreliable — the fallback is the tool's prescribed rule, not a rejected parametric fit.
- **Resource-split check (activity × resource re-fit):** `/vgr/pick_up_and_transport` is the only activity with both combos at N ≥ 15 (vgr_1 n=84, vgr_2 n=42); median difference (43.31 − 41.59)/41.59 = **4.1 % < 10 %** → fails the materiality test, **pooled fit kept**. All other multi-resource activities have at least one combo with n < 15 and are pooled within class per the extraction plan (`/wt` wt_2 n=14, `/ov/burn` ov_2 n=12, `/mm/mill` mm_2 n=4, `/mm/deburr` mm_2 n=4, `/mm/transport_from_to` n=1/2, `/sm/*` both <15, `/hbw/store_empty_bucket` hbw_1 n=1). The `/wt` class shows a 12.6 % mean difference (wt_1 26.20 s vs wt_2 29.50 s) but is pooled because wt_2 n=14 < 15 (low-sample rule); the pooled quantile table covers both regimes (25.9–29.9 s).
- Outliers kept (no data-defect removals): `/ov/burn` max 218.688 s, `/hw/human_review` max 98.143 s, `/hbw/store_empty_bucket` min 9.298 s, `/sm/sort` max 47.391 s.
- `/hw/human_review`: 30 successful starts, 6 with zero duration (green button already pressed) excluded → n=24.

## 3. Failure probabilities & retry delay

| Parameter | Basis | Value | Note |
|---|---|---|---|
| /wt/pick_up_and_transport failure p | 4 / 41 attempts | 0.0976 | matches confirmed ground truth (4×) |
| /hbw/store_empty_bucket failure p | 2 / 37 attempts | 0.0541 | matches (2×); the 2 failures were not retried (step skipped) — reported as count, n=2 |
| /hbw/unload failure p | 2 / 38 attempts | 0.0526 | matches (2×) |
| /vgr/pick_up_and_transport failure p | 1 / 127 attempts | 0.0079 | matches (1×) |
| /wt retry delay | n=4 ⚠️ | triang (11.917, 18.527, 71.755) s, c=0.110465, loc=11.917, scale=59.838 | N<10 fallback; all 4 failures on wt_1; 71.755 s observation kept (verified: wt_1 idle during the gap — real resource-side delay, not a defect) |

Total failures = 9, matching the confirmed ground truth (4× /wt, 2× /hbw/store_empty_bucket, 2× /hbw/unload, 1× /vgr).

**Correction applied:** the spec's `/wt` `retry_delay` was mis-encoded as `c=18.527` (the median, not the scipy shape parameter; c must lie in (0,1) — the previous parameters evaluate to mean = NaN). Patched to `c=0.110465 = (18.527−11.917)/(71.755−11.917)`, `loc=11.917`, `scale=59.838` (triang(min, median, max) = (11.917, 18.527, 71.755) s, unchanged in substance).

## 4. Arrivals (two_regime_bursts; all 38 cases incl. 3 failure-termination cases)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| burst_size | 14 ⚠️ | categorical {1: 0.5714, 2: 0.0714, 4: 0.1429, 5: 0.0714, 6: 0.0714, 9: 0.0714} | 2.714 | 2.714 | — | — | n/a | categorical (exact sample frequencies); small sample |
| intra_burst_iat | 24 ⚠️ | empirical_quantiles (0.563–9.873 s) | 2.4435 | 2.4435 | 2.3815 | 2.3815 | n/a (in-sample) | N<30 → quantile fallback |
| inter_burst_gap | 13 ⚠️ | empirical_quantiles (32.267–1336.649 s) | 394.6721 | 394.6721 | 357.4692 | 357.4692 | n/a (in-sample) | N<30 → quantile fallback; heavy right tail kept (part of the arrival process, not trimmed) |

Independently re-derived from the raw release timestamps: 38 releases, 37 IATs, 14 bursts (sizes [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1]), 24 intra-burst IATs, 13 gaps — all spec values match verbatim. First burst is drawn from the burst-size distribution (no `initial_burst` override), per the confirmed decision.

## 5. Cross-section consistency

- Every `eligible_resources` entry in `activities` exists in `resources` (15 resources, all capacity 1); every activity referenced by a variant step exists in `activities`; variant resource assignments (e.g. /ov/burn on ov_1 vs ov_2, /wt on wt_1 vs wt_2) are subsets of the eligible sets.
- Arrivals are consistent with the window: first release = t0 (15:24:34.013), last release 16:51:03.396, both inside the 5,943.7 s window; 38 releases = 38 cases; no censored cases (`initial_state.excluded_from_estimation` empty).
- `on_failure: "retry"` on all activities is consistent with the confirmed decisions (4/4 /wt failures retried with the fitted delay; the 2 non-retried /hbw/store_empty_bucket failures are documented in `assumptions` as failed attempts with no retry).

## 6. Low-confidence flags (⚠️)

- **dm class (n=8 total):** /dm/cylindrical_drill n=4, /dm/lower n=4 — triang fallbacks; the class-level pooled estimate (n=8, mean ≈ 22.38 s) is reported but **not** used (bimodal, non-physical).
- **pm class (n=13 total):** /pm/punch_gill n=3, /pm/punch_recesses n=5, /pm/punch_ribbing n=5 — triang fallbacks.
- **/wt retry delay n=4** — triang fallback, not a validated parametric fit.
- **Arrivals: gap n=13, burst size n=14, intra-burst IAT n=24** — empirical tables; the gap tail (up to 1,336.6 s) is low-confidence.
- All other N<30 service-time fits (12 activities) use empirical quantile tables — bounded by the observed range, so tail extrapolation is impossible by design.

## 7. Outcome

- **Confirmed unchanged:** 19 of 20 service-time distributions, all 4 failure probabilities, all 3 arrival distributions (all verbatim against re-run tool results / raw data).
- **Patched:** `/wt/pick_up_and_transport.retry_delay` triang shape parameter (c: 18.527 → 0.110465) — encoding fix only; the (min, median, max) = (11.917, 18.527, 71.755) s model is unchanged.
- **No distribution was replaced by its mean; no rejected parametric fit was substituted for a fallback; no outliers were removed.**
