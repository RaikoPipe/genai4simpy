# Distribution Fitting Report — Fischertechnik Lab C (Phase 4, finalised)

**Basis:** `eventlog_cleaned.parquet` (379 activity instances, 37 cases, 21 activities, 15 resources, window 5,461.5 s). Service time = `operation_end_time − time:timestamp` on the **start** row (fixed definition; `operation_end_time` is a planned/estimated end, ~1.9 s off the actual complete timestamp on average — kept as the fixed definition per the extraction plan). Failed instances (5) excluded from duration fitting; 2 zero-duration `/hw/human_review` instances excluded as a data defect. Retries included as normal observations. No censored cases.

## 1. Gate (enforced by `fit_activity_durations`)

A parametric family is used **only if all** hold: N ≥ 30; theoretical mean within 15 % and std within 25 % of the empirical moments; p99 ≤ 2 × observed max; non-degenerate parameters; and the parametric-bootstrap KS test (parameters re-estimated in every bootstrap sample, Lilliefors-type, B = 99) does not reject at 5 %. Otherwise the **empirical quantile table** (inverse-CDF sampling) is used, or **triangular(min, median, max)** for N < 10. No fallback was replaced by a rejected parametric fit, and no distribution was replaced by its mean — variability is preserved.

## 2. Service times per activity (spec `activities`, 21 entries)

