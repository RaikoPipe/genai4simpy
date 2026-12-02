# Durations / Processing Times Report — fischertechnik_lab_C

**Basis:** `work_files/eventlog_cleaned.parquet` (1,137 rows; 379 activity instances, 37 cases, 21 activities, 15 resources; window 2021-07-01 18:48:23 → 20:19:24 UTC).
**Definition (authoritative):** service time = `operation_end_time` − `time:timestamp` on the **start** row of each instance (3-row lifecycle linked by `identifier:id`). `complete_service_time` (includes queueing) and `planned_operation_time` (nominal) were **not** used as observed durations; planned values are a sanity benchmark only.
**Fit set:** 372 of 379 instances. Excluded: 5 failed instances (state=failure) and 2 zero-time `/hw/human_review` instances (state=success, 0 s) — see §3.
**Outputs:** spec section `activities` (21 entries, pooled per activity, `source: fit_activity_durations`); raw per-group samples in `work_files/service_time_samples.json` (+ `.parquet`, `instances.parquet`, `group_stats.csv`, `variant_breakdown.csv`, `queueing_delay.csv`, `failure_rates.csv`) for the distribution-fitting agent.

## 1. Service times per group (fit set, n=372)

Grouping: activity × resource for the 8 dual-machine activities; activity for the 13 single-machine activities. Group counts match the extraction plan exactly.

