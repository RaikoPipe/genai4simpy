# Extraction Plan Report — Fischertechnik Lab C

## 1. Scope and Data Summary

| Attribute | Value |
|---|---|
| Activity instances | 379 (374 success, 5 failure) |
| Cases (workpieces) | 37 (13 complete, 24 incomplete) |
| Distinct activities | 21 |
| Product variants | 9 |
| Observation window | ~91 min (5,461.5 s) |
| Duration source | `operation_end_time` − `time:timestamp` from `start`-transition rows |
| Service time source | `complete_service_time` (scheduled → complete, includes queueing) |

**Excluded cases**: 4 failure-ending cases (WF_101_26, WF_101_28, WF_103_27, WF_1107_13) are real scrap/early exits and excluded from duration estimation. 20 success-ending incomplete cases are missing data stubs — their observed activity instances **are included** in duration estimation (they completed successfully).

---

## 2. Agent Deployment Recommendations

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | **YES** | Actual processing durations available via `operation_end_time` − `time:timestamp` on `start` rows. 21 activities with 379 instances provide sufficient data for per-activity estimation. |
| **inter-arrival-times-agent** | **YES** | 37 case arrivals into `hbw_2/unload` define a single global arrival process. Bursty pattern (12 bursts, mean size 3.1, gap IAT ~419 s) requires explicit extraction and distribution fitting. |
| **quantities-quality-agent** | **NO** | No batch quantity columns exist. Quality is binary (success/failure) and already captured in the spec via early-exit probabilities and the WF_104 rework loop. No separate extraction needed. |
| **distribution-fitting-agent** | **YES** | Required to fit distributions to (a) per-activity processing durations and (b) inter-arrival times (burst IAT + gap IAT). Small sample sizes will constrain choices. |

---

## 3. Durations / Processing Times Extraction

### 3.1 Grouping Strategy

**Primary grouping: per activity** (not per activity × resource).

Rationale: The topology shows that most activities are executed by a single dedicated resource (e.g., `/ov/burn` → ov_1 or ov_2 depending on variant, `/mm/mill` → mm_1). Resource-specific grouping is only warranted where the same activity name is performed by different resources with potentially different durations.

**Exception — resource-specific grouping for VGR transport**:
- `/vgr/pick_up_and_transport` is executed by both `vgr_1` and `vgr_2` with different travel distances (Track 1 vs Track 2 vs cross-track). Extract durations grouped by `(activity, resource)` for this activity only.

**Exception — HBW activities**:
- `/hbw/unload` (hbw_2 only), `/hbw/store_empty_bucket` (hbw_1 or hbw_2), `/hbw/store` (hbw_1 only), `/hbw/get_empty_bucket` (hbw_1 only). These are already resource-specific by activity name, so per-activity grouping suffices.

### 3.2 Duration Computation

For each activity instance:
1. Filter to `start`-transition rows only.
2. Compute `actual_duration = operation_end_time − time:timestamp`.
3. Exclude the 4 failure-ending cases entirely.
4. Flag and exclude the `/hbw/unload` 0.03 s outlier (data error per context).

### 3.3 `/ov/burn` — Use Observed Mean

Per context instructions: use the **actual observed mean (~31 s)** for `/ov/burn`, not the planned target (222 s). The planned time represents a nominal cycle that is not reflective of actual behavior in this dataset. The agent should extract the observed distribution and report the empirical mean.

### 3.4 Activities with Very Few Observations

Some activities appear in only 1–3 complete cases. The agent should flag these and recommend using the observed mean with a fixed or narrow distribution (e.g., deterministic or exponential with small CV) rather than attempting full distribution fitting.

Low-count activities (estimated from topology):
- `/pm/punch_recesses` (WF_103 only, ~2 instances)
- `/pm/punch_ribbing` (WF_109 only, ~2 instances)
- `/pm/punch_gill` (WF_104 + WF_1107, ~5 instances)
- `/dm/lower` (WF_102 only, ~2 instances)
- `/dm/drill` (WF_1106 only, ~1 instance)
- `/dm/cylindrical_drill` (WF_1106 partial, ~1 instance)
- `/ov/temper` (WF_101, WF_103, WF_109, ~6 instances)
- `/mm/transport_from_to` (WF_1106, WF_1107, ~3 instances)

### 3.5 WF_104 Rework Loop

WF_104 has a quality rework loop: after `/hw/human_review`, the workpiece may loop back through `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn` → ... → `/sm/sort` → final transport. This is modelled as a **probabilistic branch** after human review. Duration extraction treats rework-loop activities as separate instances (they have their own `start`/`complete` rows) and includes them in the per-activity duration pool. No special handling needed — the rework loop is a routing concern, not a duration concern.

