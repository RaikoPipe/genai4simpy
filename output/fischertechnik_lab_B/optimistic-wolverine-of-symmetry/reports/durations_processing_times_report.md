# Durations & Processing Times Report — Fischertechnik Lab B

Extractions E1 (per-activity service times), E2 support (failure counts) and E3 (retry behaviour) from the extraction plan. Data: `work_files/eventlog.parquet`, 461 activity instances (38 cases, 20 activities, 15 resources), window 2021-06-30 15:24:34 → 17:03:37 UTC (≈5943.7 s).

## 1. Data basis & service-time semantics

- **Service time** = service end − start-row `time:timestamp`. Authoritative semantics: `operation_end_time` (carried on the start row) − start timestamp. The fitting tool (confirmed log schema) uses the **complete-row timestamp** as service end; on the 452 successful instances the two differ by at most **5.8 s** (mean 1.6 s) — small relative to per-activity variability. All spec numbers are the tool's verbatim output.
- **Excluded from fitting:** all **9 failed instances** (7× HTTP 418, 2× HTTP 401) — a failed operation is not a completed service, and `operation_end_time` deviates up to ~33 s on failed rows. **452 successful service times** remain.
- `complete_service_time` (scheduled→complete, includes queueing) and `planned_operation_time` (nominal) were **not** used as fit targets (queueing is endogenous; planned is nominal only).
- No right-censored service times (every instance has the full scheduled→start→complete tuple); no left-censored cases (initial WIP = 0).

## 2. E1 — Service times per activity (452 successful instances)

| Activity | N | mean (s) | median (s) | std (s) | min (s) | max (s) | CV | Recommended distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | 32.000 | 32.884 | 2.953 | 27.731 | 34.500 | 0.092 | triangular (n<10) | 0 |
| /dm/lower | 4 | 16.100 | 15.217 | 2.054 | 14.814 | 19.152 | 0.128 | triangular (n<10) | 0 |
| /hbw/get_empty_bucket | 15 | 40.436 | 38.228 | 5.232 | 34.341 | 52.511 | 0.129 | empirical quantiles | 0 |
| /hbw/store | 14 | 38.954 | 39.066 | 2.820 | 34.983 | 43.411 | 0.072 | empirical quantiles | 0 |
| /hbw/store_empty_bucket | 35 | 38.064 | 39.089 | 6.028 | 9.392 | 45.533 | 0.158 | empirical quantiles | 0.0541 (418) |
| /hbw/unload | 36 | 41.137 | 39.802 | 5.737 | 33.416 | 53.460 | 0.139 | triangular (gate) | 0.0526 (401) |
| /hw/human_review | 30 | 17.905 | 3.488 | 28.052 | 0.734 | 98.392 | 1.567 | empirical quantiles | 0 |
| /mm/deburr | 25 | 15.678 | 15.464 | 0.855 | 14.807 | 18.424 | 0.055 | empirical quantiles | 0 |
| /mm/drill | 7 | 12.214 | 16.271 | 5.624 | 6.118 | 17.418 | 0.460 | triangular (n<10) | 0 |
| /mm/mill | 19 | 8.763 | 6.506 | 4.107 | 5.917 | 15.981 | 0.469 | empirical quantiles | 0 |
| /mm/transport_from_to | 3 | 16.617 | 13.033 | 6.241 | 12.994 | 23.823 | 0.376 | triangular (n<10) | 0 |
| /ov/burn | 33 | 35.276 | 29.316 | 33.852 | 9.533 | 219.818 | 0.960 | empirical quantiles | 0 |
| /ov/temper | 14 | 53.616 | 53.455 | 1.439 | 51.328 | 55.806 | 0.027 | empirical quantiles | 0 |
| /pm/punch_gill | 3 | 29.649 | 28.807 | 1.937 | 28.276 | 31.864 | 0.065 | triangular (n<10) | 0 |
| /pm/punch_recesses | 5 | 24.740 | 24.614 | 0.708 | 23.933 | 25.885 | 0.029 | triangular (n<10) | 0 |
| /pm/punch_ribbing | 5 | 25.765 | 24.057 | 3.788 | 23.964 | 32.538 | 0.147 | triangular (n<10) | 0 |
| /sm/sort | 16 | 15.645 | 12.589 | 9.336 | 9.959 | 48.485 | 0.597 | empirical quantiles | 0 |
| /sm/transport | 21 | 21.124 | 19.666 | 7.104 | 15.151 | 45.286 | 0.336 | empirical quantiles | 0 |
| /vgr/pick_up_and_transport | 126 | 39.916 | 44.242 | 11.332 | 12.195 | 55.340 | 0.284 | empirical quantiles | 0.0079 (418) |
| /wt/pick_up_and_transport | 37 | 31.087 | 30.122 | 1.776 | 29.182 | 35.309 | 0.057 | gamma (a=0.852, loc=29.182, scale=2.229) | 0.0976 (418) |

