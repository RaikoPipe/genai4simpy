# Extraction Plan Report — Fischertechnik Lab A

## 1. Overview

This report defines the extraction strategy for simulation parameters from the cleaned event log (576 rows, 192 activity instances, 18 cases, 20 activities, 15 resources, 9 variants).

| Parameter Type | Extraction Needed | Sub-Agent |
|---|---|---|
| Processing times (service times) | **Yes** | durations-processing-times-agent |
| Inter-arrival times | **Yes** | inter-arrival-times-agent |
| Quantities and quality | **Partial** | quantities-quality-agent |
| Distribution fitting | **Yes** | distribution-fitting-agent |

## 2. Processing Times (Service Times)

### 2.1 Data Source

- **Column**: `actual_duration` (computed as `operation_end_time` − `time:timestamp` on `start` lifecycle rows)
- **Granularity**: One duration per activity instance (192 instances)
- **Lifecycle**: Extract only from `start` rows (192 of 576 rows)

### 2.2 Grouping Strategy

Group by **activity name** (`concept:name`). Within each activity, pool across identical hardware resources:

| Activity | Resources | Pooling |
|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | **Pool** (identical VGR hardware) |
| `/ov/burn` | ov_1, ov_2 | **Pool** (identical oven hardware) |
| `/mm/mill` | mm_1, mm_2 | **Pool** (identical milling hardware) |
| `/mm/deburr` | mm_1, mm_2 | **Pool** (identical milling hardware) |
| `/mm/drill` | mm_1, mm_2 | **Pool** (identical milling hardware) |
| `/sm/sort` | sm_1, sm_2 | **Pool** (identical sorting hardware) |
| `/sm/transport` | sm_1, sm_2 | **Pool** (identical sorting hardware) |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | **Pool** (identical workstation transport) |
| `/hbw/unload` | hbw_2 | Single resource |
| `/hbw/store_empty_bucket` | hbw_2 | Single resource |
| `/hbw/get_empty_bucket` | hbw_1 | Single resource |
| `/hbw/store` | hbw_1 | Single resource |
| `/ov/temper` | ov_1 | Single resource |
| `/mm/transport_from_to` | mm_2 | Single resource |
| `/pm/punch_recesses` | pm_1 | Single resource |
| `/pm/punch_ribbing` | pm_1 | Single resource |
| `/pm/punch_gill` | pm_1 | Single resource |
| `/dm/lower` | dm_2 | Single resource |
| `/dm/cylindrical_drill` | dm_2 | Single resource |
| `/hw/human_review` | hw_1 | Single resource |

**Rule**: Never pool across different activities. Pool only machine pairs performing the same activity with identical hardware.

### 2.3 Failure Handling

- **Exclude failed attempts** from service time estimation. Failed attempts (status 418: 7, status 401: 1) represent incomplete operations and do not reflect true processing times.
- **Include successful retries**: The retry (new `event_id`) that eventually succeeds is a valid observation.
- **Net effect**: 8 failed instances excluded, 184 successful instances retained for service time estimation.

### 2.4 Censoring

- **Include all completed activity instances** from censored cases. The 4 excluded cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference only. Their completed activity instances have valid durations and are retained for service time estimation.
- **Right-censored activities**: If an activity started but did not complete before the window end, exclude that specific instance (no valid `actual_duration`).

### 2.5 Context-Dependent Parameters

- **`burn_workpiece_size`**: At `/ov/burn`, this is categorical and deterministic per variant (regular/large/maxi/middle). At drill steps (`/mm/drill`, `/dm/cylindrical_drill`), it is numeric (30/40/50/60). Extract separately by activity context.
- **`burn_workpiece_thickness`**: Numeric parameter; extract as activity parameter for burn operations.

## 3. Inter-Arrival Times (Arrival Process)

### 3.1 Data Source

- **Column**: `time:timestamp` on `scheduled` lifecycle rows
- **Key**: Group by `case` to find the first `scheduled` timestamp per case (arrival time)
- **Observation**: 18 case arrivals over ~36 minutes

### 3.2 Two-Phase Arrival Model

Per authoritative context, model arrivals as **two-phase**:

#### Phase 1: Initial Burst (First 8 Cases)
- **Characteristics**: Near-simultaneous arrivals in short bursts
- **Extraction**: Identify the first 8 case arrivals and extract:
  - Burst sizes (number of cases per burst)
  - Inter-arrival times within bursts (expected: very short, ~1-2 seconds)
  - Timestamps of burst starts

#### Phase 2: Steady-State Arrivals (Remaining 10 Cases)
- **Characteristics**: Longer gaps between arrivals/bursts
- **Extraction**: Extract inter-arrival times for cases 9-18
  - Gap times between bursts (expected: ~300-400 seconds based on topology report)
  - Burst sizes in steady-state phase

### 3.3 Burst Detection

Use the topology report findings:
- **7 bursts** detected, mean burst size 2.57
- **Burst IAT** (within burst): mean 1.59 seconds
- **Gap IAT** (between bursts): mean 377.5 seconds

Extract per-burst:
1. Burst start time
2. Burst size (number of cases)
3. Within-burst inter-arrival times
4. Gap to next burst

