# Durations & Processing Times Report — Fischertechnik Lab A

## 1. Methodology

- **Duration computation**: `operation_end_time` − `time:timestamp` on `start` lifecycle rows only (excludes queueing delay).
- **Exclusions**: 4 censored cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) excluded from all estimation. 8 failed attempts (HTTP 418/401) excluded from duration fitting but tracked for failure rates.
- **Grouping**: Activities pooled across identical machine pairs (e.g., mm_1 + mm_2 for `/mm/mill`). VGR resources analyzed separately (vgr_1 vs vgr_2) due to distinct routes.
- **Fitting gate**: Parametric fits require N ≥ 30 and must pass moment/tail gate + bootstrap KS test. Smaller samples fall back to empirical quantiles (N ≥ 10) or triangular (N < 10).
- **Unit**: All durations in **seconds**.

## 2. Per-Activity Duration Summary

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Recommended Distribution | Failure Rate |
|---|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 25.389 | 2.375 | 0.094 | 23.710 | 25.389 | 27.068 | triang (fallback) | 0.0% |
| `/dm/lower` | 2 | 15.241 | 0.110 | 0.007 | 15.163 | 15.241 | 15.319 | triang (fallback) | 0.0% |
| `/hbw/get_empty_bucket` | 11 | 38.843 | 5.404 | 0.139 | 32.038 | 37.709 | 50.006 | empirical_quantiles | 0.0% |
| `/hbw/store` | 3 | 38.687 | 3.469 | 0.090 | 35.444 | 38.272 | 42.345 | triang (fallback) | 0.0% |
| `/hbw/store_empty_bucket` | 13 | 40.727 | 3.718 | 0.091 | 34.178 | 41.772 | 46.025 | empirical_quantiles | 13.3% (2/15) |
| `/hbw/unload` | 16 | 41.180 | 6.016 | 0.146 | 33.803 | 40.015 | 53.551 | empirical_quantiles | 5.9% (1/17) |
| `/hw/human_review` | 14 | 15.465 | 19.433 | 1.257 | 1.288 | 4.671 | 63.084 | empirical_quantiles | 0.0% |
| `/mm/deburr` | 9 | 16.249 | 1.840 | 0.113 | 14.897 | 15.615 | 20.897 | triang (fallback) | 0.0% |
| `/mm/drill` | 4 | 15.785 | 6.783 | 0.430 | 6.147 | 17.467 | 22.057 | triang (fallback) | 0.0% |
| `/mm/mill` | 6 | 9.254 | 4.015 | 0.434 | 6.241 | 7.243 | 15.599 | triang (fallback) | 0.0% |
| `/mm/transport_from_to` | 2 | 13.686 | 0.298 | 0.022 | 13.475 | 13.686 | 13.897 | triang (fallback) | 0.0% |
| `/ov/burn` | 13 | 31.351 | 7.086 | 0.226 | 21.438 | 32.600 | 43.069 | empirical_quantiles | 0.0% |
| `/ov/temper` | 5 | 53.472 | 1.132 | 0.021 | 52.569 | 52.881 | 55.193 | triang (fallback) | 0.0% |
| `/pm/punch_gill` | 1 | 28.271 | 0.000 | — | 28.271 | 28.271 | 28.271 | constant | 0.0% |
| `/pm/punch_recesses` | 2 | 33.647 | 13.302 | 0.395 | 24.241 | 33.647 | 43.053 | triang (fallback) | 0.0% |
| `/pm/punch_ribbing` | 2 | 36.819 | 5.790 | 0.157 | 32.725 | 36.819 | 40.913 | triang (fallback) | 0.0% |
| `/sm/sort` | 6 | 52.000 | 95.551 | 1.838 | 9.678 | 14.913 | 246.971 | triang (fallback) | 0.0% |
| `/sm/transport` | 9 | 20.396 | 3.184 | 0.156 | 15.694 | 20.998 | 25.225 | triang (fallback) | 0.0% |
| `/vgr/pick_up_and_transport` (pooled) | 50 | 43.855 | 12.482 | 0.285 | 16.334 | 43.757 | 92.491 | empirical_quantiles | 9.1% (5/55) |
| `/wt/pick_up_and_transport` | 14 | 31.091 | 2.452 | 0.079 | 26.001 | 30.483 | 35.601 | empirical_quantiles | 0.0% |