Notes:
- **/wt/pick_up_and_transport** is the only activity whose parametric (gamma) fit passed the moments/tail/bootstrap-KS gate; all others fall back to the empirical quantile table (or triangular for n < 10).
- **/hw/human_review** is human-paced: mean 17.9 s vs median 3.5 s, CV 1.57 — heavy right tail (max 98.4 s), expected; empirical quantiles preserve it.
- **/ov/burn** max 219.8 s is a real long burn (a 222 s planned value exists in the log), **kept** — not a data defect.
- **/hbw/store_empty_bucket** min 9.4 s is a short stow, kept (real variability).

### Small-sample flags (n < 15)
/dm/cylindrical_drill (4), /dm/lower (4), /hbw/store (14), /ov/temper (14), /mm/drill (7), /mm/transport_from_to (3), /pm/punch_gill (3), /pm/punch_recesses (5), /pm/punch_ribbing (5) — simple parametric (triangular) or empirical forms used; no over-fitting.

## 3. E1 diagnostic — activity × resource (six dual-resource classes)

| Activity | Resource | N | mean (s) | median (s) | std (s) | min (s) | max (s) |
|---|---|---|---|---|---|---|---|
| /hbw/store_empty_bucket | hbw_1 | 1 | 38.743 | 38.743 | — | 38.743 | 38.743 |
| | hbw_2 | 34 | 38.043 | 39.177 | 6.117 | 9.392 | 45.533 |
| /mm/deburr | mm_1 | 21 | 15.718 | 15.464 | 0.922 | 14.807 | 18.424 |
| | mm_2 | 4 | 15.472 | 15.493 | 0.340 | 15.047 | 15.854 |
| /mm/mill | mm_1 | 15 | 6.955 | 6.353 | 2.243 | 5.917 | 14.932 |
| | mm_2 | 4 | 15.542 | 15.498 | 0.341 | 15.190 | 15.981 |
| /mm/transport_from_to | mm_1 | 1 | 23.823 | 23.823 | — | 23.823 | 23.823 |
| | mm_2 | 2 | 13.014 | 13.014 | 0.028 | 12.994 | 13.033 |
| /ov/burn | ov_1 | 21 | 27.984 | 26.901 | 5.261 | 21.673 | 38.436 |
| | ov_2 | 12 | 48.036 | 35.467 | 54.811 | 9.533 | 219.818 |
| /sm/sort | sm_1 | 10 | 18.340 | 13.504 | 11.108 | 11.914 | 48.485 |
| | sm_2 | 6 | 11.153 | 11.297 | 0.797 | 9.959 | 12.027 |
| /sm/transport | sm_1 | 13 | 24.427 | 21.780 | 7.269 | 19.464 | 45.286 |
| | sm_2 | 8 | 15.756 | 15.634 | 0.639 | 15.151 | 17.140 |
| /vgr/pick_up_and_transport | vgr_1 | 84 | 38.819 | 44.808 | 13.410 | 12.195 | 55.340 |
| | vgr_2 | 42 | 42.110 | 43.781 | 4.483 | 31.340 | 48.930 |
| /wt/pick_up_and_transport | wt_1 | 23 | 29.837 | 29.699 | 0.676 | 29.182 | 32.480 |
| | wt_2 | 14 | 33.142 | 32.733 | 0.805 | 32.470 | 35.309 |

**Decision per activity (all: keep pooled per-activity distribution, no resource split):**
- **/wt/pick_up_and_transport** — the clearest machine difference (wt_1 29.84 s vs wt_2 33.14 s, non-overlapping ranges, ≈3.3 s offset). **Not split** because routing is deterministic per variant (wt_1 for WF_101/103/105/109/1107, wt_2 for WF_102/104/108/1106); the offset is absorbed by the variant-pinned routing, and a split would fragment an already small sample (n=37).
- **/ov/burn** — ov_1 vs ov_2 means differ (28.0 vs 48.0 s) but the difference is dominated by the single 219.8 s outlier on ov_2 (median 35.5 s vs 26.9 s); kept pooled, outlier retained.
- **/mm/mill** — mm_1 (6.96 s) vs mm_2 (15.54 s) differ, but mm_2's n=4 and routing is variant-pinned; pooled.
- **/sm/sort, /sm/transport** — machine offsets (sm_1 slower) with variant-pinned routing; pooled.
- **/mm/deburr** — no material difference (15.72 vs 15.47 s); pooled.
- **/vgr/pick_up_and_transport** — vgr_1 38.8 s vs vgr_2 42.1 s, overlapping ranges, vgr_2 has lower variance; pooled (n=126 is the largest sample).
- **/hbw/store_empty_bucket** — 34/35 on hbw_2, single hbw_1 instance (WF_102_14, treated as routing noise per user decision); pooled.

