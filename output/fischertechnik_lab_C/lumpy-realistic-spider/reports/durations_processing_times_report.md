# Durations & Processing Times Report — fischertechnik_lab_C (run: lumpy-realistic-spider)

**Basis.** Service time = `start` → `complete` per activity instance (seconds). Fitted from the
**374 successful instances** across 37 cases / 21 activities. The 5 failed instances are excluded
from duration fitting and used only for failure probabilities. No window-edge censoring
(`initial_state.excluded_from_estimation` is empty). Fitting gate: parametric only if it passes
moment/tail gate + bootstrap KS (B=99); else empirical quantile table; else triangular for N < 10.
All numbers below are copied verbatim from `fit_activity_durations` (group_by=`activity`,
`include_failures=False`).

## 1. Per-activity service times (spec `activities`)

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | recommended | failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 44.0535 | 5.7679 | 0.1309 | 39.975 | 48.132 | triang(c=0.5, loc=39.975, scale=8.157) | 0.0 |
| /dm/drill | 4 | 27.9085 | 10.9352 | 0.3918 | 16.615 | 42.741 | triang(c=0.364541, loc=16.615, scale=26.126) | 0.0 |
| /dm/lower | 4 | 14.9395 | 0.2369 | 0.0159 | 14.74 | 15.209 | triang(c=0.350746, loc=14.74, scale=0.469) | 0.0 |
| /hbw/get_empty_bucket | 14 | 39.7212 | 4.5675 | 0.115 | 33.803 | 50.022 | empirical_quantiles | 0.0 |
| /hbw/store | 13 | 38.6098 | 3.5667 | 0.0924 | 31.506 | 42.413 | empirical_quantiles | 0.0 |
| /hbw/store_empty_bucket | 34 | 38.2312 | 3.6798 | 0.0963 | 31.7509 | 45.162 | uniform(loc=31.75091, scale=13.41109), KS p=0.72 | 0.0 |
| /hbw/unload | 35 | 39.3414 | 5.2059 | 0.1323 | 31.6242 | 52.347 | triang(c=0.207748, loc=30.758417, scale=22.924758), KS p=0.20 | **0.0541** |
| /hw/human_review | 17 | 42.5331 | 52.9832 | 1.2457 | 0.834 | 186.444 | empirical_quantiles | 0.0 |
| /mm/deburr | 19 | 18.1099 | 11.9525 | 0.66 | 14.756 | 67.428 | empirical_quantiles | 0.0 |
| /mm/drill | 8 | 14.9125 | 9.1715 | 0.615 | 6.163 | 33.741 | triang(c=0.354649, loc=6.163, scale=27.578) | 0.0 |
| /mm/mill | 11 | 9.8598 | 4.7806 | 0.4849 | 5.96 | 16.756 | empirical_quantiles | 0.0 |
| /mm/transport_from_to | 3 | 14.178 | 1.8674 | 0.1317 | 13.069 | 16.334 | triang(c=0.018989, loc=13.069, scale=3.265) | 0.0 |
| /ov/burn | 32 | 31.5192 | 6.2123 | 0.1971 | 22.318 | 43.131 | uniform(loc=22.318, scale=20.813), KS p=0.48 | 0.0 |
| /ov/temper | 8 | 53.6939 | 2.6623 | 0.0496 | 52.303 | 59.663 | triang(c=0.014878, loc=52.303, scale=7.36) | 0.0 |
| /pm/punch_gill | 4 | 27.3175 | 1.5742 | 0.0576 | 25.1 | 28.522 | triang(c=0.796028, loc=25.1, scale=3.422) | 0.0 |
| /pm/punch_recesses | 2 | 24.702 | 0.1216 | 0.0049 | 24.616 | 24.788 | triang(c=0.5, loc=24.616, scale=0.172) | 0.0 |
| /pm/punch_ribbing | 2 | 24.4285 | 0.309 | 0.0126 | 24.21 | 24.647 | triang(c=0.5, loc=24.21, scale=0.437) | 0.0 |
| /sm/sort | 13 | 13.2453 | 3.4167 | 0.258 | 9.943 | 23.178 | empirical_quantiles | 0.0 |
| /sm/transport | 19 | 20.3293 | 9.9607 | 0.49 | 15.507 | 60.303 | empirical_quantiles | 0.0 |
| /vgr/pick_up_and_transport | 101 | 38.6587 | 13.3651 | 0.3457 | 12.115 | 82.647 | lognorm(s=0.009713, loc=-1330.456869, scale=1369.050953), KS p=0.10 — **see per-resource split below** | **0.0288** |
| /wt/pick_up_and_transport | 29 | 31.6574 | 2.3659 | 0.0747 | 25.9219 | 35.959 | empirical_quantiles | 0.0 |

