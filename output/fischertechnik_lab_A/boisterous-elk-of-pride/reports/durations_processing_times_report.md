# Durations & Processing Times Report — fischertechnik_lab_A / boisterous-elk-of-pride

**Phase 4 — Service-time & failure-probability extraction**
**Data:** `work_files/eventlog_cleaned.parquet` — 576 rows / 192 activity instances / 18 cases / 20 activities / 15 resources.
**Service-time semantics:** `operation_end_time` − `time:timestamp` on the `start` row (queueing excluded by construction). Fits use **successful instances only** (184 of 192); failed instances are reported separately (§4).
**Censoring:** the 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) are excluded from case-level estimation only; their fully completed instances (incl. the complete failed `/hbw/unload` instance in WF_108_18) remain in the instance-level service-time and failure-rate samples, per the extraction plan. The 12 interior-stopping (early-exit) cases are fully retained.

---

## 1. Service-time fits per activity (successful instances)

All numbers from `fit_activity_durations` (group_by=activity, include_failures=False, full sample). No parametric fit passed the moment/tail/bootstrap-KS gate (all activities n < 30 except `/vgr/pick_up_and_transport`, n=50, which is bimodal and also failed the gate), so the spec uses empirical quantile tables (n ≥ 10) or bounded triangular/constant fallbacks (n < 10).

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | recommended | failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 23.992 | 2.861 | 0.119 | 21.969 | 26.015 | triang (c=0.5, loc=21.969, scale=4.046) | 0.0 |
| /dm/lower | 2 | 14.008 | 0.188 | 0.013 | 13.875 | 14.141 | triang (c=0.5, loc=13.875, scale=0.266) | 0.0 |
| /hbw/get_empty_bucket | 11 | 37.062 | 5.038 | 0.136 | 30.797 | 48.594 | empirical_quantiles | 0.0 |
| /hbw/store | 3 | 37.985 | 3.951 | 0.104 | 34.641 | 42.344 | triang (c=0.302, loc=34.641, scale=7.703) | 0.0 |
| /hbw/store_empty_bucket | 13 | 39.429 | 3.852 | 0.098 | 32.641 | 44.867 | empirical_quantiles | **0.1333** (2/15) ⚠ |
| /hbw/unload | 16 | 39.292 | 5.798 | 0.148 | 32.735 | 52.248 | empirical_quantiles | **0.0588** (1/17) ⚠ |
| /hw/human_review | 14 | 13.996 | 19.210 | 1.373 | 0.438 | 62.250 | empirical_quantiles | 0.0 |
| /mm/deburr | 9 | 14.463 | 0.361 | 0.025 | 14.046 | 15.047 | triang (c=0.360, loc=14.046, scale=1.001) | 0.0 |
| /mm/drill | 4 | 14.441 | 6.570 | 0.455 | 5.281 | 20.906 | triang (c=0.673, loc=5.281, scale=15.625) | 0.0 |
| /mm/mill | 6 | 6.672 | 3.805 | 0.570 | 5.047 | 14.437 | triang (c=0.006, loc=5.047, scale=9.390) | 0.0 |
| /mm/transport_from_to | 2 | 12.868 | 0.387 | 0.030 | 12.594 | 13.141 | triang (c=0.5, loc=12.594, scale=0.547) | 0.0 |
| /ov/burn | 13 | 30.144 | 6.665 | 0.221 | 21.422 | 41.782 | empirical_quantiles | 0.0 |
| /ov/temper | 5 | 51.537 | 0.056 | 0.001 | 51.453 | 51.610 | triang (c=0.592, loc=51.453, scale=0.157) | 0.0 |
| /pm/punch_gill | 1 | 27.484 | 0.000 | — | 27.484 | 27.484 | constant (27.484) | 0.0 |
| /pm/punch_recesses | 2 | 23.641 | 0.265 | 0.011 | 23.453 | 23.828 | triang (c=0.5, loc=23.453, scale=0.375) | 0.0 |
| /pm/punch_ribbing | 2 | 27.391 | 5.414 | 0.198 | 23.562 | 31.219 | triang (c=0.5, loc=23.562, scale=7.657) | 0.0 |
| /sm/sort | 6 | 50.146 | 95.827 | 1.911 | 8.360 | 245.700 | triang (c=0.016, loc=8.36, scale=237.34) | 0.0 |
| /sm/transport | 9 | 17.523 | 3.011 | 0.172 | 14.390 | 21.578 | triang (pooled) **+ per-resource** | 0.0 |
| /vgr/pick_up_and_transport | 50 | 41.965 | 12.795 | 0.305 | 13.109 | 88.375 | empirical_quantiles | **0.0909** (5/55) |
| /wt/pick_up_and_transport | 14 | 27.377 | 1.546 | 0.057 | 25.906 | 29.235 | empirical_quantiles (pooled) **+ per-resource** | 0.0 |

