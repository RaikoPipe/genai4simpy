# Durations & Processing Times Report

**Project:** Fischertechnik Lab A
**Phase:** 4a — Duration & Processing Times Extraction
**Unit:** All durations in **seconds**

## Methodology

- **Duration computation:** `operation_end_time` − `time:timestamp` for events with `lifecycle:transition = 'start'` (actual service time, excluding queueing delay).
- **Excluded cases:** WF_104_21, WF_108_18, WF_109_16 (right-censored); WF_1107_17 (context-file exclusion).
- **Failure handling:** Failed attempts excluded from duration estimation. Retries (new event_id) included as fresh attempts.
- **Fitting gate:** Parametric fits require n ≥ 30 and must pass moment/tail gate + bootstrap KS test (B=99). Otherwise empirical_quantiles (n ≥ 10) or triang fallback (n < 10).

## Per-Activity Duration Summary

### Processing Activities (Pooled Across Resources)

| Activity | Resources | N | Mean | Std | CV | Min | Max | Recommended Distribution | Failure Rate |
|---|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | dm_2 | 2 | 25.39 | 2.37 | 0.09 | 23.71 | 27.07 | triang | 0.000 |
| /dm/lower | dm_2 | 2 | 15.24 | 0.11 | 0.01 | 15.16 | 15.32 | triang | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | 11 | 38.84 | 5.40 | 0.14 | 32.04 | 50.01 | empirical_quantiles | 0.000 |
| /hbw/store | hbw_1 | 3 | 38.69 | 3.47 | 0.09 | 35.44 | 42.34 | triang | 0.000 |
| /hbw/store_empty_bucket | hbw_2 | 11 | 39.97 | 3.50 | 0.09 | 34.18 | 45.90 | empirical_quantiles | **0.154** |
| /hbw/unload | hbw_2 | 13 | 40.99 | 6.58 | 0.16 | 33.80 | 53.55 | empirical_quantiles | 0.000 |
| /hw/human_review | hw_1 | 14 | 15.46 | 19.43 | 1.26 | 1.29 | 63.08 | empirical_quantiles | 0.000 |
| /mm/deburr | mm_1, mm_2 | 9 | 16.25 | 1.84 | 0.11 | 14.90 | 20.90 | triang | 0.000 |
| /mm/drill | mm_1, mm_2 | 4 | 15.78 | 6.78 | 0.43 | 6.15 | 22.06 | triang | 0.000 |
| /mm/mill | mm_1, mm_2 | 6 | 9.25 | 4.01 | 0.43 | 6.24 | 15.60 | triang | 0.000 |
| /mm/transport_from_to | mm_2 | 2 | 13.69 | 0.30 | 0.02 | 13.48 | 13.90 | triang | 0.000 |
| /ov/burn | ov_1, ov_2 | 12 | 30.82 | 7.13 | 0.23 | 21.44 | 43.07 | empirical_quantiles | 0.000 |
| /ov/temper | ov_1 | 5 | 53.47 | 1.13 | 0.02 | 52.57 | 55.19 | triang | 0.000 |
| /pm/punch_gill | pm_1 | 1 | 28.27 | 0.00 | — | 28.27 | 28.27 | constant | 0.000 |
| /pm/punch_recesses | pm_1 | 2 | 33.65 | 13.30 | 0.40 | 24.24 | 43.05 | triang | 0.000 |
| /pm/punch_ribbing | pm_1 | 2 | 36.82 | 5.79 | 0.16 | 32.73 | 40.91 | triang | 0.000 |
| /sm/sort | sm_1, sm_2 | 6 | 52.00 | 95.55 | 1.84 | 9.68 | 246.97 | triang | 0.000 |
| /sm/transport | sm_1, sm_2 | 9 | 20.40 | 3.18 | 0.16 | 15.69 | 25.23 | triang | 0.000 |

### Transport Activities (Extracted Per-Resource — Not Pooled)

