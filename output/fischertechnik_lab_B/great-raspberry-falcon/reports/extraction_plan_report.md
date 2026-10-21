# Extraction Plan Report — Fischertechnik Lab B

## 1. Scope and Data Summary

| Parameter | Value |
|-----------|-------|
| Source | `eventlog.parquet` (1,383 rows × 10 cleaned columns) |
| Activity instances | 461 (452 success, 9 failure) |
| Cases | 38 (14 complete, 24 early exit) |
| Activities | 20 unique types |
| Resources | 15 (9 resource classes) |
| Variants | 9 (WF_101–WF_1107) |
| Observation window | ~5,944 s (~99 min) |

## 2. Parameters to Extract

| Parameter | Source Column(s) | Granularity | Notes |
|-----------|-----------------|-------------|-------|
| **Processing times** | `operation_end_time` − `time:timestamp` (start transition) | Activity × Resource | Actual durations from successful completions |
| **Planned durations** | `planned_operation_time` | Activity × Resource | Extract separately for validation/comparison |
| **Inter-arrival times** | `time:timestamp` (first event per case) | Global (all cases) | Burst/gap decomposition |
| **Failure probabilities** | `lifecycle:state` = "failure" | Activity | Per-activity failure rate |
| **Retry delays** | Time between failed and retried instance | Activity | Delay between failure and retry on same resource |

## 3. Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| **durations-processing-times-agent** | ✅ Yes | Start/end timestamps exist for all 461 instances; extract actual and planned durations |
| **inter-arrival-times-agent** | ✅ Yes | 38 cases with timestamps; bursty arrival pattern confirmed |
| **quantities-quality-agent** | ✅ Yes | Failure outcomes present (9/461); extract failure probabilities and retry delays |
| **distribution-fitting-agent** | ✅ Yes | Required for all extracted parameters (service times, IATs, retry delays) |

## 4. Processing Time Extraction

### 4.1 Grouping Strategy

**Primary grouping**: Activity × Resource pair (e.g., `/ov/burn` on `ov_1` vs `ov_2`).

**Pooling rule**: For low-sample activity-resource combinations (≤3 observations), pool within the resource class (e.g., all `/ov/burn` durations across `ov_1` and `ov_2`). This applies to:
- `ov` class (ov_1, ov_2): `/ov/burn`, `/ov/temper`
- `mm` class (mm_1, mm_2): `/mm/mill`, `/mm/deburr`, `/mm/drill`
- `sm` class (sm_1, sm_2): `/sm/sort`, `/sm/transport`
- `wt` class (wt_1, wt_2): `/wt/pick_up_and_transport`
- `vgr` class (vgr_1, vgr_2): `/vgr/pick_up_and_transport`

**High-volume activities** requiring individual resource-level checks:
- `/vgr/pick_up_and_transport`: ~100+ instances across vgr_1 and vgr_2 — check for real duration differences before pooling
- `/hbw/unload`: hbw_2 only (no pooling needed)
- `/hbw/store`: hbw_1 only (no pooling needed)

### 4.2 Cases and Instances Excluded from Duration Estimation

| Exclusion | Reason |
|-----------|--------|
| Failed activity instances (9 total) | Failed attempts do not represent completed processing; excluded from duration estimation but used for failure probability |
| `WF_102_16` | Single-event truncation artifact; excluded from all estimation |

### 4.3 Planned vs. Actual Durations

Extract `planned_operation_time` as a parallel dataset:
- Parse timedelta strings to seconds
- Group by activity-resource pair (same grouping as actual durations)
- Compare planned vs. actual distributions for validation
- Flag activities where planned ≠ actual by >20% for review

## 5. Inter-Arrival Time Extraction

### 5.1 Case Selection

- **Include all 38 cases**, including the 3 failure-only cases (WF_102: 1 case, WF_104: 1 case, WF_109: 1 case)
- Rationale: Arrivals are real system inputs regardless of downstream outcome
- **Exclude**: `WF_102_16` (single-event truncation artifact)

### 5.2 Burst/Gap Decomposition

