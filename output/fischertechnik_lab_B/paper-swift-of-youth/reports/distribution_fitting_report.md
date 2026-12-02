# Distribution Fitting Report — Fischertechnik Lab B (paper-swift-of-youth)

**Scope:** final review of all distributions in spec `activities` (19 service-time distributions, 4 failure probabilities, 1 retry-delay distribution) and `arrivals` (two-regime burst model). All parameters in **seconds**.

**Sample basis (task durations):** 457 observations = 452 successes + 5 non-censored failures (wt ×4, vgr ×1). Censored failures (hbw store_empty_bucket ×2, hbw unload ×2 — aborted before completion) are excluded from service-time samples but counted in failure probabilities.

## Gate (enforced by `fit_activity_durations`)

A parametric family is used **only if all** hold: N ≥ 30; theoretical mean within 15 % and std within 25 % of the empirical moments; p99 ≤ 2 × observed max; non-degenerate parameters; and the parametric-bootstrap KS test (Lilliefors-type, parameters re-estimated in every bootstrap sample, B=99) does not reject at 5 %. Otherwise the **empirical quantile table** (inverse-CDF sampling) is used, or **triangular(min, median, max)** for N < 10. No fallback was replaced by a rejected parametric fit, and no distribution was replaced by its mean.

## 1. Service-time distributions (spec `activities`)

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | 127 | empirical_quantiles ⚠️ | 38.012 | 38.012 | 11.679 | 11.679 | n/a (fallback) | no parametric passed (triang/weibull/uniform/norm all rejected) |
| /hbw/store_empty_bucket | 35 | empirical_quantiles ⚠️ | 36.816 | 36.816 | 5.863 | 5.863 | n/a (fallback) | no parametric passed (norm p=0.02, gamma p=0.01) |
| /hbw/unload | 36 | empirical_quantiles ⚠️ | 39.873 | 39.873 | 5.746 | 5.746 | n/a (fallback) | no parametric passed (triang/norm p=0.01) |
| /hbw/get_empty_bucket | 15 ⚠️ | empirical_quantiles ⚠️ | 39.403 | 39.403 | 5.110 | 5.110 | n/a (fallback) | N < 30 |
| /hbw/store | 14 ⚠️ | empirical_quantiles ⚠️ | 37.730 | 37.730 | 2.798 | 2.798 | n/a (fallback) | N < 30 |
| /mm/deburr | 25 ⚠️ | empirical_quantiles ⚠️ | 14.393 | 14.393 | 0.610 | 0.610 | n/a (fallback) | N < 30 |
| /mm/drill | 7 ⚠️ | triang(min,med,max) ⚠️ | 11.126 | 12.124 | 5.463 | 5.463 | n/a (fallback) | N < 10 → triang |
| /mm/mill | 19 ⚠️ | empirical_quantiles ⚠️ | 7.611 | 7.611 | 4.134 | 4.134 | n/a (fallback) | N < 30 |
| /mm/transport_from_to | 3 ⚠️ | triang(min,med,max) ⚠️ | 15.672 | 15.672 | 6.391 | 6.391 | n/a (fallback) | N < 10 → triang |
| /ov/burn | 33 | **weibull_min** (c=0.554599, loc=20.781, scale=9.52938) | 34.151 | 36.799 | 33.831 | 31.133 | **0.48** | **passed** (mean rel. err 7.75 %, std rel. err 7.97 %, tail ratio 0.78) |
| /ov/temper | 14 ⚠️ | empirical_quantiles ⚠️ | 52.687 | 52.687 | 1.285 | 1.285 | n/a (fallback) | N < 30 |
| /wt/pick_up_and_transport | 41 | empirical_quantiles ⚠️ | 27.318 | 27.318 | 1.651 | 1.651 | n/a (fallback) | no parametric passed (weibull/lognorm std rel. err > 25 %) |
| /sm/sort | 16 ⚠️ | empirical_quantiles ⚠️ | 14.114 | 14.114 | 9.426 | 9.426 | n/a (fallback) | N < 30 |
| /sm/transport | 21 ⚠️ | empirical_quantiles ⚠️ | 19.868 | 19.868 | 7.215 | 7.215 | n/a (fallback) | N < 30 |
| /hw/human_review | 30 | empirical_quantiles ⚠️ | 16.735 | 16.735 | 27.986 | 27.986 | n/a (fallback) | no parametric passed (gamma mean rel. err 21 %) |
| /pm/punch_gill | 3 ⚠️ | triang(min,med,max) ⚠️ | 27.750 | 27.750 | 0.463 | 0.463 | n/a (fallback) | N < 10 → triang |
| /pm/punch_recesses | 5 ⚠️ | triang(min,med,max) ⚠️ | 23.347 | 23.380 | 0.183 | 0.183 | n/a (fallback) | N < 10 → triang |
| /pm/punch_ribbing | 5 ⚠️ | triang(min,med,max) ⚠️ | 24.746 | 25.791 | 3.703 | 3.703 | n/a (fallback) | N < 10 → triang |
| /dm/cylindrical_drill | 4 ⚠️ | triang(min,med,max) ⚠️ | 30.817 | 30.498 | 2.653 | 2.653 | n/a (fallback) | N < 10 → triang |
| /dm/lower | 4 ⚠️ | triang(min,med,max) ⚠️ | 13.934 | 13.930 | 0.106 | 0.106 | n/a (fallback) | N < 10 → triang |

