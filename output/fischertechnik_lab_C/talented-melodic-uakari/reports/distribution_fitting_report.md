# Distribution Fitting Report — Fischertechnik Lab C

**Phase 4d — Distribution review & finalisation.**
**Data:** `work_files/eventlog_cleaned.parquet` (1,137 rows; 379 instances × 3 lifecycle rows; 37 cases; 21 activities; 15 resources; 9 variants). Window 2021-07-01 18:48:23.227 → 20:19:24 UTC (5,461.5 s).
**Fitting population:** 374 SUCCESS service instances (`operation_end_time` − start-row `time:timestamp`); 5 failed instances excluded from fitting (described in the durations report). No censored cases.
**Spec reviewed:** `reports/simulation_spec.json` — sections `activities` (21) and `arrivals` (two-regime bursts).

---

## 1. Review method

Every distribution in the spec was re-derived from the raw parquet and checked against the stored parameters:

1. **Service times** — recomputed per activity from the 374 success start-rows; per-activity N, mean, std, min, max, and the 21-point empirical quantile tables were recomputed and compared to the spec (max |Δquantile| = 0.0000 for all 8 quantile-table activities; all N/mean/std/min/max match to 4 dp).
2. **Parametric fits (n ≥ 30)** — the moment/tail gate and the parametric-bootstrap KS test (parameters re-estimated in every bootstrap sample, Lilliefors-type) were re-run independently. Theoretical mean/std were taken from scipy's frozen distribution (authoritative), not hand formulae.
3. **Arrivals** — case release times (first `scheduled` row per case, relative to t0) were re-derived; burst segmentation (gap > 30 s), burst sizes, intra-burst IATs, inter-burst gaps, and the first-release offset were recomputed and matched to the spec (all exact).

**Gate (enforced by the tools, restated here):** a parametric family is used only if **N ≥ 30**, theoretical **mean within 15 %** and **std within 25 %** of the empirical moments, **p99 ≤ 2 × observed max**, and the **parametric-bootstrap KS test does not reject at 5 %**. Otherwise the **empirical quantile table** is used (inverse-CDF sampling), or a **bounded triangular (min, median, max)** for N < 10. A fallback is never replaced by a rejected parametric fit, and no distribution is replaced by its mean — variability is preserved.

---

## 2. Activity service-time distributions (21)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /hbw/store_empty_bucket | 34 | uniform(loc=31.734, scale=12.297) | 37.013 | 37.883 | 3.702 | 3.550 | 0.26 | ✅ PASS |
| /hbw/unload | 35 | triang(c≈0, loc=31.593, scale=21.134) | 38.249 | 38.638 | 5.220 | 4.981 | 0.27 | ✅ PASS |
| /ov/burn | 32 | uniform(loc=21.421, scale=20.111) | 30.453 | 31.477 | 6.054 | 5.806 | 0.17 | ✅ PASS |
| /vgr/pick_up_and_transport | 101 | triang(c=0.9767, loc=4.833, scale=47.717) | 36.270 | 36.273 | 11.968 | 11.118 | 0.09 | ✅ PASS |
| /hbw/get_empty_bucket | 14 | empirical_quantiles (21-pt) | 38.381 | 38.381 | 4.226 | 4.226 | — (table) | ⚠️ fallback n<30 |
| /hbw/store | 13 | empirical_quantiles (21-pt) | 37.200 | 37.200 | 3.437 | 3.437 | — (table) | ⚠️ fallback n<30 |
| /hw/human_review | 15 | empirical_quantiles (21-pt) | 46.810 | 46.810 | 54.253 | 54.253 | — (table) | ⚠️ fallback n<30 |
| /mm/deburr | 19 | empirical_quantiles (21-pt) | 17.053 | 17.053 | 11.998 | 11.998 | — (table) | ⚠️ fallback n<30 |
| /mm/mill | 11 | empirical_quantiles (21-pt) | 8.713 | 8.713 | 4.451 | 4.451 | — (table) | ⚠️ fallback n<30 |
| /sm/sort | 13 | empirical_quantiles (21-pt) | 11.775 | 11.775 | 3.347 | 3.347 | — (table) | ⚠️ fallback n<30 |
| /sm/transport | 19 | empirical_quantiles (21-pt) | 18.920 | 18.920 | 9.821 | 9.821 | — (table) | ⚠️ fallback n<30 |
| /wt/pick_up_and_transport | 29 | empirical_quantiles (21-pt) | 27.715 | 27.715 | 1.692 | 1.692 | — (table) | ⚠️ fallback n<30 |
| /dm/cylindrical_drill | 2 | triang(c=0.5, loc=39.078, scale=7.750) | 42.953 | 42.953 | 5.480 | 2.416 | — (fallback) | ⚠️ fallback n<10 |
| /dm/drill | 4 | triang(c=0.3658, loc=15.812, scale=26.142) | 27.129 | 27.714 | 10.935 | 7.546 | — (fallback) | ⚠️ fallback n<10 |
| /dm/lower | 4 | triang(c=0.9688, loc=13.828, scale=0.016) | 13.840 | 13.839 | 0.008 | 0.006 | — (fallback) | ⚠️ fallback n<10 |
| /mm/drill | 8 | triang(c=0.3566, loc=5.078, scale=27.125) | 13.711 | 17.344 | 9.056 | 7.788 | — (fallback) | ⚠️ fallback n<10 |
| /mm/transport_from_to | 3 | triang(c=0.752, loc=12.203, scale=0.250) | 12.349 | 12.349 | 0.130 | 0.090 | — (fallback) | ⚠️ fallback n<10 |
| /ov/temper | 8 | triang(c=0.0704, loc=51.437, scale=1.563) | 51.717 | 51.995 | 0.520 | 0.382 | — (fallback) | ⚠️ fallback n<10 |
| /pm/punch_gill | 4 | triang(c=0.9102, loc=23.859, scale=3.829) | 26.559 | 26.297 | 1.809 | 1.494 | — (fallback) | ⚠️ fallback n<10 |
| /pm/punch_recesses | 2 | triang(c=0.5, loc=23.672, scale=0.157) | 23.751 | 23.751 | 0.111 | 0.049 | — (fallback) | ⚠️ fallback n<10 |
| /pm/punch_ribbing | 2 | triang(c=0.5, loc=23.344, scale=0.453) | 23.571 | 23.571 | 0.320 | 0.141 | — (fallback) | ⚠️ fallback n<10 |

