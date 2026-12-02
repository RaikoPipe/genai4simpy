# Service Time Parameters (Activities)

All durations in **seconds**. Service time = `operation_end_time` − `time:timestamp` (start row), linked by `identifier:id`.

## Single-Resource Activities

### /dm/cylindrical_drill (dm_2)
| Stat | Value |
|---|---|
| N | 2 |
| Mean | 42.95 |
| Std | 5.48 |
| CV | 0.13 |
| Min | 39.08 |
| Median | 42.95 |
| Max | 46.83 |
| Distribution | triang(c=0.5, loc=39.078, scale=7.75) |
| Failure p | 0.000 |
| Note | Very small sample; triangular fallback |

### /dm/drill (dm_2)
| Stat | Value |
|---|---|
| N | 4 |
| Mean | 27.13 |
| Std | 10.93 |
| CV | 0.40 |
| Min | 15.81 |
| Median | 25.38 |
| Max | 41.95 |
| Distribution | triang(c=0.366, loc=15.812, scale=26.142) |
| Failure p | 0.000 |
| Note | Small sample; triangular fallback |

### /dm/lower (dm_2)
| Stat | Value |
|---|---|
| N | 4 |
| Mean | 13.84 |
| Std | 0.01 |
| CV | 0.001 |
| Min | 13.83 |
| Median | 13.84 |
| Max | 13.84 |
| Distribution | triang(c=0.969, loc=13.828, scale=0.016) |
| Failure p | 0.000 |
| Note | Near-constant; small sample |

### /hbw/get_empty_bucket (hbw_1)
| Stat | Value |
|---|---|
| N | 14 |
| Mean | 38.38 |
| Std | 4.23 |
| CV | 0.11 |
| Min | 32.95 |
| Median | 36.73 |
| Max | 48.11 |
| Distribution | empirical_quantiles (21-point table) |
| Failure p | 0.000 |

### /hbw/store (hbw_1)
| Stat | Value |
|---|---|
| N | 13 |
| Mean | 37.20 |
| Std | 3.44 |
| CV | 0.09 |
| Min | 30.73 |
| Median | 39.30 |
| Max | 40.19 |
| Distribution | empirical_quantiles (21-point table) |
| Failure p | 0.000 |

### /hbw/store_empty_bucket (hbw_2)
| Stat | Value |
|---|---|
| N | 34 |
| Mean | 37.01 |
| Std | 3.70 |
| CV | 0.10 |
| Min | 31.73 |
| Median | 36.14 |
| Max | 44.03 |
| Distribution | uniform(loc=31.734, scale=12.297) |
| Failure p | 0.000 |
| Note | Parametric fit passed KS test (p=0.26) |

### /hbw/unload (hbw_2)
| Stat | Value |
|---|---|
| N | 35 (37 attempts, 2 failures) |
| Mean | 38.25 |
| Std | 5.22 |
| CV | 0.14 |
| Min | 31.59 |
| Median | 36.05 |
| Max | 51.20 |
| Distribution | triang(c=1e-06, loc=31.593, scale=21.134) |
| Failure p | 0.054 |
| Note | Parametric fit passed KS test (p=0.27) |

### /hw/human_review (hw_1)
| Stat | Value |
|---|---|
| N | 15 |
| Mean | 46.81 |
| Std | 54.25 |
| CV | 1.16 |
| Min | 0.33 |
| Median | 27.13 |
| Max | 185.06 |
| Distribution | empirical_quantiles (21-point table) |
| Failure p | 0.000 |
| Note | Extreme variability (human operator timing) |

### /ov/temper (ov_1)
| Stat | Value |
|---|---|
| N | 8 |
| Mean | 51.72 |
| Std | 0.52 |
| CV | 0.01 |
| Min | 51.44 |
| Median | 51.55 |
| Max | 53.00 |
| Distribution | triang(c=0.070, loc=51.437, scale=1.563) |
| Failure p | 0.000 |
| Note | Near-constant; small sample |

### /pm/punch_gill (pm_1)
| Stat | Value |
|---|---|
| N | 4 |
| Mean | 26.56 |
| Std | 1.81 |
| CV | 0.07 |
| Min | 23.86 |
| Median | 27.34 |
| Max | 27.69 |
| Distribution | triang(c=0.910, loc=23.859, scale=3.829) |
| Failure p | 0.000 |
| Note | Small sample; triangular fallback |

### /pm/punch_recesses (pm_1)
| Stat | Value |
|---|---|
| N | 2 |
| Mean | 23.75 |
| Std | 0.11 |
| CV | 0.005 |
| Min | 23.67 |
| Median | 23.75 |
| Max | 23.83 |
| Distribution | triang(c=0.5, loc=23.672, scale=0.157) |
| Failure p | 0.000 |
| Note | Very small sample; near-constant |

### /pm/punch_ribbing (pm_1)
| Stat | Value |
|---|---|
| N | 2 |
| Mean | 23.57 |
| Std | 0.32 |
| CV | 0.01 |
| Min | 23.34 |
| Median | 23.57 |
| Max | 23.80 |
| Distribution | triang(c=0.5, loc=23.344, scale=0.453) |
| Failure p | 0.000 |
| Note | Very small sample; near-constant |

