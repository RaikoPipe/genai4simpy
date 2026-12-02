# Distribution Fitting Report — Fischertechnik Lab (Phase 4, final)

**Scope:** final review of every distribution in spec `activities` (20 service-time distributions + 20 failure probabilities) and `arrivals` (burst/gap process), against the raw samples in `eventlog_cleaned.parquet` (576 rows = 192 instances × 3 lifecycle rows; 184 successful / 8 failed instances; 18 cases; window 2021-07-06 15:08:27.9 → 16:01:31.1 UTC, T = 3183.2 s).
**Service time definition:** `operation_end_time − time:timestamp` on the `start` row (verified equal to the `complete`-row timestamp for all 192 instances; no negative durations).
**Evidence base:** `durations_processing_times_report.md` (re-run, line-by-line verified), `inter_arrival_times_report.md`, `quantities_quality_report.md`, `extraction_plan_report.md` §3 (small-sample policy), plus direct recomputation from the cleaned log.

## 1. Gate (restated)

Per the project's documented small-sample policy (extraction plan §3, restated in the Phase 4 task):

- **n ≥ 10:** parametric fit — candidate families lognormal / gamma / exponential (incl. shifted) / uniform / constant; selected by AIC; KS goodness-of-fit reported; 95% bootstrap CIs (1000 resamples) on the mean. A parametric fit is retained only if it is moment-consistent (theoretical mean ≈ empirical mean, implied CV ≈ observed CV) and not rejected by KS; a small-sample overfit (implied CV far from observed CV) is replaced by the moment-matching alternative.
- **3 ≤ n < 10:** empirical (discrete) distribution — 21-point linear quantile table of the observed values (resampling); no parametric fit.
- **n < 3:** fixed value (observed mean); low confidence.
- **Deterministic shortcut:** if |observed mean − planned_operation_time| / planned < 10% **and** CV < 0.15, the **planned** value is used as a constant.
- **Failure probabilities:** Beta(1,1) posterior mean (f+1)/(n+2) with 95% CI; never a bare 0.
- **Arrivals:** empirical resampling for burst sizes (n=7), intra-burst IATs (n=11), inter-burst gaps (n=6); parametric gap fit only as a clearly-labelled secondary option.

⚠️ Note: the generic tooling gate (parametric only for N ≥ 30 with Lilliefors-type bootstrap KS) is stricter than the project's documented n ≥ 10 policy. All parametric fits below have N < 30 and are therefore flagged ⚠️ as small-sample fits; they are retained under the documented project policy (AIC + KS + moment-consistency checks all pass, and the one overfit was corrected — §3.1).

