# Durations & Processing Times Report — Fischertechnik Lab

**Window:** 2021-07-06 15:08:27.914 → 16:01:31.117 UTC (T ≈ 3183.2 s)
**Population:** 576 rows = 192 activity instances × 3 lifecycle rows (scheduled/start/complete); 18 cases, 9 variants, 20 activities, 15 single-capacity machines (9 classes).
**Outcomes:** 184 successful (200), 8 failed (7× HTTP 418, 1× HTTP 401).

---

## 1. Methodology

- **Service time definition:** `operation_end_time − time:timestamp` on the **`start`** row (verified invariant across all 192 instances). `scheduled` rows carry the *predicted* end and `complete` rows lag the true end in 31/192 instances — neither is used.
- **Fit population:** the **184 successful** instances only. The 8 failed instances are excluded from duration fitting and used solely for failure probabilities.
- **Censoring:** none at service-time level — all 192 instances have complete rows with observed ends. Window-cut cases (WF_104_21, WF_108_18, WF_109_16) and interior-terminating cases are right-censored at *case* level only; their completed activity instances are fully observed and **included** in fitting.
- **Grouping:** per activity (20 activities). No per-activity × resource split (topology shows no resource-specific service-time behaviour; vgr_1 vs vgr_2 means 42.64 s vs 40.76 s → pooled). Parallel machines of a class are pooled (mm_1+mm_2, ov_1+ov_2, sm_1+sm_2, wt_1+wt_2, vgr_1+vgr_2). hbw activities are already resource-specific by name.
- **Fitting gate** (`fit_activity_durations`): parametric fit only if it passes moment/tail gate + bootstrap KS; else empirical quantile table; else triangular for N < 10. With n ≤ 50 per activity, **no parametric fit passed the gate** — all recommendations are empirical quantile tables or bounded triangular/constant fallbacks.
- **Thin-sample rule (n < 5 successful instances):** pool at machine-class level and assign the pooled distribution to each member activity:
  - **pm** = punch_gill (n=1) + punch_recesses (n=2) + punch_ribbing (n=2) → n=5
  - **dm** = cylindrical_drill (n=2) + lower (n=2) → n=4
  - **mm thin** = drill (n=4) + transport_from_to (n=2) → n=6
  - **hbw_1** = store (n=3) + get_empty_bucket (n=11) → n=14
- **Failure probabilities:** per activity over **all 192 attempts**; Laplace smoothing `(failures+1)/(n+2)` used as the spec model input; raw frequencies reported alongside.
- **Retry policy (authoritative):** on failure, retry the same activity as a new instance of the same case (both 418 and 401). Note: the data shows no observed same-activity re-instances after failure (cases skip or terminate) — flagged, spec follows the authoritative decision.
- **Outlier policy:** outliers are flagged but **kept** (real variability the simulation must reproduce); no data-defect removals were applied.

Overall service time (all 192 instances): mean 31.95 s, std 21.76 s, min 0.02 s, max 245.70 s. No negative or zero durations.

---

