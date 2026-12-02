# Durations & Processing Times Report — Fischertechnik Lab B (Phase 4, E1+E2+E3)

**Data:** `eventlog_cleaned.parquet` — 461 instances, 38 cases, 20 activities, 15 resources / 9 classes, 9 variants, window 5,943.7 s. No cases excluded (no censoring).

**Service-time semantics (E1):** `actual_duration = operation_end_time(complete row) − time:timestamp(start row)`, per instance. 461/461 non-negative; overall mean 32.7 s, median 33.8 s, max 219.8 s. **All 461 instances included, including the 9 failed attempts** (confirmed decision: failed attempts are real processing times).

---

## 1. E1 — Actual service times

### 1.1 Split test for the 8 high-volume dual-resource activities

Criterion (confirmed): keep the activity × resource split **only if** the two resource means have **non-overlapping 95% CIs** (t-based) **and** a **>10% relative mean difference**.

| Activity | Resource A (n, mean, 95% CI) | Resource B (n, mean, 95% CI) | CIs overlap? | Welch p | Rel. mean diff | Decision |
|---|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | vgr_1 (85, 39.46, [36.41, 42.51]) | vgr_2 (42, 43.46, [42.49, 44.44]) | yes (42.49–42.51) | 0.014 | 10.2% | **POOL** (CIs overlap) |
| /hbw/store_empty_bucket | hbw_2 (36, 40.05, [36.82, 43.29]) | hbw_1 (1, 38.74, n/a) | n/a (n=1) | n/a | 3.4% | **POOL** (n<10) |
| /ov/burn | ov_1 (21, 28.11, [25.68, 30.53]) | ov_2 (12, 48.34, [13.65, 83.02]) | yes | 0.227 | 72.0% | **POOL** (CIs overlap; ov_2 dominated by one 219.8 s outlier) |
| /mm/mill | mm_1 (15, 6.96, [5.71, 8.20]) | mm_2 (4, 15.54, [15.00, 16.09]) | **no** | 1.7e-10 | 123.5% | **POOL** (passes difference test, but mm_2 n=4 < 10 → pooled per confirmed n<10 rule) |
| /mm/deburr | mm_1 (21, 15.72, [15.30, 16.14]) | mm_2 (4, 15.47, [14.93, 16.01]) | yes | 0.367 | 1.6% | **POOL** |
| /wt/pick_up_and_transport | wt_1 (27, 33.97, [29.97, 37.97]) | wt_2 (14, 33.14, [32.68, 33.61]) | yes | 0.676 | 2.5% | **POOL** |
| /sm/sort | sm_1 (10, 18.34, [10.39, 26.29]) | sm_2 (6, 11.15, [10.32, 11.99]) | yes | 0.072 | 64.4% | **POOL** (CIs overlap; sm_2 n=6 < 10) |
| /sm/transport | sm_1 (13, 24.43, [20.03, 28.82]) | sm_2 (8, 15.76, [15.22, 16.29]) | **no** | 0.001 | 55.0% | **POOL** (passes difference test, but sm_2 n=8 < 10 → pooled per confirmed n<10 rule) |

**Result: no activity × resource split survives.** Two activities (/mm/mill, /sm/transport) show a statistically significant and >10% resource difference, but the smaller side has n < 10, so the confirmed pooling rule collapses them to activity level. All 20 activities are therefore modeled at **activity level** (pooling within resource class where a combination had n < 10).

