# Extraction Plan Report — Fischertechnik Lab A

## 1. Overview

This plan specifies which parameter extraction agents to deploy and how to configure them for the Fischertechnik Lab A manufacturing simulation. The source data contains 18 cases across 9 variants, with only 3 complete cases reaching the terminal activity `/hbw/store`. Data is sparse, requiring careful pooling strategies and conservative distribution choices.

## 2. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **YES** | Start/end timestamps available via `time:timestamp` with `start`/`complete` lifecycle transitions. Extract per-activity durations from all non-censored events. |
| `inter-arrival-times-agent` | **YES** | Case release timestamps available. Must model two-phase pattern: initial burst (first 8 cases) followed by steady-state arrivals. |
| `quantities-quality-agent` | **NO** | No quantity or quality measurement columns in the log schema. `burn_workpiece_size` is context-dependent (categorical at `/ov/burn`, numeric at drill steps) but is a process parameter, not an outcome metric. Failure/success is already captured in lifecycle transitions. |
| `distribution-fitting-agent` | **YES** | Required to fit distributions to extracted durations and inter-arrival times. Must handle sparse data with conservative choices. |

## 3. Service Time Extraction (durations-processing-times-agent)

### 3.1 Grouping Strategy

**Primary grouping: per activity** (not per activity × resource), with the following rationale and exceptions:

| Activity Group | Resources | Pooling Rationale |
|---|---|---|
| `/ov/burn` | ov_1, ov_2 | Same activity on identical hardware (both ovens). Pool across resources. |
| `/ov/temper` | ov_1 | Single resource. No pooling needed. |
| `/mm/mill` | mm_1, mm_2 | Same activity on similar machines. Pool per context guidance ("pool only machine pairs performing the same activity"). |
| `/mm/drill` | mm_1, mm_2 | Same activity on similar machines. Pool. |
| `/mm/deburr` | mm_1, mm_2 | Same activity on similar machines. Pool. |
| `/mm/transport_from_to` | mm_2 | Single resource. No pooling. |
| `/pm/punch_recesses` | pm_1 | Single resource, single variant (WF_103). |
| `/pm/punch_gill` | pm_1 | Single resource, single variant (WF_104). |
| `/pm/punch_ribbing` | pm_1 | Single resource, used by WF_109 and WF_1107. Pool across variants. |
| `/dm/lower` | dm_2 | Single resource, single variant (WF_102). |
| `/dm/cylindrical_drill` | dm_2 | Single resource, single variant (WF_1106). |
| `/sm/sort` | sm_1, sm_2 | Same activity on identical hardware. Pool. |
| `/sm/transport` | sm_1, sm_2 | Same activity on identical hardware. Pool. |
| `/hw/human_review` | hw_1 | Single resource. All variants converge here. |
| `/hbw/unload` | hbw_2 | Single resource. |
| `/hbw/store` | hbw_1 | Single resource. |
| `/hbw/store_empty_bucket` | hbw_2 | Single resource. |
| `/hbw/get_empty_bucket` | hbw_1 | Single resource. |
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | **DO NOT POOL** — different roles. vgr_2 does first transport from hbw_2; vgr_1 does all subsequent transports. Extract separately per resource. |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | **DO NOT POOL** — different lines with potentially different distances. Extract per resource. |

### 3.2 Failure Handling

- **8 failure events** (error codes 418 and 401) are treated as a unified retry mechanism.
- Each `event_id` represents one attempt. Failed attempts are **excluded from duration estimation** (they represent incomplete processing).
- The subsequent retry (new `event_id`, same activity) is included as a fresh attempt.
- Failure rates should be estimated **per activity** (not pooled across activities).
- Activities with failures: identify from data and report per-activity failure counts and rates.

### 3.3 Cases Excluded from Duration Estimation

| Case | Reason |
|---|---|
| WF_104_21 | Right-censored at window end |
| WF_108_18 | Right-censored at window end |
| WF_109_16 | Right-censored at window end |
| WF_1107_17 | Context-file exclusion |

Events from these cases are excluded from all parameter estimation.

### 3.4 Sparse Data Handling

With only 3 complete cases and 12 incomplete interior cases, many activities will have very few observations (often n=1–3). Strategy:
- Use all available observations from incomplete cases for activities that are fully observed within those cases.
- For activities with n ≤ 3 observations, flag for conservative distribution choice (e.g., deterministic or uniform) at the fitting stage.
- Never pool across different activities (e.g., never combine `/mm/mill` with `/mm/drill`).

## 4. Inter-Arrival Time Extraction (inter-arrival-times-agent)

### 4.1 Two-Phase Model

