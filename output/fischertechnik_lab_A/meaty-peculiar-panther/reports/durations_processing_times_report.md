# Durations / Processing Times Report — Fischertechnik Lab A (Phase 4, item E1)

**Data basis:** `eventlog_cleaned.parquet` — 576 rows = 192 activity instances × 3 lifecycle transitions; 18 cases; 20 activities; 15 resources; window 2021-07-06 15:08:27.91 → 16:01:31.12 UTC (T ≈ 3183.2 s).
**Spec written:** `simulation_spec.json` → section `activities` (20 entries) + 11 new `assumptions`.

---

## 1. Methodology

1. **Duration rule (binding):** `actual_duration = operation_end_time − time:timestamp` on the `start` lifecycle row **only**. `complete_service_time` was never used (it spans scheduled→complete and includes queueing). All 192 instances have complete start/end rows (`end_missing = 0`); no negative or zero durations among successful attempts.
2. **Attempt semantics (binding):** one `identifier:id` = one attempt; the `complete` row is terminal; a retry is a new `event_id`. Success/failure is read from the `complete` row's `lifecycle:state` (the `start` row is always `inProgress`). **184 successful attempts** form the duration sample; the **8 failed attempts** (HTTP 418/401 precondition failures) are excluded from durations and feed failure rates / retry delay (E4):
   - 5× `/vgr/pick_up_and_transport` @ vgr_1 (418): WF_103_29, WF_104_20, WF_1106_21, WF_109_15, WF_103_30
   - 2× `/hbw/store_empty_bucket` @ hbw_2 (418): WF_103_29, WF_105_22
   - 1× `/hbw/unload` @ hbw_2 (401): WF_108_18 (duration 0.016 s — immediate precondition rejection, confirming exclusion)
3. **Grouping (binding):** one sample per activity; the two identical-hardware machines of a pair are pooled wherever the same activity runs on both (vgr_1+vgr_2, ov_1+ov_2, wt_1+wt_2, mm_1+mm_2, sm_1+sm_2). Never pooled across different activities. Single-resource activities stay separate.
4. **Censoring (binding rule 6):** the 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are **retained** for service-time estimation (excluded from routing inference only). Fitting was run with `exclude_case_ids=[]` (i.e. none excluded). Note: `initial_state.excluded_from_estimation` lists these cases for routing; per the binding rule they are *not* excluded here. WF_108_18's only in-window instance is the failed `/hbw/unload`, so it contributes 0 duration samples; the other three contribute 8 successful samples. Total: 192 − 8 = **184 samples**.
5. **Fitting gate:** `fit_activity_durations` (group_by=activity, include_failures=false). No parametric fit passed the moment/tail gate + bootstrap KS at the per-activity pooled N (all N < 30, and the one N ≥ 30 group, VGR, failed the KS gate), so the gate recommends **empirical quantile tables** (N ≥ 10) or **bounded triangular (min, median, max)** (N < 10) / **constant** (N = 1) fallbacks. These are copied verbatim into the spec.
6. **Sparsity (binding rule 7):** n < 5 → deterministic/bounded fallback, flagged `sparse_estimate: true` in the spec and marked ⚠ below.
7. **Outlier policy:** outliers are flagged but **kept** (real variability the simulation must reproduce). No data-defect removals were made.