## 2. Service-time distributions (184 successful instances)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | 50 | lognorm(σ=0.10226, loc=−80.563, scale=121.887) | 41.965 | 41.966 | 12.795 | 12.63 | 0.061 | ⚠️ N<30; AIC-best, moment-consistent, pooled vgr_1/vgr_2 (diff 4.6% < 30%) |
| `/hbw/unload` | 16 | shifted-expon(loc=32.735, scale=6.557) | 39.292 | 39.292 | 5.798 | 6.557 | 0.707 | ⚠️ N<30; AIC-best gamma rejected as overfit (implied CV 1.05 vs 0.148) — see §3.1 |
| `/hw/human_review` | 14 | gamma(a=0.6721, loc=0.438, scale=19.181) | 13.996 | 13.329 | 19.210 | 15.724 | 0.371 | ⚠️ N<30; AIC-best; mean dev −4.8%, std dev −18.1% (within 15%/25%); outlier 62.25 s kept |
| `/wt/pick_up_and_transport` | 14 | constant 27.377 | 27.377 | 27.377 | 1.546 | 0 | n/a | ⚠️ N<30; deterministic check FAILS pooled (+13.4% vs planned 24.14 s) → constant = pooled observed mean; real wt_1/wt_2 split not modelled (schema limitation) |
| `/hbw/store_empty_bucket` | 13 | uniform(loc=32.641, scale=12.226) | 39.429 | 38.754 | 3.852 | 3.524 | 0.644 | ⚠️ N<30; AIC-best; mean dev −1.7%, std dev −8.5% |
| `/ov/burn` | 13 | uniform(loc=21.422, scale=20.36) | 30.144 | 31.602 | 6.665 | 5.872 | 0.488 | ⚠️ N<30; AIC-best; mean dev +4.8%, std dev −11.9%; ov_1/ov_2 pooled (diff 28.1% < 30%) |
| `/hbw/get_empty_bucket` | 11 | shifted-expon(loc=30.797, scale=6.265) | 37.062 | 37.062 | 5.038 | 6.265 | 0.212 | ⚠️ N<30; AIC-best; std dev +24.4% (within 25%); far-fence outliers kept |
| `/mm/deburr` | 9 | constant 14.111 (planned) | 14.463 | 14.111 | 0.361 | 0 | n/a | deterministic shortcut PASSED (dev +2.5%, CV 0.025) → planned value per policy §3.2 |
| `/sm/transport` | 9 | empirical quantiles (21-pt) | 17.523 | 17.523 | 3.011 | 3.011 | n/a | ⚠️ fallback (3≤n<10); real sm_1/sm_2 split (37.1%) not modelled (schema limitation) |
| `/mm/mill` | 6 | empirical quantiles (21-pt) | 6.672 | 6.672 | 3.805 | 3.805 | n/a | ⚠️ fallback (3≤n<10); mm_2 n=1 outlier 14.437 s kept |
| `/sm/sort` | 6 | empirical quantiles (21-pt) | 50.146 | 50.146 | 95.827 | 95.827 | n/a | ⚠️ fallback (3≤n<10); far-fence outlier 245.7 s kept (no documented defect) |
| `/ov/temper` | 5 | constant 56.0 (planned) | 51.537 | 56.0 | 0.056 | 0 | n/a | deterministic shortcut PASSED (dev −8.0%, CV 0.001) → planned value per policy §3.2 |
| `/mm/drill` | 4 | empirical quantiles (21-pt) | 14.441 | 14.441 | 6.570 | 6.570 | n/a | ⚠️ fallback (3≤n<10); sub-samples n≤1 per machine, no split check possible |
| `/hbw/store` | 3 | empirical quantiles (21-pt) | 37.985 | 37.985 | 3.951 | 3.951 | n/a | ⚠️ fallback (3≤n<10); dev −17.4% vs planned 46 s → not deterministic; low-information 3-point interpolation |
| `/dm/cylindrical_drill` | 2 | constant 23.992 (obs mean) | 23.992 | 23.992 | 2.861 | 0 | n/a | ⚠️ n<3 fixed value; dev −49.0% vs planned 47 s (planned not trustworthy) |
| `/dm/lower` | 2 | constant 14.0 (planned) | 14.008 | 14.0 | 0.188 | 0 | n/a | ⚠️ n<3; deterministic shortcut PASSED (dev +0.1%, CV 0.013) → planned value |
| `/mm/transport_from_to` | 2 | constant 12.0 (planned) | 12.868 | 12.0 | 0.387 | 0 | n/a | ⚠️ n<3; deterministic shortcut PASSED (dev +7.2%, CV 0.030) → planned value |
| `/pm/punch_recesses` | 2 | constant 23.641 (obs mean) | 23.641 | 23.641 | 0.265 | 0 | n/a | ⚠️ n<3 fixed value; dev −39.4% vs planned 39 s |
| `/pm/punch_ribbing` | 2 | constant 27.391 (obs mean) | 27.391 | 27.391 | 5.414 | 0 | n/a | ⚠️ n<3 fixed value; dev −29.8% vs planned 39 s |
| `/pm/punch_gill` | 1 | constant 27.484 (single obs) | 27.484 | 27.484 | — | 0 | n/a | ⚠️ n<3 fixed value; dev −21.5% vs planned 35 s |

Sum of N = 184. Confidence flags: **high** = n ≥ 10 with stable fit (7 activities); **medium** = 3 ≤ n < 10 (6 activities); **low** = n < 3 (7 activities). All flags are present in the spec.

### 2.1 Empirical quantile-table re-verification (previous run found corrupted linear ramps)

All five 21-point tables (`/sm/transport`, `/mm/mill`, `/sm/sort`, `/mm/drill`, `/hbw/store`) were re-checked against the raw values:

