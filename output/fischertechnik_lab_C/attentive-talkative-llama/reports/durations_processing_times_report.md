# Durations & Processing Times Report — fischertechnik_lab_C (Phase 4)

**Data basis:** `eventlog_cleaned.parquet` — 1137 rows, 379 activity instances (3 lifecycle rows each), 37 cases, 21 activities, 15 resources (all capacity 1), window t0 = 2021-07-01T18:48:23Z, T = 5461.5 s. Outcomes: 374 success / 5 failure.

**Service-time definition (binding):** `operation_end_time − time:timestamp` computed on the `start` row of each instance (service start → service end). `complete_service_time` is **not** used (it includes queueing).

## 1. Data-quality exclusions (documented defects)

5 failure instances excluded as data errors — precondition-failure stubs, not real processing:

| Activity | Resource | Case | Service time | Cause |
|---|---|---|---|---|
| /hbw/unload | hbw_2 | WF_101_26 | 0.047 s | HTTP 401 |
| /hbw/unload | hbw_2 | WF_101_28 | 0.031 s | HTTP 401 |
| /vgr/pick_up_and_transport | vgr_1 | WF_104_17 | ~0 s (end=start) | HTTP 418 |
| /vgr/pick_up_and_transport | vgr_1 | WF_1107_13 | ~0 s (end=start) | HTTP 418 |
| /vgr/pick_up_and_transport | vgr_1 | WF_103_27 | ~0 s (end=start) | HTTP 418 |

No other removals. The 24 real early-exit cases' **completed** activities are included (genuine service times); no censored cases exist (`initial_state.excluded_from_estimation` is empty).

## 2. E1 — Service times per activity (n = 374 after exclusions)

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | Recommended distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| /ov/temper | 8 | 51.717 | 0.520 | 0.010 | 51.437 | 53.000 | triang (c=0.0704, loc=51.437, scale=1.563) | 0 |
| /dm/cylindrical_drill | 2 | 42.953 | 5.480 | 0.128 | 39.078 | 46.828 | triang (c=0.5, loc=39.078, scale=7.75) | 0 |
| /hw/human_review | 17 | 41.303 | 53.076 | 1.285 | 0.000 | 185.063 | empirical_quantiles (21-pt table) | 0 |
| /hbw/get_empty_bucket | 14 | 38.381 | 4.226 | 0.110 | 32.953 | 48.109 | empirical_quantiles | 0 |
| /hbw/unload | 35 | 38.249 | 5.220 | 0.136 | 31.593 | 51.200 | triang (c≈0, loc=31.593, scale=21.134) | **0.0541** (2/37) |
| /hbw/store | 13 | 37.200 | 3.437 | 0.092 | 30.734 | 40.188 | empirical_quantiles | 0 |
| /hbw/store_empty_bucket | 34 | 37.013 | 3.702 | 0.100 | 31.734 | 44.031 | uniform (loc=31.734, scale=12.297) | 0 |
| /vgr/pick_up_and_transport | 101 | 36.270 | 11.968 | 0.330 | 10.843 | 52.203 | triang (c=0.9767, loc=4.833, scale=47.717) | **0.0288** (3/104) |
| /ov/burn | 32 | 30.453 | 6.054 | 0.199 | 21.421 | 41.532 | uniform (pooled); **per-machine split** (see §4) | 0 |
| /wt/pick_up_and_transport | 29 | 27.715 | 1.692 | 0.061 | 25.812 | 29.531 | empirical_quantiles | 0 |
| /dm/drill | 4 | 27.129 | 10.935 | 0.403 | 15.812 | 41.954 | triang (c=0.3658, loc=15.812, scale=26.142) | 0 |
| /pm/punch_gill | 4 | 26.559 | 1.809 | 0.068 | 23.859 | 27.688 | triang (c=0.9102, loc=23.859, scale=3.829) | 0 |
| /pm/punch_recesses | 2 | 23.751 | 0.111 | 0.005 | 23.672 | 23.829 | triang (c=0.5, loc=23.672, scale=0.157) | 0 |
| /pm/punch_ribbing | 2 | 23.571 | 0.320 | 0.014 | 23.344 | 23.797 | triang (c=0.5, loc=23.344, scale=0.453) | 0 |
| /sm/transport | 19 | 18.920 | 9.821 | 0.519 | 14.219 | 58.328 | empirical_quantiles (pooled); **per-machine split** (see §4) | 0 |
| /mm/deburr | 19 | 17.053 | 11.998 | 0.704 | 13.843 | 66.562 | empirical_quantiles (pooled); **per-machine split** (see §4) | 0 |
| /dm/lower | 4 | 13.840 | 0.008 | 0.001 | 13.828 | 13.844 | triang (c=0.9688, loc=13.828, scale=0.016) | 0 |
| /mm/drill | 8 | 13.711 | 9.056 | 0.661 | 5.078 | 32.203 | triang (c=0.3566, loc=5.078, scale=27.125) | 0 |
| /mm/transport_from_to | 3 | 12.349 | 0.130 | 0.011 | 12.203 | 12.453 | triang (c=0.752, loc=12.203, scale=0.25) | 0 |
| /sm/sort | 13 | 11.775 | 3.347 | 0.284 | 8.578 | 21.266 | empirical_quantiles | 0 |
| /mm/mill | 11 | 8.713 | 4.451 | 0.511 | 5.078 | 14.453 | empirical_quantiles (pooled); **per-machine split** (see §4) | 0 |

