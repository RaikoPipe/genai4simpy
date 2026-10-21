# Extraction Plan Report — Fischertechnik Lab B

**Phase:** 3 — Parameter Extraction Planning  
**Dataset:** 1,383 rows, 461 activity instances, 38 workpiece cases, 9 variants  
**Observation window:** ~5,944 s (~99 min)  
**Generated from:** Column Mapping Report + Topology Report + Spec Sections

---

## 1. Parameters to Extract

| Parameter | Extract? | Source Columns | Notes |
|---|---|---|---|
| **Processing durations** | YES | `time:timestamp` (start) → `operation_end_time` (end) | 461 activity instances; compute `actual_duration` from `start` rows only |
| **Planned durations** | YES | `planned_operation_time` | Parse from `0 days HH:MM:SS` to seconds; extract as separate set for validation |
| **Inter-arrival times** | YES | `time:timestamp` of first activity (`/hbw/unload`) per case | All 38 cases including 3 failure-only cases; arrivals are real system inputs |
| **Failure probabilities** | YES | `lifecycle:state` (`failure` vs `success`) | 9 failures / 461 instances; extract per activity |
| **Quantities / Quality** | NO | — | No batch quantity or quality metric columns exist in dataset |

---

## 2. Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **YES** | 461 activity instances with valid start/end timestamps; planned durations available for comparison |
| `inter-arrival-times-agent` | **YES** | 38 cases with arrival timestamps; bursty pattern (14 bursts, mean size 2.7) requires compound modeling |
| `quantities-quality-agent` | **NO** | No quantity or quality columns in the cleaned dataset (11 columns); nothing to extract |
| `distribution-fitting-agent` | **YES** | All extracted parameters (durations, IATs, failure rates) require distribution fitting for simulation input |

---

## 3. Grouping Strategy

### 3.1 Processing Durations

**Primary grouping: activity-resource level**

Start at the finest granularity (activity × resource) because the topology shows deterministic resource assignment per variant. Most activities use exactly one resource (e.g., `/mm/mill` → `mm_1`, `/ov/burn` → `ov_1` or `ov_2` depending on variant).

**Split only where justified:**

| Activity | Resources Used | Samples | Action |
|---|---|---|---|
| `/vgr/pick_up_and_transport` | `vgr_1`, `vgr_2` | High (~120+ instances) | **Split** — check if durations differ between vgr_1 and vgr_2; split only if difference is measurable |
| `/ov/burn` | `ov_1`, `ov_2` | Moderate | **Split** — variant-dependent routing means different resources; keep separate |
| `/wt/pick_up_and_transport` | `wt_1`, `wt_2` | Moderate | **Split** — variant-dependent routing |
| `/mm/mill` | `mm_1`, `mm_2` | Moderate | **Split** — variant-dependent routing |
| `/mm/deburr` | `mm_1`, `mm_2` | Low-moderate | **Split** — variant-dependent routing |
| `/sm/sort` vs `/sm/transport` | `sm_1`, `sm_2` | Low | **Split** — different activities, different resources |
| All other activities | Single resource | Varies | **No split needed** — deterministic 1:1 mapping |

**Low-sample pooling rule:** If an activity-resource combo has fewer than 5 observations, pool within the resource class (e.g., all `mm` activities together) only if the activity is functionally similar. Otherwise, keep separate and flag for distribution-fitting-agent to use small-sample methods.

### 3.2 Inter-Arrival Times

**Grouping: compound burst model**

Do NOT fit a single distribution to all 37 inter-arrival times. The topology reveals a two-level process:
1. **Gap process:** Time between bursts (mean 394.7 s, 13 gaps)
2. **Burst process:** Time between cases within a burst (mean 2.4 s, mean burst size 2.7)

Extract both gap IATs and burst IATs separately for distribution fitting.

### 3.3 Failure Probabilities

**Grouping: per activity**

Compute failure rate = `failure_count / total_instances` for each of the 20 activities. With only 9 failures total, most activities will have 0 failures. Report per-activity rates and an overall rate (9/461 = 1.95%).

---

## 4. Case Handling

### 4.1 Cases Included in Each Extraction

| Extraction | Cases Used | Count |
|---|---|---|
| Inter-arrival times | All 38 cases (including 3 failure-only) | 38 |
| Processing durations | All 461 instances EXCEPT the 9 failed instances | 452 |
| Failure probabilities | All 461 instances | 461 |
| Planned durations | All instances with non-null `planned_operation_time` | ~461 |

### 4.2 Cases Excluded / Censored

| Category | Count | Action |
|---|---|---|
| Right-censored (window end) | 0 | N/A |
| Left-censored (before window) | 0 | N/A |
| Failed activity instances | 9 | Exclude from processing duration extraction; include in failure probability extraction |
| Early-exit cases (24 cases) | — | Include all completed activity instances from these cases; do NOT exclude entire cases |