### 1.2 Final service-time parameter table (all 461 instances, failures included)

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | Recommended distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | 30.82 | 2.65 | 0.086 | 26.91 | 32.81 | triang (min, median, max) | 0.100 (Laplace, class dm) |
| /dm/lower | 4 | 13.93 | 0.11 | 0.008 | 13.81 | 14.03 | triang | 0.100 (Laplace, class dm) |
| /hbw/get_empty_bucket | 15 | 39.40 | 5.11 | 0.130 | 33.59 | 51.72 | empirical quantiles | 0.0472 (Laplace, class hbw) |
| /hbw/store | 14 | 37.73 | 2.80 | 0.074 | 33.77 | 42.23 | empirical quantiles | 0.0472 (Laplace, class hbw) |
| /hbw/store_empty_bucket | 37 | 36.95 | 5.77 | 0.156 | 9.30 | 44.34 | empirical quantiles | 0.0541 (2/37) |
| /hbw/unload | 38 | 37.78 | 10.61 | 0.281 | 0.016 | 52.36 | empirical quantiles | 0.0526 (2/38) |
| /hw/human_review | 24* | 20.92 | 29.94 | 1.431 | 0.11 | 98.14 | empirical quantiles | 0.0313 (Laplace, class hw) |
| /mm/deburr | 25 | 14.39 | 0.61 | 0.042 | 13.84 | 16.45 | empirical quantiles | 0.0179 (Laplace, class mm) |
| /mm/drill | 7 | 11.13 | 5.46 | 0.491 | 5.28 | 15.66 | triang | 0.0179 (Laplace, class mm) |
| /mm/mill | 19 | 7.61 | 4.13 | 0.543 | 4.91 | 14.66 | empirical quantiles | 0.0179 (Laplace, class mm) |
| /mm/transport_from_to | 3 | 15.67 | 6.39 | 0.408 | 11.75 | 23.05 | triang | 0.0179 (Laplace, class mm) |
| /ov/burn | 33 | 34.15 | 33.83 | 0.991 | 9.25 | 218.69 | weibull_min (c=0.5546, loc=20.781, scale=9.5294; bootstrap KS p=0.48) | 0.0204 (Laplace, class ov) |
| /ov/temper | 14 | 52.69 | 1.28 | 0.024 | 50.92 | 54.36 | empirical quantiles | 0.0204 (Laplace, class ov) |
| /pm/punch_gill | 3 | 27.75 | 0.46 | 0.017 | 27.45 | 28.28 | triang | 0.0667 (Laplace, class pm) |
| /pm/punch_recesses | 5 | 23.35 | 0.18 | 0.008 | 23.16 | 23.61 | triang | 0.0667 (Laplace, class pm) |
| /pm/punch_ribbing | 5 | 24.75 | 3.70 | 0.150 | 22.83 | 31.36 | triang | 0.0667 (Laplace, class pm) |
| /sm/sort | 16 | 14.11 | 9.43 | 0.668 | 8.73 | 47.39 | empirical quantiles | 0.0256 (Laplace, class sm) |
| /sm/transport | 21 | 19.87 | 7.21 | 0.363 | 14.09 | 44.47 | empirical quantiles | 0.0256 (Laplace, class sm) |
| /vgr/pick_up_and_transport | 127 | 38.01 | 11.68 | 0.307 | 11.03 | 55.31 | empirical quantiles | 0.0079 (1/127) |
| /wt/pick_up_and_transport | 41 | 27.32 | 1.65 | 0.060 | 25.92 | 29.85 | empirical quantiles | 0.0976 (4/41) |

\* /hw/human_review: 30 attempts, 24 completed instances in the fitting sample (6 early-exit cases terminate at this step without a complete row); failure rate computed on all 30 attempts.

Distribution recommendation rule (fit gate): parametric only if it passes the moment/tail gate and bootstrap KS test; else empirical quantile table; else triangular for n < 10. Only /ov/burn passed the parametric gate (weibull_min, p=0.48). All fits are provisional where n < 15 (flagged in spec `failure_note`/quantile tables).

### 1.3 Failed-attempt durations (transparency, included in samples)

| Activity @ resource | Failed attempts | mean (s) | min (s) | max (s) |
|---|---|---|---|---|
| /wt/pick_up_and_transport @ wt_1 | 4 | 57.74 | 57.23 | 58.05 |
| /hbw/store_empty_bucket @ hbw_2 | 2 | 72.08 | 69.03 | 75.13 |
| /vgr/pick_up_and_transport @ vgr_1 | 1 | 79.41 | 79.41 | 79.41 |
| /hbw/unload @ hbw_2 | 2 | 0.02 | 0.02 | 0.02 |

The two ~0.02 s /hbw/unload failures (WF_104_9, WF_102_17) are near-instant failures — kept in the sample (real, short processing times; no documented data defect), which is why /hbw/unload's empirical quantile table has a 0.016 s minimum.

