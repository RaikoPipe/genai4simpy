# Extraction Plan Report — Fischertechnik Lab A

**Generated from:** Column Mapping Report, Topology Report, Simulation Spec  
**Observation window:** 2021-07-06 15:08:27 → 16:00:49 UTC (~53.7 min)  
**Dataset:** 576 rows × 20 columns, 192 activity instances, 18 cases, 20 activities, 15 resources

---

## 1 Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| `durations-processing-times-agent` | **YES** | Primary extraction: service times for all 20 activities from start-row timestamps |
| `inter-arrival-times-agent` | **YES** | Two-phase arrival process: initial burst (first 8 cases) + steady-state gaps |
| `quantities-quality-agent` | **NO** | No stochastic quality/defect columns. `quantity` parameter is deterministic per variant. Only binary success/failure exists (handled as failure rates below). |
| `distribution-fitting-agent` | **YES** | Fit distributions to all extracted processing times, inter-arrival times, and failure rates |

---

## 2 Processing Time Extraction

### 2.1 Source Data

- **Duration formula:** `actual_duration = operation_end_time − time:timestamp` from **start transition rows only**
- **Why start rows:** Scheduled→start includes queueing delay; start→complete captures pure service time
- **Validation:** Mean actual_duration = 31.9s vs complete_service_time = 114.7s (queueing contamination confirmed)

### 2.2 Grouping Strategy

**Rule: Group by activity. Pool only machine pairs performing the same activity. Never pool across different activities.**

| Activity | Resource(s) | Grouping | Observations (est.) | Notes |
|----------|------------|----------|---------------------|-------|
| `/hbw/unload` | hbw_2 | Per activity | ~15 | All variants except WF_104 |
| `/hbw/store_empty_bucket` | hbw_2 | Per activity | ~14 | All variants except WF_1106 |
| `/hbw/get_empty_bucket` | hbw_1 | Per activity | ~15 | Canonical ending |
| `/hbw/store` | hbw_1 | Per activity | ~3 | Only 3 complete cases; **flag for revisit** |
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | **Single distribution per VGR class** | ~70 | Identical hardware; pool vgr_1 and vgr_2 |
| `/ov/burn` | ov_1, ov_2 | **Pool ov_1 + ov_2** | ~15 | Same activity on identical ovens |
| `/ov/temper` | ov_1 | Per activity | ~5 | Only Line 1 variants |
| `/mm/mill` | mm_1, mm_2 | **Pool mm_1 + mm_2** | ~5 | Same activity on identical mills |
| `/mm/drill` | mm_1, mm_2 | **Pool mm_1 + mm_2** | ~5 | Same activity on identical mills |
| `/mm/deburr` | mm_1, mm_2 | **Pool mm_1 + mm_2** | ~10 | Same activity on identical mills |
| `/mm/transport_from_to` | mm_2 | Per activity | ~2 | WF_1106 only; **very sparse, flag** |
| `/sm/sort` | sm_1, sm_2 | **Pool sm_1 + sm_2** | ~5 | Same activity on identical sorters |
| `/sm/transport` | sm_1, sm_2 | **Pool sm_1 + sm_2** | ~10 | Same activity on identical sorters |
| `/pm/punch_recesses` | pm_1 | Per activity | ~2 | WF_103 only; **very sparse, flag** |
| `/pm/punch_gill` | pm_1 | Per activity | ~1 | WF_104 only; **very sparse, flag** |
| `/pm/punch_ribbing` | pm_1 | Per activity | ~3 | WF_109, WF_1107; **sparse, flag** |
| `/dm/lower` | dm_2 | Per activity | ~3 | WF_102 only; **sparse, flag** |
| `/dm/cylindrical_drill` | dm_2 | Per activity | ~2 | WF_1106 only; **very sparse, flag** |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | **Pool wt_1 + wt_2** | ~15 | Same activity on identical water tanks |
| `/hw/human_review` | hw_1 | Per activity | ~15 | All variants; single resource |