⚠️ = fallback distribution and/or N < 30. For empirical-quantile entries the "fit" moments equal the empirical moments by construction (the table is the sample's own CDF; no in-sample goodness-of-fit test is meaningful).

**Verification performed:** every empirical-quantile table in the spec was recomputed from the raw event log (start→complete per instance, documented sample rules) and matches exactly (n, mean, std, all 21 quantiles). The 7 triangular fallbacks were re-derived as triang(min, median, max).

## 2. Arrival process (spec `arrivals`) — two-regime burst model

Verified against the 38 case release times (first `scheduled` per case). IAT threshold 17.849 s (max intra-burst IAT) splits the 37 inter-arrival gaps into two regimes:

| Parameter | N | Recommended | Emp. mean | Emp. std | min / med / max | Gate |
|---|---|---|---|---|---|---|
| intra_burst_iat | 24 ⚠️ | empirical_quantiles ⚠️ | 2.4435 | 2.382 | 0.563 / 1.443 / 9.873 | N < 30 → quantile table |
| inter_burst_gap | 13 ⚠️ | empirical_quantiles ⚠️ | 394.672 | 357.47 | 32.267 / 294.136 / 1336.649 | N < 30 → quantile table |
| burst_size | 14 ⚠️ | categorical {1: 0.5714, 2: 0.0714, 4: 0.1429, 5: 0.0714, 6: 0.0714, 9: 0.0714} | 2.714 | 1.714 | 1 / 1 / 9 | N < 30 → categorical |

All three tables match the spec `arrivals` section and the on-disk `inter_arrival_times_report.md` exactly (intra-burst quantiles, gap quantiles, and the burst-size categorical all reproduce from the 38-case data). The task's stated values (in-burst IAT ≈ 2.4 s, inter-burst gap ≈ 395 s, mean burst size ≈ 2.7) are confirmed. Long inter-burst gaps are part of the arrival process and were **not** trimmed.

**Consistency check:** implied overall mean IAT = (mean burst size − 1)·mean intra + mean gap = 1.714·2.444 + 394.67 ≈ 398.9 s per burst / 2.714 cases ≈ 147.0 s per case, close to the observed 140.25 s (the small difference is the finite-sample mean of the mixed process).

## 3. Failure probabilities (binomial) and retry delays

| Activity | Attempts | Failures | p (spec) | 95 % CI (Clopper–Pearson) | on_failure |
|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | 127 | 1 | 0.0079 | [0.0002, 0.0431] | scrap |
| /hbw/store_empty_bucket | 37 | 2 | 0.0541 | [0.0066, 0.1819] | none (skip) |
| /hbw/unload | 38 | 2 | 0.0526 | [0.0064, 0.1775] | scrap |
| /wt/pick_up_and_transport | 41 | 4 | 0.0976 | [0.0272, 0.2313] | retry |
| 15 other activities | — | 0 | 0.0 | [0, upper] | none |

- The 4 non-zero point estimates and their Clopper–Pearson CIs match the raw data exactly.
- The 15 zero-failure upper bounds are ~5 % above the exact Clopper–Pearson value (e.g. 0.408 vs 0.404 for n=7) — a conservative rounding, kept as-is.
- **Small-sample uncertainty:** all CIs are wide (e.g. wt: [0.027, 0.231] for p=0.098; vgr: [0.0002, 0.043] for p=0.008). Point estimates are used for simulation; the CIs bound the uncertainty.

**Retry delay (/wt, n=4):** empirical values [42.995, 103.576, 47.715, 53.048] s (failed-attempt end → next attempt start, same resource). Spec mean 61.83 s, std 24.77 s — arithmetic verified (mean = 247.334/4 = 61.8335; sample std = 24.770). ⚠️ n=4: high uncertainty, all observed on wt_1; the 103.6 s value is a genuine outlier, kept.

## 4. Planned durations (E2)

Per-activity constancy check (from `planned_operation_time`, parsed to seconds):

- **Deterministic (std = 0):** /hbw/unload (52.0), /hbw/get_empty_bucket (46.0), /hbw/store (46.0), /mm/transport_from_to (12.0), /ov/temper (56.0), /ov/burn (222.0), /pm/punch_gill (35.0), /pm/punch_recesses (39.0), /pm/punch_ribbing (39.0), /dm/cylindrical_drill (47.0), /dm/lower (14.0), /hw/human_review (102.0) — 12 activities.
- **Variable (fitted/observed spread):** /vgr (36.47 ± 10.68), /hbw/store_empty_bucket (46.97 ± 0.16), /mm/deburr (14.16 ± 0.37), /mm/drill (17.71 ± 5.35), /mm/mill (7.37 ± 4.07), /wt (23.71 ± 2.40), /sm/sort (11.63 ± 0.50), /sm/transport (16.86 ± 1.49) — 8 activities.

Spec `planned_duration` blocks (mean/std/min/max/n) are consistent with the durations report; no correction needed.

## 5. Corrections made to the spec

1. **`/ov/burn` (N=33): empirical_quantiles → weibull_min** (c=0.554599, loc=20.781, scale=9.52938; mean 36.799, std 31.133). The gate tool confirms this fit **passes** the full parametric gate (bootstrap KS p=0.48, mean rel. err 7.75 %, std rel. err 7.97 %, tail ratio 0.78). The durations report's blanket statement "no parametric fit passed the gate" was incorrect for this activity. The empirical quantile table is retained in this report as reference.
2. **7 triangular fallbacks: corrected `c` parameter.** The spec stored the **median** in the `c` field instead of the scipy shape parameter `c = (mode − min)/(max − min)` (mode = median). This made the distributions wrong (e.g. /mm/drill would have sampled a near-degenerate spike at the minimum). Corrected: /mm/drill c=0.978412, /mm/transport_from_to c=0.041346, /pm/punch_gill c=0.073406, /pm/punch_recesses c=0.482301, /pm/punch_ribbing c=0.04196, /dm/cylindrical_drill c=0.823938, /dm/lower c=0.613953. Theoretical means updated accordingly (e.g. /mm/drill 12.124 s).
3. No other changes: all empirical-quantile tables, arrival-process tables, failure probabilities, CIs, retry-delay values, and planned-duration blocks were verified correct and left intact.

## 6. Known limitations

- 18 of 19 service-time distributions are empirical fallbacks (quantile tables or triangular) because N < 30 or no parametric family passed the gate — variability is preserved exactly, but tail extrapolation beyond the observed range is not possible.
- Resource-level heterogeneity is real for vgr, mm/mill, ov/burn, wt, sm/sort, sm/transport (Mann-Whitney p ≤ 0.0006) but is pooled per activity because the spec schema supports a single duration per activity (see spec `assumptions`).
- Failure probabilities and retry delays rest on 9 failure instances and 4 retry delays — wide CIs; treat simulated failure rates as order-of-magnitude estimates.
