# Durations & Processing Times Report — fischertechnik_lab_B (run wild-axiomatic-pelican)

**Scope:** Extraction 1 — per-activity service (processing) times + failure probabilities + retry/abandonment.
**Data basis:** 1,383 cleaned event-log rows → **461 activity instances** (3 lifecycle rows each: `scheduled`/`start`/`complete`), 38 cases, 20 activities, 15 resources, 9 variants. Window 2021-06-30 15:24:34 → 17:03:37 UTC (5,943.7 s). Outcomes: 452 success / 9 failure (7× HTTP 418, 2× HTTP 401).

## 1. Sample construction

- **One observation per activity instance:** service time = `operation_end_time` − `time:timestamp` on the `start` row. No negative durations. 6 zero durations, all belonging to `/hw/human_review`.
- **Included:** all instances from early-exit cases (early exit does not censor completed service times) and all retry instances as independent observations (up to 6 retries of `/vgr/pick_up_and_transport` on WF_101_13).
- **Excluded from duration fitting:**
  - The **9 failed instances** (`lifecycle:state='failure'`, HTTP 418/401) — their durations are censored at failure, not processing times. They feed failure-probability estimation instead.
  - The **6 zero-time `/hw/human_review` instances** (event-driven green-button step; 6 of 30 = 20% zero-time). `/hw/human_review` is reported as diagnostics only, not a duration-driven step.
- **Fitted sample:** 452 successful instances across the 19 duration-bearing activities (461 − 9 failed). No case-level censoring (0 right-/left-censored).

## 2. Per-activity service-time distributions (deliverable)

Primary grouping is **per activity**. `N` = fitted (successful) instances. `recommended` = the gate-passing distribution written to spec `activities` (parametric only if it passed moments/tail + bootstrap KS; else empirical quantile table; else triangular for N<10). Failure p = Laplace-smoothed (k+1)/(n+2), see §4.

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | recommended | failure p |
|---|---|---|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | 126 | 37.94 | 11.77 | 0.31 | 11.03 | 55.31 | empirical_quantiles | 0.0155 |
| /wt/pick_up_and_transport | 37 | 27.45 | 1.69 | 0.06 | 25.92 | 29.85 | empirical_quantiles | 0.1163 |
| /hbw/unload | 36 | 39.87 | 5.75 | 0.14 | 32.53 | 52.36 | triang | 0.075 |
| /hbw/store_empty_bucket | 35 | 36.82 | 5.95 | 0.16 | 9.30 | 44.34 | empirical_quantiles | 0.0769 |
| /ov/burn | 33 | 34.15 | 33.83 | 0.99 | 9.25 | 218.69 | weibull_min | 0.0286 |
| /mm/deburr | 25 | 14.39 | 0.61 | 0.04 | 13.84 | 16.45 | empirical_quantiles | 0.037 |
| /sm/transport | 21 | 19.87 | 7.22 | 0.36 | 14.09 | 44.47 | empirical_quantiles | 0.0435 |
| /mm/mill | 19 | 7.61 | 4.13 | 0.54 | 4.91 | 14.66 | empirical_quantiles | 0.0476 |
| /sm/sort | 16 | 14.11 | 9.43 | 0.67 | 8.73 | 47.39 | empirical_quantiles | 0.0556 |
| /hbw/get_empty_bucket | 15 | 39.40 | 5.11 | 0.13 | 33.59 | 51.72 | empirical_quantiles | 0.0588 |
| /ov/temper | 14 | 52.69 | 1.28 | 0.02 | 50.92 | 54.36 | empirical_quantiles | 0.0625 |
| /hbw/store | 14 | 37.73 | 2.80 | 0.07 | 33.77 | 42.23 | empirical_quantiles | 0.0625 |
| /mm/drill | 7 | 11.13 | 5.46 | 0.49 | 5.28 | 15.66 | triang | 0.1111 |
| /pm/punch_ribbing | 5 | 24.75 | 3.70 | 0.15 | 22.83 | 31.36 | triang | 0.1429 |
| /pm/punch_recesses | 5 | 23.35 | 0.18 | 0.01 | 23.16 | 23.61 | triang | 0.1429 |
| /dm/cylindrical_drill | 4 | 30.82 | 2.65 | 0.09 | 26.91 | 32.81 | triang | 0.1667 |
| /dm/lower | 4 | 13.93 | 0.11 | 0.01 | 13.81 | 14.03 | triang | 0.1667 |
| /mm/transport_from_to | 3 | 15.67 | 6.39 | 0.41 | 11.75 | 23.05 | triang | 0.2 |
| /pm/punch_gill | 3 | 27.75 | 0.46 | 0.02 | 27.45 | 28.28 | triang | 0.2 |