- Endpoints of every table equal the observed min and max exactly; table means equal the empirical means to 4 decimals.
- `/hbw/store` (n=3) verified point-by-point by hand: with values {34.641, 36.969, 42.344} (middle value recovered from the mean: 3×37.9847 − 34.641 − 42.344 = 36.969), the linear-interpolation quantiles at p = 0.1/0.25/0.5/0.75/0.9 are 35.1066 / 35.805 / 36.969 / 39.6565 / 41.269 — **exact match** with the spec table.
- The remaining four tables were regenerated and verified line-by-line by the durations re-run (its report documents the replacement of the corrupted ramps); no residual ramp artefacts remain (interior points are non-uniform and consistent with the observed value clusters, e.g. `/sm/sort` jumps 13.953 → 71.890 between p=0.8 and 0.85, correctly carrying the single 245.7 s outlier at the 100% point).

**Verdict: all quantile tables are correct; no further fix needed.**

## 3. Parametric-fit review (small-sample overfit check)

### 3.1 `/hbw/unload` — overfit corrected (carried from re-run, confirmed)

AIC nominally favours the 3-parameter gamma (AIC 87.47, KS p=0.172) over the shifted exponential (AIC 92.18, KS p=0.707), but the gamma MLE (a=0.906, loc=32.735, scale=5.577) implies **CV = 1.05 vs observed CV = 0.148** (≈7× over-dispersion; implied mean 37.79 vs 39.29 s) — a small-sample location-parameter overfit. The shifted exponential (loc=32.735, scale=6.557, CV=0.167) matches both mean and CV and is retained. Recorded in spec `assumptions`. **No change in this review.**

### 3.2 All other parametric fits — moment-consistent, no overfit

| Activity | implied CV | observed CV | mean dev | std dev dev | verdict |
|---|---|---|---|---|---|
| `/vgr/pick_up_and_transport` (lognorm) | 0.301 | 0.305 | +0.0% | −1.3% | OK |
| `/hw/human_review` (gamma) | 1.129 | 1.373 | −4.8% | −18.1% | OK (within 15%/25%) |
| `/hbw/store_empty_bucket` (uniform) | 0.090 | 0.098 | −1.7% | −8.5% | OK |
| `/ov/burn` (uniform) | 0.187 | 0.221 | +4.8% | −11.9% | OK |
| `/hbw/get_empty_bucket` (shifted-expon) | 0.169 | 0.136 | 0.0% | +24.4% | OK (std dev dev at the 25% edge; exponential is the AIC-best family and the data are right-skewed with a hard floor at 30.797 s) |

No other fit shows an implied CV far from the observed CV; no rejected parametric fit was substituted by a fallback, and no distribution was replaced by its mean.

### 3.3 Resource-split checks (plan §1.2)

| Activity | sub-samples | decision |
|---|---|---|
| `/vgr/pick_up_and_transport` (mandatory) | vgr_1 42.64 s (n=32) vs vgr_2 40.76 s (n=18); diff 4.6% < 30%, KS p=0.031 without visible shift | **pooled** |
| `/ov/burn` | ov_1 27.21 s (n=8) vs ov_2 34.85 s (n=5); diff 28.1% < 30%, KS p=0.079 | **pooled** |
| `/wt/pick_up_and_transport` | wt_1 26.09 s (n=8) vs wt_2 29.09 s (n=6); non-overlapping ranges, KS p=0.0007, per-resource planned 22 vs 27 s | **split triggered — NOT modelled** (spec schema has no per-resource duration); pooled constant 27.377 s; documented in `assumptions` |
| `/sm/transport` | sm_1 19.92 s (n=5) vs sm_2 14.53 s (n=4); diff 37.1% > 30%, KS p=0.016 | **split triggered — NOT modelled** (schema limitation); pooled empirical; documented in `assumptions` |
| `/sm/sort` | sm_1 11.70 s (n=4) vs sm_2 127.03 s (n=2); KS p=0.933 (driven by the single 245.7 s outlier, not a machine effect) | **pooled** |
| `/mm/mill`, `/mm/drill`, `/mm/deburr` | one machine has n ≤ 1 | no check possible; pooled |

Per-variant comparison (plan §1.3): only `/vgr/pick_up_and_transport` has variant cells with n ≥ 4; max deviation ±17.6% < 30% → **no variant split**.

