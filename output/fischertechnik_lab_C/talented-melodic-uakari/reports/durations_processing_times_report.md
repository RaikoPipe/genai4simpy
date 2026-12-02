# Durations & Processing Times Report — Fischertechnik Lab C

**Data:** `work_files/eventlog_cleaned.parquet` — 379 activity instances (3 lifecycle rows each), 37 cases, 21 activities, 15 resources; window 2021-07-01 18:48:23 → 20:19:24 UTC.
**Service-time definition (per extraction plan §1.1):** `operation_end_time` − `time:timestamp` on the **start** row of each instance. `complete_service_time` (includes queueing) and `planned_operation_time` (nominal) are not fitted.
**Fitting population:** 374 SUCCESS instances only. 5 failed instances excluded from fitting (described in §3). Retries and early-exit cases' completed steps are included as normal observations. No cases excluded (no censoring).

---

## 1. Per-activity service times (successes, n=374)

Observed range 0–185.06 s, median 32.20 s, no negative durations. Two zero-duration successes (both `/hw/human_review`) were excluded by the fitting tool as degenerate (n=15 used for that activity).

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | Recommended distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 42.95 | 5.48 | 0.128 | 39.08 | 46.83 | triang (fallback, n<30) | 0.0 |
| /dm/drill | 4 | 27.13 | 10.93 | 0.403 | 15.81 | 41.95 | triang (fallback, n<30) | 0.0 |
| /dm/lower | 4 | 13.84 | 0.008 | 0.001 | 13.83 | 13.84 | triang (fallback, n<30) | 0.0 |
| /hbw/get_empty_bucket | 14 | 38.38 | 4.23 | 0.110 | 32.95 | 48.11 | empirical_quantiles (fallback, n<30) | 0.0 |
| /hbw/store | 13 | 37.20 | 3.44 | 0.092 | 30.73 | 40.19 | empirical_quantiles (fallback, n<30) | 0.0 |
| /hbw/store_empty_bucket | 34 | 37.01 | 3.70 | 0.100 | 31.73 | 44.03 | uniform(loc=31.734, scale=12.297), KS p=0.26 | 0.0 |
| /hbw/unload | 35 | 38.25 | 5.22 | 0.137 | 31.59 | 51.20 | triang(c≈0, loc=31.593, scale=21.134), KS p=0.27 | 0.0541 |
| /hw/human_review | 15 | 46.81 | 54.25 | 1.159 | 0.33 | 185.06 | empirical_quantiles (fallback, n<30) | 0.0 |
| /mm/deburr | 19 | 17.05 | 12.11* | 0.710* | 13.84 | 66.56 | empirical_quantiles (fallback, n<30) | 0.0 |
| /mm/drill | 8 | 13.71 | 9.06 | 0.661 | 5.08 | 32.20 | triang (fallback, n<30) | 0.0 |
| /mm/mill | 11 | 8.71 | 4.25* | 0.487* | 5.08 | 14.45 | empirical_quantiles (fallback, n<30) | 0.0 |
| /mm/transport_from_to | 3 | 12.35 | 0.13 | 0.011 | 12.20 | 12.45 | triang (fallback, n<30) | 0.0 |
| /ov/burn | 32 | 30.45 | 6.11* | 0.201* | 21.42 | 41.53 | uniform(loc=21.421, scale=20.111), KS p=0.26 | 0.0 |
| /ov/temper | 8 | 51.72 | 0.52 | 0.010 | 51.44 | 53.00 | triang (fallback, n<30) | 0.0 |
| /pm/punch_gill | 4 | 26.56 | 1.81 | 0.068 | 23.86 | 27.69 | triang (fallback, n<30) | 0.0 |
| /pm/punch_recesses | 2 | 23.75 | 0.11 | 0.005 | 23.67 | 23.83 | triang (fallback, n<30) | 0.0 |
| /pm/punch_ribbing | 2 | 23.57 | 0.32 | 0.014 | 23.34 | 23.80 | triang (fallback, n<30) | 0.0 |
| /sm/sort | 13 | 11.78 | 3.46* | 0.294* | 8.58 | 21.27 | empirical_quantiles (fallback, n<30) | 0.0 |
| /sm/transport | 19 | 18.92 | 10.01* | 0.529* | 14.22 | 58.33 | empirical_quantiles (fallback, n<30) | 0.0 |
| /vgr/pick_up_and_transport | 101 | 36.27 | 12.00* | 0.331* | 10.84 | 52.20 | triang(c=0.977, loc=4.833, scale=47.717), KS p=0.27 | 0.0288 |
| /wt/pick_up_and_transport | 29 | 27.72 | 1.66* | 0.060* | 25.81 | 29.53 | empirical_quantiles (fallback, n<30) | 0.0 |

