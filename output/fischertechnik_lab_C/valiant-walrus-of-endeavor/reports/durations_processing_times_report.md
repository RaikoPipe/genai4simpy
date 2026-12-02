# Durations & Processing Times Report — Fischertechnik Lab C (Phase 4)

**Basis:** `eventlog_cleaned.parquet` (1,137 rows = 379 activity instances × 3 lifecycle rows; 37 cases; 21 activities; 15 resources; window 5,461.5 s). All 379 instances have complete `scheduled`/`start`/`complete` rows.

**Service-time definition (fixed by extraction plan):** `operation_end_time − time:timestamp` on the **`start`** row of each instance. `complete_service_time` (scheduled → complete) includes queueing and is NOT a service time. `planned_operation_time` is the nominal duration — used only as a plausibility check, never as an observed value.

**Exclusions from service-time fitting:** the 5 failed instances (their durations are time-to-failure, not processing time). Retries are included as normal new instances. No censored cases to exclude.

---

## 1. Data-quality findings (decisions)

1. **`operation_end_time` on the start row is a planned/estimated end, not the actual end.** It equals `start + planned_operation_time` (with noise) and differs from the actual complete-row timestamp by ~1.9 s on average (max 32.9 s). The fixed definition is used throughout per the plan; the actual complete-start span is a Phase-5 validation target, not an input.
2. **2 zero-duration `/hw/human_review` instances** (`a_27823`, `a_28778`) have `operation_end_time == start timestamp` → zero service time under the fixed definition. This is a data defect (missing/zero end time), not a real zero-duration review. **Excluded** from the human_review fit (n = 15, not 17). No other data-defect removals were made.
3. **5 failed instances excluded** from duration fitting, retained for failure rates (§3).
4. **Outliers kept** (real variability, not removed): see §4.

---

## 2. Level-1 service times per activity (21 activities)

Fitted on successful instances only. `recommended` = the distribution written to spec `activities` (parametric only if it passed the moment/tail gate + bootstrap KS; else empirical quantiles; else triangular for n < 10).

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | recommended | failure p |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 42.953 | 5.480 | 0.128 | 39.078 | 46.828 | triang | 0.0 |
| `/dm/drill` | 4 | 27.129 | 10.935 | 0.403 | 15.812 | 41.954 | triang | 0.0 |
| `/dm/lower` | 4 | 13.840 | 0.008 | 0.001 | 13.828 | 13.844 | triang | 0.0 |
| `/hbw/get_empty_bucket` | 14 | 38.381 | 4.226 | 0.110 | 32.953 | 48.109 | empirical_quantiles | 0.0 |
| `/hbw/store` | 13 | 37.200 | 3.437 | 0.092 | 30.734 | 40.188 | empirical_quantiles | 0.0 |
| `/hbw/store_empty_bucket` | 34 | 37.013 | 3.702 | 0.100 | 31.734 | 44.031 | uniform | 0.0 |
| `/hbw/unload` | 35 | 38.249 | 5.220 | 0.137 | 31.593 | 51.200 | triang | **0.0541** |
| `/hw/human_review` | 15* | 46.810 | 54.253 | 1.159 | 0.328 | 185.063 | empirical_quantiles | 0.0 |
| `/mm/deburr` | 19 | 17.053 | 12.000 | 0.704 | 13.843 | 66.562 | empirical_quantiles | 0.0 |
| `/mm/drill` | 8 | 13.711 | 9.056 | 0.661 | 5.078 | 32.203 | triang | 0.0 |
| `/mm/mill` | 11 | 8.713 | 4.451 | 0.511 | 5.078 | 14.453 | empirical_quantiles | 0.0 |
| `/mm/transport_from_to` | 3 | 12.349 | 0.130 | 0.011 | 12.203 | 12.453 | triang | 0.0 |
| `/ov/burn` | 32 | 30.453 | 6.054 | 0.199 | 21.421 | 41.532 | uniform | 0.0 |
| `/ov/temper` | 8 | 51.717 | 0.520 | 0.010 | 51.437 | 53.000 | triang | 0.0 |
| `/pm/punch_gill` | 4 | 26.559 | 1.809 | 0.068 | 23.859 | 27.688 | triang | 0.0 |
| `/pm/punch_recesses` | 2 | 23.751 | 0.111 | 0.005 | 23.672 | 23.829 | triang | 0.0 |
| `/pm/punch_ribbing` | 2 | 23.571 | 0.320 | 0.014 | 23.344 | 23.797 | triang | 0.0 |
| `/sm/sort` | 13 | 11.775 | 3.347 | 0.284 | 8.578 | 21.266 | empirical_quantiles | 0.0 |
| `/sm/transport` | 19 | 18.920 | 9.822 | 0.519 | 14.219 | 58.328 | empirical_quantiles | 0.0 |
| `/vgr/pick_up_and_transport` | 101 | 36.270 | 11.968 | 0.330 | 10.843 | 52.203 | triang | **0.0288** |
| `/wt/pick_up_and_transport` | 29 | 27.715 | 1.692 | 0.061 | 25.812 | 29.531 | empirical_quantiles | 0.0 |

