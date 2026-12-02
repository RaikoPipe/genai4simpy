# Extraction Plan Report — Fischertechnik Lab A

## 1. Overview

This plan specifies which simulation parameters to extract from the cleaned event log (`work_files/eventlog_cleaned.parquet`, 576 rows, 192 activity instances, 18 cases) and how to group the data for estimation.

## 2. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | Start/end timestamps exist for all 192 activity instances. Extract service times per activity. |
| inter-arrival-times-agent | **Yes** | Arrival process must be modeled as two-phase (burst + steady-state). |
| quantities-quality-agent | **Yes** | Relevant columns exist: `quantity`, `workpiece_size`, `workpiece_thickness`, `sorting_machine_ejection_position`. |
| distribution-fitting-agent | **Yes** | Required for all extracted durations, inter-arrivals, and failure rates. |

## 3. Service Time Extraction

### 3.1 Grouping Strategy

**Primary grouping**: Per activity (e.g., `/ov/burn`, `/mm/mill`, `/vgr/pick_up_and_transport`).

**Pooling rule for sparse data**: When an activity is performed by multiple machines of the same class, pool observations across those machines. Examples:
- `/ov/burn`: pool ov_1 and ov_2 observations
- `/mm/mill`: pool mm_1 and mm_2 observations
- `/mm/drill`: pool mm_1 and mm_2 observations
- `/mm/deburr`: pool mm_1 and mm_2 observations
- `/sm/sort`: pool sm_1 and sm_2 observations
- `/sm/transport`: pool sm_1 and sm_2 observations

**Never pool across different activities** (e.g., `/mm/mill` and `/mm/drill` are distinct and must remain separate).

### 3.2 Transport Times

Use a **single transport-time distribution per VGR resource**:
- `vgr_1`: all `/vgr/pick_up_and_transport` events on vgr_1
- `vgr_2`: all `/vgr/pick_up_and_transport` events on vgr_2

Rationale: vgr_1 and vgr_2 are identical hardware performing the same activity. Pooling by resource captures any subtle differences in travel distances while maximizing sample size. **Flag for revisit at the modeling stage** — consider merging into a single distribution if evidence supports it.

### 3.3 Duration Computation

For each activity instance, compute:
```
actual_duration = operation_end_time − time:timestamp
```
using only rows where `lifecycle:transition == 'start'`.

### 3.4 Cases to Exclude

Exclude right-censored and incomplete cases from service time estimation:
- **WF_104_21** (right-censored)
- **WF_108_18** (right-censored)
- **WF_109_16** (right-censored)
- **WF_1107_17** (incomplete interior)

These cases may have truncated durations that bias estimates.

## 4. Inter-Arrival Time Extraction

### 4.1 Two-Phase Model

Model arrivals as two distinct phases:

**Phase 1 — Initial burst**: The first 8 cases arrive in near-simultaneous bursts. Extract inter-arrival times for cases 1–8 separately. Characterize burst size distribution and within-burst IAT.

**Phase 2 — Steady-state**: Cases arriving after the initial burst. Extract inter-arrival times for cases 9–18. Characterize the gap process between bursts.

### 4.2 Computation

Compute inter-arrival times from the `scheduled` timestamp of the first activity (`/hbw/unload`) for each case, ordered chronologically.

## 5. Quantities and Quality Extraction

### 5.1 Columns to Extract

| Column | Activities | Notes |
|---|---|---|
| `quantity` | All activities | Workpiece quantity parameter |
| `workpiece_size` | `/ov/burn`, drill steps | Context-dependent (see 5.2) |
| `workpiece_thickness` | `/ov/burn` | Burn thickness parameter |
| `sorting_machine_ejection_position` | `/sm/sort` | Stochastic: uniform over {1, 2, 3} |

### 5.2 Context-Dependent `burn_workpiece_size`

Treat `workpiece_size` differently by activity:

- **At `/ov/burn`**: Categorical and deterministic per variant. Each variant specifies a fixed burn size. Extract as a lookup table: variant → workpiece_size.
- **At drill steps** (`/mm/drill`, `/dm/lower`, `/dm/cylindrical_drill`): Numeric parameter. Extract as a continuous variable and fit a distribution.

### 5.3 What to Skip