**Notes on the table:**
- **Fit mean / Fit std** for the 4 parametric rows are the theoretical moments of the fitted distribution (scipy frozen). All 4 pass the moment gate (mean ≤ 3.4 % off, std ≤ 7.1 % off) and the tail gate (p99 ≤ 2 × max), and the bootstrap KS does not reject (p = 0.09–0.27).
- For the **empirical_quantiles** rows, "Fit mean/std" equal the empirical values by construction — the 21-point table is the sample's own CDF, so it reproduces the observed mean, spread, and range exactly (max |Δquantile| = 0.0000 on re-derivation). No in-sample KS is reported (it would be trivially passed).
- For the **triangular (n < 10)** rows, the triangle is bounded by (min, median, max). The theoretical mean is within 0–27 % of the empirical mean (largest: /mm/drill, +26.5 %, driven by a single 32.2 s outlier in an n=8 sample); the theoretical std is narrower than the empirical because a 3-point triangle cannot capture the full spread of a tiny sample. This is the expected, documented behaviour of the small-sample fallback — the triangle is a bounded, mean-anchored approximation, not a fitted distribution. `planned_operation_time` is retained as a documented fallback (see §5) but is **not** used as a model input.
- **/hw/human_review** uses n=15: the 2 zero-duration successes (operation_end_time = start timestamp) were excluded by the fitting tool as degenerate; documented in spec `assumptions`.

### Pool-vs-separate (7 two-machine activities)
Re-confirmed from the durations report and spec `assumptions`: all 7 two-machine activities are **pooled at activity level**. Where the resource gap is statistically significant (/vgr, /wt, /sm/transport), it tracks the per-instance `planned_operation_time` (workload-driven: different transport distances / work content), not machine-specific behaviour. The pooled empirical quantile tables preserve the workload mixture. No resource-specific split is warranted.

---

## 3. Arrival / release process (two-regime bursts)

Release is **open** (no WIP cap, no completion trigger) but **strongly bursty**: 12 bursts, regime separation ≈ 212×. The mixed mean IAT (129.3 s) is **not** used.

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| burst_size | 12 | categorical {1:0.3333, 2:0.25, 3:0.0833, 5:0.25, 9:0.0833} | 3.083 | 3.083 | — | — | — (mass fn) | ⚠️ empirical n<30 |
| intra_burst_iat | 25 | empirical_quantiles (21-pt) | 1.974 | 1.974 | 3.105 | 3.105 | — (table) | ⚠️ fallback n<30 |
| inter_burst_gap | 11 | empirical_quantiles (21-pt) | 418.827 | 418.827 | 334.421 | 334.421 | — (table) | ⚠️ fallback n<30 |
| initial_burst offset | 1 | constant 0.0 s | 0.0 | 0.0 | — | — | — | ✅ (observed) |

