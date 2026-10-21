# Extraction Plan Report — Fischertechnik Lab Manufacturing Simulation

## 1. Overview

This plan specifies which parameter extraction agents to deploy and how to extract stochastic parameters from the cleaned event log (`eventlog_cleaned.paracked`, 576 rows, 192 activity instances, 18 cases).

## 2. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| `durations-processing-times-agent` | **YES** | Start/end timestamps available for all 192 activity instances via `time:timestamp` and `operation_end_time` on `start` transition rows. |
| `inter-arrival-times-agent` | **YES** | Bursty arrival pattern observed: initial near-simultaneous burst (first 8 cases) followed by 7 bursts with ~377 s gaps. Two-phase modeling required. |
| `quantities-quality-agent` | **YES** | Parsed parameters `quantity` (33 non-null), `burn_workpiece_size` (57 non-null), `burn_workpiece_thickness` (39 non-null) exist and are context-dependent by activity. |
| `distribution-fitting-agent` | **YES** | Required for all extracted durations and inter-arrival times. Sparse data (18 cases) demands careful distribution selection. |

## 3. Processing Time Extraction

### 3.1 Duration Computation

- **Formula:** `duration = operation_end_time − time:timestamp` where `lifecycle:transition = "start"`.
- **Do NOT use** `complete_service_time` (includes queueing delay).
- **Exclude failed attempts:** 8 failure events (HTTP 418/401) are retryable. Extract durations only from successful completions (`lifecycle:state = "success"`). Each retry appears as a new `event_id` and is treated as a separate attempt.

### 3.2 Grouping Strategy

Group by **activity name** (the `concept:name` column). Pool across machines performing the same activity; never pool across different activities.

| Activity | Machines | Pool? | Notes |
|----------|----------|-------|-------|
| `/ov/burn` | ov_1, ov_2 | YES | Same activity, different machines |
| `/ov/temper` | ov_1 | — | Single machine |
| `/mm/mill` | mm_1, mm_2 | YES | Same activity across lines |
| `/mm/deburr` | mm_1, mm_2 | YES | Same activity across lines |
| `/mm/drill` | mm_1, mm_2 | YES | Same activity across lines |
| `/mm/transport_from_to` | mm_2 | — | Single machine, WF_1106 only |
| `/dm/lower` | dm_2 | — | Single machine |
| `/dm/cylindrical_drill` | dm_2 | — | Single machine |
| `/sm/sort` | sm_1, sm_2 | YES | Same activity across lines |
| `/sm/transport` | sm_1, sm_2 | YES | Same activity across lines |
| `/pm/punch_recesses` | pm_1 | — | Single machine |
| `/pm/punch_gill` | pm_1 | — | Single machine |
| `/pm/punch_ribbing` | pm_1 | — | Single machine |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | YES | Same activity across lines |
| `/hw/human_review` | hw_1 | — | Single shared resource |
| `/hbw/unload` | hbw_2 | — | Single machine |
| `/hbw/store_empty_bucket` | hbw_2 | — | Single machine |
| `/hbw/get_empty_bucket` | hbw_1 | — | Single machine |
| `/hbw/store` | hbw_1 | — | Single machine |
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | **Single distribution per VGR** | Identical hardware; pool vgr_1 and vgr_2 into one transport-time distribution. **Flag for revisit** at modeling stage if route-dependent differences emerge. |

### 3.3 Sparse Data Handling

With only 18 cases, many activities have very few observations (often 1–4 per activity). The agent should:
- Report sample sizes for each activity group.
- Flag activities with fewer than 5 observations as "insufficient data" and recommend using planned durations or expert estimates.
- Avoid overfitting; prefer simple distributions (exponential, deterministic) for very small samples.

## 4. Arrival Process Extraction

### 4.1 Two-Phase Model

Model inter-arrivals as two distinct phases:

| Phase | Cases | Pattern | Parameters to Extract |
|-------|-------|---------|----------------------|
| **Initial burst** | First 8 cases | Near-simultaneous releases | Burst IAT (~1.6 s), burst size distribution |
| **Steady-state** | Remaining 10 cases | 7 bursts, mean size 2.6 | Gap IAT (~377 s), burst size distribution |

### 4.2 Extraction Method

- Compute inter-arrival times from `time:timestamp` of `scheduled` transitions for the first activity (`/hbw/unload`) per case.
- Separate the first 8 cases (initial burst) from the remainder.
- For steady-state: extract gap IATs (time between bursts) and within-burst IATs separately.
- All 18 cases are used (including 4 right-censored cases) for arrival estimation, as arrivals are fully observed.