\* `/hw/human_review` has 17 successful instances; 2 zero-duration (data defect, §1.2) were excluded, so the fit uses n = 15.

**Plausibility vs `planned_operation_time` (nominal):** most activities are within ~0.6–1.3× of nominal. Notable deviations (reported, not corrected): `/ov/burn` planned 222 s vs observed mean 30.5 s (0.14× — the nominal burn time is far longer than the observed start-row end); `/mm/mill` planned 5 s vs observed 8.7 s (1.74×); `/hw/human_review` planned 102 s vs observed 46.8 s (0.41×).

---

## 3. Failure probabilities per activity

5 failed instances out of 379 (374/379 success ≈ 98.7%). Reported as counts + rates with 95% Clopper-Pearson uncertainty (only 5 failures, so point estimates are low-confidence). Activities with 0 observed failures get rate 0 (no failures invented).

| Activity | attempts | failures | rate | 95% CI | status code |
|---|---|---|---|---|---|
| `/hbw/unload` | 37 | 2 | **0.0541** | [0.017, 0.178] | 401 (not authorised) |
| `/vgr/pick_up_and_transport` | 104 | 3 | **0.0288** | [0.011, 0.081] | 418 (precondition not met) |
| all other 19 activities | — | 0 | 0.0 | [0, upper] | — |

**Failure locations (confirmed from `response_status_code` on `complete` rows):**
- `/hbw/unload` — 2 failures, HTTP 401, cases `WF_101_26` (`a_27814`) and `WF_101_28` (`a_29921`). These are the two WF_101 cases that exit at step 0.
- `/vgr/pick_up_and_transport` — 3 failures, HTTP 418, cases `WF_104_17` (`a_27720`), `WF_1107_13` (`a_28875`), `WF_103_27` (`a_30545`). **Note:** the plan expected these to be a single WF_104_18 retry chain; the data shows three distinct cases, each with one failed vgr attempt (no same-case retry after the failure). The failure *location* (vgr) matches the plan; the case attribution does not.