---

## 4. Inter-Arrival Times Extraction

### 4.1 Single Global Arrival Process

All 9 variants share a **single arrival stream** into `hbw_2/unload`. Variant assignment is determined by the process model proportions (spec probabilities), not by separate arrival processes.

### 4.2 Extraction Method

1. Identify case arrival times: the `scheduled`-transition timestamp of the first activity (`/hbw/unload`) for each case.
2. Compute inter-arrival times (IATs) between consecutive case arrivals.
3. Separate IATs into two regimes:
   - **Within-burst IATs**: consecutive arrivals within the same burst (mean ~2 s)
   - **Between-burst (gap) IATs**: time between the last arrival of one burst and the first of the next (mean ~419 s)

### 4.3 Burst Detection

Use the gap-to-burst ratio (~212×) to identify burst boundaries. A simple threshold approach: IATs > 60 s (well within the gap regime) mark burst boundaries. This yields 12 bursts with mean size 3.1.

### 4.4 Distribution Fitting Targets

- **Burst size**: Discrete distribution over {1, 2, ..., 9}; likely geometric or Poisson-truncated.
- **Within-burst IAT**: Continuous distribution (mean ~2 s); likely exponential or deterministic.
- **Gap IAT**: Continuous distribution (mean ~419 s); likely exponential.

---

## 5. Distribution Fitting

### 5.1 Processing Durations

For each activity (or activity × resource for VGR):
1. Collect all valid actual durations (excluding failures and the 0.03 s outlier).
2. Compute summary statistics: mean, std, min, max, CV.
3. Fit candidate distributions: exponential, lognormal, gamma, normal (truncated at 0).
4. Select the best-fitting distribution using AIC/BIC or Kolmogorov-Smirnov test.
5. For activities with < 5 observations, report the empirical mean and recommend a deterministic or exponential approximation.

### 5.2 Inter-Arrival Times

Fit distributions to:
- Burst sizes (discrete)
- Within-burst IATs (continuous)
- Gap IATs (continuous)

Given small sample sizes (12 bursts, ~37 IATs total), prefer simple parametric forms (exponential, geometric) over complex ones.

### 5.3 Constraints

- All durations must be positive (truncate or use distributions with support on (0, ∞)).
- `/ov/burn` mean must be ~31 s (observed), not 222 s (planned).
- `/hbw/unload` 0.03 s observation is excluded as a data error.

---

## 6. What to Skip and Why

| Item | Decision | Reason |
|---|---|---|
| `planned_operation_time` column | **Skip** for duration estimation | Planned times are targets, not actuals. Use observed `operation_end_time` − `time:timestamp` instead. Exception: use planned time only as a sanity check or fallback for activities with 0 valid observations. |
| `complete_service_time` column | **Skip** for processing duration | This includes queueing delay. Use only for validating total cycle times, not for service time parameters. |
| Quantities/batch sizes | **Skip entirely** | No batch quantity columns exist in the data. Each case is a single workpiece. |
| Quality yield rates | **Skip** | Quality is binary (success/failure) and already captured in the spec via early-exit probabilities. No separate yield parameter needed. |
| Activity × resource grouping (general) | **Skip** | Only VGR transport needs resource-specific grouping. All other activities are either resource-dedicated or have insufficient data to justify separate estimation. |
| Failure-ending activity durations | **Exclude** | 4 failure-ending cases are real scrap; their durations are not representative of normal processing. |
| `/hbw/unload` 0.03 s observation | **Exclude** | Data error per context instructions. |

---

## 7. Execution Order

1. **durations-processing-times-agent**: Extract per-activity (and VGR per-resource) processing durations from `start`-transition rows. Exclude failures and the 0.03 s outlier.
2. **inter-arrival-times-agent**: Extract case arrival times, detect bursts, compute within-burst and gap IATs.
3. **distribution-fitting-agent**: Fit distributions to (a) all extracted processing durations and (b) burst sizes, within-burst IATs, and gap IATs.

The **quantities-quality-agent** is not deployed.

---

## 8. Expected Outputs

| Agent | Output |
|---|---|
| durations-processing-times-agent | Per-activity duration statistics (mean, std, CV, n) and raw duration lists. VGR transport split by resource. |
| inter-arrival-times-agent | Case arrival timestamps, burst assignments, within-burst IATs, gap IATs, burst sizes. |
| distribution-fitting-agent | Fitted distribution parameters for each activity duration and each IAT regime. Goodness-of-fit metrics. |
