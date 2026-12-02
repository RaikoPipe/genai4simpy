# Distribution Fitting Report — fischertechnik_lab_B / celestial-fresh-asp

**Phase 4 deliverable (final).** All distributions in spec `activities` and `arrivals` were re-verified against the cleaned log (`eventlog_cleaned.parquet`, 1,383 rows; 461 activity instances = 452 success / 9 failure; 38 cases) and finalised. One correction was applied (see §5).

## 1. Fitting gate (enforced by `fit_activity_durations`)

A parametric family is used **only if all** hold:

1. N ≥ 30 (minimum sample for a parametric recommendation);
2. theoretical mean within 15 % of the empirical mean;
3. theoretical std within 25 % of the empirical std;
4. p99 ≤ 2 × observed max (tail gate);
5. parametric-bootstrap KS test (Lilliefors-type: parameters re-estimated in every bootstrap sample, B = 99) does not reject at 5 %.

Otherwise the **empirical quantile table** (inverse-CDF sampling) is used, or **triangular(min, median, max)** for N < 10. No fallback was replaced by a rejected parametric fit, and no distribution was replaced by its mean — variability is preserved.

## 2. Activity service times (successes only; failures excluded by design)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /hbw/unload (hbw_2) | 36 | triang (c=1e-06, loc=32.531, scale=22.095) | 39.8734 | 39.8959 | 5.7461 | 5.2078 | 0.48 | ✅ parametric (near-constant; gamma also passed, triang preferred by AIC) |
| /hbw/store_empty_bucket (pooled) | 35 | empirical quantiles | 36.8164 | 36.8164 | 5.8628 | 5.8628 | — | ⚠️ fallback (no parametric passed moment/tail/bootstrap-KS) |
| /hbw/get_empty_bucket (hbw_1) | 15 | empirical quantiles | 39.4026 | 39.4026 | 5.1100 | 5.1100 | — | ⚠️ fallback, N < 30 |
| /hbw/store (hbw_1) | 14 | empirical quantiles | 37.7296 | 37.7296 | 2.7976 | 2.7976 | — | ⚠️ fallback, N < 30 |
| /hw/human_review (hw_1) | 30 | empirical quantiles (incl. 6 zeros) | 16.7354 | 16.7354 | 27.9859 | 27.9859 | — | ⚠️ fallback (parametric fails moment gate: gamma mean err 21 %) |
| /ov/burn (pooled ov_1+ov_2) | 33 | weibull_min (c=0.554599, loc=20.781, scale=9.52938) | 34.1506 | 36.7987 | 33.8311 | 31.1334 | 0.48 | ✅ parametric (218.688 s outlier kept) |
| /ov/temper (ov_1) | 14 | empirical quantiles | 52.6866 | 52.6866 | 1.2846 | 1.2846 | — | ⚠️ fallback, N < 30 |
| /wt/pick_up_and_transport (pooled) | 37 | empirical quantiles | 27.4511 | 27.4511 | 1.6864 | 1.6864 | — | ⚠️ fallback (split kept in `duration_by_resource`) |
| — wt_1 | 23 | empirical quantiles | 26.2049 | 26.2049 | 0.5942 | 0.5942 | — | ⚠️ fallback, N < 30 |
| — wt_2 | 14 | empirical quantiles | 29.4984 | 29.4984 | 0.1275 | 0.1275 | — | ⚠️ fallback, N < 30 |
| /vgr/pick_up_and_transport (pooled) | 126 | empirical quantiles | 37.9448 | 37.9448 | 11.7012 | 11.7012 | — | ⚠️ fallback (multimodal; split kept in `duration_by_resource`) |
| — vgr_1 | 84 | empirical quantiles | 36.5033 | 36.5033 | 13.8229 | 13.8229 | — | ⚠️ fallback (multimodal ~11–21 s & ~38–55 s) |
| — vgr_2 | 42 | empirical quantiles | 40.8278 | 40.8278 | 4.2253 | 4.2253 | — | ⚠️ fallback |
| /mm/mill (pooled) | 19 | empirical quantiles | 7.6111 | 7.6111 | 4.1345 | 4.1345 | — | ⚠️ fallback, N < 30 |
| /mm/deburr (pooled) | 25 | empirical quantiles | 14.3934 | 14.3934 | 0.6101 | 0.6101 | — | ⚠️ fallback, N < 30 |
| /mm/drill (mm_2) | 7 | triang (c=0.978412, loc=5.281, scale=10.376) | 11.1264 | 12.1237 | 5.4634 | — | — | ⚠️ triang fallback, N < 10 (low confidence) |
| /mm/transport_from_to (pooled) | 3 | triang (c=0.041346, loc=11.751, scale=11.295) | 15.6717 | 15.6717 | 6.3906 | — | — | ⚠️ triang fallback, N < 10 (low confidence) |
| /sm/sort (pooled) | 16 | empirical quantiles | 14.1144 | 14.1144 | 9.4265 | 9.4265 | — | ⚠️ fallback, N < 30 (split kept) |
| — sm_1 | 10 | empirical quantiles | 16.9230 | 16.9230 | 11.1529 | 11.1529 | — | ⚠️ fallback, N < 30 |
| — sm_2 | 6 | triang (c=0.378567, loc=8.728, scale=1.647) | 9.4335 | 9.4848 | 0.7805 | — | — | ⚠️ triang fallback, N < 10 (low confidence) |
| /sm/transport (pooled) | 21 | empirical quantiles | 19.8682 | 19.8682 | 7.2148 | 7.2148 | — | ⚠️ fallback, N < 30 (split kept) |
| — sm_1 | 13 | empirical quantiles | 23.1979 | 23.1979 | 7.4290 | 7.4290 | — | ⚠️ fallback, N < 30 |
| — sm_2 | 8 | triang (c=0.478261, loc=14.093, scale=0.736) | 14.4574 | 14.4557 | 0.2529 | — | — | ⚠️ triang fallback, N < 10 (low confidence) |
| /pm/punch_gill (pm_1) | 3 | triang (c=0.073406, loc=27.453, scale=0.831) | 27.7503 | 27.7503 | 0.4632 | — | — | ⚠️ triang fallback, N < 10 (low confidence) |
| /pm/punch_recesses (pm_1) | 5 | triang (c=0.482301, loc=23.157, scale=0.452) | 23.3470 | 23.3803 | 0.1832 | — | — | ⚠️ triang fallback, N < 10 (low confidence) |
| /pm/punch_ribbing (pm_1) | 5 | triang (c=0.04196, loc=22.828, scale=8.532) | 24.7464 | 25.7913 | 3.7033 | — | — | ⚠️ triang fallback, N < 10 (low confidence) |
| /dm/lower (dm_2) | 4 | triang (c=0.613953, loc=13.814, scale=0.215) | 13.9337 | 13.9297 | 0.1061 | — | — | ⚠️ triang fallback, N < 10 (low confidence) |
| /dm/cylindrical_drill (dm_2) | 4 | triang (c=0.823938, loc=26.907, scale=5.907) | 30.8172 | 30.4983 | 2.6529 | — | — | ⚠️ triang fallback, N < 10 (low confidence) |

