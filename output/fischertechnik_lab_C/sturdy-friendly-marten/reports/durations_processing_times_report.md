# Durations & Processing Times Report — fischertechnik_lab_C (run: sturdy-friendly-marten)

## 1. Scope & Method

- **Basis:** cleaned event log, 379 activity instances (37 cases, 21 activities, 15 resources), window 2021-07-01 18:48:23 → 20:19:24 UTC.
- **Service time** = `start` timestamp → `operation_end_time` (lifecycle `start` → `complete`). Waiting/queueing time (`scheduled` → `start`) is **excluded by construction** — it is queueing delay, not service time.
- **Duration fitting population:** successful instances only (374 of 379). **Failure probabilities** estimated on **all** attempts per activity (5 failures total).
- **No censoring:** 0 right-censored, 0 left-censored, initial WIP 0 → all 379 instances usable; no cases excluded.
- **Grouping:** per activity (21 activities). **Exception:** `/vgr/pick_up_and_transport` split into **vgr_1** (main/outfeed transport, 68 attempts / 65 successes) and **vgr_2** (infeed transport, 36 attempts / 36 successes) — distinct physical operations per the extraction plan; pooling would mix two populations. All other multi-resource activities (`/ov/burn`, `/mm/*`, `/wt/*`, `/sm/*`) run the same operation on paired per-track machines with no evidence of resource-specific behaviour → pooled per activity.
- **Fitting gate** (`fit_activity_durations`): parametric family only if it passes the moment/tail gate **and** a bootstrap KS test (B=99) with n ≥ 30; else empirical quantile table; else triangular (n < 10) / constant (n = 1). Small samples (many activities n < 20) → conservative families only, no overfitting.
- **`/ov/burn`:** fitted to **observed** durations (pooled mean 30.45 s), **not** the `planned_operation_time` target of 222 s (the plan is a target; the twin must reflect actual behaviour).

## 2. Per-Activity Service-Time Summary (successful instances)

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | Recommended distribution | failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 42.953 | 5.480 | 0.128 | 39.078 | 46.828 | triang (fallback, n<10) | 0.0000 |
| /dm/drill | 4 | 27.129 | 10.935 | 0.403 | 15.812 | 41.954 | triang (fallback, n<10) | 0.0000 |
| /dm/lower | 4 | 13.840 | 0.008 | 0.001 | 13.828 | 13.844 | triang (fallback, n<10; near-constant) | 0.0000 |
| /hbw/get_empty_bucket | 14 | 38.381 | 4.226 | 0.110 | 32.953 | 48.109 | empirical_quantiles | 0.0000 |
| /hbw/store | 13 | 37.200 | 3.437 | 0.092 | 30.734 | 40.188 | empirical_quantiles | 0.0000 |
| /hbw/store_empty_bucket | 34 | 37.013 | 3.702 | 0.100 | 31.734 | 44.031 | uniform(loc=31.734, scale=12.297) — gate passed | 0.0000 |
| /hbw/unload | 35 | 38.249 | 5.220 | 0.137 | 31.593 | 51.200 | triang(c≈0, loc=31.593, scale=21.134) — gate passed | **0.0541** (2/37) |
| /hw/human_review | 15 | 46.810 | 54.253 | 1.159 | 0.328 | 185.063 | empirical_quantiles | 0.0000 |
| /mm/deburr | 19 | 17.053 | 12.00 | 0.704 | 13.843 | 66.562 | empirical_quantiles | 0.0000 |
| /mm/drill | 8 | 13.711 | 9.056 | 0.661 | 5.078 | 32.203 | triang (fallback, n<10) | 0.0000 |
| /mm/mill | 11 | 8.713 | 4.45 | 0.511 | 5.078 | 14.453 | empirical_quantiles | 0.0000 |
| /mm/transport_from_to | 3 | 12.349 | 0.130 | 0.011 | 12.203 | 12.453 | triang (fallback, n<10) | 0.0000 |
| /ov/burn | 32 | 30.453 | 6.05 | 0.199 | 21.421 | 41.532 | uniform(loc=21.421, scale=20.111) — gate passed | 0.0000 |
| /ov/temper | 8 | 51.717 | 0.520 | 0.010 | 51.437 | 53.000 | triang (fallback, n<10; near-constant) | 0.0000 |
| /pm/punch_gill | 4 | 26.559 | 1.809 | 0.068 | 23.859 | 27.688 | triang (fallback, n<10) | 0.0000 |
| /pm/punch_recesses | 2 | 23.751 | 0.111 | 0.005 | 23.672 | 23.829 | triang (fallback, n<10) | 0.0000 |
| /pm/punch_ribbing | 2 | 23.571 | 0.320 | 0.014 | 23.344 | 23.797 | triang (fallback, n<10) | 0.0000 |
| /sm/sort | 13 | 11.775 | 3.35 | 0.284 | 8.578 | 21.266 | empirical_quantiles | 0.0000 |
| /sm/transport | 19 | 18.920 | 9.82 | 0.519 | 14.219 | 58.328 | empirical_quantiles | 0.0000 |
| /vgr/pick_up_and_transport — **vgr_1** | 65 | 34.228 | 14.227 | 0.416 | 10.843 | 52.203 | empirical_quantiles | **0.0441** (3/68) |
| /vgr/pick_up_and_transport — **vgr_2** | 36 | 39.958 | 4.176 | 0.105 | 30.484 | 46.375 | empirical_quantiles | 0.0000 (0/36) |
| /wt/pick_up_and_transport | 29 | 27.715 | 1.69 | 0.061 | 25.812 | 29.531 | empirical_quantiles | 0.0000 |