## 2. Per-Activity Service Times (successful instances)

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | Recommended | Failure p (raw) | Failure p (smoothed) |
|---|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 23.992 | 2.861 | 0.119 | 21.969 | 26.015 | **dm pool** (emp. quantiles, n=4) | 0/2 = 0.000 | 1/4 = 0.250 |
| /dm/lower | 2 | 14.008 | 0.188 | 0.013 | 13.875 | 14.141 | **dm pool** (emp. quantiles, n=4) | 0/2 = 0.000 | 1/4 = 0.250 |
| /hbw/get_empty_bucket | 11 | 37.062 | 5.038 | 0.136 | 30.797 | 48.594 | **hbw_1 pool** (emp. quantiles, n=14) | 0/11 = 0.000 | 1/13 = 0.077 |
| /hbw/store | 3 | 37.985 | 3.951 | 0.104 | 34.641 | 42.344 | **hbw_1 pool** (emp. quantiles, n=14) | 0/3 = 0.000 | 1/5 = 0.200 |
| /hbw/store_empty_bucket | 13 | 39.429 | 3.852 | 0.098 | 32.641 | 44.867 | empirical quantiles (n=13) | 2/15 = 0.133 | 3/17 = 0.176 |
| /hbw/unload | 16 | 39.292 | 5.798 | 0.148 | 32.735 | 52.248 | empirical quantiles (n=16) | 1/17 = 0.059 | 2/19 = 0.105 |
| /hw/human_review | 14 | 13.996 | 19.210 | 1.373 | 0.438 | 62.250 | empirical quantiles (n=14) | 0/14 = 0.000 | 1/16 = 0.063 |
| /mm/deburr | 9 | 14.463 | 0.361 | 0.025 | 14.046 | 15.047 | triangular (n=9) | 0/9 = 0.000 | 1/11 = 0.091 |
| /mm/drill | 4 | 14.441 | 6.570 | 0.455 | 5.281 | 20.906 | **mm thin pool** (emp. quantiles, n=6) | 0/4 = 0.000 | 1/6 = 0.167 |
| /mm/mill | 6 | 6.672 | 3.805 | 0.570 | 5.047 | 14.437 | triangular (n=6) | 0/6 = 0.000 | 1/8 = 0.125 |
| /mm/transport_from_to | 2 | 12.868 | 0.387 | 0.030 | 12.594 | 13.141 | **mm thin pool** (emp. quantiles, n=6) | 0/2 = 0.000 | 1/4 = 0.250 |
| /ov/burn | 13 | 30.144 | 6.665 | 0.221 | 21.422 | 41.782 | empirical quantiles (n=13) | 0/13 = 0.000 | 1/15 = 0.067 |
| /ov/temper | 5 | 51.537 | 0.056 | 0.001 | 51.453 | 51.610 | triangular (n=5) | 0/5 = 0.000 | 1/7 = 0.143 |
| /pm/punch_gill | 1 | 27.484 | — | — | 27.484 | 27.484 | **pm pool** (emp. quantiles, n=5) | 0/1 = 0.000 | 1/3 = 0.333 |
| /pm/punch_recesses | 2 | 23.641 | 0.265 | 0.011 | 23.453 | 23.828 | **pm pool** (emp. quantiles, n=5) | 0/2 = 0.000 | 1/4 = 0.250 |
| /pm/punch_ribbing | 2 | 27.391 | 5.414 | 0.198 | 23.562 | 31.219 | **pm pool** (emp. quantiles, n=5) | 0/2 = 0.000 | 1/4 = 0.250 |
| /sm/sort | 6 | 50.146 | 95.827 | 1.911 | 8.360 | 245.700 | empirical quantiles (n=6)¹ | 0/6 = 0.000 | 1/8 = 0.125 |
| /sm/transport | 9 | 17.523 | 3.011 | 0.172 | 14.390 | 21.578 | triangular (n=9) | 0/9 = 0.000 | 1/11 = 0.091 |
| /vgr/pick_up_and_transport | 50 | 41.965 | 12.795 | 0.305 | 13.109 | 88.375 | empirical quantiles (n=50) | 5/55 = 0.091 | 6/57 = 0.105 |
| /wt/pick_up_and_transport | 14 | 27.377 | 1.546 | 0.056 | 25.906 | 29.235 | empirical quantiles (n=14) | 0/14 = 0.000 | 1/16 = 0.063 |

¹ See anomaly A1 — the quantile table replaces the tool's triangular fallback, which mis-represents the mean.

### Pooled thin-sample distributions (assigned to member activities)

| Pool | Members (n) | N | mean (s) | std (s) | min (s) | max (s) |
|---|---|---|---|---|---|---|
| pm | punch_gill (1), punch_recesses (2), punch_ribbing (2) | 5 | 25.909 | 3.051 | 23.453 | 31.219 |
| dm | cylindrical_drill (2), lower (2) | 4 | 19.000 | 5.194 | 13.875 | 26.015 |
| mm thin | drill (4), transport_from_to (2) | 6 | 13.917 | 4.707 | 5.281 | 20.906 |
| hbw_1 | store (3), get_empty_bucket (11) | 14 | 37.260 | 4.699 | 30.797 | 48.594 |

All pooled distributions are empirical quantile tables (5–14 points); the pooled means sit between the member means, consistent with the planned-time anchors (see §4).

---

## 3. Failure Probabilities (all 192 attempts)

| Activity | Attempts | Failures | Raw p | Smoothed p (spec input) | Failure detail |
|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | 55 | 5 | 0.0909 | 0.1053 | all on vgr_1, all HTTP 418 |
| /hbw/store_empty_bucket | 15 | 2 | 0.1333 | 0.1765 | both on hbw_2, HTTP 418 |
| /hbw/unload | 17 | 1 | 0.0588 | 0.1053 | hbw_2, HTTP 401 (svc 0.016 s — failed at start) |
| all other 17 activities | 105 | 0 | 0.0000 | 1/(n+2) each | — |

- 8 failures total: 7× HTTP 418, 1× HTTP 401. All are transient HTTP errors, not quality scrap.
- The 401 on /hbw/unload (WF_108_18) has a 0.016 s "service time" — the instance failed at start; it is excluded from duration fitting anyway.
- **Retry policy (authoritative):** on failure, retry the same activity as a new instance of the same case, for both 418 and 401. The observed data shows no same-activity re-instances after failure (cases skip the step or terminate) — discrepancy flagged; the spec follows the authoritative decision.

---

## 4. Cross-Check Against `planned_operation_time` (anchor only, not observed data)

