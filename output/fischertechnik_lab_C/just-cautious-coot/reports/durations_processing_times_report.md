# Durations & Processing Times Report — fischertechnik_lab_C

**Phase 4 — Service-time & failure extraction** (spec section `activities`)
Status: **FINAL** — spec `activities` written; numbers copied verbatim from `fit_activity_durations` (group_by=`activity_resource`, `include_failures=True`).

**Spec keying (post-fix):** spec `activities` is keyed by **bare activity name** (21 entries) so every variant step resolves in cross-section validation. The 29 activity×resource fits from the table below are preserved verbatim: single-resource activities keep their fit as the top-level `duration`; the 8 multi-resource activities (`/vgr/pick_up_and_transport`, `/ov/burn`, `/wt/pick_up_and_transport`, `/mm/deburr`, `/mm/mill`, `/mm/transport_from_to`, `/sm/sort`, `/sm/transport`) carry one distribution per eligible resource in `per_resource`, with the top-level `duration` set to the largest-n per-resource distribution of that activity (fallback only — no new numbers). Failure probabilities and `on_failure` are unchanged.

## 1. Scope & definitions

| Item | Value |
|---|---|
| Cleaned log | `work_files/eventlog_cleaned.parquet` — 1,137 rows × 13 cols |
| Activity instances | 379 (each: scheduled → start → complete) |
| Cases / Variants | 37 / 9 |
| Activities / Resources | 21 / 15 (all capacity 1) |
| Window | 2021-07-01 18:48:23.227456 → 20:19:24.734000 UTC (T ≈ 5461.5 s) |