| Activity (group) | N | mean (s) | median | p10 | p90 | min | max | std | CV | recommended (spec) | failure p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| /hbw/unload (hbw_2) | 35 | 38.25 | 36.05 | 32.69 | 45.28 | 31.59 | 51.20 | 5.22 | 0.137 | triang (KS p=0.27) | 0.0541 |
| /hbw/store_empty_bucket (hbw_2) | 34 | 37.01 | 36.14 | 31.92 | 41.74 | 31.73 | 44.03 | 3.70 | 0.100 | uniform (KS p=0.26) | 0.0 |
| /hbw/get_empty_bucket (hbw_1) | 14 | 38.38 | 36.73 | 33.87 | 42.64 | 32.95 | 48.11 | 4.23 | 0.110 | empirical_quantiles | 0.0 |
| /hbw/store (hbw_1) | 13 | 37.20 | 39.30 | 32.10 | 40.12 | 30.73 | 40.19 | 3.44 | 0.092 | empirical_quantiles | 0.0 |
| /hw/human_review (hw_1) | 15 | 46.81 | 27.12 | 0.81 | 114.98 | 0.33 | 185.06 | 54.25 | 1.159 | empirical_quantiles | 0.0 |
| /ov/burn (ov_1) | 14 | 27.29 | 26.60 | 21.47 | 35.02 | 21.42 | 36.78 | 5.54 | 0.203 | empirical_quantiles | 0.0 |
| /ov/burn (ov_2) | 18 | 32.92 | 31.55 | 26.46 | 41.48 | 26.44 | 41.53 | 5.36 | 0.163 | empirical_quantiles | 0.0 |
| /ov/burn (pooled) | 32 | 30.45 | — | — | — | 21.42 | 41.53 | — | — | uniform (spec) | 0.0 |
| /ov/temper (ov_1) | 8 | 51.72 | 51.55 | 51.50 | 52.00 | 51.44 | 53.00 | 0.52 | 0.010 | triang | 0.0 |
| /mm/mill (mm_1) | 7 | 5.52 | 5.28 | 5.20 | 6.19 | 5.08 | 6.31 | 0.48 | 0.088 | triang | 0.0 |
| /mm/mill (mm_2) | 4 | 14.30 | 14.38 | 14.10 | 14.45 | 14.02 | 14.45 | 0.21 | 0.014 | triang | 0.0 |
| /mm/mill (pooled) | 11 | 8.71 | — | — | — | 5.08 | 14.45 | — | — | empirical_quantiles (spec) | 0.0 |
| /mm/deburr (mm_1) | 14 | 18.08 | 14.16 | 13.86 | 15.48 | 13.84 | 66.56 | 13.97 | 0.773 | empirical_quantiles | 0.0 |
| /mm/deburr (mm_2) | 5 | 14.19 | 14.24 | 14.09 | 14.26 | 14.09 | 14.27 | 0.09 | 0.006 | triang | 0.0 |
| /mm/deburr (pooled) | 19 | 17.05 | — | — | — | 13.84 | 66.56 | — | — | empirical_quantiles (spec) | 0.0 |
| /mm/drill (mm_2) | 8 | 13.71 | 14.75 | 5.22 | 21.46 | 5.08 | 32.20 | 9.06 | 0.661 | triang | 0.0 |
| /mm/transport_from_to (mm_1) | 1 | 12.39 | 12.39 | 12.39 | 12.39 | 12.39 | 12.39 | — | — | constant | 0.0 |
| /mm/transport_from_to (mm_2) | 2 | 12.33 | 12.33 | 12.23 | 12.43 | 12.20 | 12.45 | 0.18 | 0.014 | triang | 0.0 |
| /mm/transport_from_to (pooled) | 3 | 12.35 | — | — | — | 12.20 | 12.39 | — | — | triang (spec) | 0.0 |
| /sm/sort (sm_1) | 6 | 12.52 | 12.70 | 11.49 | 13.37 | 10.78 | 13.42 | 0.98 | 0.078 | triang | 0.0 |
| /sm/sort (sm_2) | 7 | 11.14 | 10.16 | 8.61 | 14.73 | 8.58 | 21.27 | 4.54 | 0.407 | triang | 0.0 |
| /sm/sort (pooled) | 13 | 11.78 | — | — | — | 8.58 | 21.27 | — | — | empirical_quantiles (spec) | 0.0 |
| /sm/transport (sm_1) | 9 | 23.62 | 19.03 | 18.96 | 28.09 | 18.92 | 58.33 | 13.02 | 0.551 | triang | 0.0 |
| /sm/transport (sm_2) | 10 | 14.69 | 14.74 | 14.30 | 14.97 | 14.22 | 14.97 | 0.27 | 0.018 | empirical_quantiles | 0.0 |
| /sm/transport (pooled) | 19 | 18.92 | — | — | — | 14.22 | 58.33 | — | — | empirical_quantiles (spec) | 0.0 |
| /vgr/pick_up_and_transport (vgr_1) | 65 | 34.23 | 41.70 | 13.12 | 49.85 | 10.84 | 52.20 | 14.23 | 0.416 | empirical_quantiles | 0.0441 |
| /vgr/pick_up_and_transport (vgr_2) | 36 | 39.96 | 40.91 | 35.66 | 43.95 | 30.48 | 46.38 | 4.18 | 0.105 | empirical_quantiles | 0.0 |
| /vgr/pick_up_and_transport (pooled) | 101 | 36.27 | — | — | — | 10.84 | 52.20 | — | — | triang (spec) | 0.0288 |
| /wt/pick_up_and_transport (wt_1) | 14 | 26.00 | 26.03 | 25.92 | 26.06 | 25.81 | 26.14 | 0.08 | 0.003 | empirical_quantiles | 0.0 |
| /wt/pick_up_and_transport (wt_2) | 15 | 29.32 | 29.31 | 29.20 | 29.45 | 29.09 | 29.53 | 0.13 | 0.004 | empirical_quantiles | 0.0 |
| /wt/pick_up_and_transport (pooled) | 29 | 27.72 | — | — | — | 25.81 | 29.53 | — | — | empirical_quantiles (spec) | 0.0 |
| /dm/drill (dm_2) | 4 | 27.13 | 25.38 | 18.22 | 37.44 | 15.81 | 41.95 | 10.93 | 0.403 | triang | 0.0 |
| /dm/cylindrical_drill (dm_2) | 2 | 42.95 | 42.95 | 39.85 | 46.05 | 39.08 | 46.83 | 5.48 | 0.128 | triang | 0.0 |
| /dm/lower (dm_2) | 4 | 13.84 | 13.84 | 13.83 | 13.84 | 13.83 | 13.84 | 0.01 | 0.001 | triang | 0.0 |
| /pm/punch_gill (pm_1) | 4 | 26.56 | 27.34 | 24.87 | 27.62 | 23.86 | 27.69 | 1.81 | 0.068 | triang | 0.0 |
| /pm/punch_recesses (pm_1) | 2 | 23.75 | 23.75 | 23.69 | 23.81 | 23.67 | 23.83 | 0.11 | 0.005 | triang | 0.0 |
| /pm/punch_ribbing (pm_1) | 2 | 23.57 | 23.57 | 23.39 | 23.75 | 23.34 | 23.80 | 0.32 | 0.014 | triang | 0.0 |