### 3.4 Distribution Recommendations

- **Burst sizes**: Discrete distribution (likely Poisson or empirical)
- **Within-burst IAT**: Continuous distribution (likely exponential or uniform, very short)
- **Gap IAT**: Continuous distribution (likely exponential)

## 4. Quantities and Quality

### 4.1 Quantity Parameter

- **Column**: `quantity` (parsed from parameters)
- **Coverage**: Sparse — only 6/576 rows non-null
- **Activities**: Punch activities (`/pm/punch_recesses`, `/pm/punch_ribbing`, `/pm/punch_gill`) and sort activities
- **Meaning**: Repetition count for punching operations
- **Extraction**: Extract as deterministic activity parameter per variant. If values vary within an activity, model as discrete distribution.

### 4.2 Failure Rates (Quality)

- **Column**: `response_status_code` on `complete` rows
- **Overall failure rate**: 8/192 = 4.2%
- **Failure types**: 418 (7 occurrences, precondition failure), 401 (1 occurrence, authentication failure)
- **Modeling**: Treat 418 and 401 as a **single unified retry mechanism**. Extract per-activity failure rates:
  - Group failures by `concept:name`
  - Calculate failure rate = failures / total attempts per activity
  - Model as Bernoulli trial with per-activity probability

### 4.3 Quality Metrics

- **No explicit quality columns** beyond success/failure (`lifecycle:state`)
- **Success rate**: 184/192 = 95.8%
- **Extraction**: Per-activity success/failure counts and rates

### 4.4 Other Parameters

- **`sorting_machine_ejection_position`**: Stochastic parameter. Per topology report, model as uniform over {1, 2, 3}.
- **`use_nfc`**: Boolean parameter; extract as activity-specific constant or distribution.
- **`temper_intensity`**: Numeric parameter for `/ov/temper`; extract as activity parameter.
- **`hbw_slot`**: Numeric parameter for HBW operations; extract as activity parameter.

## 5. Distribution Fitting

### 5.1 Scope

Fit distributions to all extracted numerical parameters:
1. Service times per activity (184 successful instances)
2. Inter-arrival times (burst IATs and gap IATs)
3. Burst sizes (discrete)
4. Failure rates (Bernoulli per activity)

### 5.2 Candidate Distributions

| Parameter | Candidates | Selection Criteria |
|---|---|---|
| Service times | Exponential, Lognormal, Gamma, Weibull | AIC/BIC, KS test, domain knowledge |
| Burst IAT | Exponential, Uniform | Short durations, low variance |
| Gap IAT | Exponential, Lognormal | Long tails possible |
| Burst sizes | Poisson, Geometric, Empirical | Discrete, small integers |
| Failure rates | Bernoulli | Binary outcome |

### 5.3 Sparse Data Handling

- **Low sample size activities** (<5 observations): Use empirical distribution or pool with similar activities if justified by hardware/process similarity.
- **Single-observation activities**: Use planned duration (`planned_operation_time`) as point estimate; flag for validation.
- **Document all pooling decisions** and justify based on identical hardware/process.

### 5.4 Validation

- **Goodness-of-fit**: Kolmogorov-Smirnov test for continuous distributions
- **Information criteria**: AIC/BIC for model selection
- **Visual inspection**: Q-Q plots, histogram overlays
- **Cross-validation**: If sample size permits, hold-out validation

## 6. Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | Extract service times per activity; pool across identical hardware; exclude failures |
| inter-arrival-times-agent | **Yes** | Extract two-phase arrival process (burst + steady-state); identify bursts and gaps |
| quantities-quality-agent | **Partial** | Extract `quantity` for punch/sort activities; per-activity failure rates; skip if no quality columns beyond success/failure |
| distribution-fitting-agent | **Yes** | Fit distributions to all extracted parameters; handle sparse data; validate fits |

## 7. Assumptions and Decisions

1. **Failed attempts excluded from service times**: 8 failed instances (418/401) are not representative of true processing times.
2. **Censored cases retained for service times**: 4 incomplete cases excluded from routing only; their completed activities have valid durations.
3. **VGR pooling**: vgr_1 and vgr_2 are identical hardware; pool transport times for `/vgr/pick_up_and_transport`.
4. **Two-phase arrivals**: First 8 cases form initial burst phase; remaining 10 cases form steady-state phase.
5. **Unified retry mechanism**: 418 and 401 failures are modeled as a single retry mechanism with per-activity rates.
6. **`burn_workpiece_size` context**: Categorical at `/ov/burn`, numeric at drill steps. Extract separately.
7. **One event_id = one attempt**: Each event_id represents one attempt. Retries are new event_ids repeating the same process.
8. **Warehouse-return sequence**: Canonical for all variants; absence in data is window truncation.

## 8. Exclusions

| Category | Cases/Instances | Reason |
|---|---|---|
| Routing inference | WF_104_21, WF_108_18, WF_109_16, WF_1107_17 | Incomplete interior cases (window truncation) |
| Service times | 8 failed instances (status 418/401) | Incomplete operations, not representative |
| Service times | Right-censored activities (started but not completed) | No valid duration available |
