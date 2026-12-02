# Durations & Processing Times Report — Fischertechnik Lab

**Phase 4 (re-run) — service-time & failure-probability extraction**
**Data basis:** `eventlog_cleaned.parquet` — 576 rows = 192 activity instances × 3 lifecycle rows (scheduled/start/complete), 18 cases, 20 activities, 15 resources, 9 variants. Window 2021-07-06 15:08:27.9 → 16:01:31.1 UTC (T = 3183.2 s).
**Service time definition:** `operation_end_time − time:timestamp` on the `start` row (per plan §1; verified non-negative for all 192 instances).
**Fitting basis:** 184 **successful** instances. The 8 failed instances are censored at failure — excluded from service-time fitting, used only for failure probabilities (§4).
**Policy:** plan §3 — n≥10 parametric (lognormal/gamma/exponential/uniform, AIC selection, KS reported, bootstrap-1000 mean CI); 3≤n<10 empirical (21-point linear quantile table); n<3 fixed mean; deterministic shortcut if |obs−planned|/planned < 10% **and** CV < 0.15 (then the **planned** value is used, per §3.2).

> **Re-run note:** the previous run's spec `activities` section was verified line-by-line against the data. All parametric fits, means, failure probabilities and CIs reproduced correctly. Five error classes were found and fixed: (1) `/vgr/pick_up_and_transport` n was 51 → corrected to **50** successes (failure basis "56 attempts" → **55**); (2) all five empirical quantile tables (`/sm/transport`, `/mm/mill`, `/sm/sort`, `/mm/drill`, `/hbw/store`) were corrupted linear ramps not matching the data → replaced with correct 21-point linear quantiles; (3) `/wt/pick_up_and_transport` deterministic check was mislabelled ("+1.4% vs planned 27 s" — the pooled planned mean is 24.14 s, deviation is +13.4%, so the check **fails** and the constant is the pooled observed mean); (4) the four deterministic activities now use the **planned** value per policy §3.2 instead of the observed mean; (5) `/hbw/unload` source text now documents that AIC nominally favours gamma but the gamma MLE is a small-sample overfit (implied CV 1.05 vs observed 0.148), so the shifted exponential is retained.

---

## 1. Per-activity service times (184 successful instances)

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | recommended | failure p |
|---|---|---|---|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | 50 | 41.965 | 12.795 | 0.305 | 13.109 | 88.375 | lognorm(σ=0.10226, loc=−80.563, scale=121.887) — **high** | 0.1053 |
| `/hbw/unload` | 16 | 39.292 | 5.798 | 0.148 | 32.735 | 52.248 | shifted-expon(loc=32.735, scale=6.557) — **high** | 0.1053 |
| `/hw/human_review` | 14 | 13.996 | 19.210 | 1.373 | 0.438 | 62.250 | gamma(a=0.6721, loc=0.438, scale=19.181) — **high** | 0.0625 |
| `/wt/pick_up_and_transport` | 14 | 27.377 | 1.546 | 0.056 | 25.906 | 29.235 | constant 27.377 (pooled obs; det. check fails, see §2) — **high** | 0.0625 |
| `/hbw/store_empty_bucket` | 13 | 39.429 | 3.852 | 0.098 | 32.641 | 44.867 | uniform(loc=32.641, scale=12.226) — **high** | 0.1765 |
| `/ov/burn` | 13 | 30.144 | 6.665 | 0.221 | 21.422 | 41.782 | uniform(loc=21.422, scale=20.36) — **high** | 0.0667 |
| `/hbw/get_empty_bucket` | 11 | 37.062 | 5.038 | 0.136 | 30.797 | 48.594 | shifted-expon(loc=30.797, scale=6.265) — **high** | 0.0769 |
| `/mm/deburr` | 9 | 14.463 | 0.361 | 0.025 | 14.046 | 15.047 | **deterministic 14.111** (planned; dev +2.5%, CV 0.025) — **medium** | 0.0909 |
| `/sm/transport` | 9 | 17.523 | 3.011 | 0.172 | 14.390 | 21.578 | empirical quantiles (3≤n<10) — **medium** | 0.0909 |
| `/mm/mill` | 6 | 6.672 | 3.805 | 0.570 | 5.047 | 14.437 | empirical quantiles — **medium** | 0.125 |
| `/sm/sort` | 6 | 50.145 | 95.827 | 1.911 | 8.360 | 245.700 | empirical quantiles (outlier kept) — **medium** | 0.125 |
| `/ov/temper` | 5 | 51.537 | 0.056 | 0.001 | 51.453 | 51.610 | **deterministic 56.0** (planned; dev −8.0%, CV 0.001) — **medium** | 0.1429 |
| `/mm/drill` | 4 | 14.441 | 6.570 | 0.455 | 5.281 | 20.906 | empirical quantiles — **medium** | 0.1667 |
| `/hbw/store` | 3 | 37.985 | 3.951 | 0.104 | 34.641 | 42.344 | empirical quantiles (dev −17.4% vs planned 46 s → not deterministic) — **medium** | 0.2 |
| `/dm/cylindrical_drill` | 2 | 23.992 | 2.861 | 0.119 | 21.969 | 26.015 | fixed mean 23.992 (n<3; dev −49.0% vs planned 47 s) — **low** | 0.25 |
| `/dm/lower` | 2 | 14.008 | 0.188 | 0.013 | 13.875 | 14.141 | **deterministic 14.0** (planned; dev +0.1%, CV 0.013) — **low** | 0.25 |
| `/mm/transport_from_to` | 2 | 12.868 | 0.387 | 0.030 | 12.594 | 13.141 | **deterministic 12.0** (planned; dev +7.2%, CV 0.030) — **low** | 0.25 |
| `/pm/punch_recesses` | 2 | 23.640 | 0.265 | 0.011 | 23.453 | 23.828 | fixed mean 23.640 (n<3; dev −39.4% vs planned 39 s) — **low** | 0.25 |
| `/pm/punch_ribbing` | 2 | 27.391 | 5.414 | 0.198 | 23.562 | 31.219 | fixed mean 27.391 (n<3; dev −29.8% vs planned 39 s) — **low** | 0.25 |
| `/pm/punch_gill` | 1 | 27.484 | — | — | 27.484 | 27.484 | fixed value 27.484 (single obs; dev −21.5% vs planned 35 s) — **low** | 0.3333 |