**Parametric alternatives (documented, not primary):**
- **inter_burst_gap:** exponential, scale = 418.827 s (KS p = 0.83; bootstrap p = 0.97). Best of {exponential, uniform, gamma, lognormal}; preferred for parsimony and its memoryless interpretation. With n = 11 all of exponential/uniform/gamma are statistically indistinguishable, so the **empirical quantile table is the primary model** and the exponential is the recommended parametric alternative.
- **intra_burst_iat:** lognormal (sigma = 1.331, loc = 0.478, scale = 0.602; KS p = 0.59; bootstrap p = 0.70). Right-skewed with a tight core (18/25 ≤ 1.83 s) plus a few outliers (3.4–3.6 s, one 16.25 s). A constant (mean 1.97 s) would understate the tight core (median 1.08 s), so the **empirical quantile table is primary** and the lognormal is the recommended parametric alternative.
- **burst_size:** geometric (p = 0.3243, KS p = 0.127) and negative-binomial (k = 4.49, p = 0.593) both fit acceptably, but with n = 12 the **empirical mass function is the safe default** (per extraction plan §1.3).

**First-release offset:** the first case (WF_101_25) is released **exactly at t0** (offset = 0.0 s); the first burst of 9 cases completes within 7.7 s of t0. The window starts mid-burst, so the simulation starts with the first burst at t = 0 (size drawn from the burst-size distribution, or fixed at 9 for a warm-start matching the trace).

**No trace replay:** the spec stores only distribution parameters (mass functions, quantile tables, fit parameters) — no observed case ids or timestamps.

---

## 4. Changes made to the spec

**None.** Every distribution in `activities` and `arrivals` was re-derived from the raw data and found to match the stored parameters exactly (quantile tables to 0.0000 s; parametric parameters, N, and means to 4 dp; arrival mass function and quantile tables exact). The 4 parametric activity fits all pass the gate; the 17 fallbacks (8 quantile tables + 9 triangles) are the correct small-sample models; the arrival process is correctly specified as two-regime bursts. The spec is already **simulation-ready** (unambiguous, machine-readable parameters) and was left unchanged.

---

## 5. Confidence notes & assumptions

1. **Parametric fits (4 activities, n ≥ 30):** high confidence. All pass the moment/tail gate and the bootstrap KS (p = 0.09–0.27). /vgr/pick_up_and_transport (n=101) is the most robust; /ov/burn (n=32) and /hbw/store_empty_bucket (n=34) and /hbw/unload (n=35) are adequate but rest on ~30–35 samples.
2. **Empirical quantile tables (8 activities, n = 11–29):** medium confidence. The table reproduces the observed distribution exactly, but with n < 30 the upper tail (p95–p100) is estimated from 1–2 observations and is the least reliable part. /wt/pick_up_and_transport (n=29) is closest to the parametric threshold.
3. **Triangular fallbacks (9 activities, n = 2–8):** low confidence. These are bounded, mean-anchored approximations, not fitted distributions. The theoretical std is narrower than the empirical (a 3-point triangle cannot capture the spread of a tiny sample), and the theoretical mean can deviate up to ~27 % where a single outlier dominates (e.g. /mm/drill). `planned_operation_time` is the documented fallback for these (ratios 0.6–1.0 of observed, see durations report §5) but is **not** used as a model input — the observed (noisy) behaviour is preferred over the nominal.
4. **Arrival process (n = 11–25 per component):** low-to-medium confidence. The two-regime structure is robust (212× separation; segmentation invariant for any threshold in (16.25, 33.30) s), but each component rests on a small sample. The empirical quantile tables are primary; the exponential (gap) and lognormal (intra-burst) parametric fits are the recommended alternatives if a smoother model is desired.
5. **Failure probabilities** (per activity, Wilson 95 % CI): /hbw/unload 0.0541 [0.015, 0.177]; /vgr/pick_up_and_transport 0.0288 [0.010, 0.081]; all others 0. Pooled fallback 0.0132 [0.006, 0.031]. `on_failure: retry` for all. Small-sample caveat: per-activity rates are wide-CI estimates.
6. **No removals.** No negative durations; no documented data defects. Long values (/hw/human_review up to 185 s, /mm/deburr 66.6 s, /sm/transport 58.3 s) are kept as real variability. The 2 zero-duration /hw/human_review successes are excluded from that activity's fit (degenerate) and documented.
7. **planned_operation_time** is used only as a reference check and a documented fallback for n < 10 activities — never as a model input. Observed service times are broadly consistent with planned (median ratio 0.6–1.1 for 19/21 activities); /ov/burn (0.14) and /hw/human_review (0.17) run far faster than nominal.

---

## 6. Final recommendation

The spec `activities` (21 distributions) and `arrivals` (two-regime burst process) are **finalised and simulation-ready**. Use the stored parameters as-is:
- **4 parametric** activity service times (uniform ×2, triang ×2) — gate-passed.
- **8 empirical quantile tables** (n = 11–29) — inverse-CDF sampling via `np.interp(rng.uniform(), quantile_probs, quantiles)`.
- **9 bounded triangular** fallbacks (n = 2–8) — `scipy.stats.triang(c, loc, scale)`.
- **Arrivals:** categorical burst size, empirical-quantile intra-burst IAT and inter-burst gap, constant 0.0 s initial offset; exponential (gap) and lognormal (intra-burst) as documented parametric alternatives.