## 2. Per-activity results (successful attempts, machine-pair pooled)

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | recommended | failure p |
|---|---|---|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | 50 | 41.97 | 12.80 | 0.30 | 13.11 | 88.38 | empirical_quantiles | 0.0909 (5/55) |
| /hbw/unload | 16 | 39.29 | 5.80 | 0.15 | 32.74 | 52.25 | empirical_quantiles | 0.0588 (1/17) |
| /hbw/store_empty_bucket | 13 | 39.43 | 3.85 | 0.10 | 32.64 | 44.87 | empirical_quantiles | 0.1333 (2/15) |
| /ov/burn | 13 | 30.14 | 6.67 | 0.22 | 21.42 | 41.78 | empirical_quantiles | 0.0 |
| /wt/pick_up_and_transport | 14 | 27.38 | 1.55 | 0.06 | 25.91 | 29.24 | empirical_quantiles | 0.0 |
| /hw/human_review | 14 | 14.00 | 19.21 | 1.37 | 0.44 | 62.25 | empirical_quantiles | 0.0 |
| /hbw/get_empty_bucket | 11 | 37.06 | 5.04 | 0.14 | 30.80 | 48.59 | empirical_quantiles | 0.0 |
| /mm/deburr | 9 | 14.46 | 0.36 | 0.03 | 14.05 | 15.05 | triang | 0.0 |
| /sm/transport | 9 | 17.52 | 3.01 | 0.17 | 14.39 | 21.58 | triang | 0.0 |
| /mm/mill | 6 | 6.67 | 3.80 | 0.57 | 5.05 | 14.44 | triang | 0.0 |
| /sm/sort | 6 | 50.15 | 95.83 | 1.91 | 8.36 | 245.70 | triang | 0.0 |
| /ov/temper | 5 | 51.54 | 0.06 | 0.001 | 51.45 | 51.61 | triang | 0.0 |
| ⚠ /mm/drill | 4 | 14.44 | 6.57 | 0.45 | 5.28 | 20.91 | triang (sparse) | 0.0 |
| ⚠ /hbw/store | 3 | 37.98 | 3.95 | 0.10 | 34.64 | 42.34 | triang (sparse) | 0.0 |
| ⚠ /dm/cylindrical_drill | 2 | 23.99 | 2.86 | 0.12 | 21.97 | 26.02 | triang (sparse) | 0.0 |
| ⚠ /dm/lower | 2 | 14.01 | 0.19 | 0.01 | 13.88 | 14.14 | triang (sparse) | 0.0 |
| ⚠ /mm/transport_from_to | 2 | 12.87 | 0.39 | 0.03 | 12.59 | 13.14 | triang (sparse) | 0.0 |
| ⚠ /pm/punch_recesses | 2 | 23.64 | 0.27 | 0.01 | 23.45 | 23.83 | triang (sparse) | 0.0 |
| ⚠ /pm/punch_ribbing | 2 | 27.39 | 5.41 | 0.20 | 23.56 | 31.22 | triang (sparse) | 0.0 |
| ⚠ /pm/punch_gill | 1 | 27.48 | 0.00 | — | 27.48 | 27.48 | constant (sparse) | 0.0 |

Total N = 184. All 20 activities covered. `on_failure: retry` for all (unified 418/401 retry mechanism).

## 3. Context-dependent parameter `workpiece_size`

### 3.1 /ov/burn — categorical, deterministic per variant (lookup, no distribution)

| variant | size | burn n | burn mean (s) |
|---|---|---|---|
| WF_101 | regular | 2 | 21.64 |
| WF_102 | middle | 1 | 26.89 |
| WF_103 | large | 2 | 31.62 |
| WF_104 | maxi | 2 | 36.86 |
| WF_105 | regular | 2 | 26.52 |
| WF_108 | maxi | 1 | 41.78 |
| WF_109 | regular | 1 | 21.42 |
| WF_1106 | middle | 1 | 31.84 |
| WF_1107 | large | 1 | 36.67 |

Exactly one size per variant across all 13 burn instances → stored as `context_parameters.workpiece_size` (variant→size mapping) in the spec. Burn duration increases monotonically with size (pooled ov_1+ov_2): regular 23.55 s (n=5), middle 29.37 s (n=2), large 33.30 s (n=3), maxi 38.50 s (n=3); within-size std ≤ 3.5 s. **Flag: size is a candidate duration modifier at /ov/burn — revisit at the modeling stage** (the pooled distribution above already contains the size mix, so it is safe as-is).

### 3.2 Drill steps — numeric diameter (30/40/50/60)

| activity | samples (diameter, quantity, duration s) |
|---|---|
| /mm/drill | (30, 6, 16.06), (30, 4, 5.28), (40, 6, 20.91), (30, 6, 15.52) |
| /dm/cylindrical_drill | (60, 4, 26.02), (50, 4, 21.97) |
| /dm/lower | (no size/quantity populated, 13.88), (no size/quantity populated, 14.14) |

Positive duration trend with diameter (corr 0.815, n=6: 30→12.29 s n=3, 40→20.91 s, 50→21.97 s, 60→26.02 s), but per-value samples are too sparse (n ≤ 3) to separate from quantity effects → **pooled within activity, dependence noted as unverified** (consistent with the quantities report).