## 5. Quantities and Quality Parameters

### 5.1 `burn_workpiece_size`

**Context-dependent — separate by activity:**

| Activity | Type | Behavior |
|----------|------|----------|
| `/ov/burn` | Categorical, deterministic per variant | Each variant has a fixed burn size; extract as a lookup table (variant → size) |
| Drill steps (`/mm/drill`, `/dm/lower`, `/dm/cylindrical_drill`) | Numeric | If present, extract as a continuous parameter distribution |

### 5.2 `burn_workpiece_thickness`

- 39 non-null values, present at burn-related activities.
- Extract as a per-variant or per-activity parameter. If deterministic per variant, model as a lookup.

### 5.3 `quantity`

- 33 non-null values. Likely batch quantity for certain activities.
- Extract distribution per activity where present. If always 1, treat as deterministic.

### 5.4 Other Parsed Parameters

| Parameter | Non-null | Action |
|-----------|----------|--------|
| `start_position`, `end_position` | 342 each | Transport routing metadata; not stochastic parameters |
| `hbw_slot` | 138 | Warehouse slot assignment; not stochastic |
| `use_nfc` | 156 | Binary flag; extract if variant-dependent |
| `sorting_machine_ejection_position` | 18 | Uniform over {1, 2, 3} per topology report |
| `temper_intensity` | 15 | Per-variant parameter for `/ov/temper` |

## 6. Failure Modeling

### 6.1 Failure Rates

- **8 failures** out of 192 activity instances (4.2% failure rate).
- Failure types: HTTP 418 (precondition failure) and HTTP 401 (authentication failure).
- **Model as unified retry mechanism:** Both 418 and 401 trigger a re-attempt of the same activity. The retry appears as a new `event_id` with the same activity name.

### 6.2 Extraction

- Compute per-activity failure rates: `failure_count / total_attempts` (including retries).
- Extract retry durations separately (the failed attempt duration is excluded from service time estimation).
- Model retry as an immediate re-attempt with the same service time distribution.

## 7. Distribution Fitting

### 7.1 Scope

Fit distributions to:
1. Processing times per activity (20 activities, pooled where specified).
2. Transport times (single distribution for `/vgr/pick_up_and_transport`).
3. Inter-arrival times (two-phase: burst IAT and gap IAT).
4. Burst size distribution.

### 7.2 Constraints

- **Small sample warning:** Many activities have fewer than 5 observations. The agent must:
  - Report sample sizes and confidence intervals.
  - Prefer parsimonious distributions (exponential, deterministic, uniform).
  - Flag activities where distribution fitting is unreliable.
- **Goodness-of-fit:** Use KS test or AIC/BIC for model selection, but interpret cautiously with n < 10.

## 8. Cases and Data Exclusions

### 8.1 Right-Censored Cases

| Case ID | Variant | Status |
|---------|---------|--------|
| WF_104_21 | WF_104 | Retained for service times; excluded from routing inference |
| WF_108_18 | WF_108 | Retained for service times; excluded from routing inference |
| WF_109_16 | WF_109 | Retained for service times; excluded from routing inference |
| WF_1107_17 | WF_1107 | Retained for service times; excluded from routing inference |

### 8.2 Failed Attempts

- 8 failed activity instances are excluded from duration estimation.
- Retries (successful re-attempts) are included as normal observations.

### 8.3 No Exclusions For

- Early exits: 0 detected (no scrap/abandonment).
- Left-censored cases: 0 detected.

## 9. Execution Order

1. **`durations-processing-times-agent`** — Extract processing times per activity, pooling same-activity across machines. Extract transport times as single VGR distribution.
2. **`inter-arrival-times-agent`** — Extract two-phase arrival parameters (initial burst + steady-state gaps).
3. **`quantities-quality-agent`** — Extract `burn_workpiece_size` (categorical per variant at burn, numeric at drill), `burn_workpiece_thickness`, `quantity`, and other parsed parameters.
4. **`distribution-fitting-agent`** — Fit distributions to all extracted durations and inter-arrival times, with small-sample warnings.

## 10. Flags for Modeling Stage Revisit

| Flag | Description |
|------|-------------|
| VGR transport pooling | Single distribution used for vgr_1 and vgr_2; revisit if route-dependent timing differences are significant |
| Sparse activity data | Many activities have < 5 observations; consider using planned durations as priors |
| Failure rate estimation | Only 8 failures total; per-activity rates may be unreliable |
| Burst size distribution | Only 7 bursts observed; distribution may not generalize |