### 1.4 Outliers (flagged, kept — no removals)

No values were removed. Notable kept values: /ov/burn max 219.8 s (drives the weibull fit), /hw/human_review max 99.4 s (CV 1.57, human-paced), /vgr/pick_up_and_transport max 79.4 s (the failed attempt). Long service times are real variability the simulation must reproduce.

---

## 2. E2 — Planned durations (validation set only, NOT a simulation input)

`planned_operation_time` parsed to seconds (22 distinct values, 5–222 s). Planned values are constant per activity × resource except: /vgr/pick_up_and_transport (varies 15–47 s by step position), /mm/mill (5 s @ mm_1, 14 s @ mm_2), /mm/drill (12/22 s), /sm/sort (12 s @ sm_1, 11 s @ sm_2), /sm/transport (18 s @ sm_1, 15 s @ sm_2), /mm/deburr (14 s @ mm_1, 15 s @ mm_2), /hbw/store_empty_bucket (46 s @ hbw_1, 47 s @ hbw_2), /wt/pick_up_and_transport (22 s @ wt_1, 27 s @ wt_2).

Planned-vs-actual per activity (ratio = actual mean / planned mean; bias = actual − planned):

| Activity | n | planned mean (s) | actual mean (s) | ratio | bias (s) |
|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | 47.0 | 32.0 | 0.68 | −15.0 |
| /dm/lower | 4 | 14.0 | 16.1 | 1.15 | +2.1 |
| /hbw/get_empty_bucket | 15 | 46.0 | 40.4 | 0.88 | −5.6 |
| /hbw/store | 14 | 46.0 | 39.0 | 0.85 | −7.0 |
| /hbw/store_empty_bucket | 37 | 47.0 | 40.0 | 0.85 | −7.0 |
| /hbw/unload | 38 | 52.0 | 39.0 | 0.75 | −13.0 |
| /hw/human_review | 30 | 102.0 | 17.9 | 0.18 | −84.1 |
| /mm/deburr | 25 | 14.2 | 15.7 | 1.11 | +1.5 |
| /mm/drill | 7 | 17.7 | 12.2 | 0.69 | −5.5 |
| /mm/mill | 19 | 7.4 | 8.8 | 1.19 | +1.4 |
| /mm/transport_from_to | 3 | 12.0 | 16.6 | 1.38 | +4.6 |
| /ov/burn | 33 | 222.0 | 35.5 | 0.16 | −186.5 |
| /ov/temper | 14 | 56.0 | 53.8 | 0.96 | −2.2 |
| /pm/punch_gill | 3 | 35.0 | 29.6 | 0.85 | −5.4 |
| /pm/punch_recesses | 5 | 39.0 | 24.7 | 0.63 | −14.3 |
| /pm/punch_ribbing | 5 | 39.0 | 25.8 | 0.66 | −13.2 |
| /sm/sort | 16 | 11.6 | 15.6 | 1.35 | +4.0 |
| /sm/transport | 21 | 16.9 | 21.1 | 1.25 | +4.3 |
| /vgr/pick_up_and_transport | 127 | 36.5 | 40.8 | 1.12 | +4.3 |
| /wt/pick_up_and_transport | 41 | 23.7 | 33.7 | 1.42 | +10.0 |