Sum of N = 184. Confidence flags: **high** = n≥10 with stable fit; **medium** = 3≤n<10; **low** = n<3.

### 1.1 Parametric fit detail (n≥10, AIC + KS)

| Activity | best (AIC, KS p) | runner-up (AIC, KS p) | rejected | bootstrap mean CI95 (1000) |
|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | lognorm (394.18, 0.061) | gamma (394.33, 0.063) | uniform (432.10, <0.001), expon (436.23, <0.001) | [38.566, 45.547] |
| `/hbw/unload` | shifted-expon (92.18, 0.707)¹ | gamma (87.47, 0.172)¹ | uniform (95.07, 0.007), lognorm (95.24, 0.924) | [36.766, 42.198] |
| `/hw/human_review` | gamma (74.24, 0.371) | lognorm (96.81, 0.828) | expon (101.00, 0.068), uniform (115.47, 0.001) | [5.242, 23.701] |
| `/hbw/store_empty_bucket` | uniform (65.09, 0.644) | lognorm (70.91, 0.798) | gamma (70.99, 0.764), expon (75.79, 0.258) | [37.523, 41.328] |
| `/ov/burn` | uniform (78.35, 0.488) | expon (82.31, 0.456) | lognorm (85.04, 0.869), gamma (85.06, 0.861) | [26.989, 33.659] |
| `/hbw/get_empty_bucket` | shifted-expon (62.37, 0.212) | gamma (62.61, 0.459) | lognorm (62.83, 0.444), uniform (63.34, 0.008) | [34.597, 39.875] |

¹ `/hbw/unload`: AIC nominally favours the 3-parameter gamma, but its MLE (a=0.906, loc=32.735, scale=5.577) implies CV = 1.05 vs the observed CV = 0.148 (≈7× over-dispersion; implied mean 37.79 vs 39.29 s) — a small-sample location-parameter overfit. The shifted exponential (CV 0.167, KS p = 0.707) matches both mean and CV and is retained as the better descriptive fit. Recorded in spec `assumptions`.

Small-sample caveat: KS/AD have low power at n ≈ 10–16; no fit was rejected on KS grounds except where noted.

### 1.2 Deterministic shortcut (plan §3.2)

Qualifying activities (|dev| < 10% and CV < 0.15) — **planned value** used as the constant:

| Activity | planned (s) | obs mean (s) | dev | CV | constant in spec |
|---|---|---|---|---|---|
| `/dm/lower` | 14.0 | 14.008 | +0.1% | 0.013 | 14.0 |
| `/mm/deburr` | 14.111 (planned varies 14/15 s) | 14.463 | +2.5% | 0.025 | 14.111 |
| `/mm/transport_from_to` | 12.0 | 12.868 | +7.2% | 0.030 | 12.0 |
| `/ov/temper` | 56.0 | 51.537 | −8.0% | 0.001 | 56.0 |

`/wt/pick_up_and_transport` **fails** the pooled check (27.377 vs 24.14 s = +13.4% > 10%) — see §2. All other activities fail on deviation and/or CV (e.g. `/hbw/unload` −24.4%, `/hbw/store_empty_bucket` −16.1%, `/hbw/get_empty_bucket` −19.4%, `/hbw/store` −17.4%, `/hw/human_review` −86.3%, `/ov/burn` −86.4%, `/sm/sort` +329.8%).

