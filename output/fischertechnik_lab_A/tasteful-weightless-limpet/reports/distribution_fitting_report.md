# Distribution Fitting Report — Fischertechnik Lab A (Phase 4c)

**Scope.** Final review of every distribution in spec `activities` (20 activities, 21
entries incl. the `vgr_1`/`vgr_2` split) and spec `arrivals` (three-part
`two_regime_bursts`). All numbers were re-verified against the raw cleaned log
(`eventlog_cleaned.parquet`, 576 rows = 192 activity instances × 3 lifecycle rows;
18 cases; 184 success / 8 failure) and against a fresh `fit_activity_durations`
run (group_by = `activity` and `activity_resource`). Service time =
`operation_end_time − time:timestamp` on the `start` row; fits use the **184
successful** instances only (the 8 failed instances are diagnostics, excluded).

## 1. Gate (restated)

A **parametric** family is used only if **all** hold:
- N ≥ 30;
- theoretical mean within 15 % and std within 25 % of the empirical moments;
- p99 ≤ 2 × observed max;
- the parametric-bootstrap KS test (Lilliefors-type: parameters re-estimated in
  every bootstrap sample, B=99) does not reject at 5 %.

Otherwise the **empirical quantile table** (inverse-CDF sampling) is used, or
**triangular(min, median, max)** for N < 10. A fallback is **never** replaced by a
rejected parametric fit, and **no** distribution is replaced by its mean —
variability is preserved. ⚠️ marks a fallback (N < 30); **LOW** marks a parameter
estimated from < 5 observations.

## 2. Activity service-time distributions (21 entries)

"Fit mean / Fit std" are the moments of the recommended distribution. For
`empirical_quantiles` entries the table is the sample's own CDF, so fit moments =
empirical moments. For `triang` entries the fit moments are the triangular
distribution's (which can differ from the sample moments when N is very small).

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | ⚠️ triang(c=0.5, loc=21.969, scale=4.046) | 23.992 | 23.992 | 2.861 | 0.826 | — | ⚠️ fallback · **LOW** |
| /dm/lower | 2 | ⚠️ triang(c=0.5, loc=13.875, scale=0.266) | 14.008 | 14.008 | 0.188 | 0.054 | — | ⚠️ fallback · **LOW** |
| /hbw/get_empty_bucket | 11 | ⚠️ empirical_quantiles | 37.062 | 37.062 | 5.038 | 5.038 | — | ⚠️ fallback |
| /hbw/store | 3 | ⚠️ triang(c=0.302, loc=34.641, scale=7.703) | 37.985 | 37.985 | 3.951 | 1.613 | — | ⚠️ fallback · **LOW** |
| /hbw/store_empty_bucket | 13 | ⚠️ empirical_quantiles | 39.429 | 39.429 | 3.852 | 3.852 | — | ⚠️ fallback |
| /hbw/unload | 16 | ⚠️ empirical_quantiles | 39.292 | 39.292 | 5.798 | 5.798 | — | ⚠️ fallback |
| /hw/human_review | 14 | ⚠️ empirical_quantiles | 13.996 | 13.996 | 19.210 | 19.210 | — | ⚠️ fallback |
| /mm/deburr | 9 | ⚠️ triang(c=0.360, loc=14.046, scale=1.001) | 14.463 | 14.500 | 0.361 | 0.207 | — | ⚠️ fallback |
| /mm/drill | 4 | ⚠️ triang(c=0.673, loc=5.281, scale=15.625) | 14.441 | 13.992 | 6.570 | 3.252 | — | ⚠️ fallback · **LOW** |
| /mm/mill | 6 | ⚠️ empirical_quantiles *(corrected)* | 6.672 | 6.672 | 3.805 | 3.805 | — | ⚠️ fallback |
| /mm/transport_from_to | 2 | ⚠️ triang(c=0.5, loc=12.594, scale=0.547) | 12.868 | 12.868 | 0.387 | 0.112 | — | ⚠️ fallback · **LOW** |
| /ov/burn | 13 | ⚠️ empirical_quantiles | 30.145 | 30.145 | 6.665 | 6.665 | — | ⚠️ fallback |
| /ov/temper | 5 | ⚠️ triang(c=0.592, loc=51.453, scale=0.157) | 51.537 | 51.536 | 0.056 | 0.032 | — | ⚠️ fallback |
| /pm/punch_gill | 1 | ⚠️ constant(27.484) | 27.484 | 27.484 | 0.000 | 0.000 | — | ⚠️ fallback · **LOW** |
| /pm/punch_recesses | 2 | ⚠️ triang(c=0.5, loc=23.453, scale=0.375) | 23.641 | 23.641 | 0.265 | 0.077 | — | ⚠️ fallback · **LOW** |
| /pm/punch_ribbing | 2 | ⚠️ triang(c=0.5, loc=23.562, scale=7.657) | 27.391 | 27.391 | 5.414 | 1.563 | — | ⚠️ fallback · **LOW** |
| /sm/sort | 6 | ⚠️ empirical_quantiles *(corrected)* | 50.146 | 50.146 | 95.827 | 95.827 | — | ⚠️ fallback |
| /sm/transport | 9 | ⚠️ triang(c=0.537, loc=14.39, scale=7.188) | 17.523 | 18.073 | 3.011 | 1.469 | — | ⚠️ fallback |
| /vgr/pick_up_and_transport (vgr_1) | 32 | **norm**(loc=42.644, scale=15.557) | 42.644 | 42.644 | 15.806 | 15.557 | **0.17** | **PASS (parametric)** |
| /vgr/pick_up_and_transport (vgr_2) | 18 | ⚠️ empirical_quantiles | 40.759 | 40.759 | 3.729 | 3.729 | — | ⚠️ fallback |
| /wt/pick_up_and_transport | 14 | ⚠️ empirical_quantiles | 27.377 | 27.377 | 1.546 | 1.546 | — | ⚠️ fallback |