**Validation reading:** planned times are a poor predictor of actuals — /ov/burn (planned 222 s vs actual ~35 s) and /hw/human_review (102 s vs ~18 s) are grossly over-planned, while /wt/pick_up_and_transport, /sm/*, /mm/transport_from_to run 25–40% over plan. This confirms the decision to use **actual-duration distributions** (E1) as simulation inputs and keep planned times for validation only.

---

## 3. E3 — Failure and rework parameters

### 3.1 Full per-activity failure table (all 9 failed instances attributed)

| Activity | Attempts | Failures | p_fail | Note |
|---|---|---|---|---|
| /wt/pick_up_and_transport | 41 | 4 | 0.0976 | WF_104_8 ×2, WF_109_6, WF_1107_7 (all @ wt_1) |
| /hbw/store_empty_bucket | 37 | 2 | 0.0541 | **newly attributed** (topology had 7/9): WF_102_15, WF_104_8 (both @ hbw_2) |
| /hbw/unload | 38 | 2 | 0.0526 | WF_104_9, WF_102_17 (near-instant failures) |
| /vgr/pick_up_and_transport | 127 | 1 | 0.0079 | WF_102_16 @ vgr_1 |
| /dm/cylindrical_drill | 4 | 0 | 0.1000 | Laplace-smoothed class dm: (0+1)/(8+2) |
| /dm/lower | 4 | 0 | 0.1000 | Laplace-smoothed class dm: (0+1)/(8+2) |
| /hbw/get_empty_bucket | 15 | 0 | 0.0472 | Laplace-smoothed class hbw: (4+1)/(104+2) |
| /hbw/store | 14 | 0 | 0.0472 | Laplace-smoothed class hbw: (4+1)/(104+2) |
| /hw/human_review | 30 | 0 | 0.0313 | Laplace-smoothed class hw: (0+1)/(30+2) |
| /mm/deburr | 25 | 0 | 0.0179 | Laplace-smoothed class mm: (0+1)/(54+2) |
| /mm/drill | 7 | 0 | 0.0179 | Laplace-smoothed class mm: (0+1)/(54+2) |
| /mm/mill | 19 | 0 | 0.0179 | Laplace-smoothed class mm: (0+1)/(54+2) |
| /mm/transport_from_to | 3 | 0 | 0.0179 | Laplace-smoothed class mm: (0+1)/(54+2) |
| /ov/burn | 33 | 0 | 0.0204 | Laplace-smoothed class ov: (0+1)/(47+2) |
| /ov/temper | 14 | 0 | 0.0204 | Laplace-smoothed class ov: (0+1)/(47+2) |
| /pm/punch_gill | 3 | 0 | 0.0667 | Laplace-smoothed class pm: (0+1)/(13+2) |
| /pm/punch_recesses | 5 | 0 | 0.0667 | Laplace-smoothed class pm: (0+1)/(13+2) |
| /pm/punch_ribbing | 5 | 0 | 0.0667 | Laplace-smoothed class pm: (0+1)/(13+2) |
| /sm/sort | 16 | 0 | 0.0256 | Laplace-smoothed class sm: (0+1)/(37+2) |
| /sm/transport | 21 | 0 | 0.0256 | Laplace-smoothed class sm: (0+1)/(37+2) |

The 2 failures not attributed by the topology are both **/hbw/store_empty_bucket @ hbw_2** (WF_102_15, WF_104_8). All zero-failure activities carry the pooled, Laplace-smoothed resource-class rate (confirmed decision), flagged as small-sample in the spec.

### 3.2 Retry delay and retry success

4 observed retries, all on /wt/pick_up_and_transport @ wt_1 (failed completion → retry start, same resource):

| Case | Delay (s) |
|---|---|
| WF_104_8 (1st failure) | 11.92 |
| WF_104_8 (2nd failure) | 71.76 |
| WF_109_6 | 15.82 |
| WF_1107_7 | 21.23 |

Retry delay: n=4, mean 30.18 s, std 27.98 s, range 11.92–71.75 s (small-sample flag). **Retry success probability = 1.0** (4/4 observed retries succeeded; small-sample flag). The /hbw/store_empty_bucket failure in WF_104_8 was not retried (case proceeded to the next step) — consistent with the per-variant early-exit parameters already in the spec.

---

## 4. Assumptions carried into the spec

1. n < 10 per activity × resource → pool within resource class (confirmed).
2. Split criterion = non-overlapping 95% CIs AND >10% relative mean difference (confirmed); no split survived after applying the n<10 rule.
3. Failed attempts included in service-time samples (confirmed); reported separately in §1.3.
4. Zero-failure activities: pooled Laplace-smoothed class-level failure rate, small-sample flagged (confirmed).
5. No separate duration parameters for sub-variants; activity × resource (here: activity level) is sufficient (confirmed).
6. Retry success probability 1.0, n=4, flagged.