Notes:
- Only **two** parametric fits passed the full gate: `/hbw/unload` (triang, effectively a bounded near-constant) and `/ov/burn` (weibull_min). All other groups use the empirical quantile table, which reproduces the sample's own CDF exactly (fit mean = empirical mean by construction; no in-sample KS test is meaningful for it).
- Split decisions (Welch/MWU + effect size, per durations report §1) are kept: `/wt/pick_up_and_transport` (d = −7.67), `/vgr/pick_up_and_transport` (d = −0.42, multimodal vgr_1 vs tight vgr_2), `/sm/sort` (MWU p = 0.0014, d = 0.95), `/sm/transport` (d = 1.66). Pooled distributions remain in `duration`; resource-specific ones in `duration_by_resource` (used when the executing resource is known).
- Outliers kept (no data-defect removals): /ov/burn max 218.688 s; /hw/human_review max 98.143 s and 6 zero-duration instances; /hbw/store_empty_bucket min 9.298 s.

## 3. Arrivals (`two_regime_bursts`, all 38 cases)

Re-derived from the raw IAT sequence (37 IATs, span 5189.38 s; segmentation threshold 17.849 s, stable over [10, 30] s → 14 bursts, sizes [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1]).

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| burst_size | 14 | categorical {1: 0.5714, 2: 0.0714, 4: 0.1429, 5: 0.0714, 6: 0.0714, 9: 0.0714} | 2.7143 | 2.7143 | 2.19 | 2.19 | — (χ²: geom p=0.30, nbinom p=0.40, both underdetermined) | ⚠️ empirical categorical, low confidence (n = 14) |
| intra_burst_iat | 24 | expon (scale = 2.4435 s) | 2.4435 | 2.4435 | 2.3815 | 2.4435 | 0.2285 (D = 0.2056) | ⚠️ N < 30; exponential passes KS, gamma/Weibull/uniform rejected |
| inter_burst_gap | 13 | expon (scale = 394.6721 s) | 394.6721 | 394.6721 | 357.4692 | 394.6721 | 0.4454 (D = 0.2276) | ⚠️ N < 30, low confidence; Weibull (c ≈ 0.96) also passes but is indistinguishable — simpler exponential kept |