---

## 2. Resource-split checks (plan §1.2)

Split criterion: sub-sample means differ > 30% **or** KS rejects at p < 0.05 with a visible shift. The spec schema has no per-resource duration field, so all activities are pooled per activity; triggered splits are documented in spec `assumptions` as known model limitations.

| Activity | sub-samples (n, mean s, CV) | mean diff | KS p | decision |
|---|---|---|---|---|
| `/vgr/pick_up_and_transport` (mandatory) | vgr_1: 32, 42.64, 0.37 · vgr_2: 18, 40.76, 0.09 | 4.6% | 0.031 | **pool** (diff < 30%; KS rejection not accompanied by a visible shift — vgr_2 is simply tighter) |
| `/ov/burn` | ov_1: 8, 27.21, 0.21 · ov_2: 5, 34.85, 0.16 | 28.1% | 0.079 | **pool** (both criteria below threshold) |
| `/wt/pick_up_and_transport` | wt_1: 8, 26.09, 0.01 · wt_2: 6, 29.09, 0.01 | 11.5% | 0.0007 | **split triggered** (KS rejects, non-overlapping ranges; per-resource planned 22 vs 27 s) — not modelled (schema limitation); pooled constant 27.377 s used, so wt_1 is slightly over- and wt_2 slightly under-estimated |
| `/sm/transport` | sm_1: 5, 19.92, 0.07 · sm_2: 4, 14.53, 0.01 | 37.1% | 0.016 | **split triggered** (diff > 30%) — not modelled (schema limitation); pooled empirical used |
| `/sm/sort` | sm_1: 4, 11.70, 0.20 · sm_2: 2, 127.03, 1.32 | 985% | 0.933 | **pool** (KS does not reject — the "shift" is a single 245.7 s outlier on sm_2, not a machine effect) |
| `/mm/mill`, `/mm/drill`, `/mm/deburr` | one machine has n ≤ 1 | — | — | no check possible (sub-sample too small); pooled |

Single-machine activities (hbw_1, hbw_2, hw_1, pm_1, dm_2, ov_1-only `/ov/temper`, mm_2-only `/mm/transport_from_to`) need no check.

## 3. Per-variant comparison (plan §1.3, 6 deep activities)

Only `/vgr/pick_up_and_transport` has variant cells with n ≥ 4:

| variant | n | mean (s) | dev vs pooled 41.97 s |
|---|---|---|---|
| WF_101 | 8 | 39.53 | −5.8% |
| WF_102 | 6 | 41.69 | −0.6% |
| WF_103 | 6 | 45.92 | +9.4% |
| WF_104 | 5 | 44.97 | +7.2% |
| WF_105 | 7 | 49.35 | +17.6% |
| WF_108 | 4 | 34.61 | −17.5% |
| WF_1106 | 6 | 34.63 | −17.5% |
| WF_1107 | 5 | 40.58 | −3.3% |

Max deviation ±17.6% < 30% → **no variant split**. The other 5 deep activities (`/hbw/unload`, `/hbw/store_empty_bucket`, `/ov/burn`, `/wt/pick_up_and_transport`, `/hw/human_review`) have no variant cell with n ≥ 4 → no statistically supportable variant comparison; pooled per activity.

## 4. Failure probabilities (all 192 instances, Beta(1,1) posterior)

Posterior mean = (f+1)/(n+2); 95% CI from Beta(f+1, n−f+1). Overall: 8/192 = 4.2% of instances failed.

| Activity | f / n | posterior mean | 95% CI | failure codes |
|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | 5 / 55 | 0.1053 | [0.0403, 0.1962] | 5× HTTP 418 |
| `/hbw/store_empty_bucket` | 2 / 15 | 0.1765 | [0.0405, 0.3835] | 2× HTTP 418 |
| `/hbw/unload` | 1 / 17 | 0.1053 | [0.0138, 0.2729] | 1× HTTP 401 |
| all other 17 activities | 0 / n | 0.0625–0.3333 (per n) | see spec | — |

418/401 split: **7 × HTTP 418** (precondition not met: 5× `/vgr/pick_up_and_transport`, 2× `/hbw/store_empty_bucket`) and **1 × HTTP 401** (not authorised: `/hbw/unload`, WF_108_18, censored at 0.016 s). Modelled as a single per-activity Bernoulli failure probability with `on_failure: none` (no retry loop observed — the case continues to its next step or terminates; see spec `assumptions`).

Failed-instance durations (censored, excluded from fitting): 65.141, 20.687, 21.672, 40.175, 38.563, 20.813, 19.578 s (418) and 0.016 s (401).

## 5. Secondary: per-activity waiting times (start − scheduled, all 192 instances)