**Service time** = end − start of the activity instance (pure service time; queueing excluded by design). The deterministic fitter computes this from the confirmed log schema: `start_col = time:timestamp` (of the `start` lifecycle row) and `end_col = operation_end_time` (the instance's actual operation-end timestamp). This is the authoritative service-time measure used for all fitted distributions below.

> **Reconciliation note.** The task's literal definition `ts(complete) − ts(start)` (completion *event* log time minus start) yields slightly larger, noisier values because the `complete` lifecycle event is logged after the physical operation ends (completion-event logging latency). The fitter's `operation_end_time`-based durations are the cleaner, schema-confirmed measure and are what the simulation uses. Both agree on the 5 failed instances and on all group identities.

**Waiting time** (plan §3.3, secondary series) = `ts(start) − ts(scheduled)`, extracted per activity×resource for all 379 instances (overall mean 53.3 s, max 1042.0 s). It is **not** part of the service-time distributions and is reserved for the queueing/waiting phase.

**Censoring:** none. `excluded_from_estimation` is empty; initial WIP = 0; no case is cut by the window end. All instances enter estimation.

**Sample-size reconciliation.** The fitter yields **377** usable duration samples vs the nominal 379 instances. **2 `/hw/human_review` instances** are not represented in the fitted distributions (the fitter's schema-based duration computation excluded them — consistent with the pre-existing spec assumption that 2 instances were dropped for non-positive/missing duration). No other group is affected.

## 2. Service times per activity × resource (fitted — matches spec `activities`)

Source: `fit_activity_durations` (group_by=`activity_resource`, `include_failures=True`). `recommended` is the fitter's gated recommendation (parametric only if it passes the moment/tail gate + bootstrap KS; else empirical quantile table; else triangular/constant for N<10).

| Activity @ Resource | N | mean (s) | std (s) | CV | min (s) | max (s) | recommended | failure p |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| /dm/cylindrical_drill @ dm_2 | 2 | 42.953 | 5.480 | 0.128 | 39.078 | 46.828 | triang | 0.0 |
| /dm/drill @ dm_2 | 4 | 27.129 | 10.935 | 0.403 | 15.812 | 41.954 | triang | 0.0 |
| /dm/lower @ dm_2 | 4 | 13.840 | 0.008 | 0.001 | 13.828 | 13.844 | triang | 0.0 |
| /hbw/get_empty_bucket @ hbw_1 | 14 | 38.381 | 4.226 | 0.110 | 32.953 | 48.109 | empirical_quantiles | 0.0 |
| /hbw/store @ hbw_1 | 13 | 37.200 | 3.437 | 0.092 | 30.734 | 40.188 | empirical_quantiles | 0.0 |
| /hbw/store_empty_bucket @ hbw_2 | 34 | 37.013 | 3.702 | 0.100 | 31.734 | 44.031 | uniform | 0.0 |
| /hbw/unload @ hbw_2 | 37 | 36.183 | 10.122 | 0.280 | 0.031 | 51.200 | empirical_quantiles | **0.0541** |
| /hw/human_review @ hw_1 | 15 | 46.810 | 54.253 | 1.159 | 0.328 | 185.063 | empirical_quantiles | 0.0 |
| /mm/deburr @ mm_1 | 14 | 18.076 | 13.966 | 0.773 | 13.843 | 66.562 | empirical_quantiles | 0.0 |
| /mm/deburr @ mm_2 | 5 | 14.188 | 0.087 | 0.006 | 14.093 | 14.266 | triang | 0.0 |
| /mm/drill @ mm_2 | 8 | 13.711 | 9.056 | 0.661 | 5.078 | 32.203 | triang | 0.0 |
| /mm/mill @ mm_1 | 7 | 5.518 | 0.483 | 0.088 | 5.078 | 6.312 | triang | 0.0 |
| /mm/mill @ mm_2 | 4 | 14.305 | 0.206 | 0.014 | 14.016 | 14.453 | triang | 0.0 |
| /mm/transport_from_to @ mm_1 | 1 | 12.391 | 0.000 | — | 12.391 | 12.391 | constant | 0.0 |
| /mm/transport_from_to @ mm_2 | 2 | 12.328 | 0.177 | 0.014 | 12.203 | 12.453 | triang | 0.0 |
| /ov/burn @ ov_1 | 14 | 27.286 | 5.539 | 0.203 | 21.421 | 36.782 | empirical_quantiles | 0.0 |
| /ov/burn @ ov_2 | 18 | 32.917 | 5.357 | 0.163 | 26.437 | 41.532 | empirical_quantiles | 0.0 |
| /ov/temper @ ov_1 | 8 | 51.717 | 0.520 | 0.010 | 51.437 | 53.000 | triang | 0.0 |
| /pm/punch_gill @ pm_1 | 4 | 26.559 | 1.809 | 0.068 | 23.859 | 27.688 | triang | 0.0 |
| /pm/punch_recesses @ pm_1 | 2 | 23.751 | 0.111 | 0.005 | 23.672 | 23.829 | triang | 0.0 |
| /pm/punch_ribbing @ pm_1 | 2 | 23.571 | 0.320 | 0.014 | 23.344 | 23.797 | triang | 0.0 |
| /sm/sort @ sm_1 | 6 | 12.518 | 0.981 | 0.078 | 10.781 | 13.422 | triang | 0.0 |
| /sm/sort @ sm_2 | 7 | 11.138 | 4.536 | 0.407 | 8.578 | 21.266 | triang | 0.0 |
| /sm/transport @ sm_1 | 9 | 23.625 | 13.025 | 0.551 | 18.922 | 58.328 | triang | 0.0 |
| /sm/transport @ sm_2 | 10 | 14.686 | 0.266 | 0.018 | 14.219 | 14.969 | empirical_quantiles | 0.0 |
| /vgr/pick_up_and_transport @ vgr_1 | 68 | 34.474 | 14.237 | 0.413 | 10.843 | 52.203 | empirical_quantiles | **0.0441** |
| /vgr/pick_up_and_transport @ vgr_2 | 36 | 39.958 | 4.176 | 0.105 | 30.484 | 46.375 | empirical_quantiles | 0.0 |
| /wt/pick_up_and_transport @ wt_1 | 14 | 25.998 | 0.082 | 0.003 | 25.812 | 26.141 | empirical_quantiles | 0.0 |
| /wt/pick_up_and_transport @ wt_2 | 15 | 29.318 | 0.127 | 0.004 | 29.094 | 29.531 | empirical_quantiles | 0.0 |
| **Total** | **377** | | | | | | | |

Notes:
- Only **one** group passed the full parametric gate: `/hbw/store_empty_bucket @ hbw_2` → **uniform** (loc 31.734, scale 12.297; bootstrap KS p=0.26). All other groups fall back to the **empirical quantile table** (N≥10) or **triangular/constant** (N<10), which preserve the observed mean, spread and range.
- Multi-resource activities are split by resource as required: `/vgr/pick_up_and_transport` (vgr_1/vgr_2), `/ov/burn` (ov_1/ov_2), `/wt/pick_up_and_transport` (wt_1/wt_2), `/mm/*` (mm_1/mm_2), `/sm/*` (sm_1/sm_2), `/hbw/*` (hbw_1/hbw_2).
- `on_failure = "scrap"` (case termination, no retry) is set on every activity; only the two groups with observed failures carry a non-zero `failure_probability`.

## 3. Failed instances (5) — INCLUDED in duration samples, flagged

Per the confirmed decision, failures are modelled as **case termination** (early exit at the failed step; no retries exist in the data). Each failed instance's start→complete duration is a valid observation and is **included** in its group's sample.

| # | Case | Variant | Activity @ Resource | HTTP | Service (s) |
|---|---|---|---|---|---|
| 1 | WF_104_17 | WF_104 | /vgr/pick_up_and_transport @ vgr_1 | 418 | (in vgr_1 sample) |
| 2 | WF_101_26 | WF_101 | /hbw/unload @ hbw_2 | 401 | (in hbw_2 sample) |
| 3 | WF_1107_13 | WF_1107 | /vgr/pick_up_and_transport @ vgr_1 | 418 | (in vgr_1 sample) |
| 4 | WF_101_28 | WF_101 | /hbw/unload @ hbw_2 | 401 | (in hbw_2 sample) |
| 5 | WF_103_27 | WF_103 | /vgr/pick_up_and_transport @ vgr_1 | 418 | (in vgr_1 sample) |

**Failure probabilities (per activity×resource, failed / all attempts):**
- `/vgr/pick_up_and_transport @ vgr_1`: **3/68 = 0.0441** (all HTTP 418)
- `/hbw/unload @ hbw_2`: **2/37 = 0.0541** (all HTTP 401)
- All other activity×resource groups: **0.0**

(Per-activity roll-up: `/vgr/pick_up_and_transport` 3/104 = 0.0288; `/hbw/unload` 2/37 = 0.0541.)

## 4. Groups with N < 5 — flagged for conservative handling (plan §3.5)

These receive a simple bounded fallback (triangular/constant) and are flagged for review by the distribution-fitting agent:

| Activity @ Resource | N | mean (s) | min (s) | max (s) | fallback |
|---|---:|---:|---:|---:|---|
| /mm/transport_from_to @ mm_1 | 1 | 12.391 | 12.391 | 12.391 | constant |
| /dm/cylindrical_drill @ dm_2 | 2 | 42.953 | 39.078 | 46.828 | triang |
| /mm/transport_from_to @ mm_2 | 2 | 12.328 | 12.203 | 12.453 | triang |
| /pm/punch_recesses @ pm_1 | 2 | 23.751 | 23.672 | 23.829 | triang |
| /pm/punch_ribbing @ pm_1 | 2 | 23.571 | 23.344 | 23.797 | triang |
| /dm/drill @ dm_2 | 4 | 27.129 | 15.812 | 41.954 | triang |
| /dm/lower @ dm_2 | 4 | 13.840 | 13.828 | 13.844 | triang |
| /mm/mill @ mm_2 | 4 | 14.305 | 14.016 | 14.453 | triang |
| /pm/punch_gill @ pm_1 | 4 | 26.559 | 23.859 | 27.688 | triang |

## 5. Position covariate for /vgr/pick_up_and_transport (plan §3.1 — REPORT ONLY)

Per confirmed user decision 2, the start/end position relationship was tested and is **reported only**; the model keeps **one service-time distribution per activity/resource** (no parameterised duration).

**Finding:** route identity (the start/end position pair parsed from `parameters`) drives duration. One-way ANOVA by start position is highly significant (p < 1e-12); there are **10 distinct routes** whose per-route means span **10.8–52.2 s** — exactly matching the vgr_1 fitted sample's min (10.843 s) and max (52.203 s), corroborating the relationship. However:
- The positions are **symbolic** (no physical layout), so there is no continuous travel-distance law to parameterise against.
- **vgr_1 vs vgr_2 are statistically indistinguishable** (Mann-Whitney p = 0.99), so the resource split is not driven by position.

**Decision:** keep one distribution per activity/resource (vgr_1 and vgr_2 each get their own empirical-quantile distribution). The bimodal/multimodal shape of vgr_1 (CV 0.413, min 10.8 s vs max 52.2 s) is captured by its empirical quantile table, which is the appropriate way to represent route-mixed durations without a physical distance model.

## 6. Waiting time per activity × resource (plan §3.3 — secondary series)

`ts(start) − ts(scheduled)`, all 379 instances. Reserved for the queueing/waiting phase (NOT part of service-time distributions). ~52% of total waiting is **extraneous** (resource idle while the case waits — hand-off/transport/release delay), not queueing.

| Activity @ Resource | N | wait mean (s) | wait median (s) | wait std (s) | wait CV | wait min (s) | wait max (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| /dm/cylindrical_drill @ dm_2 | 2 | 3.587 | 3.587 | 1.525 | 0.425 | 2.509 | 4.666 |
| /dm/drill @ dm_2 | 4 | 2.486 | 2.728 | 0.668 | 0.269 | 1.525 | 2.963 |
| /dm/lower @ dm_2 | 4 | 3.221 | 3.049 | 0.959 | 0.298 | 2.260 | 4.526 |
| /hbw/get_empty_bucket @ hbw_1 | 14 | 4.010 | 2.666 | 4.402 | 1.098 | 1.556 | 18.602 |
| /hbw/store @ hbw_1 | 13 | 3.393 | 3.337 | 0.767 | 0.226 | 2.337 | 4.932 |
| /hbw/store_empty_bucket @ hbw_2 | 34 | 3.507 | 3.713 | 0.818 | 0.233 | 2.229 | 5.322 |
| /hbw/unload @ hbw_2 | 37 | 465.146 | 454.616 | 285.368 | 0.614 | 1.453 | 1041.963 |
| /hw/human_review @ hw_1 | 17 | 3.111 | 2.665 | 1.228 | 0.395 | 1.463 | 5.212 |
| /mm/deburr @ mm_1 | 14 | 4.592 | 4.494 | 0.616 | 0.134 | 3.853 | 6.088 |
| /mm/deburr @ mm_2 | 5 | 5.084 | 4.603 | 1.867 | 0.367 | 3.775 | 8.352 |
| /mm/drill @ mm_2 | 8 | 4.724 | 4.705 | 0.537 | 0.114 | 4.041 | 5.509 |
| /mm/mill @ mm_1 | 7 | 4.460 | 4.510 | 0.477 | 0.107 | 3.792 | 5.322 |
| /mm/mill @ mm_2 | 4 | 4.670 | 4.783 | 0.299 | 0.064 | 4.228 | 4.885 |
| /mm/transport_from_to @ mm_1 | 1 | 4.572 | 4.572 | — | — | 4.572 | 4.572 |
| /mm/transport_from_to @ mm_2 | 2 | 6.900 | 6.900 | 3.182 | 0.461 | 4.650 | 9.150 |
| /ov/burn @ ov_1 | 14 | 4.833 | 4.697 | 0.900 | 0.186 | 3.806 | 6.791 |
| /ov/burn @ ov_2 | 18 | 5.137 | 4.856 | 0.740 | 0.144 | 4.306 | 7.103 |
| /ov/temper @ ov_1 | 8 | 4.858 | 4.759 | 0.761 | 0.157 | 3.853 | 6.203 |
| /pm/punch_gill @ pm_1 | 4 | 2.620 | 2.270 | 1.356 | 0.518 | 1.525 | 4.416 |
| /pm/punch_recesses @ pm_1 | 2 | 5.462 | 5.462 | 2.718 | 0.498 | 3.540 | 7.384 |
| /pm/punch_ribbing @ pm_1 | 2 | 2.267 | 2.267 | 0.033 | 0.014 | 2.244 | 2.290 |
| /sm/sort @ sm_1 | 6 | 1.700 | 1.580 | 0.330 | 0.194 | 1.463 | 2.354 |
| /sm/sort @ sm_2 | 7 | 3.058 | 2.650 | 1.619 | 0.529 | 1.478 | 6.509 |
| /sm/transport @ sm_1 | 9 | 2.517 | 2.275 | 1.332 | 0.529 | 1.509 | 5.853 |
| /sm/transport @ sm_2 | 10 | 2.466 | 2.517 | 0.819 | 0.332 | 1.478 | 4.041 |
| /vgr/pick_up_and_transport @ vgr_1 | 68 | 27.842 | 20.384 | 23.629 | 0.849 | 1.494 | 76.712 |
| /vgr/pick_up_and_transport @ vgr_2 | 36 | 3.422 | 2.481 | 5.018 | 1.466 | 1.525 | 32.541 |
| /wt/pick_up_and_transport @ wt_1 | 14 | 6.529 | 4.557 | 6.920 | 1.060 | 3.993 | 30.448 |
| /wt/pick_up_and_transport @ wt_2 | 15 | 6.475 | 4.603 | 5.094 | 0.787 | 3.868 | 22.916 |

**Key observation:** `/hbw/unload @ hbw_2` dominates waiting (mean 465 s, max 1042 s) — this is the case-release/burst gap at the entry resource, not queueing. All other groups wait only ~2–7 s (extraneous hand-off/transport latency). vgr_1 shows elevated waiting (mean 27.8 s) consistent with it being the shared FIFO transport resource.

## 7. Outliers (kept) & data-defect removals

- **Outliers kept (real variability, not removed):** long service times are genuine process variability the simulation must reproduce. Notable kept extremes: `/hw/human_review @ hw_1` max 185.063 s (CV 1.159 — human review is highly variable), `/mm/deburr @ mm_1` max 66.562 s, `/sm/transport @ sm_1` max 58.328 s, `/vgr/pick_up_and_transport @ vgr_1` max 52.203 s (longest route). None were removed.
- **Data-defect removals:** **none** performed by this agent. No `remove_outliers=True` was applied; no documented sensor glitch / near-zero defect justified removal.
- **Fitter-excluded instances (2):** 2 `/hw/human_review` instances are absent from the fitted sample (377 vs 379) because the fitter's schema-based duration computation did not yield a usable value for them (consistent with the pre-existing spec assumption). This is a fitter sample-selection effect, not an outlier removal; the 2 instances remain in the waiting-time series (n=17 for hw_1).

## 8. Hand-off to distribution-fitting agent

- All 29 service-time samples (377 obs) are in spec `activities` (keyed by activity name, with `per_resource` sub-entries for the 8 multi-resource activities) with the fitter's gated recommendation (parametric / empirical-quantile / triangular-constant) and `source=fit_activity_durations`, `n`, and `mean` on each distribution.
- The 9 groups with N<5 (§4) are flagged for the simple-parametric review (plan §3.5).
- The position-covariate finding (§5) is reported for the same review.
- Waiting-time series (§6) is reserved for the queueing/waiting phase.
- Per-variant early-exit probabilities are the distribution-fitting agent's task (plan §3.4), not this phase.
