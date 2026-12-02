# Durations & Processing Times Report — Fischertechnik Lab A

## 1. Methodology

- **Duration computation**: `complete.timestamp − start.timestamp` for each activity instance (event_id) with both start and complete lifecycle transitions.
- **Grouping**: By activity name, pooling across identical resources (vgr_1/vgr_2, ov_1/ov_2, mm_1/mm_2, sm_1/sm_2, wt_1/wt_2, hbw_1/hbw_2).
- **Inclusion**: All complete activity instances from ALL 18 cases, including censored cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) where both start and complete transitions exist.
- **Exclusion**: Right-censored activity instances (missing complete transition) are excluded.
- **Distribution fitting**: Gate requires N ≥ 30 for parametric fits (moment/tail/bootstrap-KS). Activities with N < 30 use empirical quantile tables (N ≥ 10) or triangular fallbacks (N < 10). Constant for N = 1.
- **Failure rates**: Computed as failed attempts / total attempts per activity. HTTP 418 and 401 treated as unified retry mechanism.

## 2. Service Time Summary Table

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 25.39 | 2.37 | 0.09 | 23.71 | 27.07 | triang(min=23.71, median=25.39, max=27.07) | 0.000 |
| /dm/lower | 2 | 15.24 | 0.11 | 0.01 | 15.16 | 15.32 | triang(min=15.16, median=15.24, max=15.32) | 0.000 |
| /hbw/get_empty_bucket | 11 | 38.84 | 5.40 | 0.14 | 32.04 | 50.01 | empirical_quantiles | 0.000 |
| /hbw/store | 3 | 38.69 | 3.47 | 0.09 | 35.44 | 42.34 | triang(min=35.44, median=38.27, max=42.34) | 0.000 |
| /hbw/store_empty_bucket | 13 | 40.73 | 3.72 | 0.09 | 34.18 | 46.03 | empirical_quantiles | 0.133 |
| /hbw/unload | 16 | 41.18 | 6.02 | 0.15 | 33.80 | 53.55 | empirical_quantiles | 0.059 |
| /hw/human_review | 14 | 15.46 | 19.43 | 1.26 | 1.29 | 63.08 | empirical_quantiles | 0.000 |
| /mm/deburr | 9 | 16.25 | 1.84 | 0.11 | 14.90 | 20.90 | triang(min=14.90, median=15.62, max=20.90) | 0.000 |
| /mm/drill | 4 | 15.78 | 6.78 | 0.43 | 6.15 | 22.06 | triang(min=6.15, median=17.47, max=22.06) | 0.000 |
| /mm/mill | 6 | 9.25 | 4.01 | 0.43 | 6.24 | 15.60 | triang(min=6.24, median=7.24, max=15.60) | 0.000 |
| /mm/transport_from_to | 2 | 13.69 | 0.30 | 0.02 | 13.48 | 13.90 | triang(min=13.48, median=13.69, max=13.90) | 0.000 |
| /ov/burn | 13 | 31.35 | 7.09 | 0.23 | 21.44 | 43.07 | empirical_quantiles | 0.000 |
| /ov/temper | 5 | 53.47 | 1.13 | 0.02 | 52.57 | 55.19 | triang(min=52.57, median=52.88, max=55.19) | 0.000 |
| /pm/punch_gill | 1 | 28.27 | 0.00 | — | 28.27 | 28.27 | constant(28.27) | 0.000 |
| /pm/punch_recesses | 2 | 33.65 | 13.30 | 0.40 | 24.24 | 43.05 | triang(min=24.24, median=33.65, max=43.05) | 0.000 |
| /pm/punch_ribbing | 2 | 36.82 | 5.79 | 0.16 | 32.73 | 40.91 | triang(min=32.73, median=36.82, max=40.91) | 0.000 |
| /sm/sort | 6 | 52.00 | 95.55 | 1.84 | 9.68 | 246.97 | triang(min=9.68, median=14.91, max=246.97) | 0.000 |
| /sm/transport | 9 | 20.40 | 3.18 | 0.16 | 15.69 | 25.23 | triang(min=15.69, median=21.00, max=25.23) | 0.000 |
| /vgr/pick_up_and_transport | 50 | 43.85 | 12.48 | 0.28 | 16.33 | 92.49 | empirical_quantiles | 0.091 |
| /wt/pick_up_and_transport | 14 | 31.09 | 2.45 | 0.08 | 26.00 | 35.60 | empirical_quantiles | 0.000 |

**Total complete activity instances: 203**

## 3. Failure Rate Summary

| Activity | Total Attempts | Failures | Failure Probability | Failure Codes |
|---|---|---|---|---|
| /vgr/pick_up_and_transport | 55 | 5 | 0.091 | 418 |
| /hbw/store_empty_bucket | 15 | 2 | 0.133 | 418 |
| /hbw/unload | 17 | 1 | 0.059 | 401 |
| All other activities | — | 0 | 0.000 | — |