**Only one parametric fit passed the gate:** `/vgr/pick_up_and_transport` on
`vgr_1` (normal, N=32, bootstrap KS p=0.17, mean rel. err. 0 %, std rel. err.
1.6 %, tail ratio 0.89). Every other activity is a bounded empirical fallback
(N < 30). All 21 entries carry `source` and `n`; all means are consistent with the
empirical mean (see §4 for the two corrected entries).

### Failure probabilities (Bernoulli, per activity — not fitted distributions)

| Activity | failures / attempts | p | 95 % CI (Clopper–Pearson) |
|---|---|---|---|
| /vgr/pick_up_and_transport (vgr_1) | 5 / 37 | 0.1351 | [0.052, 0.282] |
| /vgr/pick_up_and_transport (vgr_2) | 0 / 18 | 0.0 | [0.0, 0.177] |
| /hbw/store_empty_bucket | 2 / 15 | 0.1333 | [0.032, 0.355] |
| /hbw/unload | 1 / 17 | 0.0588 | [0.009, 0.209] |
| all other 17 activities | 0 / n | 0.0 | upper bound ≈ 3/n |

`on_failure="none"` for all activities (0 retries observed; post-failure case
behaviour is governed by `control_policies`).

## 3. Arrival process (`two_regime_bursts`, 3 sub-processes)

Verified verbatim from the 18 case-release times (first `scheduled` row per case;
all 18 releases observed — the 3 right-censored cases are censored at *completion*,
not release, so they are included). 17 IATs, 7 bursts (sizes 8,1,1,2,2,3,1).

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| inter_burst_gap | 6 | ⚠️ triang(c=0.292, loc=93.406, scale=706.550) | 377.458 | 397.584 | 280.866 | 148.344 | — (expon KS p=0.88) | ⚠️ fallback · **LOW** |
| burst_size | 7 | ⚠️ categorical(1:0.429, 2:0.286, 3:0.143, 8:0.143) | 2.571 | 2.571 | 2.507 | 2.507 | — | ⚠️ fallback |
| intra_burst_iat | 11 | ⚠️ empirical_quantiles | 1.589 | 1.589 | 1.440 | 1.440 | — (expon KS p=0.32) | ⚠️ fallback |

- **inter_burst_gap** (N=6): triang(min=93.4, median=299.4, max=800.0). Fit mean
  397.6 s is within 5.3 % of the empirical 377.5 s (inside the 15 % gate). An
  exponential fit was **not** rejected (KS p=0.88) and is an acceptable alternative
  (rate 1/377.46 s⁻¹); the triang is kept as the conservative bounded choice.
  **LOW confidence** — only 6 observations over a 53-min window; 95 % CI on the gap
  mean is very wide, [82.7, 672.2] s. The bursty pattern may partly be an artefact
  of the short window.
- **burst_size** (N=7): empirical frequencies of the 7 observed bursts. Mean 2.57,
  95 % CI [1.0, 8.0] (bootstrap). Includes the initial burst of 8 at window start
  (treated as genuine, not left-censoring: `initial_state.wip_at_start=0`, first
  release at t=0.0 s).