| Activity | Resource | N | Mean | Std | CV | Min | Max | Recommended Distribution | Failure Rate |
|---|---|---|---|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | vgr_1 | 32 | 44.97 | 15.30 | 0.34 | 16.33 | 92.49 | **norm(μ=44.97, σ=15.06)** | **0.135** |
| /vgr/pick_up_and_transport | vgr_2 | 16 | 42.01 | 3.95 | 0.09 | 36.05 | 46.37 | empirical_quantiles | 0.000 |
| /wt/pick_up_and_transport | wt_1 | 8 | 30.18 | 2.63 | 0.09 | 26.00 | 35.60 | triang | 0.000 |
| /wt/pick_up_and_transport | wt_2 | 6 | 32.30 | 1.69 | 0.05 | 29.24 | 34.10 | triang | 0.000 |

## Distribution Fitting Details

### Parametric Fit That Passed All Gates

| Activity | Resource | N | Distribution | Params | KS Stat | p-value | AIC |
|---|---|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | vgr_1 | 32 | norm | μ=44.97, σ=15.06 | 0.120 | 0.22 | 268.37 |

This is the **only** activity with n ≥ 30 and a parametric fit passing the moment/tail gate + bootstrap KS test.

### Activities Using Empirical Quantiles (n ≥ 10, parametric fits not trusted)

| Activity | Resource | N | Mean | Std | Reason |
|---|---|---|---|---|---|
| /hbw/get_empty_bucket | hbw_1 | 11 | 38.84 | 5.40 | n < 30; no parametric fit trusted |
| /hbw/store_empty_bucket | hbw_2 | 11 | 39.97 | 3.50 | n < 30; no parametric fit trusted |
| /hbw/unload | hbw_2 | 13 | 40.99 | 6.58 | n < 30; no parametric fit trusted |
| /hw/human_review | hw_1 | 14 | 15.46 | 19.43 | n < 30; extreme CV (1.26) |
| /ov/burn | ov_1, ov_2 | 12 | 30.82 | 7.13 | n < 30; no parametric fit trusted |
| /vgr/pick_up_and_transport | vgr_2 | 16 | 42.01 | 3.95 | n < 30; no parametric fit trusted |

### Activities Using Triangular Fallback (n < 10)

| Activity | Resources | N | Mean | Min | Median | Max |
|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | dm_2 | 2 | 25.39 | 23.71 | 25.39 | 27.07 |
| /dm/lower | dm_2 | 2 | 15.24 | 15.16 | 15.24 | 15.32 |
| /hbw/store | hbw_1 | 3 | 38.69 | 35.44 | 38.27 | 42.34 |
| /mm/deburr | mm_1, mm_2 | 9 | 16.25 | 14.90 | 15.64 | 20.90 |
| /mm/drill | mm_1, mm_2 | 4 | 15.78 | 6.15 | 17.21 | 22.06 |
| /mm/mill | mm_1, mm_2 | 6 | 9.25 | 6.24 | 6.35 | 15.60 |
| /mm/transport_from_to | mm_2 | 2 | 13.69 | 13.48 | 13.69 | 13.90 |
| /ov/temper | ov_1 | 5 | 53.47 | 52.57 | 52.88 | 55.19 |
| /pm/punch_recesses | pm_1 | 2 | 33.65 | 24.24 | 33.65 | 43.05 |
| /pm/punch_ribbing | pm_1 | 2 | 36.82 | 32.73 | 36.82 | 40.91 |
| /sm/sort | sm_1, sm_2 | 6 | 52.00 | 9.68 | 14.91 | 246.97 |
| /sm/transport | sm_1, sm_2 | 9 | 20.40 | 15.69 | 20.99 | 25.23 |
| /vgr/pick_up_and_transport | vgr_2 | — | — | — | — | — |
| /wt/pick_up_and_transport | wt_1 | 8 | 30.18 | 26.00 | 29.99 | 35.60 |
| /wt/pick_up_and_transport | wt_2 | 6 | 32.30 | 29.24 | 32.30 | 34.10 |

### Constant (n = 1)

| Activity | Resource | N | Value |
|---|---|---|---|
| /pm/punch_gill | pm_1 | 1 | 28.27 s |

## Failure Rates

| Activity | Resource(s) | Total Attempts | Failures | Failure Probability |
|---|---|---|---|---|
| /hbw/store_empty_bucket | hbw_2 | 13 | 2 | 0.1538 |
| /vgr/pick_up_and_transport | vgr_1 | 37 | 5 | 0.1351 |
| All other activities | — | — | 0 | 0.0000 |