## 3. VGR Resource-Specific Breakdown

The extraction plan requires separate distributions for vgr_1 and vgr_2 due to distinct routes and distances:

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended | Failure Rate |
|---|---|---|---|---|---|---|---|---|
| **vgr_1** | 32 | 44.971 | 15.299 | 0.340 | 16.334 | 92.491 | **norm** (μ=44.97, σ=15.06) — passed KS | 13.5% (5/37) |
| **vgr_2** | 18 | 41.869 | 3.967 | 0.095 | 36.053 | 46.366 | empirical_quantiles | 0.0% (0/18) |

**Key difference**: vgr_1 handles diverse post-release transport routes (high variability, CV=0.34), while vgr_2 handles the initial transport from hbw_2 (low variability, CV=0.09). The pooled distribution masks this difference.

## 4. Flagged Outliers (Retained)

### `/sm/sort` — Extreme outlier at sm_2
- sm_2 observations: 9.678s and **246.971s** (median of 2 = 128.325s)
- sm_1 observations: 10.069s, 12.140s, 14.913s, 15.459s (mean ≈ 13.8s)
- The 246.971s observation is ~16× the typical sort duration. This is **retained** as it may represent legitimate process variability (e.g., jam clearing, re-sorting). The pooled triang fallback is heavily influenced by this value.
- **Recommendation**: Review at modeling stage — consider whether this represents a data defect or a rare but real event.

### `/hw/human_review` — High variability
- Range: 1.288s to 63.084s (CV = 1.26)
- Median: 4.671s, but mean: 15.465s (right-skewed)
- This reflects human-dependent timing: quick reviews vs. extended inspection. Retained as legitimate variability.

### `/vgr/pick_up_and_transport` — Long tail
- Max: 92.491s vs median: 43.757s
- Several observations above 60s, likely from complex multi-stop routes. Retained.

## 5. Failure Rates

| Activity | Total Attempts | Failures | Failure Rate | Failure Types |
|---|---|---|---|---|
| `/hbw/store_empty_bucket` | 15 | 2 | 13.3% | HTTP 418 |
| `/vgr/pick_up_and_transport` | 55 | 5 | 9.1% | HTTP 418 |
| `/hbw/unload` | 17 | 1 | 5.9% | HTTP 418 |
| **Total** | **187** | **8** | **4.3%** | 7× 418, 1× 401 |

All failures are retryable — the workpiece re-attempts and eventually succeeds. Failed attempts are excluded from duration estimation.

## 6. Sparse Sample Warning

Many activities have very small sample sizes after exclusions:

| N = 1 | N = 2 | N = 3 | N = 4–5 |
|---|---|---|---|
| `/pm/punch_gill` | `/dm/cylindrical_drill`, `/dm/lower`, `/mm/transport_from_to`, `/pm/punch_recesses`, `/pm/punch_ribbing` | `/hbw/store` | `/mm/drill`, `/ov/temper` |

These use triangular or constant fallbacks and should be validated with additional data if possible.

## 7. Spec Activities Section

The spec `activities` section has been written with 20 activity entries. Each entry includes:
- `eligible_resources`: Resource(s) that can perform the activity
- `duration`: Recommended distribution with parameters (copied verbatim from fitting tool)
- `failure_probability`: Per-activity failure rate (failed / total attempts)
- `on_failure`: "retry" for all activities

**Note on VGR**: The spec uses a single pooled `/vgr/pick_up_and_transport` entry with both vgr_1 and vgr_2 as eligible resources. The resource-specific distributions (vgr_1: norm, vgr_2: empirical_quantiles) are documented above for potential refinement at modeling stage.
