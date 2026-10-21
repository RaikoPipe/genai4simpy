# Durations & Processing Times Report — Fischertechnik Lab C

## 1. Overview

This report documents service time (processing time) extraction for 21 activities from the event log (`eventlog_cleaned.parquet`, 37 cases, 379 activity instances). Durations are computed as `operation_end_time − time:timestamp` on rows where `lifecycle:transition = "start"`.

**Total observations**: 379 start transitions across 21 distinct activities.

**Failure instances**: 5 failed activity instances (1.3%) retain `complete` transitions:
- `/hbw/unload`: 2 failures (WF_101_26: 0.047s, WF_101_28: 0.031s) — **excluded as data errors**
- `/vgr/pick_up_and_transport`: 3 failures (WF_104_17, WF_1107_13, WF_103_27) — **included** (valid durations)

## 2. Outlier Handling

| Activity | Observation | Action | Reason |
|---|---|---|---|
| `/hbw/unload` | 0.031s (WF_101_28) | **Excluded** | Physically impossible unload time from failed attempt |
| `/hbw/unload` | 0.047s (WF_101_26) | **Excluded** | Physically impossible unload time from failed attempt |
| `/ov/burn` | Planned duration 222s | **Ignored** | Used observed mean (~31s) instead — planned duration is a target, not actual behavior |

## 3. Service Time Statistics by Activity

### 3.1 Single-Resource Activities

| Activity | Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| `/hbw/unload` | hbw_2 | 35 | 38.25 | 5.15 | 0.13 | 31.59 | 51.20 | lognorm(s=0.13, scale=37.92) | 0.054 |
| `/hbw/store_empty_bucket` | hbw_2 | 34 | 37.01 | 3.65 | 0.10 | 31.73 | 44.03 | lognorm(s=0.10, scale=36.84) | 0.000 |
| `/hbw/get_empty_bucket` | hbw_1 | 14 | 38.38 | 4.07 | 0.11 | 32.95 | 48.11 | lognorm(s=0.10, scale=38.17) | 0.000 |
| `/hbw/store` | hbw_1 | 13 | 37.20 | 3.30 | 0.09 | 30.73 | 40.19 | lognorm(s=0.09, scale=37.05) | 0.000 |
| `/ov/temper` | ov_1 | 8 | 51.72 | 0.49 | 0.01 | 51.44 | 53.00 | norm(loc=51.72, scale=0.49) | 0.000 |
| `/mm/drill` | mm_2 | 8 | 13.71 | 8.47 | 0.62 | 5.08 | 32.20 | gamma(a=2.70, scale=5.08) | 0.000 |
| `/pm/punch_gill` | pm_1 | 4 | 26.56 | 1.57 | 0.06 | 23.86 | 27.69 | norm(loc=26.56, scale=1.57) | 0.000 |
| `/pm/punch_recesses` | pm_1 | 2 | 23.75 | 0.08 | 0.00 | 23.67 | 23.83 | norm(loc=23.75, scale=0.08) | 0.000 |
| `/pm/punch_ribbing` | pm_1 | 2 | 23.57 | 0.23 | 0.01 | 23.34 | 23.80 | norm(loc=23.57, scale=0.23) | 0.000 |
| `/dm/lower` | dm_2 | 4 | 13.84 | 0.01 | 0.00 | 13.83 | 13.84 | norm(loc=13.84, scale=0.01) | 0.000 |
| `/dm/drill` | dm_2 | 4 | 27.13 | 9.47 | 0.35 | 15.81 | 41.95 | lognorm(s=0.35, scale=25.54) | 0.000 |
| `/dm/cylindrical_drill` | dm_2 | 2 | 42.95 | 3.88 | 0.09 | 39.08 | 46.83 | norm(loc=42.95, scale=3.88) | 0.000 |
| `/hw/human_review` | hw_1 | 17 | 41.30 | 51.49 | 1.25 | 0.00 | 185.06 | weibull_min(c=0.64, scale=26.87) | 0.000 |

### 3.2 Multi-Resource Activities (Combined)

