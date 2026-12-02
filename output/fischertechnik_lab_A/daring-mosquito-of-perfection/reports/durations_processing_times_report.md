# Durations & Processing Times Report — Fischertechnik Lab A (Phase 4)

**Source data:** `work_files/eventlog_cleaned.parquet` (576 rows, 192 activity attempts, 18 cases, 20 activities, 15 resources; window 2021-07-06 15:08:27.914751Z → 16:01:31.117Z).
**Spec written:** `simulation_spec.json` → `activities` (20 entries) + 5 new `assumptions`.

---

## 1. Extraction basis

| Item | Decision |
|---|---|
| Service-time source | `actual_duration` on `start` rows only (= `operation_end_time − time:timestamp`; verified identical, max abs diff 0.0 s). `complete_service_time` **not used** (spans scheduled→complete, includes queueing). |
| Duration sample | **184 successful attempts.** The 8 failed attempts (7× HTTP 418, 1× HTTP 401) are excluded from duration samples; the successful retry's duration is used. |
| Grouping | One distribution per activity. Identical-hardware pairs performing the **same** activity are pooled: vgr_1+vgr_2, wt_1+wt_2, ov_1+ov_2, mm_1+mm_2 (drill, deburr), sm_1+sm_2 (sort, transport). Single-resource activities as-is. **Never pooled across activities.** |
| Censoring | **None.** All 184 successful durations used, including those from the 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) — their exclusion applies to routing inference only. |
| Failure semantics | One `event_id` = one attempt; `complete` row is terminal; retry = new `event_id` repeating the same activity. 418 and 401 treated as a **single unified retry mechanism** (operation retries, eventually succeeds, workpiece continues) → `on_failure: "retry"` for all activities. |
| Fitting gate | `fit_activity_durations` (group_by=activity, include_failures=false, no case exclusions): parametric only if it passes moments/tail gate + bootstrap KS; else empirical quantile table; else triangular for N < 10. All 20 activities fell to the fallback (N < 30 or gate failure) — see table. |

**Verification (independent, run_python):** 192 unique `identifier:id` attempts; 184 success / 8 failure (status codes 200×184, 418×7, 401×1); per-activity success counts sum to 184; no negative/zero durations; all 5 VGR failures have a visible successful retry in the log.

---

## 2. Per-activity service times (184 successful samples)

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | Recommended | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 23.992 | 2.861 | 0.119 | 21.969 | 26.015 | triang (min,med,max) | 0.0 (0/2) |
| /dm/lower | 2 | 14.008 | 0.188 | 0.013 | 13.875 | 14.141 | triang (min,med,max) | 0.0 (0/2) |
| /hbw/get_empty_bucket | 11 | 37.0619 | 5.0379 | 0.136 | 30.797 | 48.594 | empirical_quantiles | 0.0 (0/11) |
| /hbw/store | 3 | 37.9847 | 3.9507 | 0.104 | 34.641 | 42.344 | triang (min,med,max) | 0.0 (0/3) |
| /hbw/store_empty_bucket | 13 | 39.4288 | 3.8518 | 0.098 | 32.641 | 44.867 | empirical_quantiles | **0.1333 (2/15)** |
| /hbw/unload | 16 | 39.2919 | 5.7976 | 0.148 | 32.735 | 52.248 | empirical_quantiles | **0.0588 (1/17)** |
| /hw/human_review | 14 | 13.9959 | 19.210 | 1.373 | 0.438 | 62.250 | empirical_quantiles | 0.0 (0/14) |
| /mm/deburr | 9 | 14.4631 | 0.3611 | 0.025 | 14.046 | 15.047 | triang (min,med,max) | 0.0 (0/9) |
| /mm/drill | 4 | 14.4412 | 6.5698 | 0.455 | 5.281 | 20.906 | triang (min,med,max) | 0.0 (0/4) |
| /mm/mill | 6 | 6.6722 | 3.8049 | 0.570 | 5.047 | 14.437 | triang (min,med,max) | 0.0 (0/6) |
| /mm/transport_from_to | 2 | 12.8675 | 0.3868 | 0.030 | 12.594 | 13.141 | triang (min,med,max) | 0.0 (0/2) |
| /ov/burn | 13 | 30.1445 | 6.6650 | 0.221 | 21.422 | 41.782 | empirical_quantiles | 0.0 (0/13) |
| /ov/temper | 5 | 51.5374 | 0.0561 | 0.001 | 51.453 | 51.610 | triang (min,med,max) | 0.0 (0/5) |
| /pm/punch_gill | 1 | 27.484 | 0.0 | — | 27.484 | 27.484 | constant | 0.0 (0/1) |
| /pm/punch_recesses | 2 | 23.6405 | 0.2652 | 0.011 | 23.453 | 23.828 | triang (min,med,max) | 0.0 (0/2) |
| /pm/punch_ribbing | 2 | 27.3905 | 5.4143 | 0.198 | 23.562 | 31.219 | triang (min,med,max) | 0.0 (0/2) |
| /sm/sort | 6 | 50.1455 | 95.8274 | 1.911 | 8.360 | 245.700 | triang (min,med,max) | 0.0 (0/6) |
| /sm/transport | 9 | 17.5233 | 3.0105 | 0.172 | 14.390 | 21.578 | triang (min,med,max) | 0.0 (0/9) |
| /vgr/pick_up_and_transport | 50 | 41.9650 | 12.7954 | 0.305 | 13.109 | 88.375 | empirical_quantiles | **0.0909 (5/55)** |
| /wt/pick_up_and_transport | 14 | 27.3769 | 1.5460 | 0.057 | 25.906 | 29.235 | empirical_quantiles | 0.0 (0/14) |
| **Total** | **184** | | | | | | | **8/192 = 0.0417** |

