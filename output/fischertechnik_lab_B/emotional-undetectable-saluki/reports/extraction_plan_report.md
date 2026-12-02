# Extraction Plan Report — Fischertechnik Lab

## 1. Scope

Extract stochastic parameters from `eventlog.parquet` (38 cases, 461 activity instances, 20 activities, 15 resources, 9 variants) to populate the SimPy simulation model.

## 2. Sub-Agent Deployment

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **Yes** | Extract actual processing times per activity-resource; extract planned durations separately; extract failure probabilities and retry delays |
| `inter-arrival-times-agent` | **Yes** | Extract bursty arrival parameters (burst size, burst IAT, gap IAT) from all 38 cases |
| `quantities-quality-agent` | **No** | No quantity columns exist; quality captured via failure probabilities in durations agent |
| `distribution-fitting-agent` | **Yes** | Fit distributions to service times, inter-arrival times, and retry delays |

## 3. Processing Times (durations-processing-times-agent)

### 3.1 Duration Source
- **Actual processing duration**: `operation_end_time − time:timestamp` on **start rows only** (service time excluding queueing)
- **Planned duration**: `planned_operation_time` parsed to seconds (extracted separately for comparison/validation)

### 3.2 Grouping Strategy
1. **Primary grouping**: activity-resource level (e.g., `/vgr/pick_up_and_transport` × `vgr_1`)
2. **High-volume activities** (≥10 observations): test whether duration differs significantly between resources within the same class (e.g., `vgr_1` vs `vgr_2`). Split only where the difference is real and measurable.
3. **Low-sample combos** (<10 observations): pool within resource class (e.g., all `mm` activities pooled by activity name, not by `mm_1`/`mm_2`)
4. **Resource-specific behaviour**: The topology shows two parallel loops (inner `_1`, outer `_2`). Activities that route to different loops may have different durations due to physical differences. Check `/ov/burn`, `/mm/mill`, `/mm/drill`, `/sm/sort`, `/wt/pick_up_and_transport` for loop-specific duration differences.

### 3.3 Activities Requiring Resource-Level Split Check
High-volume activities with multiple resource assignments:
- `/vgr/pick_up_and_transport` (vgr_1, vgr_2) — highest volume, critical to check
- `/ov/burn` (ov_1, ov_2)
- `/mm/mill` (mm_1, mm_2)
- `/mm/deburr` (mm_1, mm_2)
- `/wt/pick_up_and_transport` (wt_1, wt_2)
- `/sm/sort` (sm_1, sm_2)
- `/sm/transport` (sm_1, sm_2)
- `/hbw/unload` (hbw_2 only — no split needed)
- `/hbw/store` (hbw_1 only — no split needed)

### 3.4 Planned vs Actual
Extract two parallel datasets:
- **Actual durations**: for simulation service time distributions
- **Planned durations**: for validation/comparison against actuals

## 4. Arrival Process (inter-arrival-times-agent)

### 4.1 Scope
- Use **all 38 cases** (including 3 failure-only cases) — arrivals are real system inputs
- First activity: `/hbw/unload`

### 4.2 Bursty Arrival Model
Extract parameters for a compound arrival process:
- **Burst size**: distribution of cases per burst (mean 2.7, range 2–9)
- **Burst IAT**: inter-arrival times within bursts (mean ~2.4 s)
- **Gap IAT**: inter-arrival times between bursts (mean ~395 s)
- **Number of bursts**: 14 observed in ~99 min window

### 4.3 Extraction Method
1. Identify burst boundaries using the gap IAT threshold (e.g., >60 s gap = new burst)
2. Extract within-burst IATs and between-burst IATs separately
3. Fit appropriate distributions to each

## 5. Failure/Rework Parameters

### 5.1 Failure Probability
- **Overall**: 9/461 = 1.95% failure rate
- **Per activity**: Extract failure probability for each activity (success/failure from `lifecycle:state` on complete rows)
- **Per variant**: Some variants have higher early exit rates (e.g., WF_103, WF_109 at 100%)

### 5.2 Retry Delay
- For failed activities, extract the time between failure and retry (if retry occurs)
- Model failures as retry-on-same-resource with extracted delay distribution

### 5.3 Early Exits
- Extract per-variant early exit probabilities and exit points (already in spec)
- These are structural, not stochastic parameters, but inform routing logic

## 6. Distribution Fitting (distribution-fitting-agent)

### 6.1 Targets
Fit distributions to:
1. **Service times**: per activity-resource group (or pooled resource class for low-sample)
2. **Within-burst IATs**: inter-arrival times within bursts
3. **Between-burst IATs**: inter-arrival times between bursts
4. **Burst sizes**: number of cases per burst
5. **Retry delays**: time between failure and retry (if sufficient data)

### 6.2 Candidate Distributions
- Service times: Exponential, Lognormal, Gamma, Weibull
- IATs: Exponential, Gamma, Weibull
- Burst sizes: Poisson, Geometric
- Use AIC/BIC and Kolmogorov-Smirnov test for selection

### 6.3 Low-Sample Handling
- For groups with <5 observations: pool with resource class or use global distribution for that activity
- Report sample size and confidence intervals for all fitted parameters

## 7. Cases and Data Handling

### 7.1 Inclusion/Exclusion
- **Arrivals**: All 38 cases (no exclusions)
- **Processing times**: All 461 activity instances (no exclusions)
- **Routing estimation**: Only 14 complete cases (as per topology report)
- **Failure analysis**: All 9 failures included

### 7.2 Censoring
- No right-censored or left-censored cases
- 24 incomplete interior cases (early exits) — handled via variant-specific early exit probabilities

## 8. Output Artifacts

| Artifact | Description |
|---|---|
| `service_times.csv` | Actual processing durations per activity-resource group |
| `planned_durations.csv` | Planned durations per activity-resource group |
| `arrival_parameters.json` | Burst size, burst IAT, gap IAT distributions |
| `failure_parameters.json` | Per-activity failure probabilities and retry delays |
| `distribution_fits.json` | Fitted distribution parameters for all stochastic elements |
| `extraction_summary.md` | Sample sizes, fit quality, and any anomalies |

## 9. Assumptions

1. All resources within a class are functionally identical unless data shows otherwise
2. Failure/rework is modeled as retry-on-same-resource with extracted delay
3. Bursty arrivals are modeled as compound process (burst size + within-burst IAT + between-burst IAT)
4. Planned durations are extracted for validation but not used as service times in simulation
5. Low-sample activity-resource combos are pooled within resource class