| Activity | Resources | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| `/ov/burn` | ov_1, ov_2 | 32 | 30.45 | 5.96 | 0.20 | 21.42 | 41.53 | gamma(a=25.90, scale=1.18) | 0.000 |
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | 104 | 36.37 | 11.97 | 0.33 | 10.84 | 52.20 | weibull_min(c=3.69, scale=40.44) | 0.030 |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | 29 | 27.72 | 1.66 | 0.06 | 25.81 | 29.53 | lognorm(s=0.06, scale=27.67) | 0.000 |
| `/mm/mill` | mm_1, mm_2 | 11 | 8.71 | 4.24 | 0.49 | 5.08 | 14.45 | lognorm(s=0.46, scale=7.79) | 0.000 |
| `/mm/deburr` | mm_1, mm_2 | 19 | 17.05 | 11.68 | 0.68 | 13.84 | 66.56 | weibull_min(c=1.71, scale=19.34) | 0.000 |
| `/mm/transport_from_to` | mm_1, mm_2 | 3 | 12.35 | 0.11 | 0.01 | 12.20 | 12.45 | norm(loc=12.35, scale=0.11) | 0.000 |
| `/sm/sort` | sm_1, sm_2 | 13 | 11.78 | 3.22 | 0.27 | 8.58 | 21.27 | lognorm(s=0.24, scale=11.42) | 0.000 |
| `/sm/transport` | sm_1, sm_2 | 19 | 18.92 | 9.56 | 0.51 | 14.22 | 58.33 | lognorm(s=0.31, scale=17.71) | 0.000 |

### 3.3 Resource-Specific Breakdowns

#### `/ov/burn` — Different oven machines (Line 1 vs Line 2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| ov_1 | 14 | 27.29 | 5.54 | 0.20 | 21.42 | 36.78 |
| ov_2 | 18 | 32.92 | 5.36 | 0.16 | 26.44 | 41.53 |

**Note**: ov_2 is ~5.6s slower on average. Different oven machines with different heating characteristics.

#### `/vgr/pick_up_and_transport` — Different transport distances

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| vgr_1 | 68 | 34.47 | 14.24 | 0.41 | 10.84 | 52.20 |
| vgr_2 | 36 | 39.96 | 4.18 | 0.10 | 30.48 | 46.38 |

**Note**: vgr_1 has much higher variability (CV=0.41 vs 0.10) due to varied transport routes. vgr_2 is ~5.5s slower on average.

#### `/wt/pick_up_and_transport` — Different lines

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| wt_1 | 14 | 26.00 | 0.08 | 0.00 | 25.81 | 26.14 |
| wt_2 | 15 | 29.32 | 0.13 | 0.00 | 29.09 | 29.53 |

**Note**: Both resources show near-zero variability (CV < 0.01). wt_2 is ~3.3s slower. Highly deterministic transport times.

#### `/mm/mill` — Different milling machines

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| mm_1 | 7 | 5.52 | 0.48 | 0.09 | 5.08 | 6.31 |
| mm_2 | 4 | 14.30 | 0.21 | 0.01 | 14.02 | 14.45 |

**Note**: mm_2 is ~8.8s slower (2.6x). Very different milling machines with different capabilities.

#### `/mm/deburr` — Different lines

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| mm_1 | 14 | 18.08 | 13.97 | 0.77 | 13.84 | 66.56 |
| mm_2 | 5 | 14.19 | 0.09 | 0.01 | 14.09 | 14.27 |

**Note**: mm_1 has high variability (CV=0.77) with one outlier at 66.56s. mm_2 is very consistent.

#### `/sm/sort` — Different lines

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| sm_1 | 6 | 12.52 | 0.98 | 0.08 | 10.78 | 13.42 |
| sm_2 | 7 | 11.14 | 4.54 | 0.41 | 8.58 | 21.27 |

**Note**: sm_1 is slightly faster but more consistent. sm_2 has higher variability.

#### `/sm/transport` — Different lines

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| sm_1 | 9 | 23.62 | 13.02 | 0.55 | 18.92 | 58.33 |
| sm_2 | 10 | 14.69 | 0.27 | 0.02 | 14.22 | 14.97 |

**Note**: sm_1 is ~8.9s slower with high variability (CV=0.55). sm_2 is very consistent (CV=0.02).

## 4. Flagged Outliers (Retained)

The following observations are flagged as statistical outliers but **retained** as they represent real process variability:

| Activity | Resource | Duration (s) | Flag Reason |
|---|---|---|---|
| `/mm/deburr` | mm_1 | 66.56 | Upper outlier (Tukey far fence) — real deburring variability |
| `/sm/transport` | sm_1 | 58.33 | Upper outlier (Tukey far fence) — real transport variability |
| `/hw/human_review` | hw_1 | 185.06 | Upper outlier — real review time variability |
| `/hw/human_review` | hw_1 | 0.00 | Near-zero — possible quick review (retained) |

## 5. Data Quality Notes

1. **`/hbw/unload` outliers excluded**: Two observations (0.031s and 0.047s) from failed attempts (WF_101_28, WF_101_26) were excluded as data errors. These represent physically impossible unload times from failed sensor readings.

2. **`/ov/burn` observed vs planned**: The planned duration of 222s is a target, not actual behavior. The observed mean of ~31s reflects actual processing times and is used for the digital twin.

3. **`/hw/human_review` bimodal**: High CV (1.25) suggests bimodal behavior — some reviews are near-instantaneous while others take minutes. Weibull distribution used due to zero/near-zero observations preventing gamma/lognorm fits.

4. **Small sample sizes**: Several activities have very few observations:
   - `/dm/cylindrical_drill`: n=2
   - `/pm/punch_recesses`: n=2
   - `/pm/punch_ribbing`: n=2
   - `/mm/transport_from_to`: n=3
   - `/dm/lower`: n=4
   - `/dm/drill`: n=4
   - `/pm/punch_gill`: n=4

   Distribution fits for these are unreliable and should be validated with additional data.

5. **Resource-specific differences**: Several activities show significant mean differences between resources (ov/burn, vgr/pick_up_and_transport, wt/pick_up_and_transport, mm/mill, mm/deburr, sm/transport). The simulation model should use resource-specific durations where possible for accuracy.

## 6. Failure Rates

| Activity | Total Attempts | Failures | Failure Rate |
|---|---|---|---|
| `/hbw/unload` | 37 | 2 | 5.4% |
| `/vgr/pick_up_and_transport` | 104 | 3 | 2.9% |
| All other activities | 238 | 0 | 0.0% |

Both activities with failures are configured with `on_failure: "retry"` in the simulation spec.

## 7. Distribution Selection Summary

| Activity | Distribution | Selection Rationale |
|---|---|---|
| `/hbw/unload` | lognorm | Best KS p-value (0.20) among valid fits |
| `/hbw/store_empty_bucket` | lognorm | Best KS p-value (0.80) among valid fits |
| `/hbw/get_empty_bucket` | lognorm | Best KS p-value (0.52) among valid fits |
| `/hbw/store` | lognorm | Best KS p-value (0.15) among valid fits |
| `/ov/burn` | gamma | Best KS p-value (0.39) among valid fits |
| `/ov/temper` | norm | Near-zero CV, all fits equivalent |
| `/vgr/pick_up_and_transport` | weibull_min | Best KS p-value (0.002) among valid fits |
| `/wt/pick_up_and_transport` | lognorm | Best KS p-value (0.005) among valid fits |
| `/mm/mill` | lognorm | Best KS p-value (0.19) among valid fits |
| `/mm/drill` | gamma | Best KS p-value (0.63) among valid fits |
| `/mm/deburr` | weibull_min | Best KS p-value (0.001) among valid fits |
| `/mm/transport_from_to` | norm | Near-zero CV, all fits equivalent |
| `/sm/sort` | lognorm | Best KS p-value (0.78) among valid fits |
| `/sm/transport` | lognorm | Best KS p-value (0.12) among valid fits |
| `/pm/punch_gill` | norm | Near-zero CV, all fits equivalent |
| `/pm/punch_recesses` | norm | n=2, all fits equivalent |
| `/pm/punch_ribbing` | norm | n=2, all fits equivalent |
| `/dm/lower` | norm | Near-zero CV, all fits equivalent |
| `/dm/drill` | lognorm | Best KS p-value (0.99) among valid fits |
| `/dm/cylindrical_drill` | norm | n=2, all fits equivalent |
| `/hw/human_review` | weibull_min | Only valid fit (gamma/lognorm fail on zero values) |