### 2.3 Exclusions from Processing Time Extraction

1. **Failed attempts (8/192):** Exclude rows where `lifecycle:state = failure` (HTTP 418 or 401). These are retryable errors; the successful retry provides the valid processing time.
2. **Right-censored cases:** Exclude all activity instances from WF_104_21, WF_108_18, WF_109_16 (cut by window end).
3. **Incomplete interior cases (12 cases):** Include their completed activity instances. These cases stopped mid-process but their finished activities have valid durations.

### 2.4 Sparse Data Handling

Activities with ≤3 observations are flagged for revisit at the modeling stage:
- `/hbw/store` (3 obs — only complete cases)
- `/mm/transport_from_to` (2 obs)
- `/pm/punch_gill` (1 obs)
- `/dm/cylindrical_drill` (2 obs)
- `/pm/punch_recesses` (2 obs)
- `/dm/lower` (3 obs)
- `/pm/punch_ribbing` (3 obs)

**Strategy:** Extract what's available. The distribution-fitting agent will flag these for potential use of planned_operation_time as fallback or for expert elicitation.

---

## 3 Inter-Arrival Time Extraction

### 3.1 Two-Phase Model

The arrival process has two distinct phases:

| Phase | Description | Cases | Extraction Method |
|-------|-------------|-------|-------------------|
| **Initial burst** | Near-simultaneous arrivals at window start | First 8 cases | Extract IATs between case start times within burst |
| **Steady-state** | Burst/gap pattern after initial load | Remaining 10 cases | Extract burst IATs (~1.6s mean) and gap IATs (~377s mean) separately |

### 3.2 Case Start Time Definition

- **Case start time:** Timestamp of the first activity's `start` transition for each case
- **First activity:** `/hbw/unload` for most variants; `/vgr/pick_up_and_transport` for WF_104
- **Burst boundary:** First 8 cases (based on topology report burst analysis)

### 3.3 Extraction Details

1. Compute case start times for all 18 cases
2. Sort by start time
3. Split into burst (first 8) and steady-state (remaining 10)
4. For steady-state: identify burst boundaries using gap IAT threshold (e.g., IAT > 100s = gap)
5. Extract two distributions: burst IAT (within-burst spacing) and gap IAT (between-burst spacing)

---

## 4 Failure Rate Extraction

### 4.1 Unified Retry Mechanism

- **HTTP 418 (precondition failed):** 7 occurrences
- **HTTP 401 (auth error):** 1 occurrence
- **Treatment:** Both codes trigger a retry → model as a single unified failure mode
- **Failure rate:** Per-activity failure probability = (failed attempts) / (total attempts including retries)

### 4.2 Extraction Method

1. Count failed attempts per activity (from `lifecycle:state = failure` rows)
2. Count total attempts per activity (including successful retries)
3. Compute empirical failure rate per activity
4. Activities with 0 failures: rate = 0 (or use pooled estimate if appropriate)

### 4.3 Event Semantics

- **One event_id = one attempt.** The complete row is terminal.
- A retry appears as a **new event_id** repeating the same activity.
- Failed attempts are excluded from processing time extraction but counted for failure rate estimation.

---

## 5 Parameter Handling

### 5.1 `burn_workpiece_size` — Context-Dependent

| Activity | Type | Values | Handling |
|----------|------|--------|----------|
| `/ov/burn` | **Categorical, deterministic** | `regular`, `large`, `maxi`, `middle` | Deterministic per variant; no distribution needed |
| `/mm/drill` | **Numeric** | `30`, `40`, `50`, `60` | Numeric parameter; may affect processing time — check for correlation |

### 5.2 Other Parameters

- `quantity`: Deterministic per variant (4, 6, 8, 10); not stochastic
- `start_position`, `end_position`: Routing context; not simulation parameters
- `parameter_burn_workpiece_thickness`: Binary (thin/thick); check if it affects processing times
- `parameter_temper_intensity`: Oven-specific; check if it affects /ov/temper duration

