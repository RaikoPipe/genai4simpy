# Durations / Processing Times Report — fischertechnik_lab_C (magnificent-mantis-of-poetry)

**Phase:** 4, Agent 1 (durations-processing-times) · **Run dir:** `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_C/magnificent-mantis-of-poetry`
**Data:** `work_files/eventlog_cleaned.parquet` — 1,137 rows, 379 activity instances (3 lifecycle rows each), 21 activities, 37 work orders, 9 variants.
**Window:** 2021-07-01 18:48:23 → 20:19:24 UTC (5,461.5 s).

## Method

- **Service time** = `operation_end_time − time:timestamp` on **`start` rows only** (excludes queueing). `complete_service_time` (includes queueing) and `planned_operation_time` (planned future timestamp) were used for context/sanity checks only.
- **Grouping:** pooled per activity across variants and resources (2–6 cases per variant makes finer splits unusable; topology shows no resource-specific behaviour). Route-dependent transport activities checked for per-route grouping (n ≥ 10 per route required) — see §4.
- **Fitting:** `fit_activity_durations` gate (moments, tail, bootstrap KS; else empirical quantile table; else triangular for n < 10). Small-sample guardrail from the plan (n < 10 → deterministic or exponential, no 3-parameter fits) applied as corrections — see §5.
- **Failure probability:** per activity from `lifecycle:state` on `complete` rows, with Clopper–Pearson 95 % CI.

## 1. Service-time distributions (final, as written to spec `activities`)

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | 95 % CI of mean (s) | Recommended distribution | Failure p (95 % CI) |
|---|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 42.953 | 5.480 | 0.128 | 39.078 | 46.828 | [−6.28, 92.19] | constant 42.953 | 0.0 (0 – 0.842) |
| /dm/drill | 4 | 27.129 | 10.935 | 0.403 | 15.812 | 41.954 | [9.73, 44.53] | exponential (scale 27.129) | 0.0 (0 – 0.602) |
| /dm/lower | 4 | 13.840 | 0.008 | 0.001 | 13.828 | 13.844 | [13.83, 13.85] | constant 13.840 | 0.0 (0 – 0.602) |
| /hbw/get_empty_bucket | 14 | 38.381 | 4.226 | 0.110 | 32.953 | 48.109 | [35.94, 40.82] | empirical quantiles | 0.0 (0 – 0.232) |
| /hbw/store | 13 | 37.200 | 3.437 | 0.092 | 30.734 | 40.188 | [35.12, 39.28] | empirical quantiles | 0.0 (0 – 0.247) |
| /hbw/store_empty_bucket | 34 | 37.013 | 3.702 | 0.100 | 31.734 | 44.031 | [35.72, 38.31] | uniform (31.734, 44.031) | 0.0 (0 – 0.103) |
| /hbw/unload | 35 | 38.249 | 5.220 | 0.136 | 31.593 | 51.200 | [36.46, 40.04] | triangular (loc 31.593, scale 21.134, c≈0) | **0.0541** (0.0066 – 0.1819) |
| /hw/human_review | 15 | 46.810 | 54.253 | 1.159 | 0.328 | 185.063 | [16.77, 76.85] | empirical quantiles | 0.0 (0 – 0.195) |
| /mm/deburr | 19 | 17.053 | 11.998 | 0.704 | 13.843 | 66.562 | [11.27, 22.84] | empirical quantiles | 0.0 (0 – 0.177) |
| /mm/drill | 8 | 13.711 | 9.056 | 0.661 | 5.078 | 32.203 | [6.14, 21.28] | exponential (scale 13.711) | 0.0 (0 – 0.369) |
| /mm/mill | 11 | 8.713 | 4.451 | 0.511 | 5.078 | 14.453 | [5.72, 11.70] | empirical quantiles | 0.0 (0 – 0.285) |
| /mm/transport_from_to | 3 | 12.349 | 0.130 | 0.011 | 12.203 | 12.453 | [12.03, 12.67] | constant 12.349 | 0.0 (0 – 0.708) |
| /ov/burn | 32 | 30.453 | 6.054 | 0.199 | 21.421 | 41.532 | [28.27, 32.64] | uniform (21.421, 41.532) | 0.0 (0 – 0.109) |
| /ov/temper | 8 | 51.717 | 0.520 | 0.010 | 51.437 | 53.000 | [51.28, 52.15] | constant 51.717 | 0.0 (0 – 0.369) |
| /pm/punch_gill | 4 | 26.559 | 1.809 | 0.068 | 23.859 | 27.688 | [23.68, 29.44] | constant 26.559 | 0.0 (0 – 0.602) |
| /pm/punch_recesses | 2 | 23.751 | 0.111 | 0.005 | 23.672 | 23.829 | [22.75, 24.75] | constant 23.751 | 0.0 (0 – 0.842) |
| /pm/punch_ribbing | 2 | 23.571 | 0.320 | 0.014 | 23.344 | 23.797 | [20.69, 26.45] | constant 23.571 | 0.0 (0 – 0.842) |
| /sm/sort | 13 | 11.775 | 3.347 | 0.284 | 8.578 | 21.266 | [9.75, 13.80] | empirical quantiles | 0.0 (0 – 0.247) |
| /sm/transport | 19 | 18.920 | 9.821 | 0.519 | 14.219 | 58.328 | [14.19, 23.65] | empirical quantiles | 0.0 (0 – 0.177) |
| /vgr/pick_up_and_transport | 101 | 36.270 | 11.968 | 0.330 | 10.843 | 52.203 | [33.91, 38.63] | triangular (loc 4.833, scale 47.717, c 0.977) | **0.0288** (0.0060 – 0.0820) |
| /wt/pick_up_and_transport | 29 | 27.715 | 1.692 | 0.061 | 25.812 | 29.531 | [27.07, 28.36] | empirical quantiles | 0.0 (0 – 0.119) |