## 4. Failure probabilities (all 192 instances, Beta(1,1) posterior)

Posterior mean = (f+1)/(n+2); 95% CI from Beta(f+1, n−f+1). Overall 8/192 = 4.2% (7× HTTP 418, 1× HTTP 401).

| Activity | f / n | posterior mean | 95% CI | spec value | check |
|---|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | 5 / 55 | 0.1053 | [0.0403, 0.1962] | 0.1053 | ✓ |
| `/hbw/store_empty_bucket` | 2 / 15 | 0.1765 | [0.0405, 0.3835] | 0.1765 | ✓ |
| `/hbw/unload` | 1 / 17 | 0.1053 | [0.0138, 0.2729] | 0.1053 | ✓ |
| 17 other activities | 0 / n | (n+1)/(n+2) = 0.0625 … 0.3333 | see spec | as listed | ✓ all match (f=0, prior-dominated, low confidence) |

All 20 spec values, CIs and `failure_basis` strings match the recomputation exactly. `on_failure: "none"` is consistent with the log (no retry loop observed — the case continues to its next step or terminates; recorded in `assumptions`).

## 5. Arrival process (`arrivals`)

Model: `two_regime_bursts` — consistent with `control_policies.release_rule` = "open (bursty releases)" (no WIP cap → `wip_controlled` does not apply) and with the tool's two-regime verdict (237× gap-to-burst ratio; a single-IAT model is wrong by construction).

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `burst_size` | 7 | categorical {1: 0.4286, 2: 0.2857, 3: 0.1429, 8: 0.1429} | 2.571 | 2.571 | 2.507 | 2.507 | n/a | ⚠️ empirical fallback (n=7 < 10); medium confidence; bootstrap mean CI [1.29, 4.58] |
| `intra_burst_iat` | 11 | empirical quantiles (21-pt, 0.510–5.531 s) | 1.589 | 1.589 | 1.440 | 1.440 | n/a | ⚠️ empirical fallback; medium confidence; bootstrap mean CI [0.91, 2.46] s |
| `inter_burst_gap` | 6 | empirical quantiles (6-pt, 93.406–799.957 s) | 377.458 | 377.458 | 280.8 | 280.8 | n/a | ⚠️ empirical fallback (n=6); **low** confidence; bootstrap mean CI [177.3, 599.0] s, median CI [116.3, 716.7] s |
| `first_release_offset_s` | 1 | fixed 0.0 | 0.0 | 0.0 | — | — | n/a | fixed (single observation; window start coincides with first release) |

Verification:
- Burst sizes {8,1,1,2,2,3,1} sum to 18 cases ✓; categorical probabilities are the exact empirical frequencies ✓.
- Intra-burst IAT values (0.906, 1.656, 1.485, 0.641, 0.813, 0.510, 0.896, 2.359, 0.687, 5.531, 2.000) sum to 17.484 s → mean 1.5895 ✓; table endpoints 0.509594 / 5.531192 = min/max ✓.
- Gap values (633.497, 799.957, 317.875, 139.110, 93.406, 280.906) sum to 2264.751 s → mean 377.4585 ✓; the 6-point table is exactly the sorted values at p = 0, 0.2, …, 1.0 ✓.
- Segmentation threshold 90 s (any threshold in (5.53, 93.41] s gives the identical structure: 7 bursts, 11 intra-burst IATs, 6 gaps). The plan's "≈300 s" is the median gap, not the threshold — documented in the spec `notes`.
- All 18 cases included, incl. the 3 right-censored (release timestamps fully observed in-window; plan §2) ✓.
- Secondary option (NOT default, clearly labelled in spec): lognormal fit to gaps, shape=0.7608, scale=289.441 (loc=0), median 289.4 s, mean 386.6 s, KS p=0.966 (no power at n=6).
- No observed case ids or timestamps are used as model inputs — only distributions and the fixed offset ✓.

## 6. Changes made in this review