---

## 6 Distribution Fitting Plan

### 6.1 Processing Time Distributions

| Activity Group | Strategy |
|---------------|----------|
| Well-sampled (n ≥ 5) | Fit parametric distributions (exponential, lognormal, gamma, Weibull); select via AIC/BIC |
| Moderately sampled (3 ≤ n < 5) | Fit but flag for sensitivity analysis; consider using planned_operation_time as reference |
| Very sparse (n < 3) | Flag for expert elicitation or use planned_operation_time as deterministic fallback |

### 6.2 Inter-Arrival Distributions

| Phase | Strategy |
|-------|----------|
| Burst IAT | Fit to within-burst spacing (~1.6s mean); likely uniform or exponential |
| Gap IAT | Fit to between-burst spacing (~377s mean); likely exponential or deterministic |
| Burst size | Empirical distribution (mean 2.57, range 1–8) |

### 6.3 Failure Rate Distributions

- Per-activity Bernoulli trial with estimated p
- If data too sparse for per-activity rates, pool across activities within the same resource class

---

## 7 Dependencies Between Extraction Tasks

```
┌─────────────────────────────────┐
│  durations-processing-times     │
│  - Exclude failures             │
│  - Exclude right-censored       │
│  - Group by activity            │
└──────────────┬──────────────────┘
               │ feeds into
               ▼
┌─────────────────────────────────┐
│  distribution-fitting-agent     │
│  - Fit processing time dists    │
│  - Fit IAT dists                │
│  - Fit failure rates            │
└─────────────────────────────────┘

┌─────────────────────────────────┐
│  inter-arrival-times-agent      │
│  - Two-phase extraction         │
│  - Burst vs gap IATs            │
└──────────────┬──────────────────┘
               │ feeds into
               │ (same distribution-fitting-agent)

┌─────────────────────────────────┐
│  Failure rate extraction        │
│  - Per-activity counts          │
│  - Unified 418/401 treatment    │
└──────────────┬──────────────────┘
               │ feeds into
               │ (same distribution-fitting-agent)
```

**No circular dependencies.** All three extraction streams feed into the single distribution-fitting agent.

---

## 8 Summary of Decisions

| Decision | Rationale |
|----------|-----------|
| Pool VGR transport times | Identical hardware (vgr_1, vgr_2); single distribution per resource class |
| Pool same-activity across machines | mm_1/mm_2 for mill/drill/deburr; sm_1/sm_2 for sort/transport; ov_1/ov_2 for burn |
| Never pool across activities | Different activities have different physical processes |
| Exclude failed attempts from durations | Retries provide valid processing times; failures are transient errors |
| Unified 418/401 failure mode | Both trigger retry; model as single Bernoulli failure per attempt |
| Two-phase arrival model | Data shows clear burst/gap structure (1.6s vs 377s IATs) |
| Flag sparse activities (n < 3) | Insufficient data for reliable distribution fitting; revisit at modeling stage |
| burn_workpiece_size context-dependent | Categorical at /ov/burn, numeric at drill steps; handle separately |

---

## 9 Revisit Flags for Modeling Stage

1. **VGR transport pooling:** Single distribution used for both vgr_1 and vgr_2; validate that transport distances don't create systematic differences
2. **Sparse activities:** `/hbw/store`, `/mm/transport_from_to`, `/pm/punch_gill`, `/dm/cylindrical_drill`, `/pm/punch_recesses`, `/dm/lower`, `/pm/punch_ribbing` — consider planned_operation_time fallback
3. **Failure rates:** Only 8 failures total; per-activity rates may be unreliable. Consider pooling or using a global failure rate
4. **Right-censored cases:** 3 cases excluded; if additional data becomes available, re-estimate
5. **burn_workpiece_size at drill steps:** Check if numeric values correlate with processing times; if so, consider conditional distributions
