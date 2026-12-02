# Extraction Plan Report — Fischertechnik Lab C

## 1. Overview

This plan specifies which stochastic parameters must be extracted from the event log to parameterize the SimPy digital twin. The goal is to capture **actual observed behavior** (digital twin of real process), not planned/target behavior.

| Parameter | Extraction Needed | Sub-Agent |
|---|---|---|
| Service times per activity | ✅ Yes | `durations-processing-times-agent` |
| Inter-arrival times | ✅ Yes | `inter-arrival-times-agent` |
| Quantities / quality | ❌ No | `quantities-quality-agent` |
| Distribution fitting | ✅ Yes | `distribution-fitting-agent` |

## 2. Service Time Extraction

### 2.1 Data Source

- **Duration computation**: `actual_duration = operation_end_time − time:timestamp` (from `start` transition rows only).
- **Available instances**: 379 activity instances across 37 cases.
- **Planned operation time** (`planned_operation_time` column): retained as context only; **not used** for parameter estimation.

### 2.2 Grouping Strategy

Group service times **per activity × resource** where the topology shows resource-specific behavior. Otherwise group **per activity** only.

| Activity | Grouping | Resources | Rationale |
|---|---|---|---|
| `/hbw/unload` | Per activity | hbw_2 | Single resource |
| `/hbw/store_empty_bucket` | Per activity | hbw_2 | Single resource |
| `/hbw/get_empty_bucket` | Per activity | hbw_1 | Single resource |
| `/hbw/store` | Per activity | hbw_1 | Single resource |
| `/vgr/pick_up_and_transport` | Per activity × resource | vgr_1, vgr_2 | Different roles (vgr_2 = inbound Track 2; vgr_1 = Track 1 + post-processing); different workload profiles |
| `/ov/burn` | Per activity × resource | ov_1, ov_2 | Two separate ovens; Track 1 vs Track 2 |
| `/ov/temper` | Per activity | ov_1 | Single resource |
| `/wt/pick_up_and_transport` | Per activity × resource | wt_1, wt_2 | Track-specific resources |
| `/mm/mill` | Per activity | mm_1 | Single resource |
| `/mm/deburr` | Per activity × resource | mm_1, mm_2 | Used on both tracks |
| `/mm/drill` | Per activity | mm_2 | Single resource |
| `/mm/transport_from_to` | Per activity × resource | mm_1, mm_2 | Used on both tracks |
| `/sm/sort` | Per activity × resource | sm_1, sm_2 | Track-specific |
| `/sm/transport` | Per activity × resource | sm_1, sm_2 | Track-specific |
| `/pm/punch_gill` | Per activity | pm_1 | Single resource |
| `/pm/punch_recesses` | Per activity | pm_1 | Single resource |
| `/pm/punch_ribbing` | Per activity | pm_1 | Single resource |
| `/dm/lower` | Per activity | dm_2 | Single resource |
| `/dm/drill` | Per activity | dm_2 | Single resource |
| `/dm/cylindrical_drill` | Per activity | dm_2 | Single resource |
| `/hw/human_review` | Per activity | hw_1 | Single resource |

### 2.3 Cases to Include / Exclude

| Case Type | Count | Include in Service Time Estimation? | Rationale |
|---|---|---|---|
| Complete cases (all 13) | 13 | ✅ Yes | Full duration data |
| Incomplete interior cases (24) | 24 | ✅ Yes (partial durations) | These are NOT right-censored by the window edge. Each completed activity instance within these cases has a valid start→end duration. Only the *missing* (never-started) steps are excluded. |
| WF_104 cases (3, 0 complete) | 3 | ✅ Yes (partial durations) | Rework loop cases; all started activities have valid durations |
| Failed activity instances (5) | 5 | ❌ No | `lifecycle:state == 'failure'`; duration may be truncated or anomalous |

### 2.4 Outlier Handling

| Activity | Issue | Action |
|---|---|---|
| `/hbw/unload` | 0.03s outlier (data error) | **Exclude** this observation before fitting |
| `/ov/burn` | Planned time = 222s; actual observed mean ≈ 31s | Use **actual observed mean (~31s)**, not planned. The planned time is a target that doesn't reflect real oven behavior. |

### 2.5 Small Sample Warning

Some activity × resource combinations have very few observations (≤5). The distribution-fitting agent should:
- Report sample sizes for each group.
- Use conservative distribution choices (e.g., exponential or deterministic) when n < 10.
- Flag groups with n ≤ 3 for manual review.

## 3. Inter-Arrival Time Extraction

### 3.1 Arrival Process Structure

**Single global arrival process** into `hbw` (via `/hbw/unload`), followed by variant assignment according to process-model proportions.