**Rationale:** The 24 early-exit cases represent genuine process behavior (scrap/abandonment after human review or mid-process). Their completed activity instances contain valid processing times. Only the 9 failed instances are excluded from duration extraction because `lifecycle:state = failure` may indicate incomplete or abnormal processing.

### 4.3 Failure-Only Cases

3 cases have failures as their only or terminal events. These are:
- **Included** in inter-arrival time extraction (they are real arrivals)
- **Excluded** from processing duration extraction (no valid completed activities)
- **Included** in failure probability extraction

---

## 5. Planned vs Actual Durations

Extract `planned_operation_time` as a parallel dataset:
1. Parse `planned_operation_time` from `0 days HH:MM:SS` format to seconds
2. Compute `actual_duration` = `operation_end_time` − `time:timestamp` (from `start` rows)
3. For each activity, compare planned vs actual:
   - Mean planned vs mean actual
   - Ratio (actual / planned)
   - Variance ratio
4. Use planned durations as a sanity check: if actual durations are wildly different from planned, flag for review
5. In simulation, use **actual durations** (fitted distributions) as the primary input; planned durations serve as validation

---

## 6. Failure / Rework Parameters

### 6.1 Failure Probability

- **Overall rate:** 9 / 461 = 1.95%
- **Per-activity rates:** Extract for all 20 activities
- **Modeling:** Use Bernoulli trial with activity-specific probability in simulation
- **Behavior:** Failed instances cause immediate case termination (no retry observed)

### 6.2 Retry Delay

- **Not applicable:** No retries observed in the dataset
- **Simulation modeling:** Failed cases terminate; no retry logic needed
- **Flag:** If the real system has retry logic that wasn't captured in this 99-minute window, this should be added manually

### 6.3 Early Exit (Scrap/Abandonment)

Already captured in the spec as `early_exit_probability` and `early_exit_after` per variant. No additional extraction needed — these are structural parameters, not stochastic durations.

---

## 7. Distribution Fitting Strategy

| Parameter | Candidate Distributions | Notes |
|---|---|---|
| Processing durations (per activity) | Exponential, Lognormal, Gamma, Weibull | Start with exponential; use AIC/BIC to select; small samples (<10) may require pooling or default to exponential |
| Gap IATs (between bursts) | Exponential, Lognormal, Gamma | 13 gap observations; moderate sample |
| Burst IATs (within bursts) | Uniform, Exponential | 25 intra-burst observations; short durations (~2.4s mean) |
| Burst sizes | Poisson, Geometric | 14 bursts; mean 2.7 |
| Failure probabilities | Bernoulli | Per-activity; most will be 0 or very low |

**Small-sample handling:** Activities with fewer than 10 observations should:
1. First attempt fitting with all candidate distributions
2. If fit quality is poor (low p-value in goodness-of-fit), pool with functionally similar activities within the same resource class
3. If pooling is not possible, default to exponential with mean = sample mean and flag for manual review

---

## 8. Edge Cases and Assumptions

1. **Sub-second rounding:** 2 timestamp values appear twice (out of 1,383). No impact on duration computation.
2. **Concurrent activities:** 5 overlapping step pairs identified. These are structural (modeled in spec) and do not affect duration extraction — each activity instance has its own start/end times.
3. **`complete_service_time` column:** Includes queueing delay. Do NOT use for processing duration extraction. Use only for validation/analysis of total response time.
4. **WF_103 and WF_109:** No complete cases. Their activity instances are still valid for duration extraction (the activities that did complete have valid durations).
5. **Resource class inference:** Resource prefixes (hbw, vgr, mm, ov, wt, sm, pm, dm, hw) define functional groups. Use these for low-sample pooling when needed.

---

## 9. Extraction Order

1. **Inter-arrival times** (independent of other extractions)
2. **Processing durations** (requires lifecycle parsing: start → end)
3. **Planned durations** (parallel with processing durations)
4. **Failure probabilities** (requires state column)
5. **Distribution fitting** (depends on all above)

---

## 10. Deliverables

| Deliverable | Format | Description |
|---|---|---|
| Processing durations table | CSV | activity, resource, duration_s, planned_s, outcome |
| Inter-arrival times table | CSV | case_id, arrival_time_s, burst_id, gap_iat_s, burst_iat_s |
| Failure summary table | CSV | activity, total_instances, failure_count, failure_rate |
| Distribution fit results | JSON | Per-parameter: distribution_name, parameters, AIC, BIC, p_value |
| Planned vs actual comparison | CSV | activity, mean_planned, mean_actual, ratio, variance_ratio |
