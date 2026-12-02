# Activities — Service Time Distributions

Source: `fit_activity_durations` (group_by=activity, exclude failures, exclude censored cases WF_104_21, WF_108_18, WF_109_16).
Unit: **seconds**.

| Activity | Eligible Resources | N | Mean (s) | Std (s) | CV | Distribution | Params | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | dm_2 | 2 | 23.99 | 2.86 | 0.12 | triang | c=0.5, loc=21.969, scale=4.046 | 0.000 |
| /dm/lower | dm_2 | 2 | 14.01 | 0.19 | 0.01 | triang | c=0.5, loc=13.875, scale=0.266 | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | 11 | 37.06 | 5.04 | 0.14 | empirical_quantiles | (see quantile table) | 0.000 |
| /hbw/store | hbw_1 | 3 | 37.98 | 3.95 | 0.10 | triang | c=0.302, loc=34.641, scale=7.703 | 0.000 |
| /hbw/store_empty_bucket | hbw_2 | 12 | 39.17 | 3.85 | 0.10 | empirical_quantiles | (see quantile table) | 0.143 |
| /hbw/unload | hbw_2 | 14 | 39.35 | 5.80 | 0.15 | empirical_quantiles | (see quantile table) | 0.000 |
| /hw/human_review | hw_1 | 14 | 14.00 | 19.21 | 1.37 | empirical_quantiles | (see quantile table) | 0.000 |
| /mm/deburr | mm_1, mm_2 | 9 | 14.46 | — | — | triang | c=0.360, loc=14.046, scale=1.001 | 0.000 |
| /mm/drill | mm_1, mm_2 | 4 | 14.44 | — | — | triang | c=0.673, loc=5.281, scale=15.625 | 0.000 |
| /mm/mill | mm_1, mm_2 | 6 | 6.67 | — | — | triang | c=0.006, loc=5.047, scale=9.390 | 0.000 |
| /mm/transport_from_to | mm_2 | 2 | 12.87 | 0.39 | 0.03 | triang | c=0.5, loc=12.594, scale=0.547 | 0.000 |
| /ov/burn | ov_1, ov_2 | 12 | 29.58 | — | — | empirical_quantiles | (see quantile table) | 0.000 |
| /ov/temper | ov_1 | 5 | 51.54 | 0.06 | 0.00 | triang | c=0.592, loc=51.453, scale=0.157 | 0.000 |
| /pm/punch_gill | pm_1 | 1 | 27.48 | 0.00 | — | constant | value=27.484 | 0.000 |
| /pm/punch_recesses | pm_1 | 2 | 23.64 | 0.27 | 0.01 | triang | c=0.5, loc=23.453, scale=0.375 | 0.000 |
| /pm/punch_ribbing | pm_1 | 2 | 27.39 | 5.41 | 0.20 | triang | c=0.5, loc=23.562, scale=7.657 | 0.000 |
| /sm/sort | sm_1, sm_2 | 6 | 50.15 | — | — | triang | c=0.016, loc=8.360, scale=237.340 | 0.000 |
| /sm/transport | sm_1, sm_2 | 9 | 17.52 | — | — | triang | c=0.537, loc=14.390, scale=7.188 | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | 49 | 42.07 | — | — | empirical_quantiles | (see quantile table) | 0.093 |
| /wt/pick_up_and_transport | wt_1, wt_2 | 14 | 27.38 | — | — | empirical_quantiles | (see quantile table) | 0.000 |

## Resource-Specific Notes

### /vgr/pick_up_and_transport

Split by resource in the fitting analysis:

| Resource | N | Mean (s) | Std (s) | CV | Distribution | Params |
|---|---|---|---|---|---|---|
| vgr_1 | 32 | 42.64 | 15.81 | 0.37 | norm | loc=42.64, scale=15.56 |
| vgr_2 | 18 | 40.76 | 3.73 | 0.09 | empirical_quantiles | (see quantile table) |

vgr_1 (finishing area) has much higher variability than vgr_2 (initial processing). A single pooled empirical_quantiles distribution is used in the spec because variant definitions route each step to the correct resource.

### /sm/sort

| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| sm_1 | 4 | 11.70 | 2.28 | 0.20 |
| sm_2 | 2 | 127.03 | 167.82 | 1.32 |

Extreme difference: sm_2 has one very long observation (245.70s). Pooled triangular distribution is dominated by this outlier.

### /ov/burn

| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| ov_1 | 8 | 27.20 | 5.67 | 0.21 |
| ov_2 | 5 | 34.85 | 5.67 | 0.16 |

ov_2 is ~28% slower. Pooled due to small per-resource samples.

### /mm/mill

| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| mm_1 | 5 | 5.12 | 0.10 | 0.02 |
| mm_2 | 1 | 14.44 | 0.00 | — |

mm_1 is ~3× faster. Only 1 observation on mm_2; pooled.

### /wt/pick_up_and_transport

| Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|
| wt_1 | 8 | 26.09 | 0.18 | 0.01 |
| wt_2 | 6 | 29.09 | 0.16 | 0.01 |

Both resources show very low variability. Pooled empirical_quantiles adequate.

## Failure Probabilities

| Activity | Failure p | Source |
|---|---|---|
| /hbw/store_empty_bucket | 0.143 | 2 failures / 15 attempts |
| /vgr/pick_up_and_transport | 0.093 | 5 failures / 55 attempts (all on vgr_1) |
| All other activities | 0.000 | No observed failures |

## Fitting Methodology

- **Parametric gate:** moment match + tail match + bootstrap KS (B=99). Only used when n ≥ 30.
- **n ≥ 10 but < 30:** empirical_quantiles (inverse-CDF sampling from quantile table).
- **n < 10:** triangular(min, median, max) fallback.
- **n = 1:** constant.
- Only `/vgr/pick_up_and_transport` on `vgr_1` (n=32) passed the full parametric gate → norm(μ=42.64, σ=15.56).