*std for /vgr, /wt, /hbw/store_empty_bucket are pooled across resource cells (see §3); all other std are direct per-activity. Only /hbw/unload (triang) and /ov/burn (weibull_min) passed the parametric gate; all others use empirical quantile tables (10≤N<30) or triangular min/median/max fallback (N<10).*

### /hw/human_review (diagnostics only — excluded from fitting)
- 30 instances; **6 of 30 (20%) have zero observed service time** (event-driven green-button press).
- Non-zero subset (n=24): mean 20.92 s, std 29.94 s, CV 1.43, min 0.11 s, max 98.14 s — highly variable, right-skewed.
- **hw_1 waiting times** (start − scheduled, n=30): mean 2.95 s, std 1.03 s, range 1.46–5.08 s (tight; queueing at hw_1 is small).
- Kept in spec `activities` with its empirical quantile table (n=24) as an event-driven step; not a duration-driven bottleneck.

## 3. Secondary grouping — activity × resource (n ≥ 10 gate)

Per plan §2.2, the activity × resource split is reported only where each cell has n ≥ 10; the **pooled per-activity distribution is the deliverable** and resource splits are diagnostics. Cells below the gate are flagged low-sample.

| Activity | Resource | n | mean (s) | std (s) | note |
|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | vgr_1 | 84 | 36.50 | 13.82 | bimodal: short ~11–21 s bucket moves + long ~38–55 s |
| /vgr/pick_up_and_transport | vgr_2 | 42 | 40.83 | 4.23 | tight 31.3–46.2 s (first transport) |
| /wt/pick_up_and_transport | wt_1 | 27 | 26.20 | 0.59 | |
| /wt/pick_up_and_transport | wt_2 | 14 | 29.50 | 0.13 | |
| /ov/burn | ov_1 | 21 | 26.79 | 5.27 | |
| /ov/burn | ov_2 | 12 | 47.03 | 54.72 | dominated by one 218.69 s outlier (WF_108_9) |
| /mm/deburr | mm_1 | 21 | 14.41 | 0.67 | |
| /mm/deburr | mm_2 | 4 | 14.32 | 0.12 | **low-sample (<10)**; no difference vs mm_1 |
| /sm/sort | sm_1 | 10 | 16.92 | 11.15 | |
| /sm/sort | sm_2 | 6 | 9.43 | 0.78 | **low-sample (<10)** |
| /sm/transport | sm_1 | 13 | 23.20 | 7.43 | |
| /sm/transport | sm_2 | 8 | 14.46 | 0.25 | **low-sample (<10)** |
| /mm/mill | mm_1 | 15 | 5.80 | 2.30 | |
| /mm/mill | mm_2 | 4 | 14.40 | 0.21 | **low-sample (<10)**; clear resource difference |
| /hbw/unload | hbw_2 | 36 | 39.87 | 5.75 | single resource |
| /hbw/store_empty_bucket | hbw_2 | 34 | 36.80 | 5.95 | |
| /hbw/store_empty_bucket | hbw_1 | 1 | 37.30 | 0.00 | **low-sample (<10)** |
| /hbw/get_empty_bucket | hbw_1 | 15 | 39.40 | 5.11 | single resource |
| /hbw/store | hbw_1 | 14 | 37.73 | 2.80 | single resource |
| /ov/temper | ov_1 | 14 | 52.69 | 1.28 | single resource |