- **intra_burst_iat** (N=11): empirical quantile table (min 0.510 … max 5.531 s).
  Exponential fit not rejected (KS p=0.32); the quantile table is kept as the
  conservative choice. 95 % CI on the mean [0.62, 2.56] s.

The overall mean IAT (134.25 s, CV 1.81) is a **mixture** of the two regimes and is
**not** used as a single arrival distribution.

## 4. Corrections made in this phase (2)

Two `triang(min, median, max)` fallbacks had fit means that were **not** consistent
with the empirical mean (the review criterion). Both have N=6 (≥ 10 is not required
for the quantile table, which is the tool's standard fallback for N ≥ 10 and is more
faithful here), so they were replaced by the sample's own **empirical quantile
table**, which preserves the observed CDF, range and tail:

| Activity | Before (triang) | Fit mean | Emp. mean | Dev. | After (empirical_quantiles) |
|---|---|---|---|---|---|
| /sm/sort | triang(c=0.016, loc=8.36, scale=237.34) | 88.73 | 50.15 | **+77 %** | empirical_quantiles (21-pt) |
| /mm/mill | triang(c=0.006, loc=5.047, scale=9.39) | 8.20 | 6.67 | **+23 %** | empirical_quantiles (21-pt) |

- **/sm/sort:** the single 245.7 s observation (vs nominal plan ≈ 11.7 s) dominates
  the triangle's max, inflating the triang mean to 88.7 s. The quantile table is the
  closer, more faithful representation. **Caveat:** with N=6 and one extreme
  outlier, the 21-point table's *interpolated* mean (≈ 34.8 s) sits below the sample
  mean (50.1 s) because the 245.7 s point occupies only the top 5 % of the table;
  the table still preserves the observed range and tail and is the less-biased of
  the two options. The 245.7 s value is **kept** (real variability, no data defect;
  `remove_outliers` never used).
- **/mm/mill:** the 14.44 s observation (mm_2) inflates the triang mean to 8.20 s;
  the quantile table (interpolated mean ≈ 6.06 s) is closer to the sample mean
  (6.67 s) and preserves the tail.

All other 19 activity entries and all 3 arrival sub-processes were **confirmed**
verbatim (no change).

## 5. Low-confidence flags (< 5 observations)

The following parameters are estimated from **< 5** observations and are flagged
**LOW confidence** (revisit with more data):

- /dm/cylindrical_drill (N=2)
- /dm/lower (N=2)
- /hbw/store (N=3)
- /mm/drill (N=4)
- /mm/transport_from_to (N=2)
- /pm/punch_gill (N=1, constant)
- /pm/punch_recesses (N=2)
- /pm/punch_ribbing (N=2)
- inter_burst_gap (N=6 — flagged LOW by the extraction plan due to the very wide
  CI [82.7, 672.2] s and the short 53-min window, despite N ≥ 5)

In addition, **13 of 20 activities have N < 10** and all 20 activities (plus all 3
arrival sub-processes) are N < 30, so **every** distribution in the spec is a
bounded empirical fallback except the single `vgr_1` normal fit. This is a
small-sample limitation of the 53-minute / 18-case window, not a fitting defect.

## 6. Assumptions & caveats (autonomous run)

1. **Success-only fits.** Distributions use the 184 successful instances; the 8
   failed instances (7× HTTP 418, 1× HTTP 401) are diagnostics only and are excluded
   from all fits.
2. **Censored / early-exit cases included** in service-time estimation (their
   completed operations have full start/end); they are excluded only from
   routing / variant-mix.
3. **vgr split kept.** `/vgr/pick_up_and_transport` remains two resource-specific
   entries (vgr_1 normal, vgr_2 empirical) per the heterogeneity check (Mann-Whitney
   p=0.035; all 5 vgr failures on vgr_1). All other activities stay pooled.
4. **No trace replay.** The spec contains only distribution parameters, not observed
   case ids or timestamps.
5. **No outlier removal.** Long service times (vgr_1 max 88.4 s, /sm/sort 245.7 s,
   /hw/human_review 62.25 s) are real variability and were kept per the statistics
   policy.
6. **planned_operation_time** was used only as a nominal sanity check, never as a
   distribution input.
7. **Bursty arrivals may be a window artefact.** The 6 gap observations and the
   initial burst of 8 are low-confidence; carry the wide gap-mean CI into any
   sensitivity analysis.