## Multi-Resource Activities

### /mm/deburr (mm_1, mm_2)

**Pooled (N=19)**: mean=17.05, std=12.43, CV=0.73, range=[13.84, 66.56]
Distribution: empirical_quantiles

| Resource | N | Mean | Std | CV | Min | Max |
|---|---|---|---|---|---|---|
| mm_1 | 14 | 18.08 | 13.97 | 0.77 | 13.84 | 66.56 |
| mm_2 | 5 | 14.19 | 0.09 | 0.01 | 14.09 | 14.27 |

mm_1 has a long tail (max=66.56s); mm_2 is near-constant at ~14.2s.

### /mm/mill (mm_1, mm_2)

**Pooled (N=11)**: mean=8.71, std=4.52, CV=0.52, range=[5.08, 14.45]
Distribution: empirical_quantiles

| Resource | N | Mean | Std | CV | Min | Max |
|---|---|---|---|---|---|---|
| mm_1 | 7 | 5.52 | 0.48 | 0.09 | 5.08 | 6.31 |
| mm_2 | 4 | 14.30 | 0.21 | 0.01 | 14.02 | 14.45 |

**Major difference**: mm_1 is ~3× faster than mm_2. Bimodal pooled distribution.

### /mm/transport_from_to (mm_1, mm_2)

**Pooled (N=3)**: mean=12.35, std=0.10, CV=0.01, range=[12.20, 12.45]
Distribution: triang(c=0.752, loc=12.203, scale=0.250)

| Resource | N | Mean | Std | Min | Max |
|---|---|---|---|---|---|
| mm_1 | 1 | 12.39 | 0.00 | 12.39 | 12.39 |
| mm_2 | 2 | 12.33 | 0.18 | 12.20 | 12.45 |

Very small sample; near-constant.

### /ov/burn (ov_1, ov_2)

**Pooled (N=32)**: mean=30.45, std=5.55, CV=0.18, range=[21.42, 41.53]
Distribution: uniform(loc=21.421, scale=20.111)

| Resource | N | Mean | Std | CV | Min | Max |
|---|---|---|---|---|---|---|
| ov_1 | 14 | 27.29 | 5.54 | 0.20 | 21.42 | 36.78 |
| ov_2 | 18 | 32.92 | 5.36 | 0.16 | 26.44 | 41.53 |

ov_2 is ~5.6s slower on average.

### /sm/sort (sm_1, sm_2)

**Pooled (N=13)**: mean=11.78, std=3.32, CV=0.28, range=[8.58, 21.27]
Distribution: empirical_quantiles

| Resource | N | Mean | Std | CV | Min | Max |
|---|---|---|---|---|---|---|
| sm_1 | 6 | 12.52 | 0.98 | 0.08 | 10.78 | 13.42 |
| sm_2 | 7 | 11.14 | 4.54 | 0.41 | 8.58 | 21.27 |

Similar means; sm_2 has higher variability.

### /sm/transport (sm_1, sm_2)

**Pooled (N=19)**: mean=18.92, std=6.35, CV=0.34, range=[14.22, 58.33]
Distribution: empirical_quantiles

| Resource | N | Mean | Std | CV | Min | Max |
|---|---|---|---|---|---|---|
| sm_1 | 9 | 23.62 | 13.02 | 0.55 | 18.92 | 58.33 |
| sm_2 | 10 | 14.69 | 0.27 | 0.02 | 14.22 | 14.97 |

**Major difference**: sm_1 is ~9s slower with high variability; sm_2 is near-constant at ~14.7s.

### /vgr/pick_up_and_transport (vgr_1, vgr_2)

**Pooled (N=101, 104 attempts, 3 failures)**: mean=36.27, std=10.95, CV=0.30, range=[10.84, 52.20]
Distribution: triang(c=0.977, loc=4.833, scale=47.717)
Failure p: 0.029

| Resource | N | Mean | Std | CV | Min | Max |
|---|---|---|---|---|---|---|
| vgr_1 | 65 | 34.23 | 14.23 | 0.42 | 10.84 | 52.20 |
| vgr_2 | 36 | 39.96 | 4.18 | 0.10 | 30.48 | 46.38 |

vgr_1 has wider spread (CV=0.42) and lower mean; vgr_2 is consistent (CV=0.10).

### /wt/pick_up_and_transport (wt_1, wt_2)

**Pooled (N=29)**: mean=27.72, std=2.01, CV=0.07, range=[25.81, 29.53]
Distribution: empirical_quantiles

| Resource | N | Mean | Std | CV | Min | Max |
|---|---|---|---|---|---|---|
| wt_1 | 14 | 26.00 | 0.08 | 0.003 | 25.81 | 26.14 |
| wt_2 | 15 | 29.32 | 0.13 | 0.004 | 29.09 | 29.53 |

Both near-constant; wt_2 is ~3.3s slower (different transport distances).
