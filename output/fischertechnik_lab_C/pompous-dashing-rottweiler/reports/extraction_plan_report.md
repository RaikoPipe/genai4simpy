# Extraction Plan Report — Fischertechnik Manufacturing Simulation

## 1. Scope and Data Summary

| Attribute | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` |
| Activity instances | 379 |
| Unique cases | 37 (13 complete, 24 truncated, 5 failures) |
| Unique activities | 21 |
| Unique resources | 15 (9 resource classes) |
| Observation window | 2021-07-01 18:48:23 → 20:19:25 (~5,462 s ≈ 91 min) |
| Variants | 9 (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107) |

## 2. Agent Deployment Recommendations

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | **YES** | Service times must be extracted per activity from actual start→end durations. Critical for digital twin fidelity. |
| **inter-arrival-times-agent** | **YES** | Single global arrival process into hbw must be characterised (burst/gap structure). |
| **quantities-quality-agent** | **NO** | No quantity or quality measurement columns exist in the event log. Quality is captured via failure states (1.3%) and WF_104 rework routing. |
| **distribution-fitting-agent** | **YES** | All extracted durations and inter-arrival times require distribution fitting for stochastic simulation. |

## 3. durations-processing-times-agent — Extraction Plan

### 3.1 Grouping Strategy

**Group by: activity** (not activity × resource)

Rationale: The topology shows resources are track-specific (Track 1 vs Track 2), but activities within each track are performed by a single dedicated resource. There is no evidence of resource-specific performance variation within an activity type. Grouping by activity maximises sample size for distribution fitting.

**Exception — `/vgr/pick_up_and_transport`**: This activity is performed by both `vgr_1` (shop-floor-1) and `vgr_2` (shop-floor-2). The topology shows these serve different physical zones. **Extract separately by resource** (`vgr_1` vs `vgr_2`) to capture potential zone-specific transport time differences.

### 3.2 Duration Computation

- **Processing time**: `operation_end_time − time:timestamp(start)` from the **start** transition row.
- **Note**: `operation_end_time` is a *planned* end time (start + planned_operation_time), not actual completion. For actual processing duration, compute from the start transition's timestamp to the complete transition's timestamp.
- **Planned vs actual**: Use **actual observed durations** (digital twin of real behaviour), not `planned_operation_time`.

### 3.3 Activities to Extract (21 total)

| Activity | Resource(s) | Notes |
|---|---|---|
| `/hbw/unload` | hbw_2 | Exclude 0.03s outlier (data error). Exclude 2 failure cases (WF_101_26, WF_101_28). |
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | **Split by resource**. Exclude 3 failure cases at vgr_1 (WF_103_27, WF_104_17, WF_1107_13). |
| `/hbw/store_empty_bucket` | hbw_2 | — |
| `/ov/burn` | ov_1, ov_2 | **Use observed mean ~31s**, not planned 222s. Planned time is preheat target, not actual burn duration. |
| `/ov/temper` | ov_1 | — |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | — |
| `/mm/mill` | mm_1, mm_2 | — |
| `/mm/deburr` | mm_1, mm_2 | — |
| `/mm/drill` | mm_2 | — |
| `/mm/transport_from_to` | mm_1, mm_2 | — |
| `/sm/sort` | sm_1, sm_2 | — |
| `/sm/transport` | sm_1, sm_2 | — |
| `/hw/human_review` | hw_1 | — |
| `/pm/punch_gill` | pm_1 | — |
| `/pm/punch_recesses` | pm_1 | Low sample (WF_103 optional step, ~1 case). |
| `/pm/punch_ribbing` | pm_1 | Low sample (WF_109, ~2 cases). |
| `/dm/lower` | dm_2 | Low sample (WF_102, ~2 cases). |
| `/dm/drill` | dm_2 | Low sample (WF_102/WF_1106, ~3 cases). |
| `/dm/cylindrical_drill` | dm_2 | Low sample (WF_1106, ~2 cases). |
| `/hbw/get_empty_bucket` | hbw_1 | — |
| `/hbw/store` | hbw_1 | — |

### 3.4 Cases to Exclude

| Exclusion Type | Cases | Count | Reason |
|---|---|---|---|
| **Failure cases** | WF_101_26, WF_101_28, WF_103_27, WF_104_17, WF_1107_13 | 5 | `lifecycle:state=failure` — abnormal termination, not representative of normal processing. |
| **Truncated cases** | 24 cases ending at non-terminal activities with `success` | 24 | Incomplete due to observation window. Exclude from duration estimation to avoid right-censored bias. |
| **Outlier** | `/hbw/unload` instance with 0.03s duration | 1 | Data error (physically impossible). |

**Total usable instances for duration estimation**: ~373 (379 − 5 failures − 1 outlier), further reduced by truncation exclusions.

### 3.5 Low-Sample Activities

Activities with ≤3 observations require special handling:
- `/pm/punch_recesses` (~1 case): Use planned_operation_time as fallback if insufficient data.
- `/pm/punch_ribbing` (~2 cases): Fit with caution; may need to pool with similar pm activities.
- `/dm/lower`, `/dm/drill`, `/dm/cylindrical_drill` (~2–3 cases each): Consider pooling dm activities if distributions are similar.

## 4. inter-arrival-times-agent — Extraction Plan

### 4.1 Arrival Process Definition

**Single global arrival process**: One order stream enters the system at `/hbw/unload`. Variant mix is determined by process-model proportions (9 variants as interleaved draws from the variant distribution).

### 4.2 Extraction Method

1. Extract **scheduled timestamps** of all `/hbw/unload` instances (first activity per case).
2. Compute inter-arrival times as consecutive differences.
3. Characterise the **burst/gap structure**:
   - **Bursts**: Groups of arrivals within short intervals (observed: mean burst size 3.1, mean burst IAT 2.0s).
   - **Gaps**: Long intervals between bursts (observed: mean gap IAT 419s).

### 4.3 Cases to Exclude

- **Failure cases at `/hbw/unload`** (WF_101_26, WF_101_28): Exclude from IAT computation as these represent failed releases, not valid arrivals.
- **Truncated cases**: Include in IAT computation — they represent valid arrivals that were simply not observed to completion.

### 4.4 Expected Output

- Burst IAT distribution (short intervals within bursts)
- Gap IAT distribution (long intervals between bursts)
- Burst size distribution (Poisson or geometric)
- Overall arrival rate: ~37 cases / 5462s ≈ 0.0068 cases/s ≈ 1 case per 147s

## 5. distribution-fitting-agent — Extraction Plan

### 5.1 Fitting Scope

Fit distributions to:
1. **Service times** for each activity (21 activities, with `/vgr/pick_up_and_transport` split into vgr_1 and vgr_2).
2. **Inter-arrival times** (burst IAT and gap IAT separately).

### 5.2 Candidate Distributions

| Parameter Type | Candidate Distributions | Priority |
|---|---|---|
| Service times (short, <10s) | Exponential, Uniform, Triangular | Exponential first |
| Service times (medium, 10–60s) | Normal, Lognormal, Gamma | Normal first |
| Service times (long, >60s) | Lognormal, Gamma, Weibull | Lognormal first |
| Burst IAT | Exponential, Uniform | Exponential first |
| Gap IAT | Exponential, Lognormal, Gamma | Exponential first |
| Burst size | Poisson, Geometric | Poisson first |

### 5.3 Fitting Criteria

- **Minimum sample size**: 5 observations per activity for reliable fitting. Activities with fewer samples should use planned_operation_time as deterministic fallback.
- **Goodness-of-fit**: Kolmogorov-Smirnov test (α=0.05), AIC/BIC for model selection.
- **Physical constraints**: All distributions must be bounded at 0 (no negative times).

### 5.4 Special Cases

- **`/ov/burn`**: Force mean to observed ~31s (not planned 222s). Fit distribution around this observed mean.
- **Low-sample activities**: If <5 observations, report planned_operation_time as deterministic value and flag for manual review.
- **`/vgr/pick_up_and_transport`**: Fit separate distributions for vgr_1 and vgr_2 if sample sizes permit (≥5 each). Otherwise, pool and fit single distribution.

## 6. Execution Order

1. **durations-processing-times-agent**: Extract all service times per activity (with vgr split).
2. **inter-arrival-times-agent**: Extract arrival process parameters.
3. **distribution-fitting-agent**: Fit distributions to all extracted durations and IATs.

## 7. Risk Register

| Risk | Impact | Mitigation |
|---|---|---|
| Low sample sizes for dm/pm activities | Poor distribution fits | Use planned_operation_time as deterministic fallback; flag for review. |
| Only 13 complete cases for routing validation | Routing probabilities may be imprecise | Use all 37 cases for activity-level duration estimation (truncated cases still have valid start→end times for activities they completed). |
| Short observation window (91 min) | May not capture full variability | Accept as-is; digital twin reflects observed behaviour during this window. |
| `/ov/burn` planned vs actual discrepancy (222s vs 31s) | Major duration error if using planned | Explicitly use observed mean ~31s. |