**Overall**: 8 failures across 203+ attempts. All failures are modeled as per-activity Bernoulli retry mechanisms.

### Failure Details by Resource
- `/vgr/pick_up_and_transport`: 5 failures, all on vgr_1 (37 attempts, 5 failures, p=0.135). vgr_2 had 0 failures (18 attempts).
- `/hbw/store_empty_bucket`: 2 failures on hbw_2 (15 attempts, p=0.133).
- `/hbw/unload`: 1 failure on hbw_2 (17 attempts, p=0.059).

## 4. Flagged Outliers (Retained)

Per policy, outliers are flagged but NOT removed unless a documented data defect exists.

| Activity | Value (s) | Reason Flagged | Action |
|---|---|---|---|
| /sm/sort (sm_2) | 246.97 | Extreme value; CV=1.84 for pooled /sm/sort. sm_2 has only 2 samples (9.68, 246.97). | Retained — possible real variability (e.g., jamming). Insufficient evidence for data defect. |
| /hw/human_review | 63.08 | High CV (1.26); max is 13× the median (4.67). | Retained — human review inherently variable. |
| /vgr/pick_up_and_transport | 92.49 | Max is 2.1× the mean (43.85). | Retained — transport variability (e.g., congestion, longer routes). |
| /mm/drill | 6.15 | Min is 0.39× the mean (15.78). | Retained — may reflect different workpiece sizes. |

## 5. Resource-Specific Observations

Resource-specific fitting was performed to check for pooling validity. Key findings:

| Activity | Resource | N | Mean (s) | Std (s) | Notes |
|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | vgr_1 | 32 | 44.97 | 15.30 | Higher variance; includes long transports and failures |
| /vgr/pick_up_and_transport | vgr_2 | 18 | 41.87 | 3.97 | Lower variance; shorter routes |
| /sm/sort | sm_1 | 4 | 13.84 | 2.55 | Normal range |
| /sm/sort | sm_2 | 2 | 128.32 | 167.79 | Extreme outlier (246.97s) |
| /ov/burn | ov_1 | 8 | 28.60 | 6.63 | Regular workpieces |
| /ov/burn | ov_2 | 5 | 35.76 | 5.85 | Maxi workpieces (WF_104, WF_108, WF_1106) |
| /mm/mill | mm_1 | 5 | 7.99 | 2.84 | — |
| /mm/mill | mm_2 | 1 | 15.60 | 0.00 | Single observation |
| /mm/drill | mm_1 | 1 | 22.06 | 0.00 | Single observation |
| /mm/drill | mm_2 | 3 | 13.69 | 6.54 | — |
| /sm/transport | sm_1 | 5 | 22.76 | 1.53 | — |
| /sm/transport | sm_2 | 4 | 17.44 | 1.71 | — |
| /wt/pick_up_and_transport | wt_1 | 8 | 30.18 | 2.63 | — |
| /wt/pick_up_and_transport | wt_2 | 6 | 32.30 | 1.69 | — |

**Pooling decisions**: Despite some resource-level differences (notably /ov/burn: ov_1 vs ov_2, and /vgr/pick_up_and_transport: vgr_1 vs vgr_2), pooling is maintained because:
1. Sample sizes per resource are too small for reliable separate distributions.
2. Differences may reflect workpiece variant effects (e.g., burn_workpiece_size at /ov/burn) rather than resource differences.
3. The extraction plan explicitly calls for pooling across identical hardware.

## 6. Distribution Fitting Notes

- **N ≥ 30**: Only `/vgr/pick_up_and_transport` (N=50) qualifies. No parametric fit passed the bootstrap KS gate; empirical quantiles used.
- **10 ≤ N < 30**: `/hbw/get_empty_bucket` (11), `/hbw/store_empty_bucket` (13), `/hbw/unload` (16), `/hw/human_review` (14), `/ov/burn` (13), `/wt/pick_up_and_transport` (14) — empirical quantile tables.
- **N < 10**: Triangular fallbacks using (min, median, max).
- **N = 1**: `/pm/punch_gill` — constant distribution.

## 7. Data Quality Notes

- **Small samples**: Most activities have N < 10. Distribution estimates carry high uncertainty.
- **/sm/sort**: The extreme value (246.97s) on sm_2 dominates the pooled statistics. This may represent a real operational event (e.g., sorting jam) or a data artifact. Retained per policy.
- **/hw/human_review**: Very high CV (1.26) reflects inherent human variability. Median (4.67s) is much lower than mean (15.46s), indicating right-skewed distribution.
- **/ov/burn**: Resource-level means differ (ov_1: 28.60s vs ov_2: 35.76s), likely reflecting workpiece size differences (regular vs maxi). Pooling is maintained; variant routing determines burn_workpiece_size deterministically.