**Resource-specific behaviour worth noting:** `/mm/mill` differs strongly by resource (mm_1 ≈ 5.8 s vs mm_2 ≈ 14.4 s) but mm_2 is below the n≥10 gate, so the pooled per-activity estimate (mean 7.61 s) is retained. `/ov/burn` ov_2 mean is inflated by a single 218.69 s outlier. `/vgr` vgr_1 is bimodal (short bucket moves vs long transports). These are recorded in spec `assumptions`; the pooled per-activity distribution remains the deliverable per plan.

**Activity × variant:** not fitted — with 38 cases over 9 variants, no activity × variant cell reaches n ≥ 10 (largest variant WF_101 has 6 cases). Per-activity pooling is the deliverable per plan §2.2.

## 4. Failure probabilities per activity

Estimated from `complete` rows with `lifecycle:state='failure'`, broken down by `response_status_code`. 9 failures over 461 instances; 16 of 20 activities have k=0. **Point estimate** = Laplace-smoothed (k+1)/(n+2) (written to spec); **raw** = k/n; **95% upper bound** = rule of three (3/n) for k=0, Clopper–Pearson for k>0 (approx.).

| Activity | n (total) | k | status codes | raw k/n | Laplace (spec) | 95% UB |
|---|---|---|---|---|---|---|
| /wt/pick_up_and_transport | 41 | 4 | 4×418 | 0.0976 | 0.1163 | ≈0.167 |
| /hbw/store_empty_bucket | 37 | 2 | 2×418 | 0.0541 | 0.0769 | ≈0.16 |
| /hbw/unload | 38 | 2 | 2×401 | 0.0526 | 0.075 | ≈0.117 |
| /vgr/pick_up_and_transport | 127 | 1 | 1×418 | 0.0079 | 0.0155 | ≈0.023 |
| /ov/burn | 33 | 0 | — | 0 | 0.0286 | 0.091 |
| /hw/human_review | 30 | 0 | — | 0 | 0.0313 | 0.10 |
| /mm/deburr | 25 | 0 | — | 0 | 0.037 | 0.12 |
| /sm/transport | 21 | 0 | — | 0 | 0.0435 | 0.143 |
| /mm/mill | 19 | 0 | — | 0 | 0.0476 | 0.158 |
| /sm/sort | 16 | 0 | — | 0 | 0.0556 | 0.188 |
| /hbw/get_empty_bucket | 15 | 0 | — | 0 | 0.0588 | 0.20 |
| /hbw/store | 14 | 0 | — | 0 | 0.0625 | 0.214 |
| /ov/temper | 14 | 0 | — | 0 | 0.0625 | 0.214 |
| /mm/drill | 7 | 0 | — | 0 | 0.1111 | 0.429 |
| /pm/punch_recesses | 5 | 0 | — | 0 | 0.1429 | 0.60 |
| /pm/punch_ribbing | 5 | 0 | — | 0 | 0.1429 | 0.60 |
| /dm/cylindrical_drill | 4 | 0 | — | 0 | 0.1667 | 0.75 |
| /dm/lower | 4 | 0 | — | 0 | 0.1667 | 0.75 |
| /mm/transport_from_to | 3 | 0 | — | 0 | 0.2 | 1.0 |
| /pm/punch_gill | 3 | 0 | — | 0 | 0.2 | 1.0 |