- `use_nfc`: Binary flag with no simulation impact (always true/false per activity, not stochastic).
- `hbw_slot`: Deterministic per variant/activity, already captured in routing.
- `start_position`, `end_position`: Deterministic routing parameters, not stochastic.
- `temper_intensity`: Deterministic per variant, not stochastic.

## 6. Failure Rate Extraction

### 6.1 Per-Activity Failure Rates

Extract failure rates per activity. Observed failures:
- 7× HTTP 418 (precondition failure)
- 1× HTTP 401 (authentication failure)

### 6.2 Unified Retry Mechanism

Treat HTTP 418 and 401 as a **single unified retry mechanism**. Both trigger a re-attempt (new `event_id` with the same activity). The complete row is terminal; a retry appears as a separate event_id.

Compute per-activity failure probability as:
```
failure_rate(activity) = failed_attempts(activity) / total_attempts(activity)
```

### 6.3 Event Semantics

- One `event_id` = one attempt
- The complete row (lifecycle:transition == 'complete') is terminal for that attempt
- A retry = new `event_id` repeating the same activity

## 7. Distribution Fitting

### 7.1 Scope

Fit distributions to:
1. Service times per activity (pooled by machine class where applicable)
2. Transport times per VGR resource (vgr_1, vgr_2)
3. Inter-arrival times (burst phase and steady-state phase separately)
4. Failure rates per activity (Bernoulli/binomial)
5. `workpiece_size` at drill steps (continuous)
6. `sorting_machine_ejection_position` (discrete uniform over {1, 2, 3})

### 7.2 Candidate Distributions

- **Service times**: Lognormal, Gamma, Normal (right-truncated if needed)
- **Inter-arrivals (steady-state)**: Exponential, Gamma, Weibull
- **Inter-arrivals (burst)**: Empirical or discrete distribution
- **Failure rates**: Bernoulli (per attempt)
- **Ejection position**: Discrete uniform {1, 2, 3}

### 7.3 Small Sample Warning

Many activities have fewer than 10 observations. Flag all distributions fitted from n < 15 for manual review. Prioritize goodness-of-fit tests (KS, AD) but rely on domain judgment for very small samples.

## 8. Summary of Extraction Tasks

| Task | Grouping | Sample Size (approx.) | Notes |
|---|---|---|---|
| `/hbw/unload` duration | Per activity | ~18 | Exclude censored cases |
| `/hbw/store_empty_bucket` duration | Per activity | ~14 | |
| `/hbw/get_empty_bucket` duration | Per activity | ~18 | |
| `/hbw/store` duration | Per activity | ~3 | Very small sample |
| `/ov/burn` duration | Pool ov_1 + ov_2 | ~12 | |
| `/ov/temper` duration | Per activity | ~6 | Small sample |
| `/mm/mill` duration | Pool mm_1 + mm_2 | ~6 | Small sample |
| `/mm/drill` duration | Pool mm_1 + mm_2 | ~5 | Very small sample |
| `/mm/deburr` duration | Pool mm_1 + mm_2 | ~8 | Small sample |
| `/mm/transport_from_to` duration | Per activity | ~1 | Single observation |
| `/sm/sort` duration | Pool sm_1 + sm_2 | ~5 | Small sample |
| `/sm/transport` duration | Pool sm_1 + sm_2 | ~8 | Small sample |
| `/pm/punch_*` duration | Per activity (3 types) | ~1–2 each | Very small samples |
| `/dm/lower` duration | Per activity | ~1 | Single observation |
| `/dm/cylindrical_drill` duration | Per activity | ~1 | Single observation |
| `/wt/pick_up_and_transport` duration | Per activity | ~12 | |
| `/hw/human_review` duration | Per activity | ~12 | |
| `/vgr/pick_up_and_transport` (vgr_1) | Per resource | ~50+ | Largest sample |
| `/vgr/pick_up_and_transport` (vgr_2) | Per resource | ~18 | |
| Inter-arrivals (burst) | First 8 cases | 7 IATs | |
| Inter-arrivals (steady-state) | Cases 9–18 | 9 IATs | |
| Failure rates | Per activity | 8 failures total | Unified 418+401 |
| `workpiece_size` (burn) | Per variant | 9 variants | Categorical lookup |
| `workpiece_size` (drill) | Per activity | ~5 | Numeric |
| Ejection position | Per activity | ~5 | Discrete uniform |