Parametric fits that passed the gate (N ≥ 30): /hbw/store_empty_bucket (uniform), /hbw/unload
(triang), /ov/burn (uniform), /vgr/pick_up_and_transport (lognorm, pooled). All other activities
fall back to the empirical quantile table (10 ≤ N < 30) or the bounded triangular(min, median, max)
(N < 10).

## 2. /vgr/pick_up_and_transport per-resource split (per extraction plan)

vgr_2 = first pick-up, vgr_1 = subsequent pick-ups. The two roles differ clearly in spread
(CV 0.11 vs 0.43), so per-resource durations are stored in `duration.resource_durations`
(pooled lognorm kept as top-level fallback):

| Resource | N | mean (s) | std (s) | CV | min (s) | max (s) | recommended |
|---|---|---|---|---|---|---|---|
| vgr_1 | 65 | 37.2945 | 16.2013 | 0.4344 | 12.115 | 82.647 | lognorm(s=0.141795, loc=-76.212534, scale=112.374844), KS p=0.07 |
| vgr_2 | 36 | 41.1218 | 4.5497 | 0.1106 | 30.6468 | 48.522 | triang(c=0.768757, loc=29.080455, scale=20.167035), KS p=0.19 |

## 3. Failure probabilities (scrap — case ends)

| Activity | failures / attempts | p | 95% CI (Clopper–Pearson) | on_failure |
|---|---|---|---|---|
| /hbw/unload | 2 / 37 | 0.0541 | [0.0066, 0.1819] | scrap |
| /vgr/pick_up_and_transport | 3 / 104 | 0.0288 | [0.0060, 0.0820] | scrap |

- /hbw/unload failures: 2 instances on hbw_2 (HTTP 401, "workpiece not found").
- /vgr failures: 3 instances, all on vgr_1 (HTTP 418). Modelled **per activity** (not
  resource-specific) per the context decision; the resource-specific rate would be
  3/68 = 0.0441 (95% CI [0.0092, 0.1236]) on vgr_1 and 0 on vgr_2.
- All other activities: 0 failures, `failure_probability = 0.0`, `on_failure = "retry"`.
- Small-count estimates: CIs are wide; treat as order-of-magnitude scrap rates.

## 4. Exclusions & data quality

- **5 failed instances** (2× /hbw/unload, 3× /vgr/pick_up_and_transport): excluded from duration
  fitting (`include_failures=False`); used only for failure probabilities.
- **0.03 s /hbw/unload outlier** (extraction plan §1.1): verified against the raw log — it is
  event 2322 (case WF_101_28), one of the **2 failed** /hbw/unload attempts (duration 0.031 s,
  `lifecycle:state=failure`, error "High Bay Warehouse does not contain any workpiece with the
  given business_key WF_101"; the other failed attempt is 0.047 s, event 2164). It is therefore
  already excluded from the success-duration fit (n = 35, min = 31.6242 s); **no additional
  removal was needed**.
- **/ov/burn**: fitted to observed durations (mean 31.52 s), **not** `planned_operation_time`
  (222 s) — the twin models actual behaviour per the extraction plan.
- **Flagged long values kept (real variability, not removed):** /hw/human_review max 186.444 s
  (CV 1.25 — human-paced), /mm/deburr max 67.428 s, /sm/transport max 60.303 s,
  /vgr/pick_up_and_transport max 82.647 s.
- **Waiting times** (e.g. /hbw/unload mean 465 s) are queueing effects of the priority/FIFO
  disciplines in `control_policies` — no separate extraction.

## 5. Small-count caveats

Activities with N < 10 use the triangular(min, median, max) fallback and are low-confidence
point estimates: /dm/cylindrical_drill (2), /pm/punch_recesses (2), /pm/punch_ribbing (2),
/mm/transport_from_to (3), /dm/drill (4), /dm/lower (4), /pm/punch_gill (4), /mm/drill (8),
/ov/temper (8). /wt/pick_up_and_transport (N=29) just misses the parametric gate and uses the
empirical quantile table.