⚠ = small-sample failure-rate flag (see §3). All 20 activities carry a small-sample flag for the duration fit (n ≤ 50; only `/vgr` reaches n ≥ 30 and still falls back to empirical quantiles due to bimodality).

## 2. Floor-split diagnostic (_1 vs _2, success-only, Welch t-test)

| Activity | _1 (n, mean s) | _2 (n, mean s) | p | d | decision |
|---|---|---|---|---|---|
| /wt/pick_up_and_transport | 8, 26.09 | 6, 29.09 | <0.001 | 16.95 | **SPLIT** — zero overlap (25.91–26.37 vs 28.88–29.24) |
| /sm/transport | 5, 19.92 | 4, 14.53 | 0.001 | 5.03 | **SPLIT** — zero overlap (18.25–21.58 vs 14.39–14.66) |
| /ov/burn | 8, 27.20 | 5, 34.85 | 0.043 | 1.35 | pooled — borderline, cell samples (n=5/8) too small to support a split |
| /vgr/pick_up_and_transport | 32, 42.64 | 18, 40.76 | 0.524 | 0.15 | pooled — no difference |
| /sm/sort | 4, 11.70 | 2, 127.03 | 0.509 | 1.37 | pooled — driven by one 245.7 s outlier, not significant |
| /mm/deburr | 8, 14.49 | 1, 14.24 | — | — | pooled — n=1 on _2 |
| /mm/drill | 1, 20.91 | 3, 12.29 | — | — | pooled — n=1 on _1 |
| /mm/mill | 5, 5.12 | 1, 14.44 | — | — | pooled — n=1 on _2 (single mm_2 observation is atypical but cannot support a split) |

Per-resource parameters were emitted in the spec (`resource_durations`) for the two justified splits only:
- `/wt/pick_up_and_transport`: wt_1 triang(c=0.307, loc=25.906, scale=0.459), n=8, mean 26.09 s; wt_2 triang(c=0.767, loc=28.875, scale=0.36), n=6, mean 29.09 s.
- `/sm/transport`: sm_1 triang(c=0.350, loc=18.25, scale=3.328), n=5, mean 19.92 s; sm_2 triang(c=0.560, loc=14.39, scale=0.266), n=4, mean 14.53 s.

The pooled distribution is kept as the activity-level fallback in both cases.

## 3. Failure probabilities

8 of 192 instances failed: 7× HTTP 418 ("precondition not met": light-barrier interrupted, NFC read mismatch, hbw state not ready, workpiece not found) and 1× HTTP 401 ("not authorised"). Each failed instance was retried as a new instance of the same case.

| Activity | attempts | failures | p_fail | flag |
|---|---|---|---|---|
| /hbw/store_empty_bucket | 15 | 2 | 0.1333 | ⚠ small sample (2 failures) |
| /vgr/pick_up_and_transport | 55 | 5 | 0.0909 | — |
| /hbw/unload | 17 | 1 | 0.0588 | ⚠ small sample (1 failure) |
| all other 17 activities | 105 | 0 | 0.0 | ⚠ 0 observed, not 0 true |

**Pooled fallback rate: 8/192 = 0.0417 (≈ 4.2%)** — recommended as the simulation default where per-activity rates are unreliable (0–1 failures). All activities use `on_failure: "retry"`, matching observed log behaviour; the failure mechanism itself (precondition checks) is not modelled.

## 4. Failed-instance durations (reported separately, NOT in success fits)