\* std/CV computed on the pooled sample (includes the resource-level spread documented in §2); the spec's quantile tables are the authoritative model.

**Distribution selection:** only 3 activities (n≥30) passed the parametric gate (moment/tail + bootstrap KS): `/hbw/store_empty_bucket` (uniform), `/hbw/unload` (triang), `/ov/burn` (uniform), plus `/vgr/pick_up_and_transport` (triang, n=101). All other activities fall back to empirical quantile tables (n≥10) or bounded triangular (n<10), per the small-sample protocol — no parametric fit is forced. All distributions and failure probabilities are written to spec section `activities` (source: `fit_activity_durations`).

## 2. Pool-vs-separate test — 7 two-machine activities

Success-only samples per resource, with two-sample KS and Welch t tests:

| Activity | Resource A (n, mean s, CV) | Resource B (n, mean s, CV) | KS p | Welch t p | Decision |
|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | vgr_1 (65, 34.23, 0.416) | vgr_2 (36, 39.96, 0.105) | <0.001 | 0.003 | **Pool** — gap matches planned_operation_time spread (15–47 s per instance); workload-driven |
| /ov/burn | ov_1 (14, 27.29, 0.203) | ov_2 (18, 32.92, 0.163) | 0.090 | 0.007 | **Pool** — KS not significant; means within planned-time tolerance |
| /wt/pick_up_and_transport | wt_1 (14, 26.00, 0.003) | wt_2 (15, 29.32, 0.004) | <0.001 | <0.001 | **Pool** — both near-constant; gap = planned 22 s vs 27 s (workload) |
| /mm/deburr | mm_1 (14, 18.08, 0.773) | mm_2 (5, 14.19, 0.006) | 0.254 | 0.317 | **Pool** — no significant difference |
| /mm/transport_from_to | mm_1 (1, 12.39, —) | mm_2 (2, 12.33, 0.014) | 1.000 | n/a | **Pool** — means identical (n=3 total) |
| /sm/sort | sm_1 (6, 12.52, 0.078) | sm_2 (7, 11.14, 0.407) | 0.008 | 0.460 | **Pool** — means not significantly different |
| /sm/transport | sm_1 (9, 23.62, 0.551) | sm_2 (10, 14.69, 0.018) | <0.001 | 0.074 | **Pool** — gap matches planned 15 s vs 18 s (workload) |

**Verdict: all 7 pooled at activity level.** Where the resource gap is statistically significant (vgr, wt, sm/transport), it tracks the per-instance `planned_operation_time` (i.e. different transport distances / work content routed to different machines), not machine-specific behaviour. The pooled empirical quantile tables preserve the workload mixture.

**Additional finding:** `/mm/mill` was observed on **both** mm_1 (n=7, mean 5.52 s) and mm_2 (n=4, mean 14.30 s) despite the extraction plan's single-machine assumption. The gap matches planned_operation_time (5 s vs 14 s) — workload-driven. Pooled with `eligible_resources: [mm_1, mm_2]` (already in spec).

## 3. Failed instances (n=5) — descriptive only, excluded from fitting

| Case | Activity | Resource | Status | Duration (s) | Planned (s) |
|---|---|---|---|---|---|
| WF_104_17 | /vgr/pick_up_and_transport | vgr_1 | 418 (precondition not met) | 20.891 | 24 |
| WF_101_26 | /hbw/unload | hbw_2 | 401 (not authorised) | 0.047 | 52 |
| WF_1107_13 | /vgr/pick_up_and_transport | vgr_1 | 418 (precondition not met) | 50.094 | 46 |
| WF_101_28 | /hbw/unload | hbw_2 | 401 (not authorised) | 0.031 | 52 |
| WF_103_27 | /vgr/pick_up_and_transport | vgr_1 | 418 (precondition not met) | 48.453 | 46 |

Two distinct failure modes: **401** = immediate rejection (0.03–0.05 s, before service); **418** = precondition detected only after 20.9–50.1 s of service (≈ planned time). n=5 is too small to fit; the simulation models failure as a per-operation branch (`on_failure: retry`), with the 401-style immediate rejection and 418-style late failure both covered by the retry semantics.