Notes:
- **/ov/burn:** observed mean 30.45 s used (digital twin of actual behavior), NOT the planned 222 s.
- **/hw/human_review:** human-dependent, 0–185 s, CV 1.29. n=17 includes 2 genuine instant reviews (0.000 s, completed cases WF_1106_16 / WF_102_28) — kept, not defects. Empirical quantiles used; no narrow parametric fit forced.
- **Small samples (n < 5):** /dm/cylindrical_drill (2), /pm/punch_recesses (2), /pm/punch_ribbing (2), /mm/transport_from_to (3), /dm/drill (4), /dm/lower (4), /pm/punch_gill (4) — bounded triangular fallbacks (min/median/max); low confidence, do not over-parameterize.
- **Flagged outliers (KEPT, real variability):** /mm/deburr max 66.56 s (mm_1), /sm/transport max 58.33 s (sm_1), /hw/human_review max 185.06 s, /mm/drill min 5.08 s, /vgr min 10.84 s. No Tukey far-fence removals performed.
- **Failure probabilities:** 5 failures / 379 instances overall. /hbw/unload 2/37 = 0.0541; /vgr/pick_up_and_transport 3/104 = 0.0288; all other activities 0. `on_failure: retry` for all.

## 3. Fit quality

Parametric fits passed the moment/tail gate + bootstrap KS only for: /hbw/store_empty_bucket (uniform, KS p=0.26), /hbw/unload (triang, KS p=0.27). All other activities fell back to empirical quantile tables (n ≥ 10) or bounded triangular (n < 10) — the tables preserve observed mean, spread and range exactly.

## 4. Per-machine diagnostic (paired track classes, threshold: >20% relative mean difference)

| Activity | Machine A (mean s, n) | Machine B (mean s, n) | Rel. diff | Split? |
|---|---|---|---|---|
| /ov/burn | ov_1: 27.286 (14) | ov_2: 32.917 (18) | **+20.6%** | **YES** |
| /mm/deburr | mm_1: 18.076 (14) | mm_2: 14.188 (5) | **−21.5%** | **YES** |
| /mm/mill | mm_1: 5.518 (7) | mm_2: 14.305 (4) | **+159.1%** | **YES** |
| /sm/transport | sm_1: 23.625 (9) | sm_2: 14.686 (10) | **−37.8%** | **YES** |
| /mm/drill | mm_2 only: 13.711 (8) | — | — | n/a (single machine) |
| /mm/transport_from_to | mm_1: 12.391 (1) | mm_2: 12.328 (2) | −0.5% | no |
| /sm/sort | sm_1: 12.518 (6) | sm_2: 11.138 (7) | −11.0% | no |
| /wt/pick_up_and_transport | wt_1: 25.998 (14) | wt_2: 29.318 (15) | +12.8% | no |

**Spec encoding:** the four split activities keep their canonical name and pooled `duration` (fallback) and carry a `resource_durations` map with the per-machine distribution (verbatim from `fit_activity_durations` group_by=activity_resource):

- `/ov/burn`: ov_1 empirical_quantiles (mean 27.286, n=14); ov_2 empirical_quantiles (mean 32.917, n=18)
- `/mm/deburr`: mm_1 empirical_quantiles (mean 18.076, n=14, heavy right tail to 66.6 s); mm_2 triang (mean 14.188, n=5, near-constant)
- `/mm/mill`: mm_1 triang (mean 5.518, n=7); mm_2 triang (mean 14.305, n=4, near-constant)
- `/sm/transport`: sm_1 triang (mean 23.625, n=9, right-skewed to 58.3 s); sm_2 empirical_quantiles (mean 14.686, n=10, near-constant)

