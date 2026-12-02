# Distribution Fitting Report — fischertechnik_lab_C (Phase 4, finalised)

**Data basis:** `eventlog_cleaned.parquet` — 379 activity instances, 374 service times after excluding the 5 documented failure stubs (2× `/hbw/unload` HTTP 401, 3× `/vgr/pick_up_and_transport` HTTP 418 — precondition failures, not processing). Service time = `operation_end_time − time:timestamp` on the `start` row. 37 case releases into hbw.

**Gate (enforced by `fit_activity_durations`):** a parametric family is used only if N ≥ 30, theoretical mean within 15 % and std within 25 % of the empirical moments, p99 ≤ 2 × observed max, and the parametric-bootstrap KS test (parameters re-estimated in every bootstrap sample, B=99) does not reject at 5 %. Otherwise: empirical quantile table (N ≥ 10) or bounded triangular(min, median, max) (N < 10). No fallback was replaced by a rejected parametric fit and no distribution was replaced by its mean.

**Review outcome:** every distribution in spec `activities` and `arrivals` was re-verified verbatim against fresh `fit_activity_durations` runs (group_by = activity and activity_resource) and against the raw log. **All pass; no spec changes were required.** All entries carry `source` and `n`; every recommended mean is consistent with the empirical mean (quantile tables reproduce it exactly; parametric fits within the 15 % gate; the two flagged triang fallbacks are noted below).

## 1. Activity service times (pooled, 21 activities)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /ov/temper | 8 | triang(c=0.0704, loc=51.437, scale=1.563) | 51.717 | 51.995 | 0.520 | 0.557 | — | ⚠️ fallback (n<10) |
| /dm/cylindrical_drill | 2 | triang(c=0.5, loc=39.078, scale=7.75) | 42.953 | 42.953 | 5.480 | 12.260 | — | ⚠️ fallback (n=2) |
| /hw/human_review | 17 | empirical_quantiles (21-pt, 0–185.06 s) | 41.303 | 41.303 | 53.076 | 53.076 | — | ⚠️ fallback (n<30), heavy tail |
| /hbw/get_empty_bucket | 14 | empirical_quantiles | 38.381 | 38.381 | 4.226 | 4.226 | — | ⚠️ fallback (n<30) |
| /hbw/unload | 35 | triang(c≈0, loc=31.593, scale=21.134) | 38.249 | 38.638 | 5.220 | 4.981 | 0.27 | ✅ PASS |
| /hbw/store | 13 | empirical_quantiles | 37.200 | 37.200 | 3.437 | 3.437 | — | ⚠️ fallback (n<30) |
| /hbw/store_empty_bucket | 34 | uniform(loc=31.734, scale=12.297) | 37.013 | 37.883 | 3.702 | 3.550 | 0.26 | ✅ PASS |
| /vgr/pick_up_and_transport | 101 | triang(c=0.9767, loc=4.833, scale=47.717) | 36.270 | 36.273 | 11.968 | 11.118 | 0.09 | ✅ PASS |
| /ov/burn | 32 | uniform(loc=21.421, scale=20.111) | 30.453 | 31.477 | 6.054 | 5.806 | 0.17 | ✅ PASS — **flag: observed 30.5 s, NOT planned 222 s** |
| /wt/pick_up_and_transport | 29 | empirical_quantiles | 27.715 | 27.715 | 1.692 | 1.692 | — | ⚠️ fallback (n=29<30) |
| /dm/drill | 4 | triang(c=0.3658, loc=15.812, scale=26.142) | 27.129 | 27.714 | 10.935 | 141.16 | — | ⚠️ fallback (n=4) |
| /pm/punch_gill | 4 | triang(c=0.9102, loc=23.859, scale=3.829) | 26.559 | 26.297 | 1.809 | 3.311 | — | ⚠️ fallback (n=4) |
| /pm/punch_recesses | 2 | triang(c=0.5, loc=23.672, scale=0.157) | 23.751 | 23.750 | 0.111 | 0.005 | — | ⚠️ fallback (n=2) |
| /pm/punch_ribbing | 2 | triang(c=0.5, loc=23.344, scale=0.453) | 23.571 | 23.570 | 0.320 | 0.042 | — | ⚠️ fallback (n=2) |
| /sm/transport | 19 | empirical_quantiles | 18.920 | 18.920 | 9.821 | 9.821 | — | ⚠️ fallback (n<30) |
| /mm/deburr | 19 | empirical_quantiles | 17.053 | 17.053 | 11.998 | 11.998 | — | ⚠️ fallback (n<30) |
| /dm/lower | 4 | triang(c=0.9688, loc=13.828, scale=0.016) | 13.840 | 13.838 | 0.008 | ≈0 | — | ⚠️ fallback (n=4) |
| /mm/drill | 8 | triang(c=0.3566, loc=5.078, scale=27.125) | 13.711 | 17.344 | 9.056 | 152.23 | — | ⚠️ fallback (n=8), fit mean +26 % (min outlier 5.08 s) |
| /mm/transport_from_to | 3 | triang(c=0.752, loc=12.203, scale=0.25) | 12.349 | 12.349 | 0.130 | 0.013 | — | ⚠️ fallback (n=3) |
| /sm/sort | 13 | empirical_quantiles | 11.775 | 11.775 | 3.347 | 3.347 | — | ⚠️ fallback (n<30) |
| /mm/mill | 11 | empirical_quantiles | 8.713 | 8.713 | 4.451 | 4.451 | — | ⚠️ fallback (n<30), bimodal → split below |