- **Total arrivals**: 37 cases (all start within the observation window).
- **Initial WIP**: 0 (no cases in progress at t₀).
- **Variant split**: After arrival, each case is assigned a variant (WF_101…WF_1107) according to observed proportions.

### 3.2 Bursty Pattern

The arrival process exhibits **bursty releases**:

| Metric | Value |
|---|---|
| Burst count | 12 |
| Mean burst size | 3.08 cases |
| Mean gap IAT (between bursts) | 418.8 s |
| Mean within-burst IAT | 1.97 s |

### 3.3 Extraction Approach

Extract two distributions:
1. **Gap IAT**: Time between bursts (long gaps, ~419 s mean).
2. **Within-burst IAT**: Time between consecutive arrivals within a burst (short gaps, ~2 s mean).

Alternatively, extract a single empirical distribution of all 36 inter-arrival times and let the distribution-fitting agent determine if a mixture model is appropriate.

### 3.4 Variant Proportions

Use **all 37 cases** (not just complete cases) for variant-mix estimation:

| Variant | Count | Proportion |
|---|---|---|
| WF_1106 | 6 | 16.2% |
| WF_102 | 5 | 13.5% |
| WF_103 | 5 | 13.5% |
| WF_101 | 4 | 10.8% |
| WF_105 | 4 | 10.8% |
| WF_1107 | 4 | 10.8% |
| WF_104 | 3 | 8.1% |
| WF_108 | 3 | 8.1% |
| WF_109 | 3 | 8.1% |

## 4. Quantities / Quality — Skipped

**No extraction needed.** The event log contains no quantity columns (batch sizes, throughput volumes) or quality metrics (defect rates, yield). Quality-related behavior is already captured in the topology as:
- Early exit probabilities per variant (scrap/abandonment).
- WF_104 rework loop (probabilistic branch after `/hw/human_review`).

## 5. Distribution Fitting

### 5.1 Scope

Fit distributions to:
1. **Service times** for each activity × resource group (see §2.2).
2. **Inter-arrival times** (gap IAT and within-burst IAT, or single empirical distribution).

### 5.2 Candidate Distributions

| Parameter Type | Candidates (in priority order) |
|---|---|
| Service times | Exponential, Lognormal, Gamma, Weibull, Deterministic (for very low variance) |
| Gap IAT | Exponential, Lognormal, Gamma |
| Within-burst IAT | Exponential, Uniform, Deterministic |

### 5.3 Fitting Criteria

- Use **AIC/BIC** for model selection.
- Require **Kolmogorov-Smirnov p > 0.05** for acceptance.
- If no distribution passes KS test, fall back to **empirical distribution** (discrete).
- Report fitted parameters, sample size, KS statistic, and p-value for each group.

### 5.4 Special Cases

| Activity | Special Handling |
|---|---|
| `/ov/burn` | Force mean ≈ 31s (observed); do not use planned 222s. Fit distribution to actual durations. |
| `/hbw/unload` | Remove 0.03s outlier before fitting. |
| Low-sample groups (n ≤ 5) | Prefer exponential or deterministic; flag for review. |

## 6. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | ✅ **Yes** | 379 activity instances with valid start/end timestamps. Extract per activity × resource groups. Exclude 5 failed instances and 0.03s `/hbw/unload` outlier. |
| `inter-arrival-times-agent` | ✅ **Yes** | 37 case arrivals with bursty pattern. Extract gap IAT and within-burst IAT. |
| `quantities-quality-agent` | ❌ **No** | No quantity or quality columns in the event log. Quality behavior captured via early exits and rework in topology. |
| `distribution-fitting-agent` | ✅ **Yes** | Fit distributions to all extracted service times and inter-arrival times. Handle small samples conservatively. |

## 7. Summary of Key Decisions

1. **Actual behavior, not planned**: Use observed durations for all activities, especially `/ov/burn` (~31s actual vs 222s planned).
2. **Resource-specific grouping**: Split by resource for activities served by multiple resources (vgr, ov, wt, mm, sm). Single-resource activities are grouped by activity only.
3. **Include partial durations from incomplete cases**: 24 incomplete interior cases contribute valid durations for their completed steps. Only failed instances (5) are excluded.
4. **Bursty arrivals**: Model as two-component process (gap IAT + within-burst IAT) or single empirical distribution.
5. **Variant mix from all cases**: Use all 37 cases (including incomplete) for variant proportions.
6. **WF_104 rework**: Treated as probabilistic branch after human review; durations from 3 partial cases are included.
7. **Outlier removal**: `/hbw/unload` 0.03s observation is a data error and must be excluded.