All 21 spec entries were re-verified against a fresh `fit_activity_durations` run (group_by = activity, failures excluded): family, parameters, n, source and means match verbatim. **No spec changes were required.**

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 ⚠️ | triang(c=0.5, loc=39.078, scale=7.75) | 42.953 | 42.953 | 5.480 | — | n/a (fallback) | ⚠️ N<10 → triang fallback |
| `/dm/drill` | 4 ⚠️ | triang(c=0.36581, loc=15.812, scale=26.142) | 27.129 | 27.714 | 10.935 | — | n/a (fallback) | ⚠️ N<10 → triang fallback |
| `/dm/lower` | 4 ⚠️ | triang(c=0.96875, loc=13.828, scale=0.016) | 13.840 | 13.839 | 0.008 | — | n/a (fallback) | ⚠️ N<10 → triang fallback |
| `/hbw/get_empty_bucket` | 14 ⚠️ | empirical_quantiles (21 pts) | 38.381 | 38.381 | 4.226 | 4.226 | n/a (table = sample CDF) | ⚠️ N<30 → quantile fallback |
| `/hbw/store` | 13 ⚠️ | empirical_quantiles (21 pts) | 37.200 | 37.200 | 3.437 | 3.437 | n/a (table = sample CDF) | ⚠️ N<30 → quantile fallback |
| `/hbw/store_empty_bucket` | 34 | uniform(loc=31.734, scale=12.297) | 37.013 | 37.883 | 3.702 | 3.550 | 0.26 | ✅ parametric (mean err 2.4 %, std err 4.1 %) |
| `/hbw/unload` | 35 | triang(c≈0, loc=31.593, scale=21.134) | 38.249 | 38.638 | 5.220 | 4.981 | 0.27 | ✅ parametric (mean err 1.0 %, std err 4.6 %) |
| `/hw/human_review` | 15 ⚠️ | empirical_quantiles (21 pts) | 46.810 | 46.810 | 54.253 | 54.253 | n/a (table = sample CDF) | ⚠️ N<30 → quantile fallback (2 zero-duration defect rows excluded) |
| `/mm/deburr` | 19 ⚠️ | empirical_quantiles (21 pts) | 17.053 | 17.053 | 12.000 | 12.000 | n/a (table = sample CDF) | ⚠️ N<30 → quantile fallback |
| `/mm/drill` | 8 ⚠️ | triang(c=0.356553, loc=5.078, scale=27.125) | 13.711 | 17.344 | 9.056 | — | n/a (fallback) | ⚠️ N<10 → triang fallback (fit mean +26 % vs emp — flagged, kept per fallback rule) |
| `/mm/mill` | 11 ⚠️ | empirical_quantiles (21 pts) | 8.713 | 8.713 | 4.451 | 4.451 | n/a (table = sample CDF) | ⚠️ N<30 → quantile fallback |
| `/mm/transport_from_to` | 3 ⚠️ | triang(c=0.752, loc=12.203, scale=0.25) | 12.349 | 12.349 | 0.130 | — | n/a (fallback) | ⚠️ N<10 → triang fallback |
| `/ov/burn` | 32 | uniform(loc=21.421, scale=20.111) | 30.453 | 31.477 | 6.054 | 5.806 | 0.17 | ✅ parametric (mean err 3.4 %, std err 4.1 %) |
| `/ov/temper` | 8 ⚠️ | triang(c=0.070377, loc=51.437, scale=1.563) | 51.717 | 51.995 | 0.520 | — | n/a (fallback) | ⚠️ N<10 → triang fallback |
| `/pm/punch_gill` | 4 ⚠️ | triang(c=0.910159, loc=23.859, scale=3.829) | 26.559 | 26.297 | 1.809 | — | n/a (fallback) | ⚠️ N<10 → triang fallback |
| `/pm/punch_recesses` | 2 ⚠️ | triang(c=0.5, loc=23.672, scale=0.157) | 23.751 | 23.751 | 0.111 | — | n/a (fallback) | ⚠️ N<10 → triang fallback |
| `/pm/punch_ribbing` | 2 ⚠️ | triang(c=0.5, loc=23.344, scale=0.453) | 23.571 | 23.571 | 0.320 | — | n/a (fallback) | ⚠️ N<10 → triang fallback |
| `/sm/sort` | 13 ⚠️ | empirical_quantiles (21 pts) | 11.775 | 11.775 | 3.347 | 3.347 | n/a (table = sample CDF) | ⚠️ N<30 → quantile fallback |
| `/sm/transport` | 19 ⚠️ | empirical_quantiles (21 pts) | 18.920 | 18.920 | 9.822 | 9.822 | n/a (table = sample CDF) | ⚠️ N<30 → quantile fallback |
| `/vgr/pick_up_and_transport` | 101 | triang(c=0.976708, loc=4.832668, scale=47.71674) | 36.270 | 36.273 | 11.968 | 11.118 | 0.09 | ✅ parametric (mean err 0.01 %, std err 7.1 %) |
| `/wt/pick_up_and_transport` | 29 ⚠️ | empirical_quantiles (21 pts) | 27.715 | 27.715 | 1.692 | 1.692 | n/a (table = sample CDF) | ⚠️ N<30 (by 1) → quantile fallback |