The simulator must use `resource_durations[resource]` when present.

## 5. E3 — Waiting times (scheduled → start), per activity × resource class

**Decision (confirmed):** these hand-off/transport delays are modelled as **EXPLICIT DELAYS** in the simulation, NOT folded into service times. Statistics below are for the simulation to consume.

| Activity | Resource class | N | mean (s) | std (s) | min (s) | median (s) | max (s) |
|---|---|---|---|---|---|---|---|
| /hbw/unload | hbw | 37 | 465.15 | 285.37 | 1.45 | 454.62 | 1041.96 |
| /vgr/pick_up_and_transport | vgr | 104 | 19.39 | 22.54 | 1.49 | 4.92 | 76.71 |
| /wt/pick_up_and_transport | wt | 29 | 6.50 | 5.93 | 3.87 | 4.59 | 30.45 |
| /mm/transport_from_to | mm | 3 | 6.12 | 2.62 | 4.57 | 4.65 | 9.15 |
| /pm/punch_recesses | pm | 2 | 5.46 | 2.72 | 3.54 | 5.46 | 7.38 |
| /ov/burn | ov | 32 | 5.00 | 0.81 | 3.81 | 4.82 | 7.10 |
| /ov/temper | ov | 8 | 4.86 | 0.76 | 3.85 | 4.76 | 6.20 |
| /mm/drill | mm | 8 | 4.72 | 0.54 | 4.04 | 4.70 | 5.51 |
| /mm/deburr | mm | 19 | 4.72 | 1.05 | 3.78 | 4.56 | 8.35 |
| /mm/mill | mm | 11 | 4.54 | 0.42 | 3.79 | 4.54 | 5.32 |
| /hbw/get_empty_bucket | hbw | 14 | 4.01 | 4.40 | 1.56 | 2.67 | 18.60 |
| /dm/cylindrical_drill | dm | 2 | 3.59 | 1.53 | 2.51 | 3.59 | 4.67 |
| /hbw/store_empty_bucket | hbw | 34 | 3.51 | 0.82 | 2.23 | 3.71 | 5.32 |
| /hbw/store | hbw | 13 | 3.39 | 0.77 | 2.34 | 3.34 | 4.93 |
| /dm/lower | dm | 4 | 3.22 | 0.96 | 2.26 | 3.05 | 4.53 |
| /hw/human_review | hw | 17 | 3.11 | 1.23 | 1.46 | 2.66 | 5.21 |
| /pm/punch_gill | pm | 4 | 2.62 | 1.36 | 1.52 | 2.27 | 4.42 |
| /sm/transport | sm | 19 | 2.49 | 1.06 | 1.48 | 2.40 | 5.85 |
| /dm/drill | dm | 4 | 2.49 | 0.67 | 1.53 | 2.73 | 2.96 |
| /sm/sort | sm | 13 | 2.43 | 1.36 | 1.46 | 2.23 | 6.51 |
| /pm/punch_ribbing | pm | 2 | 2.27 | 0.03 | 2.24 | 2.27 | 2.29 |

Per resource class (all activities): hbw 177.86 s (n=98, dominated by /hbw/unload release waits), vgr 19.39 s (n=104), wt 6.50 s (n=29), ov 4.97 s (n=40), mm 4.77 s (n=41), pm 3.24 s (n=8), hw 3.11 s (n=17), dm 3.00 s (n=10), sm 2.47 s (n=32). Overall: n=379, mean 53.34 s, median 4.32 s, max 1041.96 s; 100% of waits > 1 s, 21.4% > 10 s.

Interpretation: the dominant "extraneous" wait is the **release/burst gap at /hbw/unload** (mean 465 s — this is the arrival-process gap, already modelled by the bursty arrival stream, so it must NOT be double-counted as a delay). The remaining hand-off delays are small and tight: vgr ≈ 5 s median (tail to 77 s), wt ≈ 4.6 s, ov/mm ≈ 4.5–5 s, hbw (non-unload) ≈ 3.5 s, dm/hw/pm/sm ≈ 2.3–3.6 s. Recommended explicit delays: per-class constants near the medians above (vgr: median 4.92 s with occasional long tail; all others: median values), with the /hbw/unload wait supplied by the arrival process instead.

## 6. Deliverables

- Spec section `activities`: 21 activities, per-activity service-time distributions (parametric where the gate passed, else empirical quantiles / bounded triangular), failure probabilities, `on_failure: retry`; 4 activities carry `resource_durations` per-machine overrides.
- Spec section `assumptions`: definitions, exclusions, split rationale, small-sample caveats.