The arrival process must be modelled as two distinct phases:

| Phase | Description | Cases | Configuration |
|---|---|---|---|
| **Burst phase** | Initial near-simultaneous releases | First 8 cases | Extract intra-burst IATs (mean ~1.6 s). Model as fixed or near-zero IAT. |
| **Steady-state phase** | Regular releases after burst | Remaining cases | Extract inter-burst IATs (mean ~453 s). Fit distribution to gap times. |

### 4.2 Extraction Details

- **Burst identification**: The first 8 cases form the initial burst. Subsequent bursts are identified by groups of cases released within ~10 s of each other.
- **Burst size**: Mean 2.83 cases per burst. Extract burst sizes as a separate parameter.
- **Gap IATs**: Time between the last case of one burst and the first case of the next burst. Mean ~453 s.
- **Burst IATs**: Time between consecutive cases within a burst. Mean ~1.6 s.
- **Excluded cases**: WF_104_21, WF_108_18, WF_109_16, WF_1107_17 are excluded from IAT estimation.

### 4.3 Release Control

- Release rule: **Open (bursty releases)** — not completion-triggered.
- Max WIP observed: 12. Time-averaged WIP: 6.88.
- No capacity-based release control detected.

## 5. Distribution Fitting (distribution-fitting-agent)

### 5.1 Scope

Fit distributions to:
1. **Processing durations** per activity group (as defined in Section 3.1)
2. **Inter-arrival times**: burst IATs, gap IATs, burst sizes
3. **Transport times**: per VGR resource (vgr_1, vgr_2 separately) and per WT resource (wt_1, wt_2 separately)

### 5.2 Constraints for Sparse Data

- **n ≤ 2**: Use deterministic (fixed value = observed mean) or uniform[min, max] if multiple observations.
- **n = 3–5**: Prefer simple distributions (exponential, uniform, triangular). Avoid complex fits.
- **n ≥ 6**: Standard distribution fitting (exponential, normal, lognormal, gamma) with goodness-of-fit testing.
- Always prefer simpler distributions when AIC/BIC differences are small (< 2).

### 5.3 Transport Time Pooling

- **VGR**: Use a single transport-time distribution per VGR resource (vgr_1 and vgr_2 separately). Do not pool vgr_1 and vgr_2 due to different roles. Flag this decision for revisit at the modeling stage — if vgr_1 and vgr_2 are identical hardware, pooling may be justified later.
- **WT**: Extract per resource (wt_1, wt_2) due to different line distances.

## 6. burn_workpiece_size Handling

This column is context-dependent and must be handled differently per activity:

| Activity | Treatment | Rationale |
|---|---|---|
| `/ov/burn` | **Categorical, deterministic per variant** | Each variant has a fixed burn size. Not a stochastic parameter. |
| Drill activities (`/mm/drill`, `/dm/lower`, `/dm/cylindrical_drill`) | **Numeric** | Represents a measurable parameter that may vary. |

Do not extract `burn_workpiece_size` as a stochastic distribution. Use it as a deterministic variant attribute at `/ov/burn` and as a numeric context variable at drill steps.

## 7. Summary of Extraction Tasks

| Task | Agent | Input | Output |
|---|---|---|---|
| Per-activity durations | durations-processing-times-agent | Cleaned event log (excluding censored cases and failed attempts) | Duration samples grouped by activity |
| Two-phase IATs | inter-arrival-times-agent | Case release timestamps | Burst IATs, gap IATs, burst sizes |
| Per-resource transport times | durations-processing-times-agent | VGR and WT events | Duration samples per vgr_1, vgr_2, wt_1, wt_2 |
| Per-activity failure rates | durations-processing-times-agent | Failed events (error 418/401) | Failure counts and rates per activity |
| Distribution fitting | distribution-fitting-agent | All extracted samples | Fitted distributions with parameters |

## 8. Risks and Flags for Modeling Stage

1. **Extreme sparsity**: Many activities have n ≤ 3 observations. Distribution fits will be unreliable. Consider deterministic or uniform defaults.
2. **VGR pooling**: Currently extracting vgr_1 and vgr_2 separately. If modeling stage determines they are functionally identical, consider pooling.
3. **Cross-line routing (WF_104)**: Unusual routing pattern. Verify that extracted durations for line 2 activities (ov_2, mm_2) are consistent with other variants using those resources.
4. **Concurrent steps**: `/hbw/store_empty_bucket` overlaps with `/ov/burn` and `/vgr/pick_up_and_transport`. Ensure duration extraction does not double-count overlapping time.
5. **Right-censored cases**: 3 cases excluded. If these cases had unique activity sequences, some activities may have zero observations from complete cases.