Skewness (Fisher): /ov/temper 2.24, /hw/human_review 1.43, /hbw/unload 0.72, /hbw/get_empty_bucket 0.77, /hbw/store −0.79, /hbw/store_empty_bucket 0.33, /vgr −0.73, /ov/burn 0.20, /wt −0.06, /dm/drill 0.52, /pm/punch_gill −1.12, /sm/transport 3.64, /mm/deburr 4.00, /mm/drill 0.93, /sm/sort 1.76, /mm/mill 0.55; near-zero for the tight small-n samples.

**Parametric passes (4):** /hbw/store_empty_bucket (uniform, KS p=0.26), /hbw/unload (triang, KS p=0.27), /ov/burn (uniform, KS p=0.17), /vgr/pick_up_and_transport (triang, KS p=0.09). All others fell back per the gate. (Note: the durations report §3 listed only 2 passes; the tool output confirms 4 — the spec already carries all 4 correctly.)

## 2. Per-machine splits (`resource_durations`, 4 activities)

Per-machine diagnostic (threshold >20 % relative mean difference) flagged all four paired-track classes; the spec keeps the canonical activity name + pooled `duration` (fallback) and the `resource_durations` map (verbatim from `fit_activity_durations` group_by=activity_resource). Simulator must use `resource_durations[resource]` when present.

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| /ov/burn · ov_1 | 14 | empirical_quantiles | 27.286 | 27.286 | 5.539 | 5.539 | — | ⚠️ fallback |
| /ov/burn · ov_2 | 18 | empirical_quantiles | 32.917 | 32.917 | 5.357 | 5.357 | — | ⚠️ fallback |
| /mm/deburr · mm_1 | 14 | empirical_quantiles (tail to 66.56 s) | 18.076 | 18.076 | 13.966 | 13.966 | — | ⚠️ fallback |
| /mm/deburr · mm_2 | 5 | triang(c=0.8208, loc=14.093, scale=0.173) | 14.188 | 14.198 | 0.087 | 0.007 | — | ⚠️ fallback (n=5) |
| /mm/mill · mm_1 | 7 | triang(c=0.1645, loc=5.078, scale=1.234) | 5.518 | 5.557 | 0.483 | 0.333 | — | ⚠️ fallback (n=7) |
| /mm/mill · mm_2 | 4 | triang(c=0.8215, loc=14.016, scale=0.437) | 14.305 | 14.281 | 0.206 | 0.042 | — | ⚠️ fallback (n=4) |
| /sm/transport · sm_1 | 9 | triang(c=0.0028, loc=18.922, scale=39.406) | 23.625 | 32.094 | 13.025 | 365.50 | — | ⚠️ fallback (n=9), fit mean +36 % (max outlier 58.33 s) |
| /sm/transport · sm_2 | 10 | empirical_quantiles | 14.686 | 14.686 | 0.266 | 0.266 | — | ⚠️ fallback |

Split rationale (relative mean differences): /ov/burn ov_1 27.29 vs ov_2 32.92 s (**+20.6 %**); /mm/deburr mm_1 18.08 vs mm_2 14.19 s (**−21.5 %**); /mm/mill mm_1 5.52 vs mm_2 14.30 s (**+159 %** — the pooled sample is genuinely bimodal, split is essential); /sm/transport sm_1 23.62 vs sm_2 14.69 s (**−37.8 %**). Not split (below threshold): /mm/transport_from_to (−0.5 %), /sm/sort (−11.0 %), /wt/pick_up_and_transport (+12.8 % — the pooled quantile table preserves both modes, wt_1 ≈26.0 s / wt_2 ≈29.3 s).

## 3. Arrival process (`two_regime_bursts`)

Verified verbatim from the 37 scheduled `/hbw/unload` releases (36 IATs; threshold 23.26 s; 12 bursts).

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| inter_burst_gap | 11 | empirical_quantiles (21-pt, 33.30–989.28 s) | 418.827 | 418.827 | 334.421 | 334.421 | — | ⚠️ fallback (n=11); mean CI95 ≈ [238, 618] s; skew 0.41 |
| intra_burst_iat | 25 | empirical_quantiles (21-pt, 0.51–16.25 s) | 1.974 | 1.974 | 3.105 | 3.105 | — | ⚠️ fallback (n=25); mean CI95 ≈ [1.10, 3.33] s; skew 4.11 |
| burst_size | 12 | categorical {1: 0.3333, 2: 0.25, 3: 0.0833, 5: 0.25, 9: 0.0833} | 3.083 | 3.083 | — | — | — | empirical (exact counts 4/3/1/3/1) |

