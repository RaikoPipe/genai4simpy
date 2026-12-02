# Durations / Processing-Times Report — fischertechnik_lab_C

Run dir: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_C/tentacled-cryptic-lizard/`
Window: 2021-07-01 18:48:23 → 20:19:24 UTC (5461.5 s) · 37 cases · 379 activity instances · 21 activities

## 1. Method

- **Service time** = `operation_end_time − time:timestamp` on `start` rows only (379 values, 0 s – 185.06 s, none negative). Queueing is excluded by construction (start→end, not scheduled→complete).
- **Fitting sample**: 374 success-ending instances. The 5 failed instances are excluded from service-time fitting (see §4). Completed steps of the 19 success-ending incomplete cases and of the 4 scrap cases (before the failing step) are **kept** — they are complete start→end observations with no activity-level censoring.
- **Grouping**: per activity (21); per activity × resource for the 8 multi-resource activities (topology: two parallel lines + shared exchange point). **Collapse rule**: cells with n < 5 are pooled into the per-activity estimate and flagged (§3).
- **Fitting gate** (`fit_activity_durations`): parametric fit only if it passes the moment/tail gate and the bootstrap KS test; else empirical quantile table; else triangular (n < 10). `planned_operation_time` is **not** a fitting input anywhere.
- **Failure probabilities**: NOT re-derived — fixed at the variant level in spec `variants` (`early_exit_probability`: WF_101 0.5, WF_103 0.333, WF_1107 0.333, others 0). All activity-level `failure_probability` = 0.0 (see §5).

## 2. Per-activity service times (recommended distributions in spec `activities`)

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | Recommended | failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 42.953 | 5.480 | 0.128 | 39.078 | 46.828 | triang (fallback, n<10) | 0.0 |
| /dm/drill | 4 | 27.129 | 10.935 | 0.403 | 15.812 | 41.954 | triang (fallback, n<10) | 0.0 |
| /dm/lower | 4 | 13.840 | 0.008 | 0.001 | 13.828 | 13.844 | triang (fallback, n<10) | 0.0 |
| /hbw/get_empty_bucket | 14 | 38.381 | 4.226 | 0.110 | 32.953 | 48.109 | empirical_quantiles | 0.0 |
| /hbw/store | 13 | 37.200 | 3.437 | 0.092 | 30.734 | 40.188 | empirical_quantiles | 0.0 |
| /hbw/store_empty_bucket | 34 | 37.013 | 3.702 | 0.100 | 31.734 | 44.031 | uniform(loc 31.734, scale 12.297) | 0.0 |
| /hbw/unload | 35 | 38.249 | 5.220 | 0.136 | 31.593 | 51.200 | triang(c 1e-06, loc 31.593, scale 21.134) | 0.0 |
| /hw/human_review | 15 | 46.810 | 54.253 | 1.159 | 0.328 | 185.063 | empirical_quantiles | 0.0 |
| /mm/deburr | 19 | 17.053 | 11.998 | 0.704 | 13.843 | 66.562 | empirical_quantiles | 0.0 |
| /mm/drill | 8 | 13.711 | 9.056 | 0.661 | 5.078 | 32.203 | triang (fallback, n<10) | 0.0 |
| /mm/mill | 11 | 8.713 | 4.451 | 0.511 | 5.078 | 14.453 | empirical_quantiles | 0.0 |
| /mm/transport_from_to | 3 | 12.349 | 0.130 | 0.011 | 12.203 | 12.453 | triang (fallback, n<10) | 0.0 |
| /ov/burn | 32 | 30.453 | 6.054 | 0.199 | 21.421 | 41.532 | uniform(loc 21.421, scale 20.111) | 0.0 |
| /ov/temper | 8 | 51.717 | 0.520 | 0.010 | 51.437 | 53.000 | triang (fallback, n<10) | 0.0 |
| /pm/punch_gill | 4 | 26.559 | 1.809 | 0.068 | 23.859 | 27.688 | triang (fallback, n<10) | 0.0 |
| /pm/punch_recesses | 2 | 23.751 | 0.111 | 0.005 | 23.672 | 23.829 | triang (fallback, n<10) | 0.0 |
| /pm/punch_ribbing | 2 | 23.571 | 0.320 | 0.014 | 23.344 | 23.797 | triang (fallback, n<10) | 0.0 |
| /sm/sort | 13 | 11.775 | 3.347 | 0.284 | 8.578 | 21.266 | empirical_quantiles | 0.0 |
| /sm/transport | 19 | 18.920 | 9.821 | 0.519 | 14.219 | 58.328 | empirical_quantiles | 0.0 |
| /vgr/pick_up_and_transport | 101 | 36.270 | 11.968 | 0.330 | 10.843 | 52.203 | triang (fallback, n<10) | 0.0 |
| /wt/pick_up_and_transport | 29 | 27.715 | 1.692 | 0.061 | 25.812 | 29.531 | empirical_quantiles | 0.0 |

Notes:
- **/ov/burn**: fitted to **observed** durations only (mean 30.45 s, n=32) — NOT the planned 222 s (digital twin of actual behavior).
- **/hw/human_review**: n=15 (2 zero-duration artifacts excluded, §4); highly variable (CV 1.16, 0.33 s – 185 s) — human-paced, kept as empirical quantiles.
- **/mm/mill** pooled table is a ~7:4 mixture of two modes: mm_1 ≈ 5.5 s (n=7) and mm_2 ≈ 14.3 s (n=4, collapsed).
- **/vgr/pick_up_and_transport** is bimodal on vgr_1 (short ~11–26 s + long ~38–52 s) and tight on vgr_2 (~30–46 s); the pooled triangular keeps the observed mean/spread.

## 3. Per activity × resource (8 multi-resource activities)

| Activity | Resource | N | mean (s) | std (s) | min (s) | max (s) | Flag |
|---|---|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | vgr_1 | 65 | 34.228 | 14.227 | 10.843 | 52.203 | bimodal |
| /vgr/pick_up_and_transport | vgr_2 | 36 | 39.958 | 4.176 | 30.484 | 46.375 | |
| /ov/burn | ov_1 | 14 | 27.286 | 5.539 | 21.421 | 36.782 | |
| /ov/burn | ov_2 | 18 | 32.917 | 5.357 | 26.437 | 41.532 | |
| /mm/mill | mm_1 | 7 | 5.518 | 0.483 | 5.078 | 6.312 | |
| /mm/mill | mm_2 | 4 | 14.305 | 0.206 | 14.016 | 14.453 | **COLLAPSED (n<5)** |
| /mm/deburr | mm_1 | 14 | 18.076 | 13.966 | 13.843 | 66.562 | outlier kept |
| /mm/deburr | mm_2 | 5 | 14.188 | 0.087 | 14.093 | 14.266 | |
| /mm/transport_from_to | mm_1 | 1 | 12.391 | – | 12.391 | 12.391 | **COLLAPSED (n<5)** |
| /mm/transport_from_to | mm_2 | 2 | 12.328 | 0.177 | 12.203 | 12.453 | **COLLAPSED (n<5)** |
| /wt/pick_up_and_transport | wt_1 | 14 | 25.998 | 0.082 | 25.812 | 26.141 | |
| /wt/pick_up_and_transport | wt_2 | 15 | 29.318 | 0.127 | 29.094 | 29.531 | |
| /sm/sort | sm_1 | 6 | 12.518 | 0.981 | 10.781 | 13.422 | |
| /sm/sort | sm_2 | 7 | 11.138 | 4.536 | 8.578 | 21.266 | |
| /sm/transport | sm_1 | 9 | 23.625 | 13.025 | 18.922 | 58.328 | outlier kept |
| /sm/transport | sm_2 | 10 | 14.686 | 0.266 | 14.219 | 14.969 | |

Resources clearly differ (e.g. /wt wt_1 26.0 s vs wt_2 29.3 s; /ov/burn ov_1 27.3 s vs ov_2 32.9 s; /mm/mill 5.5 s vs 14.3 s; /sm/transport 23.6 s vs 14.7 s), but the spec `activities` schema carries one duration per activity, so the **pooled per-activity distribution is used** and the per-resource means are recorded in spec `assumptions` for a future per-resource refinement.

## 4. Exclusions and data-quality handling

**Excluded from service-time fitting (5 failed instances, terminal scraps — captured by variant early-exit probabilities):**

| Case | Activity | Resource | dur (s) | Reason |
|---|---|---|---|---|
| WF_101_26 | /hbw/unload | hbw_2 | 0.047 | "workpiece not in HBW" (missing workpiece) |
| WF_101_28 | /hbw/unload | hbw_2 | 0.031 | "workpiece not in HBW" — the documented 0.03 s data error |
| WF_103_27 | /vgr/pick_up_and_transport | vgr_1 | 48.453 | NFC mismatch |
| WF_1107_13 | /vgr/pick_up_and_transport | vgr_1 | 50.094 | NFC mismatch |
| WF_104_17 | /vgr/pick_up_and_transport | vgr_1 | 20.891 | NFC mismatch (transient — case continued to step 15) |

**Data-defect removals (documented):**
- The 0.031 s `/hbw/unload` (WF_101_28) is a data error (failed unload, no workpiece) — excluded together with the other failed instances above.
- 2 zero-duration `/hw/human_review` instances (WF_1106_16, WF_102_28; start-row `operation_end_time` == start timestamp = 0.000 s while the complete row is ~1.3 s later) are timestamp artifacts — excluded by the fitter (n=15 used).

**Flagged outliers (Tukey far fence k=3) — KEPT, real variability:**
- /mm/deburr: 66.562 s (mm_1)
- /sm/transport: 58.328 s (sm_1)
- /ov/temper: 53.000 s (borderline, mm… ov_1)

No other removals were made; long service times are genuine variability the simulation must reproduce.

## 5. Failure / scrap probabilities (reference only — not re-derived)

Fixed in spec `variants` per the context-file decision (only failure-ending cases are real scrap; the 19 success-ending incomplete cases are missing data):

| Variant | early_exit_probability | After |
|---|---|---|
| WF_101 | 0.5 (2/4) | /hbw/unload |
| WF_103 | 0.333 (1/3) | /vgr/pick_up_and_transport |
| WF_1107 | 0.333 (1/3) | /vgr/pick_up_and_transport |
| all others | 0 | – |

All activity-level `failure_probability` = 0.0: the 5 failed instances are terminal scraps modeled at the variant level; a non-zero activity-level failure with `on_failure=retry` would double-count them and mis-model terminal scraps as retries. The single transient /vgr failure (WF_104_17) is 1/104 and not modeled.

## 6. Assumptions carried into spec `assumptions`

1. Service time = start→end on `start` rows; fitted on 374 success-ending instances; 5 failed instances excluded; completed steps of incomplete/scrap cases kept.
2. Per-resource means for the 8 multi-resource activities recorded (pooled distribution used in spec; n<5 cells collapsed and flagged).
3. 2 zero-duration /hw/human_review artifacts excluded (n=15).
4. /ov/burn fitted to observed durations (30.45 s), not planned 222 s.
5. Activity-level failure p = 0.0; failures modeled at variant level.