| case | activity | resource | status | duration (s) |
|---|---|---|---|---|
| WF_103_29 | /hbw/store_empty_bucket | hbw_2 | 418 | 65.141 |
| WF_103_29 | /vgr/pick_up_and_transport | vgr_1 | 418 | 20.687 |
| WF_104_20 | /vgr/pick_up_and_transport | vgr_1 | 418 | 21.672 |
| WF_1106_21 | /vgr/pick_up_and_transport | vgr_1 | 418 | 40.175 |
| WF_105_22 | /hbw/store_empty_bucket | hbw_2 | 418 | 38.563 |
| WF_109_15 | /vgr/pick_up_and_transport | vgr_1 | 418 | 20.813 |
| WF_103_30 | /vgr/pick_up_and_transport | vgr_1 | 418 | 19.578 |
| WF_108_18 | /hbw/unload | hbw_2 | 401 | 0.016 |

Failed durations: mean 28.33 s, median 21.24 s, min 0.016 s, max 65.14 s. The 418s ran 19.6–65.1 s before the precondition check failed (i.e. the check happens mid-operation, not instantly); the 401 failed in 0.016 s. Failed durations are not mixed into the success fits.

## 5. Cross-check vs `planned_operation_time` (nominal, sanity reference only)

Overall: median observed/nominal ratio **0.948** (mean 0.968), correlation 0.003 — nominal times are a loose reference, not a target. Per-activity mean ratios:

| ratio ≈ 1.0 (nominal ≈ observed) | ratio ≪ 1 (nominal includes waiting) | ratio ≫ 1 |
|---|---|---|
| /dm/lower 1.001, /mm/deburr 1.026, /mm/mill 1.025, /mm/transport_from_to 1.072, /ov/temper 0.920, /sm/transport 1.045, /vgr 1.125, /wt 1.139 | /hw/human_review 0.137, /ov/burn 0.136, /hbw/unload 0.756, /hbw/get_empty_bucket 0.806, /hbw/store 0.826, /hbw/store_empty_bucket 0.839, /mm/drill 0.718, /pm/punch_gill 0.785, /pm/punch_ribbing 0.702, /pm/punch_recesses 0.606, /dm/cylindrical_drill 0.510 | /sm/sort 4.500 (driven by the single 245.7 s outlier) |

No fit was adjusted to match nominal times.

## 6. Outliers (flagged, KEPT — real variability, no data-quality defect)

- `/sm/sort` 245.7 s (sm_2, WF_108_17) — other 5 instances 8.36–13.95 s; inflates the pooled mean (50.1 s) and CV (1.91). Kept: a genuine long sort, not a sensor defect.
- `/hw/human_review` 62.25 s — median 3.75 s, CV 1.37; human-paced review, highly variable by nature.
- `/vgr/pick_up_and_transport` 88.375 s — max of 50; the sample is bimodal (fast ~36–44 s cluster + slow tail), which is why no parametric fit passed the gate and the empirical quantile table is used.
- `/mm/mill` 14.437 s (mm_2, single observation) vs 5.05–5.28 s on mm_1; `/mm/drill` 5.281 s (mm_2) vs 15.5–20.9 s — small-cell anomalies, pooled (see §2).

**No values were removed** (no `remove_outliers` applied; no documented data-quality defect found).

## 7. Decisions & corrections (autonomous mode)

1. **Censored-case instances restored to service-time/failure samples.** `draft_activities_spec` excluded the 3 right-censored cases' instances from the duration fits and failure counts (n=12/14/49, p=2/14, 0/14). The extraction plan (§3) excludes them from *case-level* estimation only; their instances are complete scheduled→start→complete triples. Corrected to the full success-only samples: `/hbw/store_empty_bucket` n=13 (p=2/15=0.1333), `/hbw/unload` n=16 (p=1/17=0.0588), `/ov/burn` n=13, `/vgr/pick_up_and_transport` n=50 (p=5/55=0.0909).
2. **Per-resource parameters emitted for exactly two activities** (`/wt/pick_up_and_transport`, `/sm/transport`) where the floor-split diagnostic found a significant, non-overlapping difference and the cell samples (n=4–8) support it; all other multi-floor activities pooled, with the borderline `/ov/burn` case documented.
3. **Failure rates kept per-activity with small-sample flags** plus the pooled 4.2% fallback; `on_failure: "retry"` on all activities.
4. **No data-defect removals**; all flagged outliers retained.
