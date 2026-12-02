# Durations & Processing Times Report — fischertechnik_lab_A

Run dir: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_A/liberal-cuddly-mink`
Window: 2021-07-06 15:08:27.91 → 16:01:31.12 UTC (T = 3183.2 s).

## 1. Method

- **Duration rule (confirmed plan):** `duration = operation_end_time − time:timestamp` of the `start` row of each event_id (one event_id = one attempt). `complete_service_time` (includes queueing) and `planned_operation_time` were reference-only and never used for fitting.
- **Sample:** the **184 successful completions** (192 instances − 8 failed attempts). The 8 failed attempts (7× HTTP 418 precondition, 1× HTTP 401 auth) are **excluded from service-time fitting** and used only for per-activity failure rates.
- **Censored cases included:** the 12 interior-incomplete and 3 right-censored cases (incl. the 4 named cases WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are **included** in the service-time and failure-rate samples — every observed instance has a complete start→end pair (0 missing end times). Censoring affects case-level routing only.
- **Grouping:** per activity (20 groups). The only activity run on two same-class machines is `/vgr/pick_up_and_transport` (vgr_1/vgr_2), pooled per the confirmed plan (role-based routing, not resource-specific behaviour). No pooling across different activities.
- **Fitting gate:** parametric family only if it passes moment/tail gate + bootstrap KS; else empirical quantile table; else bounded triangular fallback for n < 10 (tool: `fit_activity_durations`, group_by=activity).
- **Outlier policy:** outliers detected and reported but **kept** (real variability). No data-defect removals were made.

## 2. Per-activity service times (n = 184 successful completions)

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | recommended | failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 23.992 | 2.861 | 0.119 | 21.969 | 26.015 | triang (fallback) | 0.0 |
| /dm/lower | 2 | 14.008 | 0.188 | 0.013 | 13.875 | 14.141 | triang (fallback) | 0.0 |
| /hbw/get_empty_bucket | 11 | 37.062 | 5.038 | 0.136 | 30.797 | 48.594 | empirical_quantiles | 0.0 |
| /hbw/store | 3 | 37.985 | 3.951 | 0.104 | 34.641 | 42.344 | triang (fallback) | 0.0 |
| /hbw/store_empty_bucket | 13 | 39.429 | 3.852 | 0.098 | 32.641 | 44.867 | empirical_quantiles | **0.1333** (2/15) |
| /hbw/unload | 16 | 39.292 | 5.798 | 0.148 | 32.735 | 52.248 | empirical_quantiles | **0.0588** (1/17) |
| /hw/human_review | 14 | 13.996 | 19.210 | 1.373 | 0.438 | 62.250 | empirical_quantiles | 0.0 |
| /mm/deburr | 9 | 14.463 | 0.361 | 0.025 | 14.046 | 15.047 | triang (fallback) | 0.0 |
| /mm/drill | 4 | 14.441 | 6.570 | 0.455 | 5.281 | 20.906 | triang (fallback) | 0.0 |
| /mm/mill | 6 | 6.672 | 3.805 | 0.570 | 5.047 | 14.437 | triang (fallback) | 0.0 |
| /mm/transport_from_to | 2 | 12.868 | 0.387 | 0.030 | 12.594 | 13.141 | triang (fallback) | 0.0 |
| /ov/burn | 13 | 30.145 | 6.665 | 0.221 | 21.422 | 41.782 | empirical_quantiles | 0.0 |
| /ov/temper | 5 | 51.537 | 0.056 | 0.001 | 51.453 | 51.610 | triang (fallback) | 0.0 |
| /pm/punch_gill | 1 | 27.484 | 0.0 | — | 27.484 | 27.484 | constant (fallback) | 0.0 |
| /pm/punch_recesses | 2 | 23.641 | 0.265 | 0.011 | 23.453 | 23.828 | triang (fallback) | 0.0 |
| /pm/punch_ribbing | 2 | 27.391 | 5.414 | 0.198 | 23.562 | 31.219 | triang (fallback) | 0.0 |
| /sm/sort | 6 | 50.146 | 95.827 | 1.911 | 8.360 | 245.700 | triang (fallback) | 0.0 |
| /sm/transport | 9 | 17.523 | 3.011 | 0.172 | 14.390 | 21.578 | triang (fallback) | 0.0 |
| /vgr/pick_up_and_transport | 50 | 41.965 | 12.795 | 0.305 | 13.109 | 88.375 | empirical_quantiles | **0.0909** (5/55) |
| /wt/pick_up_and_transport | 14 | 27.377 | 1.546 | 0.057 | 25.906 | 29.235 | empirical_quantiles | 0.0 |

All distributions were written to spec section `activities` verbatim from `fit_activity_durations` (source recorded on each entry). No parametric family passed the gate for any group: n < 30 for 19 groups, and for `/vgr/pick_up_and_transport` (n = 50) norm/lognorm/gamma all failed the bootstrap KS test (p = 0.01) — hence empirical quantile tables for the 7 larger groups and bounded triangular/constant fallbacks for the 13 small groups.

## 3. Failure probabilities (8 failed attempts, unified retry mechanism)

HTTP 418 (precondition) and HTTP 401 (auth) are modelled as **one unified retryable failure**: a single per-activity failure probability drives a retry loop (`on_failure: "retry"`); no case is lost.

| Activity | attempts | failures | p_fail |
|---|---|---|---|
| /hbw/store_empty_bucket | 15 | 2 | 0.1333 |
| /hbw/unload | 17 | 1 | 0.0588 |
| /vgr/pick_up_and_transport | 55 | 5 | 0.0909 |
| all other 17 activities | 105 | 0 | 0.0 |

Failure context: the 5 vgr failures are 418s on the warehouse-return leg (light-barrier/NFC precondition at hbw_1); the 2 store_empty_bucket failures are 418s (hbw_2 not ready); the 1 unload failure is a 401 (workpiece not found in HBW, case WF_108_18 — its retry is not observed, consistent with window truncation).

## 4. VGR pooling check (vgr_1 vs vgr_2)

| resource | n | mean (s) | std (s) | min (s) | max (s) |
|---|---|---|---|---|---|
| vgr_1 | 32 | 47.80 | 14.67 | 16.33 | 92.49 |
| vgr_2 | 18 | 43.51 | 2.72 | 38.17 | 46.99 |

Pooled per the confirmed plan (role-based routing: vgr_2 = first transport of each case, vgr_1 = subsequent). The vgr_2 sample is tightly bounded (38.2–47.0 s) while vgr_1 spans 16.3–92.5 s; the pooled empirical quantile table (n = 50) is used. Noted in spec `assumptions`.

## 5. Flagged outliers (KEPT — real variability, no removals)

- **/sm/sort, 245.7 s** (WF_108_17, sm_2) — ~10× the other five observations (8.4–15.5 s). Kept: no documented data defect; the empirical spread is preserved by the bounded triang fallback.
- **/hw/human_review, 62.25 s** (WF_101_30) — next-longest is 48.85 s; the group is highly variable (CV 1.37, median 3.75 s). Kept; empirical quantile table preserves the heavy tail.
- **/vgr/pick_up_and_transport, 88.375 s** — longest of 50; kept in the quantile table.
- No values were removed: no data-quality defect (sensor glitch, negative/zero duration, etc.) was found — 0 negative, 0 zero durations across all 192 instances.

## 6. Sparse groups (n < 5) — flagged for the distribution-fitting agent

| Activity | n | note |
|---|---|---|
| /pm/punch_gill | 1 | single observation → constant 27.484 s |
| /dm/cylindrical_drill | 2 | triang(min, median, max) |
| /dm/lower | 2 | near-deterministic (CV 0.013) |
| /mm/transport_from_to | 2 | near-deterministic (CV 0.030) |
| /pm/punch_recesses | 2 | near-deterministic (CV 0.011) |
| /pm/punch_ribbing | 2 | triang |
| /hbw/store | 3 | triang |
| /mm/drill | 4 | wide spread (CV 0.455), triang |

## 7. Context-dependent parameters (not used as duration covariates)

- `workpiece_size` is **categorical at /ov/burn** (regular/large/middle/maxi; deterministic per variant) and **numeric at drill steps** (/mm/drill: 30/40; /dm/cylindrical_drill: 50/60). Burn durations are fitted pooled across ov_1/ov_2 and variants; no covariate split was made (confirmed plan §2.4: kept as potential covariate, no separate extraction).

## 8. Deviations from the draft

`draft_activities_spec` initially excluded the 4 censored cases from fitting (e.g. /hbw/unload n = 13, p_fail 0.0). This contradicted the confirmed extraction plan (§2.1: censored cases INCLUDED; every observed instance has a complete start→end pair) and the existing spec assumption that the 4 named cases "are retained for arrival and service-time estimation". The spec `activities` section was therefore rewritten verbatim from `fit_activity_durations` (no case exclusion): 184 service-time samples, failure rates over all attempts (2/15, 1/17, 5/55). Override logged with justification (context_file).
