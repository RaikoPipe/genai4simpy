# Durations & Processing Times Report

## 1. Scope and Methodology

| Property | Value |
|---|---|
| Activity instances (start→complete) | 379 |
| Successful completions | 374 |
| Failed completions | 5 |
| Distinct activities | 21 |
| Service time formula | `operation_end_time − time:timestamp` (on 'start' row) |
| Unit | seconds |
| Failed instances excluded from service time estimation | 5 (2× /hbw/unload, 3× /vgr/pick_up_and_transport) |
| Retry instances included | Yes (if completed successfully) |
| Early exit cases excluded | No (completed steps have valid service times) |

## 2. Service Time Summary (Pooled by Activity)

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p | Confidence |
|---|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 42.95 | 5.48 | 0.128 | 39.08 | 46.83 | triang | 0.000 | **LOW** |
| /dm/drill | 4 | 27.13 | 10.93 | 0.403 | 15.81 | 41.95 | triang | 0.000 | **LOW** |
| /dm/lower | 4 | 13.84 | 0.008 | 0.001 | 13.83 | 13.84 | triang | 0.000 | **LOW** |
| /hbw/get_empty_bucket | 14 | 38.38 | 4.23 | 0.110 | 32.95 | 48.11 | empirical_quantiles | 0.000 | **LOW** |
| /hbw/store | 13 | 37.20 | 3.44 | 0.092 | 30.73 | 40.19 | empirical_quantiles | 0.000 | **LOW** |
| /hbw/store_empty_bucket | 34 | 37.01 | 3.70 | 0.100 | 31.73 | 44.03 | uniform | 0.000 | OK |
| /hbw/unload | 35 | 38.25 | 5.22 | 0.137 | 31.59 | 51.20 | triang | 0.054 | OK |
| /hw/human_review | 15 | 46.81 | 54.25 | 1.159 | 0.33 | 185.06 | empirical_quantiles | 0.000 | **LOW** |
| /mm/deburr | 19 | 17.05 | 11.95 | 0.660 | 13.84 | 66.56 | empirical_quantiles | 0.000 | **LOW** |
| /mm/drill | 8 | 13.71 | 9.06 | 0.661 | 5.08 | 32.20 | triang | 0.000 | **LOW** |
| /mm/mill | 11 | 8.71 | 4.78 | 0.485 | 5.08 | 16.76 | empirical_quantiles | 0.000 | **LOW** |
| /mm/transport_from_to | 3 | 12.35 | 1.87 | 0.132 | 12.20 | 16.33 | triang | 0.000 | **LOW** |
| /ov/burn | 32 | 30.45 | 6.02 | 0.189 | 21.42 | 43.13 | uniform | 0.000 | OK |
| /ov/temper | 8 | 51.72 | 0.52 | 0.010 | 51.44 | 53.00 | triang | 0.000 | **LOW** |
| /pm/punch_gill | 4 | 26.56 | 1.81 | 0.068 | 23.86 | 27.69 | triang | 0.000 | **LOW** |
| /pm/punch_recesses | 2 | 23.75 | 0.11 | 0.005 | 23.67 | 23.83 | triang | 0.000 | **LOW** |
| /pm/punch_ribbing | 2 | 23.57 | 0.32 | 0.014 | 23.34 | 23.80 | triang | 0.000 | **LOW** |
| /sm/sort | 13 | 11.78 | 3.42 | 0.258 | 8.58 | 21.27 | empirical_quantiles | 0.000 | **LOW** |
| /sm/transport | 19 | 18.92 | 9.96 | 0.490 | 14.22 | 58.33 | empirical_quantiles | 0.000 | **LOW** |
| /vgr/pick_up_and_transport | 101 | 36.27 | 13.89 | 0.349 | 10.84 | 52.20 | triang | 0.029 | OK |
| /wt/pick_up_and_transport | 29 | 27.72 | 2.26 | 0.071 | 25.81 | 29.53 | empirical_quantiles | 0.000 | OK |

**Confidence legend:** LOW = n < 15; OK = n ≥ 15.

## 3. Failure Probabilities

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| /hbw/unload | 37 | 2 | 0.0541 |
| /vgr/pick_up_and_transport | 104 | 3 | 0.0288 |
| All other activities | — | 0 | 0.0000 |

**Total failures:** 5 out of 379 instances (1.32%). Failures are precondition errors (HTTP 418) or authorization errors (HTTP 401).

## 4. Resource-Specific Service Times

The following activities are executed on multiple resources with potentially different service characteristics. Pooled distributions are used in the spec due to small per-resource sample sizes, but resource-specific statistics are reported here for reference.

### 4.1 /vgr/pick_up_and_transport (vgr_1 vs vgr_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| vgr_1 | 65 | 34.23 | 14.23 | 0.416 | 10.84 | 52.20 |
| vgr_2 | 36 | 39.96 | 4.18 | 0.105 | 30.48 | 46.38 |

**Observation:** vgr_1 has a lower mean but much higher variability (CV=0.42 vs 0.10). vgr_2 is more consistent with a tighter range. The difference likely reflects different transport distances between shop floors.