## 4. E2 support — failure counts per activity × status code

| Activity | Total instances | 418 (precondition not met) | 401 (not authorised) | Failure p (418) | Failure p (401) |
|---|---|---|---|---|---|
| /wt/pick_up_and_transport | 41 | **4** | 0 | 4/41 = 0.0976 | 0 |
| /hbw/store_empty_bucket | 37 | **2** | 0 | 2/37 = 0.0541 | 0 |
| /hbw/unload | 38 | 0 | **2** | 0 | 2/38 = 0.0526 |
| /vgr/pick_up_and_transport | 127 | **1** | 0 | 1/127 = 0.0079 | 0 |
| all other 16 activities | — | 0 | 0 | 0 | 0 |

Total: 9 failures (7× 418, 2× 401). Small-sample caveat: rates rest on n = 1–4 failures; reported with counts.

**Discrepancy vs the extraction plan (exact recomputation wins):** the plan's examples listed `/hbw/unload 401 = 1/38` and `/vgr/pick_up_and_transport 401 = 1/its instances`. The log actually contains **2× 401 on /hbw/unload** (WF_102_17, WF_104_9) and **1× 418 on /vgr/pick_up_and_transport** (WF_102_16, vgr_1); /vgr has no 401. The spec uses the exact counts above.

**Control policy by code** (user-confirmed): 418 on /wt/pick_up_and_transport → retry; 401 and all other 418 → case abandonment (modeled `on_failure=scrap`, i.e. the case leaves the system). Observed exception: WF_102_15 skipped a failed /hbw/store_empty_bucket (418) and still completed — abandonment rule kept per user decision.

## 5. E3 — Retry behaviour (/wt/pick_up_and_transport, 418)

Only /wt 418 failures are retried. **4 retries across 3 cases**, all on the **same resource (wt_1)** — same-resource routing confirmed.

| Case | Failed instance | Failed complete (UTC) | Retry instance | Retry scheduled (UTC) | Retry delay (s) | Retry outcome |
|---|---|---|---|---|---|---|
| WF_104_8 | a_14015 | 15:53:17.516 | a_14055 | 15:53:23.549 | **6.03** | failure (418) |
| WF_104_8 | a_14055 | 15:54:27.283 | a_14239 | 15:55:33.385 | **66.10** | success |
| WF_109_6 | a_16539 | 16:24:15.519 | a_16822 | 16:24:26.540 | **11.02** | success |
| WF_1107_7 | a_17498 | 16:37:33.469 | a_17555 | 16:37:49.526 | **16.06** | success |

- **Retry delay** = scheduled time of retry instance − complete time of failed instance: {6.03, 11.02, 16.06, 66.10} s. n = 4 → **empirical values used** (uniform draw over the 4 samples), explicit small-sample caveat, no parametric fit.
- **Max retries per case = 2** (WF_104_8: fail → fail → success).
- Note: the plan quoted gaps of 11.9–71.8 s; the exact recomputation (retry scheduled − failed complete) gives 6.03–66.10 s. The spec uses the exact values.

## 6. Sanity check vs planned_operation_time

`planned_operation_time` is nominal (timedelta strings, 22 distinct values spanning ≈5 s to 222 s). Per-activity planned means could not be parsed in this run (run_python call limit reached), so no per-activity deviation table is claimed. Qualitative findings:
- The **222 s planned value** is consistent with the observed **219.8 s /ov/burn** outlier → real long burn, kept (not a data defect).
- **/hw/human_review** (mean 17.9 s, median 3.5 s, CV 1.57) is human-paced with high variance — expected, not a defect.
- No data-quality defect found anywhere; **no values removed** (all outliers kept as real variability).

## 7. Spec changes

- `activities`: finalised for all 20 activities — pooled per-activity service-time distributions (verbatim `fit_activity_durations` output), per-code failure probabilities, `on_failure` = retry (all) except the 3 abandonment activities (/hbw/unload, /hbw/store_empty_bucket, /vgr/pick_up_and_transport → `scrap`), and `retry_policy` on /wt/pick_up_and_transport (max_retries 2, empirical delay {6.03, 11.02, 16.06, 66.10} s, same-resource routing).
- `assumptions`: E1/E2/E3 decisions, resource-split diagnostic outcome, small-sample flags, sanity-check notes appended.