| Activity | Planned (s) | Observed mean (s) | Verdict |
|---|---|---|---|
| /dm/cylindrical_drill | 47 | 23.99 (pool 19.00) | ⚠ planned ≈ 2× observed; observed kept |
| /dm/lower | 14 | 14.01 | ✓ match |
| /hbw/get_empty_bucket | 46 | 37.06 (pool 37.26) | ✓ same order, observed ~20% below |
| /hbw/store | 46 | 37.98 (pool 37.26) | ✓ same order |
| /hbw/store_empty_bucket | 47 | 39.43 | ✓ same order |
| /hbw/unload | 52 | 39.29 | ✓ same order |
| /hw/human_review | 102 | 13.996 | ⚠ planned ≈ 7× observed (human step, highly variable) |
| /mm/deburr | 14–15 | 14.46 | ✓ match |
| /mm/drill | 12–22 | 14.44 (pool 13.92) | ✓ within planned range |
| /mm/mill | 5–14 | 6.67 | ✓ within planned range |
| /mm/transport_from_to | 12 | 12.87 (pool 13.92) | ✓ match |
| /ov/burn | 222 | 30.14 | ⚠ planned ≈ 7× observed; observed kept |
| /ov/temper | 56 | 51.54 | ✓ close |
| /pm/punch_gill | 35 | 27.48 (pool 25.91) | ✓ same order |
| /pm/punch_recesses | 39 | 23.64 (pool 25.91) | ⚠ planned ~1.6× observed |
| /pm/punch_ribbing | 39 | 27.39 (pool 25.91) | ✓ same order |
| /sm/sort | 11–12 | 50.15 (median 12.14) | ⚠ mean inflated by 245.7 s outlier (A1); median matches planned |
| /sm/transport | 15–18 | 17.52 | ✓ within planned range |
| /vgr/pick_up_and_transport | 15–47 | 41.97 | ✓ within planned range (upper end) |
| /wt/pick_up_and_transport | 22–27 | 27.38 | ✓ within planned range |

`planned_operation_time` is constant per activity (24 distinct values) and is used **only** as a sanity anchor. Where planned and observed diverge strongly (/ov/burn, /hw/human_review, /dm/cylindrical_drill), the observed data is kept — the plan is a schedule estimate, not a measurement.

---

## 5. Anomalies & Data-Quality Notes

- **A1 — /sm/sort 245.7 s outlier (kept).** One instance (WF_108_17, sm_2) took 245.7 s vs planned 11 s and the other five instances (8.36–13.95 s). No documented data defect (no sensor glitch, no negative/zero value), so per the outlier policy it is **kept**. Consequence: the tool's triangular fallback (min, median, max) would imply a mean of 88.7 s vs the observed 50.1 s — a severe mis-representation. The spec therefore uses the **empirical quantile table** (mean 50.15 s, 80th percentile 13.95 s, 90th 129.8 s), which preserves both the typical ~12 s behaviour and the rare long event.
- **A2 — /hw/human_review heavy right tail (kept).** CV = 1.37; 8 of 14 instances ≤ 5.1 s, two at 47.8 s and 62.3 s (planned 102 s). No parametric fit passed the gate; the empirical quantile table preserves the observed mixture of fast and slow reviews.
- **A3 — /vgr/pick_up_and_transport tail.** n=50 (largest group); vgr_1 (n=32, mean 42.64 s, max 88.38 s) is more variable than vgr_2 (n=18, mean 40.76 s, max 45.30 s) — consistent with vgr_1 being the contended machine (46% contention, FIFO). Pooled per the plan; no parametric fit passed the bootstrap KS gate (norm/lognorm/gamma all rejected at p=0.01), so the empirical quantile table is used.
- **A4 — 401 failure at start.** The single HTTP 401 (/hbw/unload, WF_108_18) has a 0.016 s duration — the instance failed immediately. Excluded from duration fitting; counted in failure probability.
- **A5 — No data-defect removals.** No values were removed from any distribution; all flagged outliers are kept as real variability.
- **A6 — Thin samples.** 10 of 20 activities have n < 5 successful instances (pm ×3, dm ×2, mm drill/transport, hbw store); class pooling was applied per the plan. All distributions carry wide uncertainty; `planned_operation_time` is the fallback anchor for calibration.

---

## 6. Spec Output

Written to spec section `activities` (20 entries) with:
- `duration.family` / `params` / `quantiles` / `mean` / `n` / `source` per activity (empirical quantile tables for n ≥ 5 where the parametric gate failed; class-pooled tables for the 10 thin activities; triangular fallbacks for /mm/deburr, /mm/mill, /ov/temper, /sm/transport);
- `failure_probability` = Laplace-smoothed `(f+1)/(n+2)` over all 192 attempts (raw values in §3);
- `on_failure: "retry"` for all activities (authoritative retry-as-new-instance policy);
- supporting notes in spec `assumptions`.