- KS p-values for the arrival components are classical (Lilliefors) KS tests, not bootstrap — the bootstrap gate applies to the activity fitter; both components pass at 5 % anyway.
- The mixed mean IAT (140.25 s, CV ≈ 2.0) is **not** used as a single renewal model — it would misrepresent both regimes.
- Effective rate check: 2.714 / (394.67 + 2.714 × 2.4435) = 0.00676 /s vs observed 38 / 5189.38 s = 0.00732 /s (≈ 8 % below, finite-window artifact with the first burst at t = 0).

## 4. Retry delay (pooled, LOW N — flagged)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| retry_delay | 4 | empirical quantiles [42.995 … 103.576] | 61.834 | 61.834 | 28.13 | 28.13 | — | ⚠️ N < 10, **low confidence** — indicative only |

Only 4 of the 9 failures were retried on the same resource (all on wt_1: 43.0, 58.7, 71.2, 103.6 s). The other 5 failures (incl. the 3 failure-terminated cases) contribute only to failure probability.

## 5. Correction applied during review

**`/hw/human_review` duration table rebuilt (n = 24 → 30).** The table in the spec had been computed on the 24 non-zero durations only: the fitter's default `min_value = 0.0` filter silently dropped the 6 zero-duration reviews, contradicting the documented keep-decision (durations report §6: "6 zero-duration instances kept"). The zeros are real instantaneous reviews (no data defect) and are now included: quantiles [0, 0, 0, 0, 0.0872, 0.659, 1.1379, 1.2367, 1.4886, 1.9817, 2.296, 2.72145, 5.0976, 10.9157, 13.2955, 15.58375, 31.502, 36.0478, 51.6839, 86.3356, 98.143], mean 16.7354 s, std 27.9859 s. No other distribution in the spec was affected (verified: no other activity has zero/negative durations among successes).

All other `activities` and `arrivals` entries were re-run through `fit_activity_durations` (group_by = activity and activity_resource) and re-derived from the raw IAT sequence; every parameter, n, and source matched the spec and was kept verbatim.

## 6. Planned vs. actual comparison (validation set — not a simulation input)

Actual = successful instances only; planned = all instances of the group.