N = instances used for service-time fitting (after exclusions, §3). Failure denominators use all `complete` rows of the activity (37 for /hbw/unload, 104 for /vgr, 17 for /hw/human_review, etc.).

## 2. Sanity check vs `planned_operation_time`

Fitted mean vs planned mean per activity (ratio = observed/planned):

| Activity | observed mean | planned mean | ratio | Flag (>2× or <0.5×) |
|---|---|---|---|---|
| /ov/burn | 30.45 s | 222 s | 0.14 | **KNOWN EXCEPTION** — observed ≈ 31 s is authoritative per plan (digital twin of actual behaviour) |
| /hw/human_review | 46.81 s | 102 s | 0.46 | **Flagged** — human-paced activity; observed times are highly variable (CV 1.16, 0.3–185 s). Kept as observed (digital twin); plan value is a nominal target, not a machine cycle |
| all other 19 activities | — | — | 0.60 – 1.20 | none |

No other activity deviates > 2× from plan.

## 3. Exclusions & data-defect removals

| Item | Instances | Handling | Reason |
|---|---|---|---|
| /hbw/unload 0.031 s | WF_101_28 (a_29921) | **Dropped** from fitting | Data error per plan (0.03 s unload is physically impossible; the same case's complete row shows the failure) |
| /hbw/unload HTTP 401 failures | WF_101_26 (a_27814, 0.047 s), WF_101_28 (a_29921) | Excluded from service-time fitting; **included** in failure rate (2/37) | Precondition violation ("workpiece not in warehouse"), no real service performed |
| /vgr HTTP 418 failures | WF_104_17 (a_27720, 20.89 s), WF_1107_13 (a_28875, 50.09 s), WF_103_27 (a_30545, 48.45 s) | Excluded from service-time fitting; **included** in failure rate (3/104) | Precondition violation (NFC read unsatisfied), no real service performed |
| /hw/human_review zero-duration | WF_1106_16 (a_27823), WF_102_28 (a_28778) | **Dropped** from fitting (n 17 → 15) | Data defect: start row has `operation_end_time == time:timestamp` (missing end timestamp); the complete row shows ~3 s service, so the true duration is not 0 |

Resulting fit sample: 379 − 5 (failed) − 2 (zero-duration) = **372 instances** across 21 activities.

## 4. Route-dependent transport activities (pooling decision)

Per-route check (route = start/end positions from `parameters`):

- **/vgr/pick_up_and_transport** (n = 104): 11 distinct routes; largest route n = 21, but 4 routes have n ≤ 2. Route means span 15.3–47.3 s (e.g. hbw_1_waiting_platform→hbw_1 15.3 s vs dm_2_sink→ov_1 47.3 s). **n ≥ 10 per route not met for all routes → pooled.** The pooled triangular fit (mean 36.27 s) carries the route-mix residual variance (std 11.97 s).
- **/wt/pick_up_and_transport** (n = 29): 2 routes, n = 14 (ov_1→mm_1, mean 26.00 s) and n = 15 (ov_2→mm_2, mean 29.32 s). Both ≥ 10, but the two modes are tight and distinct (CV ≈ 0.003 within route); the **pooled empirical quantile table preserves both modes** exactly, which a single parametric fit would smear. Pooled per plan default; residual variance is the 3.3 s route offset.
- **/mm/transport_from_to** (n = 3): routes n = 1 and 2 → **pooled**, constant 12.349 s (CV 0.011, route offset < 0.1 s).

## 5. Small-sample guardrail corrections (n < 10)

The draft fitter used 3-parameter triangular fits for all n < 10 activities; the plan's guardrail (n < 10 → deterministic or exponential, no 3-parameter fits) was applied as spec corrections:

| Activity | n | CV | Draft | Corrected to |
|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 0.128 | triangular | constant 42.953 |
| /dm/drill | 4 | 0.403 | triangular | exponential (scale 27.129) |
| /dm/lower | 4 | 0.001 | triangular | constant 13.840 |
| /mm/drill | 8 | 0.661 | triangular | exponential (scale 13.711) |
| /mm/transport_from_to | 3 | 0.011 | triangular | constant 12.349 |
| /ov/temper | 8 | 0.010 | triangular | constant 51.717 |
| /pm/punch_gill | 4 | 0.068 | triangular | constant 26.559 |
| /pm/punch_recesses | 2 | 0.005 | triangular | constant 23.751 |
| /pm/punch_ribbing | 2 | 0.014 | triangular | constant 23.571 |

Rule: CV ≤ 0.13 → constant at observed mean; higher CV → exponential at observed mean.

## 6. Outliers (flagged, KEPT — real variability)

Tukey far fence (k = 3), per activity, on the fit sample:

| Activity | Outlier (s) | Fence (s) | Note |
|---|---|---|---|
| /mm/deburr | 66.56 | 16.1 | 1 of 19; kept in empirical quantiles (95th pct = 20.75, max = 66.56) |
| /sm/transport | 58.33 | 31.8 | 1 of 19; kept (95th pct = 24.31, max = 58.33) |
| /ov/temper | 53.00 | 51.7 | marginal; kept (n = 8, constant fit at mean 51.72) |

No removals for outliers (no documented data defect).

## 7. Failure probabilities

| Activity | Failures / attempts | p | 95 % CI (Clopper–Pearson) |
|---|---|---|---|
| /hbw/unload | 2 / 37 | 0.0541 | [0.0066, 0.1819] |
| /vgr/pick_up_and_transport | 3 / 104 | 0.0288 | [0.0060, 0.0820] |
| all other 19 activities | 0 | 0.0 | upper bound 0.10–0.84 (n-dependent) |

All 5 failures are **terminal precondition violations** (HTTP 401 / 418) that abort the case (scrap) — verified: no subsequent activity in the same case. Spec keeps `on_failure: "retry"` as the schema default; the retry path is never exercised in the data, so the effective modelled behaviour is failure → case abort, consistent with the variants' failure-only early exits.

## DECISIONS (assumptions made autonomously)

1. **Service time from `start` rows only** (`operation_end_time − time:timestamp`); `complete_service_time` and `planned_operation_time` used for context/sanity only, per plan.
2. **Pooled per activity** across variants and resources (plan default); per-route grouping not applied because the n ≥ 10-per-route condition fails for /vgr (4 of 11 routes have n ≤ 2) and /mm/transport_from_to (n = 3 total); /wt pooled because the empirical quantile table preserves the two tight route modes better than any single parametric fit. Route-mix residual variance is flagged in spec `assumptions`.
3. **2 zero-duration /hw/human_review instances dropped as a data defect** (start row missing end timestamp; complete row shows ~3 s service) — this is an addition to the plan's exclusion list, documented in spec `assumptions`.
4. **Small-sample guardrail enforced** (n < 10 → constant or exponential at observed mean; no 3-parameter fits), overriding the draft's triangular fits for 9 activities.
5. **/ov/burn fitted to observed 30.45 s** (uniform 21.42–41.53 s, n = 32), overriding the 222 s plan, per plan.
6. **/hw/human_review flagged** (observed 46.8 s vs planned 102 s, ratio 0.46): kept as observed — human-paced, highly variable (CV 1.16); the plan value is a nominal target.
7. **Outliers kept** (deburr 66.56 s, sm/transport 58.33 s, ov/temper 53.0 s) — real variability, no documented defect.
8. **Failure probabilities** estimated on all `complete` rows per activity (failed instances included), with Clopper–Pearson CIs; `on_failure: "retry"` retained as schema default (observed failures are terminal).