### 4.2 /ov/burn (ov_1 vs ov_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| ov_1 | 14 | 27.29 | 5.54 | 0.203 | 21.42 | 36.78 |
| ov_2 | 18 | 32.92 | 5.36 | 0.163 | 26.44 | 41.53 |

**Observation:** ov_1 is consistently faster (~5.6s difference). Pooled distribution used in spec.

### 4.3 /mm/mill (mm_1 vs mm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| mm_1 | 7 | 5.52 | 0.48 | 0.088 | 5.08 | 6.31 |
| mm_2 | 4 | 14.30 | 0.21 | 0.014 | 14.02 | 14.45 |

**Observation:** mm_1 is ~2.6× faster than mm_2. Both have very low variability. This is a significant difference but sample sizes are too small for separate distributions.

### 4.4 /mm/deburr (mm_1 vs mm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| mm_1 | 14 | 18.08 | 13.97 | 0.773 | 13.84 | 66.56 |
| mm_2 | 5 | 14.19 | 0.087 | 0.006 | 14.09 | 14.27 |

**Observation:** mm_1 has high variability (one outlier at 66.56s); mm_2 is extremely consistent. Pooled distribution used.

### 4.5 /sm/sort (sm_1 vs sm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| sm_1 | 6 | 12.52 | 0.98 | 0.078 | 10.78 | 13.42 |
| sm_2 | 7 | 11.14 | 4.54 | 0.407 | 8.58 | 21.27 |

**Observation:** sm_1 is more consistent; sm_2 has higher variability. Means are similar.

### 4.6 /sm/transport (sm_1 vs sm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| sm_1 | 9 | 23.62 | 13.02 | 0.551 | 18.92 | 58.33 |
| sm_2 | 10 | 14.69 | 0.27 | 0.018 | 14.22 | 14.97 |

**Observation:** sm_1 is ~6s slower with high variability; sm_2 is very fast and consistent. Pooled distribution used.

### 4.7 /wt/pick_up_and_transport (wt_1 vs wt_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| wt_1 | 14 | 26.00 | 0.08 | 0.003 | 25.81 | 26.14 |
| wt_2 | 15 | 29.32 | 0.13 | 0.004 | 29.09 | 29.53 |

**Observation:** wt_1 is ~3.3s faster than wt_2. Both are extremely consistent (CV < 0.005). Pooled distribution used.

## 5. Flagged Outliers (Retained)

The following observations are flagged as statistical outliers (Tukey far fences, k=3) but are **retained** as they represent genuine process variability:

| Activity | Resource | Value (s) | Group Mean (s) | Group Std (s) |
|---|---|---|---|---|
| /hw/human_review | hw_1 | 185.06 | 46.81 | 54.25 |
| /mm/deburr | mm_1 | 66.56 | 18.08 | 13.97 |
| /sm/transport | sm_1 | 58.33 | 23.62 | 13.02 |

No data-defect removals were performed. All outliers are retained as genuine variability.

## 6. Distribution Fitting Notes

- **Parametric fits passed** (moment/tail gate + bootstrap KS): /hbw/store_empty_bucket (uniform), /hbw/unload (triang), /ov/burn (uniform), /vgr/pick_up_and_transport (triang).
- **Empirical quantiles used** (n < 30, no parametric fit passed): /hbw/get_empty_bucket, /hbw/store, /hw/human_review, /mm/deburr, /mm/mill, /sm/sort, /sm/transport, /wt/pick_up_and_transport.
- **Triangular fallback** (n < 10): /dm/cylindrical_drill, /dm/drill, /dm/lower, /mm/drill, /mm/transport_from_to, /ov/temper, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing.

## 7. Low-Confidence Estimates (n < 15)

The following activities have fewer than 15 observations and should be treated as low-confidence estimates:

| Activity | N | Mean (s) | Note |
|---|---|---|---|
| /dm/cylindrical_drill | 2 | 42.95 | Very small sample |
| /dm/drill | 4 | 27.13 | Very small sample |
| /dm/lower | 4 | 13.84 | Very small sample, near-constant |
| /hbw/get_empty_bucket | 14 | 38.38 | Just below threshold |
| /hbw/store | 13 | 37.20 | Just below threshold |
| /hw/human_review | 15 | 46.81 | High CV (1.16), wide range |
| /mm/drill | 8 | 13.71 | Small sample, high CV |
| /mm/mill | 11 | 8.71 | Small sample, bimodal (mm_1 vs mm_2) |
| /mm/transport_from_to | 3 | 12.35 | Very small sample |
| /ov/temper | 8 | 51.72 | Small sample, near-constant |
| /pm/punch_gill | 4 | 26.56 | Very small sample |
| /pm/punch_recesses | 2 | 23.75 | Very small sample |
| /pm/punch_ribbing | 2 | 23.57 | Very small sample |
| /sm/sort | 13 | 11.78 | Just below threshold |

## 8. Data Quality Notes

- **No negative or zero durations** detected.
- **5 failed instances excluded** from service time estimation (precondition/authorization failures).
- **Retry instances included** when they completed successfully.
- **Early exit cases NOT excluded** — their completed activity steps have valid service times.
- **WF_104 variant** has no complete cases; late-stage activities for this variant are unavailable.