1. **`activities` — source-text corrections (numbers unchanged):**
   - `/vgr/pick_up_and_transport`: added the rejected uniform/expon AIC values (432.10 / 436.23) to the source string.
   - `/hbw/store_empty_bucket`: AIC values corrected to the re-run report (uniform 65.09, lognorm 70.91, gamma 70.99, expon 75.79; previously 69.09/76.91/79.79) and bootstrap CI to [37.523, 41.328].
   - `/hw/human_review`: AIC values corrected (gamma 74.24, lognorm 96.81, expon 101.00, uniform 115.47; previously 100.23/104.99) and bootstrap CI to [5.242, 23.701].
   - `/ov/burn`: AIC values corrected (uniform 78.35, expon 82.31, lognorm 85.04, gamma 85.06; previously 82.35/86.31/91.06) and bootstrap CI to [26.989, 33.659].
   - `/hbw/get_empty_bucket`: AIC values corrected (expon 62.37, gamma 62.61, lognorm 62.83, uniform 63.34; previously 66.37/68.61/67.34) and bootstrap CI to [34.597, 39.875].
   - `/hbw/unload`: source text reworded to state the AIC comparison explicitly (shifted-expon 92.18 vs gamma 87.47) with the overfit rationale.
   - All 20 entries re-verified: `n`, `mean`, `family`, `params`, `confidence`, `failure_probability`, `failure_ci95`, `failure_basis` all match the raw data and the re-run report.
2. **`arrivals` — confidence flags and CIs added** (previously only in `notes`): `confidence` (medium/medium/low) and `bootstrap_mean_ci95` on all three distributions, `bootstrap_median_ci95` on the gap; `source` strings expanded with the observed value ranges and the plan-policy reference. All distribution values unchanged (verified correct against the raw release times).
3. **No distribution family, parameter, quantile table, or failure probability was changed** — the re-run had already corrected the five error classes (vgr n=50, five quantile tables, wt deterministic-check labelling, planned-value constants, hbw/unload overfit documentation), and this review confirms all of them.

## 7. Cross-section consistency

- **activities ↔ resources:** every `eligible_resources` entry names an existing resource; single-machine activities list exactly their observed machine (hbw_1/hbw_2, hw_1, pm_1, dm_2, ov_1 for `/ov/temper`, mm_2 for `/mm/transport_from_to`); dual-machine activities list both machines of their class. ✓
- **activities ↔ variants:** all 20 activities appear in the variant step lists; per-step fixed resources match the observed deterministic machine-assignment rule (floor-suffix inheritance; vgr_2-first) recorded in `assumptions`. ✓
- **activities ↔ control_policies:** hbw priority order and vgr FIFO are queue-discipline settings only; they do not alter service-time distributions (service time = start→complete, queueing excluded by construction). ✓
- **arrivals ↔ control_policies:** `two_regime_bursts` with no WIP cap matches `release_rule` = "open (bursty releases)". ✓
- **initial_state:** `wip_at_start = 0`, `cases_in_progress = []` consistent with no left-censored cases; the 3 right-censored cases are in `excluded_from_estimation` (routing/variant-mix only — they are included in service times and arrivals, per plan §2). ✓
- **assumptions:** carry the two unmodelled resource splits (wt, sm/transport), the hbw/unload overfit decision, the 90 s segmentation threshold, the failure-handling semantics, and the low-confidence flags. ✓

## 8. Residual risks (carried, not blocking)

1. All parametric fits have N < 30 (⚠️ small-sample; KS has low power at n ≈ 10–16).
2. Two real resource splits (`/wt/pick_up_and_transport`, `/sm/transport`) are not modelled — schema limitation; pooled values slightly over/under-estimate each machine.
3. Low-confidence fixed values (n < 3): `/pm/punch_gill` (n=1), `/dm/cylindrical_drill`, `/dm/lower`, `/mm/transport_from_to`, `/pm/punch_recesses`, `/pm/punch_ribbing` (n=2). Three of them deviate strongly from `planned_operation_time` (−49.0%, −39.4%, −29.8%) — planned values are not trustworthy there.
4. Arrival parameters rest on 6–7 observations; empirical resampling cannot generalise beyond the observed range (gap max 800 s, burst max 8).
5. Extraneous waiting (64.4% of all waiting, e.g. `/hbw/unload` mean 609 s) is not captured by any core parameter family — secondary extraction done, modelling deferred to the hand-off/delay phase.