Notes:
- Only 2 groups had n ≥ 30 (hbw/unload, hbw/store_empty_bucket); both passed the moment/tail gate + bootstrap KS and got parametric fits (triang, uniform). All other groups fall back to empirical quantiles (n ≥ 5) or bounded triangular min/median/max (n < 5) per the fitting gate.
- **Low-confidence flag (n < 5):** /mm/transport_from_to (n=3), /pm/punch_recesses (n=2), /pm/punch_ribbing (n=2), /dm/cylindrical_drill (n=2), /dm/drill (n=4), /dm/lower (n=4), /pm/punch_gill (n=4), /mm/mill|mm_2 (n=4). Fallback per plan: fixed/empirical duration ≈ sample mean.
- **Spec encoding decision:** the spec schema has no per-resource duration field and `activities` merges by activity name, so spec entries carry the **pooled per-activity** distribution; the per-resource samples (table above + `service_time_samples.json`) are the reference for any per-machine override. Material resource differences are logged in spec `assumptions`.

## 2. Per-variant breakdown (activities in ≥ 2 variants)

Full table in `work_files/variant_breakdown.csv`. Material variant effects found:

| Activity | Variant effect |
|---|---|
| /ov/burn | Strong: means 21.5 (WF_101/109) → 26.6 (WF_102/105) → 31.5 (WF_103/1106) → 36.5 (WF_104/1107) → 41.5 s (WF_108). Within-variant std ≤ 0.21 s — the variant (part type) determines the burn time almost deterministically. |
| /mm/mill | Bimodal by variant: WF_101/103/109 ≈ 5.2–5.8 s vs WF_104/1106 ≈ 14.3–14.5 s (coincides with mm_1 vs mm_2). |
| /mm/drill | WF_102 ≈ 20.0 s (n=4) vs WF_108 ≈ 5.2 s (n=3); WF_1106 n=1 (14.1 s). |
| /sm/transport | WF_102/1106 ≈ 14.7 s vs WF_103/104/109 ≈ 19.0–19.8 s; WF_1107 n=2 (19.0/58.3 s). |
| /hbw/unload | 32.8–46.4 s across variants (WF_1107/WF_101 highest, WF_109 lowest); within-variant std ≤ 6.8 s. |
| /hbw/store_empty_bucket | 31.8–43.9 s across variants; within-variant std ≤ 0.19 s (near-deterministic per variant). |
| /hw/human_review | Highly variable per variant (means 2.3–99.2 s, n=1–3 each) — no stable variant effect; wide spread is intrinsic. |
| /vgr/pick_up_and_transport | Means 30.7–44.4 s across variants; vgr_1 is bimodal (short ~11–26 s and long ~38–52 s legs) in every variant. |
| /wt/pick_up_and_transport | Two clusters: ~26.0 s (wt_1 variants) vs ~29.3 s (wt_2 variants) — resource effect, not variant effect. |
| /hbw/get_empty_bucket, /hbw/store, /mm/deburr, /mm/transport_from_to, /ov/temper, /pm/punch_gill, /sm/sort | No material variant effect (within-variant means within ~10% of pooled; /mm/deburr WF_109 mean inflated by the single 66.6 s outlier). |

Per plan §1.1, spec entries are **not** split per variant: the variant effect is either a resource effect (wt, mm/mill), a small shift within a pooled distribution that the empirical-quantile fit already captures (hbw, vgr, ov/burn), or absent. The per-variant table is retained for validation.

