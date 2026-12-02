# Extraction Plan Report — Fischertechnik Lab C

## 1. Objective

Extract stochastic parameters from the observed event log (379 activity instances, 37 cases, 9 variants, ~5,462 s horizon) to calibrate a digital twin of the **actual** Fischertechnik Lab C manufacturing system.

## 2. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **YES** | Start/end timestamps available for all 21 activities; extract service times from `start` transitions |
| `inter-arrival-times-agent` | **YES** | Single global arrival process into `hbw`; bursty release pattern (12 bursts, ~3.1 cases/burst, ~419 s gaps) |
| `quantities-quality-agent` | **NO** | No quantity or quality columns in the cleaned dataset (11 retained columns); quality is implicit in early exits and failure states |
| `distribution-fitting-agent` | **YES** | Fit distributions to all extracted service times and inter-arrival times |

## 3. Service Time Extraction

### 3.1 Grouping Strategy

**Default: Group by activity name only.** The two-track architecture uses parallel resources (e.g., `ov_1`/`ov_2`, `mm_1`/`mm_2`) that perform the same activity with the same physical process. No evidence of resource-specific duration differences warrants separate grouping.

**Exception — `/ov/burn`:** Use the **actual observed mean (~31 s)**, not the planned operation time (222 s). The planned time is a system configuration target, not observed behavior. The digital twin must reflect actual throughput.

### 3.2 Duration Computation

- Source: `start` lifecycle transitions only
- Formula: `duration = operation_end_time − time:timestamp` where `lifecycle:transition == 'start'`
- Parse `planned_operation_time` (format `"0 days HH:MM:SS"`) for reference only; do not use as primary estimate

### 3.3 Activities to Extract (21 total)

| Activity | Resource(s) | Notes |
|---|---|---|
| `/hbw/unload` | hbw_2 | Exclude 0.03 s outlier (data error) |
| `/hbw/store_empty_bucket` | hbw_2 | Concurrent with next step; extract actual service time |
| `/hbw/get_empty_bucket` | hbw_1 | — |
| `/hbw/store` | hbw_1 | Terminal activity |
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | Grouped together; 100% FIFO |
| `/ov/burn` | ov_1, ov_2 | **Use observed mean ~31 s** |
| `/ov/temper` | ov_1 | Track 1 only |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | Grouped together |
| `/mm/mill` | mm_1 | Track 1 only |
| `/mm/drill` | mm_2 | Track 2 only |
| `/mm/deburr` | mm_1, mm_2 | Grouped together |
| `/mm/transport_from_to` | mm_1, mm_2 | Grouped together |
| `/sm/sort` | sm_1, sm_2 | Grouped together |
| `/sm/transport` | sm_1, sm_2 | Grouped together |
| `/dm/lower` | dm_2 | Track 2 only |
| `/dm/drill` | dm_2 | Track 2 only |
| `/dm/cylindrical_drill` | dm_2 | Track 2 only |
| `/hw/human_review` | hw_1 | Shared resource |
| `/pm/punch_gill` | pm_1 | Shared resource |
| `/pm/punch_recesses` | pm_1 | Shared resource |
| `/pm/punch_ribbing` | pm_1 | Shared resource |

### 3.4 Observations to Exclude from Duration Estimation

| Exclusion | Reason |
|---|---|
| `/hbw/unload` 0.03 s observation | Data error (outlier) |
| Activities after `/hbw/unload` failure in WF_101_26, WF_101_28 | Cases failed at entry; no downstream durations to estimate |

## 4. Inter-Arrival Time Extraction

### 4.1 Arrival Process Model

**Single global arrival process** with bursty structure:
- Orders arrive into `hbw` (first activity: `/hbw/unload`)
- Variant assignment follows process-model proportions (9 variants, probabilities from spec)
- Burst structure: ~3.1 cases per burst, ~2 s intra-burst spacing, ~419 s inter-burst gaps

### 4.2 Extraction Method

1. Extract timestamps of all `/hbw/unload` `start` transitions (global arrivals)
2. Compute inter-arrival times between consecutive arrivals
3. Separate into:
   - **Intra-burst IATs**: short gaps (~2 s) within bursts
   - **Inter-burst IATs**: long gaps (~419 s) between bursts
4. Fit distributions to both components for a compound arrival process

### 4.3 Cases to Exclude from IAT Estimation

- WF_101_26, WF_101_28: Failed at `/hbw/unload` (failure state); include in arrival count but flag as scrap at entry

## 5. Distribution Fitting

### 5.1 Scope

Fit probability distributions to:
1. **Service times** for each of the 21 activities (grouped per §3.1)
2. **Inter-arrival times** (intra-burst and inter-burst components)

### 5.2 Candidate Distributions

- Primary: Exponential, Lognormal, Gamma, Weibull
- Selection criterion: AIC/BIC with goodness-of-fit (KS test)
- Minimum sample size: Use all available observations per activity group; flag activities with <5 observations as low-confidence

### 5.3 Special Cases

| Parameter | Treatment |
|---|---|
| `/ov/burn` | Fix mean to observed ~31 s; fit shape around this mean |
| Low-sample activities (e.g., `/pm/punch_recesses`, `/dm/cylindrical_drill`) | Report wide confidence intervals; consider pooling with related activities if distributions are similar |

## 6. Quality and Rework Parameters

### 6.1 Early Exit Probabilities

Extracted from observed variant completion rates (already in spec). No separate extraction needed — these are structural routing parameters, not stochastic durations.

### 6.2 WF_104 Rework Loop

- Model as probabilistic branch after `/hw/human_review`
- Rework probability: estimated from observed WF_104 cases (3 cases, all incomplete; rework loop observed in 1/3 = 33%)
- Rework path: `human_review → vgr → store_empty_bucket → burn → wt → mill → sort → vgr → vgr → vgr` (incomplete)

### 6.3 Failure at Entry

- 2/37 cases (5.4%) fail at `/hbw/unload`
- Model as Bernoulli trial at entry: P(failure) ≈ 0.054

## 7. Execution Order

1. **durations-processing-times-agent**: Extract all service times, apply exclusions
2. **inter-arrival-times-agent**: Extract arrival timestamps, compute IATs, identify burst structure
3. **distribution-fitting-agent**: Fit distributions to all extracted parameters

## 8. Assumptions

| # | Assumption | Justification |
|---|---|---|
| 1 | Service times are grouped by activity name, not by resource | Two-track resources perform identical processes; no evidence of resource-specific duration differences |
| 2 | `/ov/burn` observed mean (~31 s) reflects actual behavior, not planned (222 s) | Digital twin must model actual throughput |
| 3 | `/hbw/unload` 0.03 s is a data error | Extreme outlier inconsistent with all other observations |
| 4 | Early exits are legitimate process terminations | Cases end with success states at quality gates or for simpler variants |
| 5 | Burst structure (12 bursts, ~3.1/burst, ~419 s gaps) is stable | Observed over full 5,462 s horizon |
| 6 | Variant mix proportions from spec are stable | 37 cases across 9 variants; proportions used for routing |
| 7 | No quantity or quality metrics need extraction | No relevant columns in cleaned dataset |