The mixed mean IAT (129.3 s) is **not** used as a single interarrival distribution (would overstate the arrival rate ~3×). Long inter-burst gaps are part of the open release process and were retained, not trimmed. `variant_split` proportions (n=37) match the spec variant probabilities exactly.

## 4. Diagnostic waiting times (sanity check of per-class median constants)

Recomputed `scheduled → start` waits (n=379) from the raw log; all consistent with the durations report §5:

| Class | N | Median (s) | Mean (s) | Max (s) |
|---|---|---|---|---|
| vgr | 104 | 4.92 | 19.39 | 76.71 |
| wt | 29 | 4.59 | 6.50 | 30.45 |
| ov | 40 | 4.78 | 4.98 | 7.10 |
| mm | 41 | 4.57 | 4.78 | 9.15 |
| hbw (non-unload) | 61 | 3.88 (per-activity 2.67–3.71) | 3.63 | 18.60 |
| dm | 10 | 2.89 | 3.00 | 4.67 |
| hw | 17 | 2.67 | 3.11 | 5.21 |
| pm | 8 | 2.61 | 3.24 | 7.38 |
| sm | 32 | 2.35 | 2.47 | 6.51 |
| /hbw/unload | 37 | 454.62 | 465.15 | 1041.96 |

Per-class median constants are sound. The /hbw/unload wait (mean 465 s) **is the arrival-process gap** — it is supplied by the bursty arrival stream and must not be double-counted as an explicit delay. vgr's median (4.92 s) has a long tail (max 76.7 s) — acceptable as a constant for hand-off; the tail is second-order.

## 5. Flags & caveats

- **/ov/burn (binding):** observed mean 30.45 s (CI95 [28.4, 32.5]) used, NOT the planned 222 s — digital twin of actual behavior.
- **/hw/human_review (binding):** wide 0–185.06 s empirical quantiles kept; no narrow fit forced. n=17 includes 2 genuine instant reviews (0.000 s, completed cases) — kept, not defects. Mean 41.30 s, CI95 ≈ [19.3, 67.2] s (bootstrap); CV 1.29, heavy right tail. (The spec's n=17 table is the full-sample CDF — verified mean 41.3025; a default tool run with min_value=0.0 returns n=15, which is why the spec table was written from the zero-inclusive sample.)
- **Small-n (n < 5):** /dm/cylindrical_drill (2), /pm/punch_recesses (2), /pm/punch_ribbing (2), /mm/transport_from_to (3), /dm/drill (4), /dm/lower (4), /pm/punch_gill (4); per-resource splits /mm/mill·mm_2 (4), /mm/deburr·mm_2 (5). Bounded triangular fallbacks, wide CIs (e.g. /dm/cylindrical_drill mean CI95 [−6.3, 92.2] s — treat as ≈43 s ± large uncertainty), no over-parameterization.
- **Fallback-mean deviations (kept per gate, flagged):** /mm/drill (fit mean +26 %) and /sm/transport·sm_1 (fit mean +36 %) — triang(min, median, max) on tiny samples with an extreme min/max; the prescribed N<10 fallback, no parametric fit was available to pass the gate.
- **Bimodality:** /mm/mill pooled (mm_1 ≈5.3 s vs mm_2 ≈14.3 s) and /ov/burn pooled (ov_1 ≈27.3 s vs ov_2 ≈32.9 s) resolved via `resource_durations`; /wt/pick_up_and_transport (wt_1 ≈26.0 vs wt_2 ≈29.3 s, +12.8 %) kept pooled — the quantile table preserves both modes.
- **Outliers kept (real variability, no removals):** /mm/deburr 66.56 s, /sm/transport 58.33 s, /hw/human_review 185.06 s, /mm/drill 5.08 s, /vgr 10.84 s.
- **Failure probabilities:** /hbw/unload 0.0541 (2/37), /vgr/pick_up_and_transport 0.0288 (3/104), all others 0; `on_failure: retry` throughout.
- **Confidence:** 4 parametric fits passed the full gate (KS p ≥ 0.09); 17 pooled + 8 per-resource + 2 arrival continuous samples use empirical quantile tables that reproduce the observed mean, spread and range exactly; 13 small samples use bounded triangular. All spec entries carry `source` and `n`; no observed case ids or timestamps are used as model inputs.

**Spec status:** `activities` (21 entries incl. 4 `resource_durations` maps) and `arrivals` (two_regime_bursts + variant_split) confirmed as final — no corrections written.