**Total failures observed:** 8 events (error codes 418 and 401). All treated as unified retry mechanism.

## Flagged Outliers (Retained — Not Removed)

Outliers detected using Tukey far fences (k=3) but **retained** as real process variability:

| Activity | Resource | Flagged Value(s) | Notes |
|---|---|---|---|
| /sm/sort | sm_2 | 246.97 s | Extreme duration; ~25× the sm_1 mean. Retained as real variability. |
| /sm/sort | sm_2 | 9.68 s | Very short duration. Retained as real variability. |
| /hw/human_review | hw_1 | 63.08 s | Long review time. Retained as real variability. |
| /hw/human_review | hw_1 | 1.29 s | Very short review. Retained as real variability. |
| /vgr/pick_up_and_transport | vgr_1 | 92.49 s | Long transport. Retained as real variability. |
| /vgr/pick_up_and_transport | vgr_1 | 16.33 s | Short transport. Retained as real variability. |

**No data-defect removals were performed.** All flagged values are retained as real process variability.

## Resource-Specific Notes

### /sm/sort — Extreme Variability Between Resources
- **sm_1 (n=4):** mean=13.84 s, std=2.55 s, CV=0.18 — consistent and fast.
- **sm_2 (n=2):** mean=128.32 s, std=167.79 s, CV=1.31 — extremely variable (9.68 s to 246.97 s).
- **Pooled (n=6):** mean=52.00 s, std=95.55 s, CV=1.84 — dominated by sm_2 outliers.
- **Assumption:** sm_1 and sm_2 are identical hardware. The extreme sm_2 values may reflect operator-dependent variability or equipment issues. The pooled triangular distribution captures the full range but has very high variance.

### /vgr/pick_up_and_transport — Different Roles, Different Distributions
- **vgr_1 (n=32):** norm(μ=44.97, σ=15.06), p_fail=0.135. Handles all subsequent transports after initial hbw_2 handoff. Higher variability due to diverse routing destinations.
- **vgr_2 (n=16):** empirical_quantiles, mean=42.01, std=3.95, p_fail=0.0. Handles first transport from hbw_2 only. Lower variability due to single route.
- **Not pooled** per extraction plan: different roles and different statistical profiles.

### /wt/pick_up_and_transport — Different Lines
- **wt_1 (n=8):** mean=30.18 s, std=2.63 s — line 1 transport.
- **wt_2 (n=6):** mean=32.30 s, std=1.69 s — line 2 transport.
- **Not pooled** per extraction plan: different line distances.

### /ov/burn — Pooled Across Ovens
- **ov_1 (n=8):** mean=28.60 s, std=6.63 s.
- **ov_2 (n=4):** mean=35.27 s, std=6.63 s.
- **Pooled (n=12):** mean=30.82 s, std=7.13 s.
- Identical hardware; pooled per extraction plan.

### /mm/drill — Pooled Across Machines
- **mm_1 (n=1):** 22.06 s (single observation, constant).
- **mm_2 (n=3):** mean=13.69 s, std=6.54 s.
- **Pooled (n=4):** mean=15.78 s, std=6.78 s.
- Similar machines; pooled per extraction plan despite sparse data.

## Data Quality Notes

1. **Extreme sparsity:** Many activities have n ≤ 3 observations. Distribution fits are unreliable; triangular or constant fallbacks used.
2. **No data-defect removals:** No outliers were removed. All flagged values retained as real process variability.
3. **Right-censored cases excluded:** WF_104_21, WF_108_18, WF_109_16, WF_1107_17 excluded from all estimation per initial_state specification.
4. **sm/sort anomaly:** The 246.97 s observation on sm_2 is ~25× the sm_1 mean. While retained, this warrants investigation at the modeling stage.

## Spec Section `activities` — Written

The spec section `activities` has been written with:
- 20 activity entries (including separate entries for vgr_1, vgr_2, wt_1, wt_2)
- Per-activity eligible resources, duration distributions, and failure probabilities
- All distributions sourced from `fit_activity_durations` with verified sample sizes