| Group | n (actual) | Act. mean | Act. median | Pln. mean | Pln. median | Mean ratio | Median ratio |
|---|---|---|---|---|---|---|---|
| /hbw/unload | 36 | 39.87 | 38.38 | 52.00 | 52.00 | 0.767 | 0.738 |
| /hbw/store_empty_bucket | 35 | 36.82 | 37.30 | 46.97 | 47.00 | 0.784 | 0.794 |
| /hbw/get_empty_bucket | 15 | 39.40 | 37.25 | 46.00 | 46.00 | 0.857 | 0.810 |
| /hbw/store | 14 | 37.73 | 37.20 | 46.00 | 46.00 | 0.820 | 0.809 |
| /hw/human_review | 30 | 16.74 | 2.30 | 102.00 | 102.00 | 0.164 | 0.023 |
| /ov/burn | 33 | 34.15 | 28.38 | 222.00 | 222.00 | 0.154 | 0.128 |
| /ov/temper | 14 | 52.69 | 52.41 | 56.00 | 56.00 | 0.941 | 0.936 |
| /wt/pick_up_and_transport — wt_1 | 23 | 26.20 | 26.03 | 22.00 | 22.00 | 1.191 | 1.183 |
| /wt/pick_up_and_transport — wt_2 | 14 | 29.50 | 29.49 | 27.00 | 27.00 | 1.093 | 1.092 |
| /vgr/pick_up_and_transport — vgr_1 | 84 | 36.50 | 41.59 | 35.72 | 42.00 | 1.022 | 0.990 |
| /vgr/pick_up_and_transport — vgr_2 | 42 | 40.83 | 43.31 | 38.00 | 40.00 | 1.074 | 1.083 |
| /mm/mill | 19 | 7.61 | 5.28 | 7.37 | 5.00 | 1.033 | 1.056 |
| /mm/deburr | 25 | 14.39 | 14.23 | 14.16 | 14.00 | 1.016 | 1.017 |
| /mm/drill | 7 | 11.13 | 15.43 | 17.71 | 22.00 | 0.628 | 0.702 |
| /mm/transport_from_to | 3 | 15.67 | 12.22 | 12.00 | 12.00 | 1.306 | 1.018 |
| /sm/sort — sm_1 | 10 | 16.92 | 12.40 | 12.00 | 12.00 | 1.410 | 1.033 |
| /sm/sort — sm_2 | 6 | 9.43 | 9.35 | 11.00 | 11.00 | 0.858 | 0.850 |
| /sm/transport — sm_1 | 13 | 23.20 | 20.66 | 18.00 | 18.00 | 1.289 | 1.148 |
| /sm/transport — sm_2 | 8 | 14.46 | 14.44 | 15.00 | 15.00 | 0.964 | 0.963 |
| /pm/punch_gill | 3 | 27.75 | 27.51 | 35.00 | 35.00 | 0.793 | 0.786 |
| /pm/punch_recesses | 5 | 23.35 | 23.38 | 39.00 | 39.00 | 0.599 | 0.599 |
| /pm/punch_ribbing | 5 | 24.75 | 23.19 | 39.00 | 39.00 | 0.635 | 0.595 |
| /dm/lower | 4 | 13.93 | 13.95 | 14.00 | 14.00 | 0.995 | 0.996 |
| /dm/cylindrical_drill | 4 | 30.82 | 31.77 | 47.00 | 47.00 | 0.656 | 0.676 |

**Reading:** most machine activities run within ±20 % of plan (ratios 0.8–1.4). Large under-runs are structural, not noise: `/ov/burn` (0.15) and `/hw/human_review` (0.16) — the planned values are nominal cycle allowances while actuals are event-to-event service times (burn finishes early; reviews are often instantaneous). `/wt` runs ~10–19 % **over** plan. The planned set is therefore used for validation only; the simulation uses the fitted actuals.

## 7. Assumptions (autonomous-mode resolutions)

1. **Zero-duration human reviews are real** (instantaneous approval), not a logging defect → kept in the fit (this drove the §5 correction).
2. **Failed attempts excluded from service-time fits** (time-to-failure ≠ service time); failures modelled as Bernoulli + same-resource retry with the pooled retry delay.
3. **Retry delay pooled across activities** (n = 4) — flagged low confidence; all 4 observed delays are on wt_1, so the pooled table is in practice a wt_1 estimate.
4. **Categorical burst sizes** rather than a parametric discrete fit — n = 14 cannot discriminate geometric vs negative binomial; the empirical distribution is exact and schema-supported.
5. **Exponential for both arrival components** — both pass KS; the also-passing Weibull for gaps (c ≈ 0.96) is statistically indistinguishable, so the simpler model is kept.
6. **No gaps removed** — long inter-burst gaps are part of the arrival process (idle periods between batches), not outliers.
7. **Split groups keep pooled `duration` + `duration_by_resource`** — the spec schema allows one `duration` per activity; the resource-specific tables are authoritative when the executing resource is known (it is, per variant).