## 4. Failure probabilities (per activity, Wilson 95% CI)

| Activity | Failures / Total | p | Wilson 95% CI |
|---|---|---|---|
| /hbw/unload | 2 / 37 | 0.0541 | [0.015, 0.177] |
| /vgr/pick_up_and_transport | 3 / 104 | 0.0288 | [0.010, 0.081] |
| all other 19 activities | 0 / (2–34) | 0.0 | [0, 0.10–0.66] |
| **Pooled** | **5 / 379** | **0.0132** | **[0.006, 0.031]** |

Spec values: `failure_probability` = 0.0541 (/hbw/unload), 0.0288 (/vgr/pick_up_and_transport), 0.0 elsewhere, `on_failure: retry` for all. Small-sample caveat: per-activity rates are wide-CI estimates; the pooled rate 0.0132 is the fallback lower-bound alternative for activities with 0 observed failures.

## 5. Reference check — observed vs `planned_operation_time`

Per-instance ratio (observed service / planned), median per activity:

| Activity | N | Observed mean (s) | Planned (s) | Ratio (median) | Ratio (mean) |
|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 42.95 | 47 | 0.91 | 0.91 |
| /dm/drill | 4 | 27.13 | 42 | 0.60 | 0.65 |
| /dm/lower | 4 | 13.84 | 14 | 0.99 | 0.99 |
| /hbw/get_empty_bucket | 14 | 38.38 | 46 | 0.80 | 0.83 |
| /hbw/store | 13 | 37.20 | 46 | 0.85 | 0.81 |
| /hbw/store_empty_bucket | 34 | 37.01 | 47 | 0.77 | 0.79 |
| /hbw/unload | 35 | 38.25 | 52 | 0.69 | 0.74 |
| /hw/human_review | 17† | 41.30 | 102 | 0.17 | 0.41 |
| /mm/deburr | 19 | 17.05 | 14–15 | 1.00 | 1.20 |
| /mm/drill | 8 | 13.71 | 12–22 | 0.67 | 0.70 |
| /mm/mill | 11 | 8.71 | 5–14 | 1.06 | 1.07 |
| /mm/transport_from_to | 3 | 12.35 | 12 | 1.03 | 1.03 |
| /ov/burn | 32 | 30.45 | 222 | 0.14 | 0.14 |
| /ov/temper | 8 | 51.72 | 56 | 0.92 | 0.92 |
| /pm/punch_gill | 4 | 26.56 | 35 | 0.78 | 0.76 |
| /pm/punch_recesses | 2 | 23.75 | 39 | 0.61 | 0.61 |
| /pm/punch_ribbing | 2 | 23.57 | 39 | 0.60 | 0.60 |
| /sm/sort | 13 | 11.78 | 11–12 | 0.94 | 1.03 |
| /sm/transport | 19 | 18.92 | 15–18 | 1.00 | 1.14 |
| /vgr/pick_up_and_transport | 101 | 36.27 | 15–47 | 1.07 | 1.03 |
| /wt/pick_up_and_transport | 29 | 27.72 | 22–27 | 1.09 | 1.13 |

† includes the 2 zero-duration successes (n=15 in the spec fit).

**Verdict:** 19 of 21 activities run at 60–115% of planned time — the `operation_end_time` interpretation is sound. Two exceptions: **/ov/burn** (observed ~30 s vs planned 222 s, ratio 0.14) and **/hw/human_review** (observed median 17.5 s vs planned 102 s, ratio 0.17) run far faster than nominal. `planned_operation_time` is **not** used as a model input; observed distributions stand.

## 6. Data-quality notes

- **No removals.** No negative durations; no documented data defects. All flagged long values (e.g. /hw/human_review up to 185 s, /mm/deburr 66.6 s, /sm/transport 58.3 s) are kept as real variability.
- **Kept as-is:** 2 zero-duration successes (/hw/human_review) — excluded from that activity's fit by the tool (degenerate), documented in spec assumptions.
- **Small samples (n<10):** /dm/cylindrical_drill (2), /pm/punch_recesses (2), /pm/punch_ribbing (2), /mm/transport_from_to (3), /dm/drill (4), /dm/lower (4), /pm/punch_gill (4), /mm/drill (8), /ov/temper (8) — bounded triangular fallbacks; `planned_operation_time` noted as a documented fallback but not used.