Per plan §1.7 — the largest unmodelled time component (64.4% of all waiting is extraneous). Overall mean 79.13 s, median 5.2 s (heavy right tail).

| Activity | n | mean (s) | median (s) | max (s) |
|---|---|---|---|---|
| `/hbw/unload` | 17 | 609.22 | 519.88 | 1253.06 |
| `/hbw/get_empty_bucket` | 11 | 261.03 | 69.70 | 823.20 |
| `/vgr/pick_up_and_transport` | 55 | 26.43 | 11.63 | 98.98 |
| `/mm/mill` | 6 | 6.81 | 7.49 | 8.90 |
| `/mm/deburr` | 9 | 6.46 | 5.87 | 10.93 |
| `/ov/burn` | 13 | 6.33 | 5.68 | 11.91 |
| `/ov/temper` | 5 | 5.77 | 4.97 | 9.12 |
| `/wt/pick_up_and_transport` | 14 | 5.48 | 5.79 | 7.10 |
| `/hbw/store` | 3 | 5.17 | 5.42 | 6.36 |
| `/mm/transport_from_to` | 2 | 5.13 | 5.13 | 5.51 |
| `/mm/drill` | 4 | 5.06 | 5.13 | 5.60 |
| `/pm/punch_ribbing` | 2 | 4.37 | 4.37 | 5.74 |
| `/dm/cylindrical_drill` | 2 | 4.33 | 4.33 | 5.56 |
| `/hw/human_review` | 14 | 3.87 | 2.77 | 10.43 |
| `/dm/lower` | 2 | 3.82 | 3.82 | 5.16 |
| `/hbw/store_empty_bucket` | 15 | 3.35 | 3.24 | 5.90 |
| `/sm/transport` | 9 | 2.88 | 2.59 | 6.12 |
| `/pm/punch_gill` | 1 | 2.60 | 2.60 | 2.60 |
| `/sm/sort` | 6 | 2.47 | 2.45 | 3.01 |
| `/pm/punch_recesses` | 2 | 2.43 | 2.43 | 3.20 |

Interpretation: waits concentrate on the hbw class (`/hbw/unload` mean 609 s — the priority queue + first-step position; `/hbw/get_empty_bucket` mean 261 s) and on `/vgr/pick_up_and_transport` (26 s, FIFO contention). All other activities wait ~2–7 s (hand-off/release latency). These are **secondary outputs for the hand-off/delay modelling phase**, not part of the four core parameter families.

## 6. Outliers (flagged, kept) & data-defect removals

Per the statistics policy, outliers are flagged but **kept** (long service times are real variability the simulation must reproduce). **No values were removed** — no documented data-quality defect was found (no sensor-glitch near-zero durations among successes; the single 0.016 s duration belongs to a *failed* instance and is censored, not removed).

Flagged (Tukey far fences, k=3) and kept:
- `/sm/sort`: **245.7 s** (sm_2, WF_108_17) — 17× the next-highest value; dominates the activity mean (50.15 s vs 11.7 s without it). Kept: no evidence of a logging defect; the empirical quantile table carries it at the 100% point.
- `/hw/human_review`: **62.25 s** — human-review variability (CV 1.37); kept.
- `/hbw/get_empty_bucket`: 30.797 / 43.624 / 48.594 s flagged by far fences; kept (tight machine operation, no defect).
- `/mm/mill`: 14.437 s (mm_2, n=1) — kept; sub-sample too small to treat as a machine effect.

## 7. Assumptions & low-confidence flags (carried into spec)

1. Machines within a class are identical twins across floors; pooling per activity is the default, with the §2 split check as the guard. Two triggered splits (`/wt`, `/sm/transport`) are **not modelled** because the spec schema has no per-resource duration field — recorded as a known limitation.
2. Failed-instance durations are censored and excluded from service-time fitting; failure is a Bernoulli outcome per attempt with no retry.
3. The 12 interior stops are early exits; their executed steps are valid service-time observations.
4. Low-confidence parameters (n<3): `/pm/punch_gill` (n=1), `/dm/cylindrical_drill`, `/dm/lower`, `/mm/transport_from_to`, `/pm/punch_recesses`, `/pm/punch_ribbing` (n=2 each) — fixed values, validate against `planned_operation_time` as plausibility anchor. Note `/dm/cylindrical_drill` (−49.0%), `/pm/punch_recesses` (−39.4%) and `/pm/punch_ribbing` (−29.8%) deviate strongly from planned — the planned values are not trustworthy for these.
5. `/hbw/store` (n=3) empirical table is a low-information interpolation between 3 points.
6. `/hbw/unload` distribution: shifted-expon retained over AIC-best gamma (small-sample overfit) — see §1.1 note.
7. Waiting times (§5) are a secondary output for a later hand-off/delay phase; 64.4% of waiting is extraneous and is not captured by any core parameter family.
