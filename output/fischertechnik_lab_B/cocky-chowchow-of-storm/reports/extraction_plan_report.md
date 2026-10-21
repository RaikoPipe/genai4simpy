# Extraction Plan Report — Fischertechnik Manufacturing Simulation

## 1. Overview

This report defines the extraction strategy for simulation parameters from the Fischertechnik manufacturing event log (38 cases, 461 activity instances, 99-minute observation window). Four sub-agents are deployed to extract processing times, inter-arrival times, quantities/quality metrics, and distribution fits.

## 2. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **Yes** | 461 activity instances with valid start/end timestamps; extract actual durations per activity-resource combo |
| `inter-arrival-times-agent` | **Yes** | 38 cases with bursty arrival pattern; extract gap and burst IATs |
| `quantities-quality-agent` | **No** | No quantity columns in log (1 workpiece per case); quality metrics (failure rates, early exit probs) already captured in variant routing spec |
| `distribution-fitting-agent` | **Yes** | Required for all extracted durations and IATs; small samples require careful distribution selection |

## 3. Processing Times / Durations Extraction

### 3.1 Source Data
- **Actual duration**: Computed from `start` rows only: `actual_duration = operation_end_time − time:timestamp`
- **Planned duration**: Parse `planned_operation_time` column (format: `"0 days HH:MM:SS"`) to seconds; extract as separate dataset for validation/comparison
- **Failure instances**: Include durations from failed activity instances (9 failures have valid `start` rows with valid timestamps)

### 3.2 Grouping Strategy
- **Primary grouping**: Activity × Resource (e.g., `/ov/burn` on `ov_1`, `/ov/burn` on `ov_2`)
- **Rationale**: Topology shows clear line assignments (Line 1: ov_1, mm_1, sm_1, wt_1, vgr_1, hbw_1; Line 2: ov_2, mm_2, sm_2, wt_2, vgr_2, hbw_2, dm_2). Activities on different resources may have different durations due to machine-specific characteristics.
- **Pooling rule**: If an activity-resource combo has fewer than 5 observations, pool within the resource class (e.g., all `/vgr/pick_up_and_transport` observations across vgr_1 and vgr_2). This applies primarily to low-frequency activities like `/dm/cylindrical_drill` (dm_2 only, ~4 cases) and `/pm/punch_*` activities (pm_1 only, ~6 cases total across 3 punch variants).
- **No further splitting**: Do not split by variant unless statistical evidence shows duration differs significantly between variants on the same activity-resource combo. Given small samples, default to pooling.

### 3.3 Cases to Exclude
- **None for duration extraction**: All 38 cases contribute valid duration data. Even early-exiting cases have valid durations for the activities they completed.
- **Censored activities**: None — the 24 incomplete cases are early exits (scrap), not window truncation. All their completed activities have valid end times.

### 3.4 Planned vs. Actual Durations
- Extract both planned and actual durations for every activity instance
- Use planned durations as a validation benchmark: compare mean actual vs. mean planned per activity-resource combo
- Flag combos where actual duration deviates >20% from planned for manual review

## 4. Inter-Arrival Times Extraction

### 4.1 Source Data
- Use `time:timestamp` from `scheduled` rows of the first activity (`/hbw/unload`) for each case
- **Include all 38 cases**, including the 3 failure-only cases (cases that fail at `/hbw/unload` or `/vgr/pick_up_and_transport`). These are real system arrivals, not artifacts.

### 4.2 Bursty Arrival Model
- **Two-level extraction**:
  1. **Gap IATs**: Time between bursts (mean ~394.7s, 13 gaps from 14 bursts)
  2. **Burst IATs**: Time within bursts (mean ~2.4s, ~90 intra-burst intervals)
- **Burst detection**: Use the existing burst detection results (14 bursts, mean burst size 2.7, range 1–9)
- **Burst size distribution**: Extract burst sizes as a discrete distribution (1–9 workpieces per burst)

### 4.3 Cases to Exclude
- **None**: All 38 arrivals are valid, including failed cases

## 5. Quantities and Quality Metrics