Notes on the table:
- N = number of **successful** instances used for the duration fit. Failure p = failed attempts / all attempts (per activity; per resource for the vgr split).
- Pooled std for multi-resource activities is derived from the per-resource group statistics (weighted sample variance); pooled min/max are the group extremes.
- The vgr split is the only activity × resource split. The spec carries it in `resource_durations` (vgr_1 / vgr_2) and `resource_failure_probabilities`; the top-level `duration` on the vgr entry is set to the vgr_1 distribution as a fallback. The two sub-populations are clearly different (vgr_1: mean 34.2 s, CV 0.42, wide 10.8–52.2 s range with a fast/slow mode; vgr_2: mean 40.0 s, CV 0.10, tight 30.5–46.4 s band) → **not pooled**, contrary to the plan's optional pooling clause.
- `/ov/burn` observed mean 30.45 s (ov_1: 27.29 s, ov_2: 32.92 s) — fitted to observed, not the planned 222 s.

## 3. Failure Probabilities (all attempts)

5 failed instances out of 379 attempts:

| Activity | Resource | Failed | Attempts | p_fail |
|---|---|---|---|---|
| /vgr/pick_up_and_transport | vgr_1 | 3 | 68 | 0.0441 |
| /vgr/pick_up_and_transport | vgr_2 | 0 | 36 | 0.0 |
| /hbw/unload | hbw_2 | 2 | 37 | 0.0541 |
| all other activities | — | 0 | 274 | 0.0 |

- Per-activity `/vgr/pick_up_and_transport` p_fail = 3/104 = **0.0288** (spec `failure_probability`); per-resource values in `resource_failure_probabilities`.
- `on_failure: retry` for all activities (failed attempts are re-attempted in the log; the 5 failure-ending cases are modeled as early exits/scrap at the case level, not as infinite retry loops).

## 4. Outliers Flagged (KEPT — real variability)

Per policy, outliers are detected but **not** removed (no documented data defect):

- **/hw/human_review:** max 185.063 s (the log-wide maximum) and min 0.328 s; CV 1.16. Human review time is genuinely heavy-tailed (waiting for a human decision) — kept; empirical quantiles preserve the tail.
- **/mm/deburr:** max 66.562 s vs median ≈ 14.2 s (mm_1 only) — kept.
- **/sm/transport:** max 58.328 s vs median ≈ 19.0 s (sm_1 only) — kept.
- **/mm/drill:** range 5.078–32.203 s (CV 0.66) — kept.
- **/vgr vgr_1:** min 10.843 s and a fast/slow bimodal pattern (≈ 11–26 s and ≈ 38–52 s) — kept; no parametric fit passed the gate, so empirical quantiles reproduce the shape.

## 5. Data-Defect Removals

- **0.03 s `/hbw/unload` instance (case WF_101_28, hbw_2):** near-zero duration is a data error. It is a **failed** attempt, so it is excluded from the success-only duration fit (n = 35) and **retained in the failure count** (2/37 = 0.0541). The other failed `/hbw/unload` attempt (WF_101_26, 0.047 s) is likewise excluded from the duration fit and counted in failures. No other removals.

## 6. Assumptions & Notes

1. Service times fitted from successful instances only; failure probabilities from all attempts (per extraction plan §2).
2. The vgr_1/vgr_2 split is the only activity × resource split (distinct physical operations: main/outfeed vs infeed transport). The two samples are statistically distinguishable (means 34.2 vs 40.0 s; CVs 0.42 vs 0.10; non-overlapping lower ranges), so they are **not** pooled.
3. All other multi-resource activities are pooled per activity (paired per-track machines, same operation, no resource-specific evidence).
4. `/ov/burn` uses observed durations (mean ≈ 30.5 s), not the planned 222 s.
5. Small samples (16 of 21 activities have n < 20) → conservative families only (constant / empirical quantiles / uniform / triang); parametric fits used only where the moment/tail gate and bootstrap KS passed (n ≥ 30): `/hbw/store_empty_bucket` (uniform), `/hbw/unload` (triang, c≈0 ≈ uniform), `/ov/burn` (uniform).
6. Waiting times (scheduled → start) are queueing delay and are excluded from all service distributions.
7. Early-exit cases (5 scrap + 19 abandonment) are not censored — all their instances have complete start/end and are used for estimation.