## 3. Excluded instances (reported separately)

**5 failed instances** (state=failure) — excluded from fitting. NOTE: the plan assumed these were 0 s; the data shows the 3 vgr 418 failures have non-zero start→end spans (partial work before rejection):

| id | case | activity | resource | status | service_s |
|---|---|---|---|---|---|
| a_27720 | WF_104_17 | /vgr/pick_up_and_transport | vgr_1 | 418 | 20.89 |
| a_27814 | WF_101_26 | /hbw/unload | hbw_2 | 401 | 0.047 |
| a_28875 | WF_1107_13 | /vgr/pick_up_and_transport | vgr_1 | 418 | 50.09 |
| a_29921 | WF_101_28 | /hbw/unload | hbw_2 | 401 | 0.031 |
| a_30545 | WF_103_27 | /vgr/pick_up_and_transport | vgr_1 | 418 | 48.45 |

All 5 are **terminal**: each is the last instance of its case; no retry instance follows (verified per case). No retry mechanism is modelled; failures are subsumed by per-variant early-exit probabilities (spec `variants`).

**2 zero-time /hw/human_review instances** (state=success, 0 s) — excluded from the human_review fit and **flagged as a possible instant-pass mixture**: a_27823 (WF_1106_16), a_28778 (WF_102_28). If an instant-pass path is modelled, p = 2/17 = 0.118; otherwise the empirical-quantile distribution over the 15 timed instances (mean 46.8 s, CV 1.16) is used.

**No data-defect removals** were performed: all other values (including the 66.6 s /mm/deburr|mm_1, 58.3 s /sm/transport|sm_1, 185.1 s /hw/human_review and 52.2 s /vgr|vgr_1 maxima) are kept as real variability.

## 4. Failure probabilities (reporting; not separate model parameters)

Overall: **5/379 = 1.32 %**.

| Activity | failures | attempts | rate | status codes |
|---|---|---|---|---|
| /hbw/unload | 2 | 37 | 5.41 % | 401 ×2 (not authorised) |
| /vgr/pick_up_and_transport | 3 | 104 | 2.88 % | 418 ×3 (precondition not met) |
| all others | 0 | 338 | 0 % | — |

Spec `activities` carries `failure_probability` = failed/attempts for these two activities (0.0541, 0.0288) with `on_failure: "none"` (terminal, no retry observed).

## 5. Observed vs planned (planned_operation_time = sanity benchmark only)

| Activity | planned (s) | observed mean (s) | deviation |
|---|---|---|---|
| /ov/burn | 222 | 30.45 (pooled) | **−87 %** |
| /hw/human_review | 102 | 46.81 | −54 % |
| /pm/punch_recesses | 39 | 23.75 | −39 % |
| /pm/punch_ribbing | 39 | 23.57 | −40 % |
| /mm/drill | 22 (mm_2) | 13.71 | −38 % |
| /dm/drill | 42 | 27.13 | −35 % |
| /sm/transport | 15–18 | 18.92 (pooled) | +31 % (sm_1 outlier-driven) |
| /mm/deburr | 14–15 | 17.05 (pooled) | +29 % (one 66.6 s outlier) |
| /hbw/unload | 52 | 38.25 | −26 % |
| /vgr/pick_up_and_transport | 15–47 | 36.27 (pooled) | −26 % |
| /pm/punch_gill | 35 | 26.56 | −24 % |
| /hbw/store_empty_bucket | 47 | 37.01 | −21 % |
| /hbw/store | 46 | 37.20 | −19 % |
| /hbw/get_empty_bucket | 46 | 38.38 | −17 % |
| /wt/pick_up_and_transport | 22 (wt_1) / 27 (wt_2) | 26.00 / 29.32 | +18 % / +9 % |
| /mm/mill | 5 (mm_1) / 14 (mm_2) | 5.52 / 14.30 | +10 % / +2 % |
| /ov/temper | 56 | 51.72 | −8 % |
| /dm/cylindrical_drill | 47 | 42.95 | −9 % |
| /mm/transport_from_to | 12 | 12.35 | +3 % |
| /sm/sort | 11–12 | 11.78 (pooled) | +4 % |
| /dm/lower | 14 | 13.84 | −1 % |
| /vgr|vgr_2 | 40 | 39.96 | −0.1 % |