**Status-code breakdown:** 7× HTTP 418 (I'm-a-teapot — machine/transport faults: 4× /wt, 2× /hbw/store_empty_bucket, 1× /vgr) and 2× HTTP 401 (unauthorized — both /hbw/unload). The 418 failures cluster on the transport/weighting path; the 401 failures are both on the initial /hbw/unload.

## 5. Retry / abandonment

- **Model:** `on_failure='retry'` for all activities — a failed attempt is retried until success or abandonment.
- **Abandonment probability = 0.5** (Laplace-smoothed (3+1)/(7+1); raw 3/7 ≈ 0.43): the case-level probability that a failed attempt is **not** retried, estimated from **3 abandoned cases out of 7 cases with ≥1 failed attempt**:
  - WF_102_16 — abandoned after `/vgr/pick_up_and_transport` failure (418).
  - WF_102_17 — abandoned after `/hbw/unload` failure (401).
  - WF_104_9 — abandoned after `/hbw/unload` failure (401).
  - **WF_109_6 is NOT an abandonment** — it had a `/wt/pick_up_and_transport` 418 but recovered and completed `/hw/human_review` (its normal exit point).
- **Recovered cases (4):** WF_102_15 (store_empty_bucket 418), WF_104_8 (store_empty_bucket 418 + /wt 418 twice — retried /wt to success), WF_1107_7 (/wt 418). All retried to success.
- `abandonment_probability: 0.5` is attached in spec to the three activities with observed failures that can lead to abandonment (/hbw/unload, /vgr/pick_up_and_transport, /wt/pick_up_and_transport).

## 6. Planned vs observed sanity check

`planned_operation_time` is a nominal constant per activity; the **observed distribution is the deliverable**. Observed means are close to planned for most activities. Largest deviations:

| Activity | observed mean (s) | planned (s) | comment |
|---|---|---|---|
| /ov/burn | 34.15 | 222 | planned is a nominal worst-case; observed burn is far shorter (outlier 218.69 s is the only near-planned value) |
| /hbw/unload | 39.87 | 52 | observed ~77% of planned |
| /dm/cylindrical_drill | 30.82 | 47 | observed ~66% of planned |
| /mm/drill | 11.13 | 22 | observed ~51% of planned |
| /pm/punch_gill | 27.75 | 35 | observed ~79% of planned |
| /pm/punch_recesses | 23.35 | 39 | observed ~60% of planned |
| /pm/punch_ribbing | 24.75 | 39 | observed ~63% of planned |
| /wt/pick_up_and_transport | 27.45 | 22 | observed ~125% of planned |
| /mm/mill | 7.61 | 5 | observed ~152% of planned (bimodal by resource) |

Close matches: /ov/temper 52.69 vs 56, /mm/deburr 14.39 vs 14, /dm/lower 13.93 vs 14, /hbw/store 37.73 vs 46, /hbw/get_empty_bucket 39.40 vs 46, /hbw/store_empty_bucket 36.82 vs 47, /vgr 37.94 vs 40.

## 7. Outliers (flagged, KEPT) & data-defect removals

Outliers were detected (Tukey far fences, k=3) but **kept** — long service times are real variability the simulation must reproduce. **No data-defect removals were performed.**

| Activity | value (s) | case | side |
|---|---|---|---|
| /ov/burn | 218.69 | WF_108_9 (ov_2) | high |
| /hbw/store_empty_bucket | 9.30 | WF_104_7 (hbw_2) | low |
| /sm/sort | 47.39 | WF_101_15 (sm_1) | high |
| /sm/transport | 44.47 | WF_1107_7 (sm_1) | high |
| /mm/deburr | 16.06, 16.45 | (mm_1) | high |
| /hbw/get_empty_bucket | 51.72 | (hbw_1) | high |
| /pm/punch_ribbing | 31.36 | (pm_1) | high |

The two 0.016 s `/hbw/unload` durations (WF_102_17, WF_104_9) are the failed 401 attempts and are excluded with the other 9 failed instances (not treated as data defects). The 6 zero-time `/hw/human_review` instances are excluded as event-driven, not as defects.

## 8. Assumptions & caveats

1. Service time computed from the `start` row (`operation_end_time` − `time:timestamp`), per the confirmed log schema; `complete_service_time` column not used (unreliable for 43/461).
2. Failed-instance durations are censored and excluded from processing-time fitting (failure time ≠ processing time).
3. Failure probabilities use Laplace smoothing (k+1)/(n+2) given 9 failures over 461 instances; upper bounds via rule of three / Clopper–Pearson.
4. Abandonment probability 0.5 (Laplace 4/8; raw 3/7) is case-level, from 3 abandoned cases out of 7 with ≥1 failed attempt; WF_109_6 excluded (normal exit, not abandonment).
5. Resource/variant splits reported only where n ≥ 10; pooled per-activity estimate is the deliverable. Low-sample cells flagged in §3.
6. Small-sample activities (N<10) use the triangular (min, median, max) fallback; 10≤N<30 use empirical quantile tables; only /hbw/unload and /ov/burn passed the parametric gate.
