# Extraction Plan Report

## 1. Overview

| Property | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` (576 rows × 19 columns) |
| Activity instances | 192 (184 success, 8 failure) |
| Cases | 18 (3 complete, 3 right-censored, 12 incomplete interior) |
| Variants | 9 (WF_101–WF_1107) |
| Activities | 20 distinct |
| Resources | 15 (9 resource classes) |
| Time window | 2021-07-06 15:08:27 → 16:01:31 (~3183 s) |

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | **YES** | Start/end timestamps exist for all 192 instances. Service durations computed as `operation_end_time` − `time:timestamp` at `start` transition. 20 activities require per-activity duration estimation. Sparse data requires pooling identical machines performing the same activity. |
| **inter-arrival-times-agent** | **YES** | 18 cases with bursty release pattern (6 bursts, mean burst size 2.83). Two-phase model required: initial near-simultaneous burst (first 8 cases) followed by steady-state arrivals. |
| **quantities-quality-agent** | **YES** | `quantity` parameter present (values: 4, 6, 8, 10). `workpiece_size` is context-dependent: categorical at `/ov/burn` (regular/middle/large/maxi), numeric at drill steps (30/40/50/60). Both require extraction. |
| **distribution-fitting-agent** | **YES** | All extracted parameters (durations, inter-arrivals, transport times) require distribution fitting. Small sample sizes (18 cases, 192 instances) necessitate careful distribution selection and goodness-of-fit reporting. |

## 3. durations-processing-times-agent

### 3.1 Duration Computation

- **Formula**: `service_time = operation_end_time − time:timestamp` where `lifecycle:transition = 'start'`
- **Do NOT use**: `complete_service_time` (includes queueing delay) or `planned_operation_time` (reference only)

### 3.2 Grouping Strategy

**Per-activity grouping** (primary): Extract durations for each of the 20 distinct activities.

**Pooling rules for sparse data**:
- Pool identical machines performing the **same activity**:
  - `/ov/burn`: pool ov_1 and ov_2 observations
  - `/mm/mill`: pool mm_1 and mm_2 observations
  - `/mm/deburr`: pool mm_1 and mm_2 observations
  - `/mm/drill`: pool mm_1 and mm_2 observations
  - `/sm/sort`: pool sm_1 and sm_2 observations
  - `/sm/transport`: pool sm_1 and sm_2 observations
  - `/wt/pick_up_and_transport`: pool wt_1 and wt_2 observations
- **Never pool across different activities** (e.g., `/mm/mill` ≠ `/mm/deburr` ≠ `/mm/drill`)
- `/vgr/pick_up_and_transport`: pool vgr_1 and vgr_2 (identical hardware, single transport-time distribution). Flag for revisit at modeling stage.
- `/hbw/unload`, `/hbw/store_empty_bucket`, `/hbw/get_empty_bucket`, `/hbw/store`: keep separate by activity name (hbw_1 vs hbw_2 may differ by role)

### 3.3 Failure Handling

- 8 failure events (HTTP 418/401) observed across the dataset
- Per directive: 418 and 401 are a **unified retry mechanism**
- **Exclusion rule**: Exclude failed attempts from duration estimation. Each retry appears as a new `event_id` and is treated as a separate process instance
- **Failure rate extraction**: Compute per-activity failure rates (failures / total attempts) for use in simulation retry logic
- One `event_id` = one attempt; the complete row is terminal

### 3.4 Cases to Exclude

| Case | Reason |
|---|---|
| WF_104_21, WF_108_18, WF_109_16 | Right-censored (cut by window end); excluded from routing inference per directive |
| WF_1107_17 | Excluded from routing inference per directive |
| Failed attempts (8 event_ids) | Excluded from duration estimation; used only for failure rate computation |

### 3.5 Sparsity Concerns

With only 18 cases and 20 activities, many activities have ≤5 observations. Pooling identical machines is essential. The distribution-fitting-agent must handle small-sample regimes and report confidence intervals.

## 4. inter-arrival-times-agent

### 4.1 Two-Phase Arrival Model

**Phase 1 — Initial Burst (first 8 cases)**:
- Extract timestamps of first 8 case arrivals (from `scheduled` transition)
- Model as near-simultaneous burst with mean burst IAT of 1.59 s
- Burst size distribution: extract from observed 6 bursts (mean size 2.83)

**Phase 2 — Steady-State Arrivals (cases 9–18)**:
- Extract inter-arrival times between case 9 and subsequent cases
- Model gap IAT (mean 452.95 s) and burst IAT separately
- Release pattern: open (bursty releases), not completion-triggered (0% within 5s/30s of completion)

### 4.2 Data Source

- Use `time:timestamp` where `lifecycle:transition = 'scheduled'` and `lifecycle:state = 'assigned'`
- Group by `case` to identify case-level arrival times
- Sort chronologically to compute inter-arrival times

### 4.3 WIP Context

- Max WIP: 12; Time-averaged WIP: 6.88
- No WIP cap observed (open release)
- This context informs whether arrival generation needs WIP-aware throttling

## 5. quantities-quality-agent

### 5.1 Quantity Parameter

- **Source**: `parameter_quantity` from parsed `parameters` column
- **Values observed**: 4, 6, 8, 10
- **Extraction**: Per-variant quantity distribution. Determine if quantity is deterministic per variant or stochastic
- **Simulation role**: Batch size / workpiece count per case

### 5.2 Workpiece Size (Context-Dependent)

| Activity | Type | Values | Handling |
|---|---|---|---|
| `/ov/burn` | **Categorical** | `regular`, `middle`, `large`, `maxi` | Deterministic per variant; extract variant→size mapping |
| Drill steps (`/mm/drill`, `/dm/cylindrical_drill`, `/dm/lower`) | **Numeric** | `30`, `40`, `50`, `60` | Numeric parameter; extract distribution per activity |

- **Do NOT pool** categorical and numeric interpretations
- At `/ov/burn`: `workpiece_size` determines burn duration (categorical → deterministic mapping per variant)
- At drill activities: `workpiece_size` is a numeric dimension that may affect processing time

### 5.3 Additional Parameters (Reference Only)

- `parameter_burn_workpiece_thickness`: `thin`, `thick` — note for modeling stage
- `parameter_use_nfc`: `true`, `false` — note for modeling stage
- `parameter_temper_intensity`: `ov_1_temper_high` — deterministic, note for modeling stage
- `parameter_sorting_machine_ejection_position`: `1.0`, `2.0`, `3.0` — stochastic uniform per topology report

## 6. distribution-fitting-agent

### 6.1 Scope

Fit distributions to all extracted parameters:
1. **Service times**: Per-activity (with pooling as specified in §3.2)
2. **Transport times**: Single distribution for `/vgr/pick_up_and_transport` (pooled vgr_1 + vgr_2)
3. **Inter-arrival times**: Two-phase model (burst IAT + gap IAT)
4. **Failure rates**: Per-activity Bernoulli rates

### 6.2 Small-Sample Protocol

- Many activities have ≤5 observations after pooling
- Use non-parametric empirical CDF as baseline
- Fit parametric candidates (exponential, lognormal, gamma, Weibull) where sample size permits
- Report Kolmogorov-Smirnov or Anderson-Darling p-values
- Flag distributions with insufficient data for parametric fitting
- Use bootstrapping for confidence intervals where possible

### 6.3 Distribution Candidates by Parameter Type

| Parameter | Recommended Candidates | Rationale |
|---|---|---|
| Processing times (machining) | Lognormal, Gamma, Weibull | Positive, right-skewed, variable CV |
| Transport times | Exponential, Lognormal | Positive, potentially low variance |
| hbw operations | Lognormal, Gamma | Positive, may have setup overhead |
| Inter-arrival (gap) | Exponential, Weibull | Positive, memoryless or shaped |
| Inter-arrival (burst IAT) | Uniform, Exponential | Very short, near-simultaneous |
| Failure rates | Bernoulli (per-activity) | Binary outcome per attempt |

## 7. Execution Order

1. **durations-processing-times-agent**: Extract all service times, apply pooling, exclude failures, compute per-activity statistics
2. **inter-arrival-times-agent**: Extract case arrival times, split into burst/steady-state phases, compute IATs
3. **quantities-quality-agent**: Parse quantity and workpiece_size, build variant→parameter mappings
4. **distribution-fitting-agent**: Fit distributions to all extracted parameters, report goodness-of-fit, flag low-confidence estimates

## 8. Known Limitations & Flags for Modeling Stage

| Issue | Impact | Flag |
|---|---|---|
| Very small sample (18 cases) | Low confidence in distribution fits | HIGH — use empirical CDFs as fallback |
| VGR pooling (vgr_1 + vgr_2) | Single transport distribution may mask route-specific differences | REVISIT at modeling stage |
| Right-censored cases (3) | Some durations may be truncated | Excluded from estimation |
| 12 incomplete interior cases | Partial activity sequences | Use available durations; exclude from routing |
| `workpiece_size` dual semantics | Categorical vs numeric by activity | Handled separately per §5.2 |
| Intra-case concurrency (3 pairs) | Overlapping steps affect effective throughput | Noted for modeling; durations are per-attempt |
| hbw priority queue | Non-FIFO affects waiting time decomposition | Handled in control policies, not durations |