Notes:
- Empirical-quantile rows have fit mean/std = empirical by construction (the table is the sample's own CDF); no in-sample KS test is meaningful and none is reported.
- The 4 parametric rows are the only cells with N ≥ 30; all four passed the full gate. `/wt/pick_up_and_transport` (N = 29) missed the N ≥ 30 threshold by one observation and correctly stays on the quantile fallback.
- Outliers kept (real variability, no data defect): `/hw/human_review` max 185.06 s, `/mm/deburr` max 66.56 s, `/sm/transport` max 58.33 s, `/vgr` min 10.84 s.

## 3. Failure probabilities (Bernoulli, per attempt)

5 failures out of 379 attempts (374/379 ≈ 98.7 % success). Point estimates with 95 % Clopper–Pearson intervals (low confidence — only 5 failures):

| Activity | Attempts | Failures | p (spec) | 95 % CI | Status code |
|---|---|---|---|---|---|
| `/hbw/unload` | 37 | 2 | **0.0541** | [0.017, 0.178] | 401 not-authorised |
| `/vgr/pick_up_and_transport` | 104 | 3 | **0.0288** | [0.011, 0.081] | 418 precondition-not-met |
| all other 19 activities | — | 0 | 0.0 | [0, upper] | — |

`on_failure = "retry"` on all activities (retry-as-new-instance semantics, matching the log). No failures were invented for zero-observation activities. The spec values match the fit output verbatim.

## 4. Level-2 (activity × resource) review — 8 dual-machine activities

`fit_activity_durations` (group_by = activity_resource) was re-run. Cells with n ≥ 10:

| Activity × resource | n | Emp. mean | Emp. std | Recommended (cell) |
|---|---|---|---|---|
| `/vgr/pick_up_and_transport` × vgr_1 | 65 | 34.228 | 14.227 | empirical_quantiles (no parametric passed gate) |
| `/vgr/pick_up_and_transport` × vgr_2 | 36 | 39.958 | 4.176 | empirical_quantiles (no parametric passed gate) |
| `/ov/burn` × ov_1 | 14 ⚠️ | 27.286 | 5.539 | empirical_quantiles (N<30) |
| `/ov/burn` × ov_2 | 18 ⚠️ | 32.917 | 5.357 | empirical_quantiles (N<30) |
| `/wt/pick_up_and_transport` × wt_1 | 14 ⚠️ | 25.998 | 0.082 | empirical_quantiles (N<30) |
| `/wt/pick_up_and_transport` × wt_2 | 15 ⚠️ | 29.318 | 0.127 | empirical_quantiles (N<30) |
| `/mm/deburr` × mm_1 | 14 ⚠️ | 18.076 | 13.966 | empirical_quantiles (N<30) |
| `/sm/transport` × sm_2 | 10 ⚠️ | 14.686 | 0.266 | empirical_quantiles (N<30) |

Cells with n < 10 (mm_2 for mill/deburr/transport_from_to, sm_1 for sort/transport, mm_1 for transport_from_to) fall back to Level 1 and are flagged low-confidence.

**Decision — keep the pooled (Level-1) fit in the spec.** Rationale:
1. The `activities` schema carries one duration per activity; per-resource durations are not expressible.
2. The resource differences are real but moderate relative to the pooled spread: vgr_1 34.2 s (CV 0.42, long low tail) vs vgr_2 40.0 s (CV 0.10); ov_1 27.3 s vs ov_2 32.9 s; wt_1 26.0 s vs wt_2 29.3 s (both CV < 0.01); mm_1 deburr 18.1 s (CV 0.77) vs mm_2 14.2 s (n = 5, low confidence); sm_2 14.7 s (tight) vs sm_1 23.6 s (n = 9, long high tail). The pooled distributions (triang for vgr, uniform for ov/burn, quantile tables for wt/sm) already span these ranges and preserve the observed mean.
3. Splitting would halve already-small samples (ov/wt cells n = 14–18) and push them further below the parametric gate.

The Level-2 cells above are carried to Phase 5 as the refinement path (vgr/ov/wt cells are the reliable ones, all n ≥ 10).

## 5. Arrivals (spec `arrivals`, two_regime_bursts)

Regime decomposition (threshold 23.26 s, gap-to-burst ratio ≈ 212) confirmed the two-regime structure; a single renewal on the mixed mean IAT (129.3 s) would understate idle gaps. All three components verified against the extraction report; **no spec changes required.**

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `burst_size` | 12 ⚠️ | categorical {1: 0.3333, 2: 0.25, 3: 0.0833, 5: 0.25, 9: 0.0833} | 3.083 | 3.083 | — | — | n/a (exact empirical counts) | ⚠️ N<30 → empirical categorical (exact frequencies, no parametric fit attempted) |
| `intra_burst_iat` | 25 ⚠️ | empirical_quantiles (21 pts) | 1.974 | 1.974 | 3.11 | 3.11 | n/a (table = sample CDF) | ⚠️ N<30 → quantile fallback (keeps the 16.25 s outlier) |
| `inter_burst_gap` | 11 ⚠️ | empirical_quantiles (21 pts) | 418.827 | 418.827 | 334.42 | 334.42 | n/a (table = sample CDF) | ⚠️ N<30 → quantile fallback (keeps 33.3–989.3 s range; gaps are part of the process, never trimmed) |

- Burst sizes observed (12): 9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3. The categorical is the exact empirical distribution — the correct small-sample treatment (a geometric/negative-binomial fit on 12 points would be low-confidence and would not reproduce the observed mass at 5 and 9).
- **Variant mix** (9 variants, 37 releases): WF_1106 0.1622, WF_102 0.1351, WF_103 0.1351, WF_101 0.1081, WF_105 0.1081, WF_1107 0.1081, WF_104 0.0811, WF_108 0.0811, WF_109 0.0811 — verified against the log, matches spec `variants`. No per-variant arrival process (3–6 releases per variant is far too little data; variants interleave within bursts).
- First release coincides with window start, initial WIP = 0 → the arrival process is the sole case source; no WIP cap (open release).

## 6. Plausibility vs `planned_operation_time` (nominal)

Most activities fall within ~0.6–1.3× of nominal. Large deviations, **reported, not corrected**:

| Activity | Planned (s) | Observed mean (s) | Ratio | Note |
|---|---|---|---|---|
| `/ov/burn` | 222 | 30.45 | 0.14× | Nominal burn time far longer than the observed start-row end; the fixed definition (planned end on the start row) is used per the extraction plan — the gap is a Phase-5 validation target |
| `/hw/human_review` | 102 | 46.81 | 0.41× | Human review often shorter than nominal (early approval); heavy right tail (max 185 s) |
| `/mm/mill` | 5 | 8.71 | 1.74× | Observed milling longer than nominal; bimodal (mm_1 ≈ 5.5 s vs mm_2 ≈ 14.3 s) |

All other activities: ratio within ~0.6–1.3×, no action.

## 7. Decisions & assumptions (autonomous run)

1. **Spec unchanged.** Every distribution in `activities` (21) and `arrivals` (3 components + variant mix) was re-verified against fresh tool output; family, parameters, n, source and means match verbatim. No gate violations, no rejected parametric fits masquerading as recommendations, no means substituted for distributions.
2. **Pooled Level-1 durations kept** for the 8 dual-machine activities (schema limitation + moderate resource differences + small per-cell n); Level-2 cells documented in §4 for Phase-5 refinement.
3. **Small-sample policy applied as gated:** N < 10 → triangular(min, median, max); 10 ≤ N < 30 → empirical quantile table; N ≥ 30 → parametric only if the full gate passes. Burst size (N = 12) kept as the exact empirical categorical rather than a low-confidence geometric/negative-binomial fit.
4. **Exclusions:** 5 failed instances (time-to-failure, not processing time) out of duration fits, in for failure rates; 2 zero-duration `/hw/human_review` rows (data defect) out of that fit only. No other removals; all flagged outliers kept.
5. **Failure rates** are point estimates with wide CIs (5 failures total); `/hbw/unload` 0.0541, `/vgr/pick_up_and_transport` 0.0288, all others 0.
6. **`dm_1`** received no instances in-window — no service-time estimate; remains in the resource list for topology completeness only.

## 8. Phase-5 validation targets carried forward

- Reproduce waiting-time decomposition (hbw mean ≈ 177.9 s, p90 ≈ 643 s; vgr ≈ 19.4 s; others ≤ ~7 s) and the hbw priority overtaking pattern (122 overtakes).
- Reproduce bursty release cadence (12 bursts / ~91 min, gap ≈ 419 s) and WIP profile (time-averaged ≈ 6.1, max 9).
- Compare simulated service-time means against `planned_operation_time` per activity (deviations in §6 are expected under the fixed definition).
- The 2 failed `/hbw/unload` (401) and 3 failed `/vgr` (418) attempts should reproduce as occasional failures with retry.
- If per-resource service times are needed, refine vgr/ov/wt cells first (all n ≥ 10, §4).