Per topology findings, arrivals follow a bursty pattern:
- **Burst IATs**: Extract inter-arrival times within bursts (mean ~2.4 s)
- **Gap IATs**: Extract inter-arrival times between bursts (mean ~394.7 s)
- **Burst sizes**: Extract distribution of cases per burst (mean 2.7, range 1–9)
- **Burst detection**: Use the 5-second threshold from topology analysis (releases within 5 s of each other = same burst)

### 5.3 Variant Mix

Extract variant probabilities from all 38 cases:

| Variant | Probability | Cases |
|---------|-------------|-------|
| WF_101 | 0.158 | 6 |
| WF_102 | 0.132 | 5 |
| WF_103 | 0.132 | 5 |
| WF_104 | 0.132 | 5 |
| WF_105 | 0.105 | 4 |
| WF_108 | 0.079 | 3 |
| WF_109 | 0.105 | 4 |
| WF_1106 | 0.105 | 4 |
| WF_1107 | 0.053 | 2 |

## 6. Failure and Rework Extraction

### 6.1 Failure Probabilities

Extract per-activity failure rates from the 9 observed failures:

| Activity | Failures | Total Instances | Failure Rate |
|----------|----------|-----------------|--------------|
| `/hbw/unload` | 4 | ~38 | ~10.5% |
| `/vgr/pick_up_and_transport` | 3 | ~100+ | ~3% |
| `/ov/burn` | 2 | ~38 | ~5.3% |

*(Exact counts to be computed during extraction)*

### 6.2 Retry Delays

For each failed instance, extract the time between:
1. The failure completion timestamp
2. The retry start timestamp (same activity, same case, second attempt)

Group retry delays by activity for distribution fitting.

### 6.3 Modelling Approach

- **Failure**: Model as Bernoulli trial at each activity (probability extracted from data)
- **Retry**: On failure, retry the same activity on the same resource after a delay (delay distribution extracted from data)
- **No deferral**: All failure/rework parameters extracted from data; no manual modelling

## 7. Distribution Fitting

### 7.1 Parameters Requiring Distribution Fitting

| Parameter | Sample Size (est.) | Candidate Distributions |
|-----------|-------------------|------------------------|
| Processing times (per activity-resource) | 2–40+ | Exponential, Lognormal, Gamma, Normal |
| Burst IATs | ~20–30 | Exponential, Uniform |
| Gap IATs | ~13–14 | Exponential, Lognormal, Gamma |
| Burst sizes | 14 bursts | Poisson, Geometric |
| Retry delays | 9 | Exponential, Constant |

### 7.2 Low-Sample Handling

- For activity-resource combos with <5 samples: use resource-class pooled distribution
- For retry delays (n=9): fit a single distribution across all activities unless clear differences exist
- For gap IATs (n≈14): fit with caution; consider non-parametric bootstrap for confidence intervals

## 8. Edge Cases and Decisions

| Edge Case | Decision |
|-----------|----------|
| Early exits (24 cases) | Not censored — these are real process terminations. Include in IAT extraction. Exclude incomplete activity durations from processing time estimation. |
| Failed instances | Exclude from duration estimation. Use for failure probability and retry delay extraction. |
| `WF_102_16` | Exclude entirely (single-event truncation artifact). |
| Low-sample activity-resource combos | Pool within resource class. |
| Planned vs. actual duration mismatch | Extract both; flag >20% differences for review. |
| Intra-case concurrency | Not a parameter extraction concern; handled in model structure (parallel SimPy processes). |
| Priority queue (hbw) | Not a parameter extraction concern; handled in model structure (simpy.PriorityResource). |

## 9. Extraction Order

1. **Inter-arrival times** (all 38 cases, burst/gap decomposition)
2. **Processing times** (successful completions only, activity-resource grouping)
3. **Planned durations** (parallel to processing times)
4. **Failure probabilities** (per activity)
5. **Retry delays** (per activity)
6. **Distribution fitting** (all extracted parameters)

## 10. Deliverables

| Deliverable | Format |
|-------------|--------|
| Processing time distributions | Per activity-resource (or pooled resource class) |
| Planned duration summary | Per activity-resource with actual vs. planned comparison |
| Arrival process parameters | Burst IAT, gap IAT, burst size distributions |
| Failure parameters | Per-activity failure probability |
| Retry delay parameters | Per-activity delay distribution |
| Variant mix | Probability table (9 variants) |