### 5.1 Decision: No Separate Extraction
- **Quantities**: Each case represents exactly 1 workpiece. No batch/lot size variation.
- **Quality metrics** already captured in the variant routing spec:
  - Failure rate: 9/461 = 1.95% per activity instance
  - Early exit probabilities per variant (from topology report)
  - Failure locations: `/hbw/unload` and `/vgr/pick_up_and_transport`
- **No additional columns** in the log provide quantity or quality data beyond what's already extracted

### 5.2 Failure/Rework Parameters (Extracted from Durations Agent)
- **Failure probability**: Extract per activity-resource combo (9 failures across 461 instances)
- **Retry behavior**: Observed failures result in immediate case exit (no retry). Model as early exits, not retries.
- **Failure delay**: Not applicable — failed cases exit without retry delay

## 6. Distribution Fitting Approach

### 6.1 Processing Time Distributions
- **Per activity-resource combo**: Fit candidate distributions (exponential, lognormal, gamma, Weibull) to actual durations
- **Model selection**: Use AIC (Akaike Information Criterion) for small samples; fall back to KS test if AIC is inconclusive
- **Minimum sample threshold**: Require ≥5 observations per combo. Below 5, use pooled resource-class distribution or fixed mean
- **Planned duration comparison**: Report mean actual vs. mean planned for each combo; flag significant deviations

### 6.2 Inter-Arrival Time Distributions
- **Gap IATs**: Fit to 13 gap observations (between bursts). Candidates: exponential, lognormal, gamma
- **Burst IATs**: Fit to ~90 intra-burst observations. Candidates: exponential, uniform (given short mean of 2.4s)
- **Burst sizes**: Model as discrete distribution (empirical frequencies for sizes 1–9)

### 6.3 Small Sample Handling
- **<5 observations**: Use fixed mean (deterministic) or pool with resource-class data
- **5–10 observations**: Fit distributions but report wide confidence intervals; prefer simpler distributions (exponential over gamma)
- **>10 observations**: Full distribution fitting with AIC selection

### 6.4 Distribution Fitting Priority
1. High-volume activities first: `/vgr/pick_up_and_transport` (~120 instances), `/hbw/*` (~60 instances), `/ov/burn` (~35 instances)
2. Medium-volume: `/mm/*`, `/sm/*`, `/wt/*` (~15–25 instances each)
3. Low-volume: `/dm/*`, `/pm/*`, `/hw/*` (<15 instances each) — may require pooling

## 7. Extraction Output Format

### 7.1 Processing Times
```json
{
  "activity": "/ov/burn",
  "resource": "ov_1",
  "actual_durations": [45.2, 47.1, 44.8, ...],
  "planned_durations": [47.0, 47.0, 47.0, ...],
  "n": 12,
  "mean_actual": 45.7,
  "mean_planned": 47.0,
  "deviation_pct": -2.8
}
```

### 7.2 Inter-Arrival Times
```json
{
  "gap_iats": [394.7, 412.3, 356.1, ...],
  "burst_iats": [2.4, 1.8, 3.1, ...],
  "burst_sizes": [3, 2, 4, 1, ...],
  "n_gaps": 13,
  "n_burst_iats": 90,
  "n_bursts": 14
}
```

### 7.3 Distribution Fits
```json
{
  "activity": "/ov/burn",
  "resource": "ov_1",
  "best_distribution": "lognormal",
  "parameters": {"mu": 3.82, "sigma": 0.15},
  "aic": 45.2,
  "n": 12,
  "ks_statistic": 0.08
}
```

## 8. Execution Order

1. **durations-processing-times-agent**: Extract actual and planned durations per activity-resource combo
2. **inter-arrival-times-agent**: Extract gap IATs, burst IATs, and burst sizes from all 38 case arrivals
3. **distribution-fitting-agent**: Fit distributions to all extracted durations and IATs; report best-fit parameters

## 9. Risk Mitigation

| Risk | Mitigation |
|---|---|
| Small samples for low-volume activities | Pool within resource class; use deterministic means if pooling still yields <5 |
| Planned vs. actual duration mismatch | Flag deviations >20% for manual review; use actual durations for simulation |
| Burst detection sensitivity | Use existing burst detection results; validate with visual inspection of arrival timeline |
| Distribution fit instability with small n | Prefer simpler distributions (exponential) over complex ones (gamma) for n<10 |