Notes:
- **No parametric fit passed the gate for any activity** (all N < 30; for /vgr/pick_up_and_transport, n=50, norm/lognorm/gamma all failed the bootstrap KS at p=0.01). Fallbacks: empirical quantile table for N ≥ 10 (inverse-CDF sampling, preserves observed mean/spread/range); triangular(min, median, max) for N < 10; constant for N = 1.
- **Small-sample flags:** N ≤ 6 for /dm/cylindrical_drill, /dm/lower, /hbw/store, /mm/drill, /mm/mill, /mm/transport_from_to, /ov/temper, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing, /sm/sort — treat as provisional; revisit with more data.
- **/sm/sort:** one 245.7 s observation (sm_2) drives CV 1.91; the triang fallback's theoretical mean (88.7 s) exceeds the empirical mean (50.1 s) — flagged for the modeling stage.
- **/hw/human_review:** highly variable (0.4–62.3 s, CV 1.37) — human-paced, kept as empirical quantiles.

---

## 3. Pooled-pair check (same activity, identical hardware)

Per-resource means within each pooled pair (successful attempts only):

| Activity | Resource A | Resource B |
|---|---|---|
| /vgr/pick_up_and_transport | vgr_1: n=32, 42.64 s | vgr_2: n=18, 40.76 s |
| /wt/pick_up_and_transport | wt_1: n=8, 26.09 s | wt_2: n=6, 29.09 s |
| /ov/burn | ov_1: n=8, 27.20 s | ov_2: n=5, 34.85 s |
| /mm/drill | mm_1: n=1, 20.91 s | mm_2: n=3, 12.29 s |
| /mm/deburr | mm_1: n=8, 14.49 s | mm_2: n=1, 14.23 s |
| /mm/mill | mm_1: n=5, 5.12 s | mm_2: n=1, 14.44 s |
| /sm/sort | sm_1: n=4, 11.70 s | sm_2: n=2, 127.03 s |
| /sm/transport | sm_1: n=5, 19.92 s | sm_2: n=4, 14.53 s |

No systematic resource split justifies a per-resource distribution (differences are within small-sample noise, except /sm/sort which is the single 245.7 s outlier on sm_2). **VGR transport:** single pooled distribution for vgr_1+vgr_2 per binding context — **flagged for revisit at the modeling stage** (role-based vgr_1/vgr_2 assignment may imply different transport distances).

---

## 4. Failure probabilities (per activity, 418+401 unified retry)

| Activity | Failed | Total | p |
|---|---|---|---|
| /vgr/pick_up_and_transport | 5 | 55 | 0.0909 |
| /hbw/store_empty_bucket | 2 | 15 | 0.1333 |
| /hbw/unload | 1 | 17 | 0.0588 |
| all other 17 activities | 0 | 105 | 0.0 |
| **Overall** | **8** | **192** | **0.0417** |

- Failure events: 7× HTTP 418 (5× /vgr/pick_up_and_transport on vgr_1, 2× /hbw/store_empty_bucket on hbw_2) + 1× HTTP 401 (/hbw/unload on hbw_2, WF_108_18).
- **Small-sample caveats:** denominators are 1–55 attempts. Zero-failure activities carry wide upper confidence bounds (e.g. /hbw/get_empty_bucket 0/11 → 95% upper bound ≈ 0.26); the 1–2 failure rates (0.0588, 0.1333) are imprecise. Rates are **not pooled across activities** (per extraction plan).
- **Retry visibility:** 5 of 8 failures (all VGR) have a visible successful retry in the log. The other 3 (WF_103_29 /hbw/store_empty_bucket, WF_105_22 /hbw/store_empty_bucket, WF_108_18 /hbw/unload) belong to cases truncated by the observation window, so the retry is not logged; the unified retry mechanism is still assumed per binding context (workpiece continues).
- Failed attempts contribute **no duration samples** (their `actual_duration` is a failed-attempt span, not a service time); the successful retry's duration is used instead.

---

## 5. Outliers (flagged, KEPT) & data-defect removals

Tukey far fences (k=3) per activity — **all flagged values kept as real variability; no removals** (no documented data-quality defect):

| Activity | Flagged values (s) |
|---|---|
| /hbw/get_empty_bucket | 30.797, 43.624, 48.594 |
| /hw/human_review | 62.25 |
| /mm/mill | 14.437 |
| /ov/temper | 51.453, 51.61 |
| /sm/sort | 245.7 |
| /vgr/pick_up_and_transport | 88.375 |

No negative or zero durations found; no sensor-glitch-style defects identified → `remove_outliers` never invoked.

---

## 6. Spec changes

- `activities`: **overwritten** (previous version had been fitted with the 4 incomplete cases excluded — 176 samples, e.g. /vgr n=48, /hbw/unload n=13, /hbw/store_empty_bucket n=11, /ov/burn n=12 — contradicting the extraction plan's explicit no-censoring rule). Now all 20 activities carry the 184-sample fits verbatim from `fit_activity_durations` (source + n on every distribution) and per-activity `failure_probability` with `on_failure: "retry"`.
- `assumptions`: 5 new entries (service-time source & sample, grouping/pooling, VGR pooling flag, failure-rate caveats & retry visibility, outliers kept).