`on_failure = "retry"` is set on all activities (matching the log's retry-as-new-instance semantics).

---

## 4. Flagged outliers (kept, not removed)

Tukey far fences (k = 3) flag the following as extreme but **real variability** — kept in the fit:

| Activity | value (s) | fence (s) | note |
|---|---|---|---|
| `/hw/human_review` | 185.063 (max) | ~103.5 | long human wait; real |
| `/mm/deburr` | 66.562 (max) | ~47.4 | long deburr; real |
| `/sm/transport` | 58.328 (max) | ~46.4 | long transport; real |
| `/vgr/pick_up_and_transport` | 10.843 (min) | ~13.4 (lower) | fast pick-up; real |

No data-defect removals other than the 2 zero-duration human_review instances (§1.2).

---

## 5. Level-2 (activity × resource) — 8 dual-machine activities

Computed for the 8 activities the topology shows running on both machines of a class. A cell is reported only if n ≥ 10; otherwise it falls back to Level 1 and is flagged low-confidence.

| Activity | Resource | n | mean (s) | std (s) | CV | min (s) | max (s) | reported? |
|---|---|---|---|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1 | 65 | 34.228 | 14.227 | 0.416 | 10.843 | 52.203 | **yes** |
| `/vgr/pick_up_and_transport` | vgr_2 | 36 | 39.958 | 4.176 | 0.105 | 30.484 | 46.375 | **yes** |
| `/ov/burn` | ov_1 | 14 | 27.286 | 5.539 | 0.203 | 21.421 | 36.782 | **yes** |
| `/ov/burn` | ov_2 | 18 | 32.917 | 5.357 | 0.163 | 26.437 | 41.532 | **yes** |
| `/wt/pick_up_and_transport` | wt_1 | 14 | 25.998 | 0.082 | 0.003 | 25.812 | 26.141 | **yes** |
| `/wt/pick_up_and_transport` | wt_2 | 15 | 29.318 | 0.127 | 0.004 | 29.094 | 29.531 | **yes** |
| `/mm/mill` | mm_1 | 7 | 5.518 | 0.483 | 0.088 | 5.078 | 6.312 | no (n<10) |
| `/mm/mill` | mm_2 | 4 | 14.305 | 0.206 | 0.014 | 14.016 | 14.453 | no (n<10) |
| `/mm/deburr` | mm_1 | 14 | 18.076 | 13.966 | 0.773 | 13.843 | 66.562 | **yes** |
| `/mm/deburr` | mm_2 | 5 | 14.188 | 0.087 | 0.006 | 14.093 | 14.266 | no (n<10) |
| `/mm/transport_from_to` | mm_1 | 1 | 12.391 | — | — | 12.391 | 12.391 | no (n<10) |
| `/mm/transport_from_to` | mm_2 | 2 | 12.328 | 0.177 | 0.014 | 12.203 | 12.453 | no (n<10) |
| `/sm/sort` | sm_1 | 6 | 12.518 | 0.981 | 0.078 | 10.781 | 13.422 | no (n<10) |
| `/sm/sort` | sm_2 | 7 | 11.138 | 4.536 | 0.407 | 8.578 | 21.266 | no (n<10) |
| `/sm/transport` | sm_1 | 9 | 23.625 | 13.025 | 0.551 | 18.922 | 58.328 | no (n<10) |
| `/sm/transport` | sm_2 | 10 | 14.686 | 0.266 | 0.018 | 14.219 | 14.969 | **yes** |

**Resource differences (where both cells n ≥ 10):**
- `/vgr/pick_up_and_transport`: vgr_1 mean 34.2 s (CV 0.42, wide) vs vgr_2 mean 40.0 s (CV 0.10, tight). vgr_2 is slower but far more consistent; vgr_1 has a long low tail (min 10.8 s).
- `/ov/burn`: ov_1 mean 27.3 s vs ov_2 mean 32.9 s — ov_2 ~5.6 s slower.
- `/wt/pick_up_and_transport`: wt_1 mean 26.0 s vs wt_2 mean 29.3 s — wt_2 ~3.3 s slower; both very tight (CV < 0.01).
- `/mm/deburr`: only mm_1 reaches n ≥ 10 (n = 14, mean 18.1 s, CV 0.77); mm_2 (n = 5) is low-confidence.
- `/sm/transport`: only sm_2 reaches n ≥ 10 (n = 10, mean 14.7 s, tight); sm_1 (n = 9) is low-confidence and has a long high tail (max 58.3 s).

**Spec handling:** the `activities` schema carries one duration per activity, so the spec keeps the **Level-1** (pooled) duration for each of these 8 activities. The Level-2 cells above are reported here for Phase-5 refinement; if per-resource service times are needed, the vgr/ov/wt cells (all n ≥ 10) are the reliable ones. Cells with n < 10 fall back to Level 1 and are flagged low-confidence.

---

## 6. Notes for Phase 5

- `dm_1` received no instances in-window → no service-time estimate; it remains in the resource list for topology completeness only.
- Queue/wait times are NOT extracted (emergent from resource contention + the hbw priority / vgr FIFO queues fixed in `control_policies`). The hbw "extraneous" wait share (~50%) is a Phase-5 validation target, not an input.
- Validate fitted service-time means against `planned_operation_time` per activity (plausibility, §2).
- The 2 failed `/hbw/unload` (401) and 3 failed `/vgr` (418) instances should reproduce as occasional failures with retry in simulation.