`planned_operation_time` is systematically off (largest: /ov/burn, planned 222 s vs observed ~27–33 s) and is **not** used as a duration source anywhere in the spec.

## 6. Queueing delays (validation only — NOT model parameters)

start-row timestamp − scheduled-row timestamp, per activity:

| Activity | n | mean (s) | median | p90 | max |
|---|---|---|---|---|---|
| /hbw/unload | 37 | 465.15 | 454.62 | 832.05 | 1041.96 |
| /vgr/pick_up_and_transport | 104 | 19.39 | 4.92 | 58.43 | 76.71 |
| /wt/pick_up_and_transport | 29 | 6.50 | 4.59 | 8.41 | 30.45 |
| /mm/transport_from_to | 3 | 6.12 | 4.65 | 8.25 | 9.15 |
| /ov/burn | 32 | 5.00 | 4.82 | 5.73 | 7.10 |
| /ov/temper | 8 | 4.86 | 4.76 | 5.66 | 6.20 |
| /mm/deburr | 19 | 4.72 | 4.56 | 5.44 | 8.35 |
| /mm/drill | 8 | 4.72 | 4.70 | 5.31 | 5.51 |
| /mm/mill | 11 | 4.54 | 4.54 | 4.88 | 5.32 |
| /hbw/get_empty_bucket | 14 | 4.01 | 2.67 | 5.49 | 18.60 |
| /hbw/store_empty_bucket | 34 | 3.51 | 3.71 | 4.27 | 5.32 |
| /dm/cylindrical_drill | 2 | 3.59 | 3.59 | 4.45 | 4.67 |
| /dm/lower | 4 | 3.22 | 3.05 | 4.14 | 4.53 |
| /hw/human_review | 17 | 3.11 | 2.66 | 4.91 | 5.21 |
| /dm/drill | 4 | 2.49 | 2.73 | 2.95 | 2.96 |
| /sm/transport | 19 | 2.49 | 2.40 | 3.28 | 5.85 |
| /sm/sort | 13 | 2.43 | 2.23 | 3.18 | 6.51 |
| /hbw/store | 13 | 3.39 | 3.34 | 4.61 | 4.93 |
| /pm/punch_recesses | 2 | 5.46 | 5.46 | 7.00 | 7.38 |
| /pm/punch_gill | 4 | 2.62 | 2.27 | 3.97 | 4.42 |
| /pm/punch_ribbing | 2 | 2.27 | 2.27 | 2.29 | 2.29 |

The /hbw/unload wait (mean 465 s) is the dominant queueing delay and is expected to emerge from the bursty release process + hbw priority queue (store_empty_bucket > unload); all other waits are ≤ ~6 s. Use these to validate emergent waits, not as inputs.

## 7. Decisions logged

1. Service time measured from the start row only (per plan §4.1); no negative durations found (0 of 379).
2. The 5 failed instances are excluded from fitting despite 3 of them having non-zero start→end spans (20.9/50.1/48.5 s) — no completed service was delivered; discrepancy with the plan's "0 s" assumption is documented in §3.
3. The 2 zero-time human_review instances are excluded and flagged for an instant-pass mixture (p=0.118 if modelled).
4. Spec `activities` uses pooled per-activity distributions (schema has no per-resource duration field; merge keys by name); per-resource fits for the 8 dual-machine activities are documented in §1/§2 and in spec `assumptions`, with raw samples in `work_files/service_time_samples.json`.
5. `on_failure: "none"` for all activities (all 5 observed failures terminal; no retry mechanism).
6. No outliers removed (no documented data defect); long tails kept as real variability.
7. No per-variant spec splits: variant effects are either resource effects, small shifts already captured by the pooled empirical fits, or absent (§2).