## 4. VGR pooling flag (binding rule 4)

One transport-time distribution pools vgr_1 and vgr_2 (identical hardware). Role split observed:

| resource | role | n | mean (s) | std (s) | min–max (s) |
|---|---|---|---|---|---|
| vgr_2 | first transport of each case | 18 | 40.76 | 3.73 | 35.73–45.30 |
| vgr_1 | all subsequent transports | 32 | 42.64 | 15.81 | 13.11–88.38 |

Pooled: n=50, mean 41.97 s, std 12.80 s, empirical quantiles. **Flag (in spec `activities` and `assumptions`): revisit at the modeling stage** — vgr_1's spread is ~4× vgr_2's (short 13–24 s hops vs vgr_2's tight 36–45 s), so the first-vs-subsequent role split may deserve separate distributions.

## 5. Anomalies and data-quality notes

1. **/sm/sort 245.7 s outlier (kept):** WF_108_17 @ sm_2, start 15:30:40.099 → end 15:34:45.799, clean lifecycle, HTTP 200, no error text — a genuine long service (sm_2's other sort is 8.36 s; sm_1 sorts are 8.6–14.0 s). Not a data defect → kept per outlier policy. Consequence: the triang fallback mean (88.73 s) exceeds the empirical mean (50.15 s); the pooled /sm/sort estimate is dominated by this one observation — flagged for the modeling stage.
2. **/mm/mill 14.44 s outlier (kept):** WF_104_20 @ mm_2 (maxi workpiece) vs mm_1's tight 5.05–5.28 s (n=5). Real workpiece-size effect, kept. Pooled mean 6.67 s; triang fallback mean 8.20 s — flagged.
3. **/mm/drill 5.28 s low (kept):** WF_108_17 @ mm_2, quantity 4 (vs 6 for the other mm_2 drills) — consistent with a quantity effect, genuine, kept.
4. **/hw/human_review high skew (kept):** median 3.75 s but max 62.25 s (CV 1.37) — human review time is highly variable; empirical quantiles preserve the skew.
5. **/ov/temper near-constant:** 51.45–51.61 s (std 0.056 s, all ov_1, temper_intensity constant 'ov_1_temper_high') — effectively deterministic; triang fallback is a no-op spread.
6. **Resource-level differences (pooled per binding rule, flagged for modeling stage):** /sm/transport sm_1 19.92 s (n=5) vs sm_2 14.53 s (n=4); /mm/mill mm_1 5.12 s (n=5) vs mm_2 14.44 s (n=1); /sm/sort sm_1 11.70 s (n=4) vs sm_2 127.03 s (n=2, outlier-driven); /wt/pick_up_and_transport wt_1 26.09 s (n=8) vs wt_2 29.09 s (n=6); /ov/burn ov_1 27.20 s (n=8) vs ov_2 34.85 s (n=5, confounded with size mix).
7. **No data-defect removals:** no durations were removed; `remove_outliers` was never used.
8. **WF_108_18:** retained per binding rule 6 but contributes 0 duration samples (its only in-window instance is the failed /hbw/unload).

## 6. Failure probabilities (for E4 cross-check)

| activity | attempts | failures | p |
|---|---|---|---|
| /vgr/pick_up_and_transport | 55 | 5 | 0.0909 |
| /hbw/store_empty_bucket | 15 | 2 | 0.1333 |
| /hbw/unload | 17 | 1 | 0.0588 |
| all others | — | 0 | 0.0 |

All failures are HTTP 418 (precondition) or 401 (auth) — one unified retry mechanism; `on_failure: retry` set for every activity.

## 7. Deliverables

- Spec `activities`: 20 entries with per-activity n/mean/std/min/max, the gate-recommended distribution (empirical quantile table or bounded triang/constant) copied verbatim from `fit_activity_durations`, `sparse_estimate` flags (8 activities with n < 5), the burn variant→size lookup under `context_parameters`, and the VGR pooling flag.
- Spec `assumptions`: 11 new entries documenting the duration rule, pooling, VGR flag, burn mapping, drill-diameter pooling, sparse flags, kept outliers, retained incomplete cases, resource-level differences, and failure probabilities.
