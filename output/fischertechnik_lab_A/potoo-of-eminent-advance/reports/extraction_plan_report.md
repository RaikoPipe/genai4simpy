# Extraction Plan Report — Fischertechnik Lab A

## 1. Overview

This plan specifies parameter extractions needed for Phase 4 (simulation model parameterization) of the Fischertechnik Lab A manufacturing simulation. The event log contains 192 activity instances across 18 cases, 20 distinct activities, 15 resources, and 9 product variants, observed over ~53 minutes.

## 2. Agent Deployment Recommendations

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | ✅ YES | Actual service durations available via `operation_end_time − time:timestamp` on start rows (range: 0.02–245.7s). Needed for all 20 activities. |
| **inter-arrival-times-agent** | ✅ YES | Bursty arrival pattern confirmed: 6 bursts, mean burst size 2.83, gap IAT ~453s, burst IAT ~1.6s. First 8 cases form an initial burst at window start. |
| **quantities-quality-agent** | ✅ YES | `quantity` column present; `burn_workpiece_size` is context-dependent (categorical at /ov/burn, numeric at drill steps); `sorting_machine_ejection_position` is stochastic (uniform {1,2,3}). |
| **distribution-fitting-agent** | ✅ YES | Required for service times, transport times, inter-arrival gaps, burst sizes, and failure rates. |

## 3. Extraction Strategy by Parameter Type

### 3.1 Service Times (Processing Durations)

**Source:** `operation_end_time − time:timestamp` on **start rows** only.

**Grouping strategy:**
- **Primary grouping:** Per activity (e.g., `/ov/burn`, `/mm/mill`, `/mm/drill`).
- **Pooling rule for sparse data:** Pool only machine pairs performing the **same activity**. Examples:
  - `/ov/burn`: pool ov_1 and ov_2 observations (both perform burn)
  - `/mm/mill`: pool mm_1 and mm_2 observations
  - `/mm/deburr`: pool mm_1 and mm_2 observations
  - `/mm/drill`: pool mm_1 and mm_2 observations
  - `/sm/sort` and `/sm/transport`: pool sm_1 and sm_2 observations
  - `/wt/pick_up_and_transport`: pool wt_1 and wt_2 observations
- **Never pool across different activities** (e.g., do not pool `/mm/mill` with `/mm/drill` even though both use mm resources).
- **Single-instance activities** (e.g., `/pm/punch_recesses`, `/pm/punch_gill`, `/pm/punch_ribbing`, `/dm/lower`, `/dm/cylindrical_drill`, `/hw/human_review`): use observed values directly; flag low sample size for modeling-stage review.

**Failure handling:**
- 8 failure events (HTTP 418: 7, HTTP 401: 1) are **retryable**.
- Model failures with **per-activity failure rates**.
- Treat 418 and 401 as a **single unified retry mechanism** that triggers a re-attempt.
- Event semantics: one `event_id` = one attempt; the complete row is terminal. A retry appears as a new `event_id` repeating the same activity.
- Extract failure rates per activity from the ratio of failed event_ids to total event_ids for that activity.

### 3.2 Transport Times (VGR)

**Source:** `/vgr/pick_up_and_transport` activity durations.

**Grouping strategy:**
- **Single distribution per VGR resource** (vgr_1 and vgr_2 separately), as they are identical hardware with different role assignments.
- vgr_2: first transport from hbw_2 (shorter, fewer observations)
- vgr_1: all subsequent transports (longer tail, more observations)
- **Flag for revisit at modeling stage:** Consider pooling vgr_1 and vgr_2 into a single transport-time distribution if distributions are statistically indistinguishable.

### 3.3 Inter-Arrival Times

**Source:** Case start times (first `scheduled` transition per case).

**Model:** Bursty arrivals with two-level structure:
1. **Gap IAT** (between bursts): ~453s mean, CV=1.2 (high variance)
2. **Burst IAT** (within bursts): ~1.6s mean
3. **Burst size**: mean 2.83, observed 6 bursts

**Key note:** The first 8 cases form one burst at the start of the observation window. This is part of the observed burst size distribution, not an extra arrival stream.

**Extraction:**
- Extract gap IATs between burst start times
- Extract within-burst IATs
- Extract burst sizes (count of cases per burst)
- Fit distributions to each component

### 3.4 Quantities and Quality Parameters

**`quantity` column:**
- Extract per activity to check if quantity varies by activity or variant.
- Most activities handle single workpieces; flag any multi-quantity observations.

**`burn_workpiece_size` (context-dependent):**
- **At `/ov/burn`:** Categorical and deterministic per variant (linked to `process_model_id`). Extract as a lookup table: variant → workpiece_size.
- **At drill steps (`/mm/drill`, `/dm/cylindrical_drill`):** Numeric parameter. Extract distribution per activity.

**`sorting_machine_ejection_position`:**
- Stochastic: uniform over {1, 2, 3} per user specification.
- Verify observed distribution matches uniform assumption.

**`burn_workpiece_thickness`:**
- Categorical (thin/thick). Extract per variant to check if deterministic or stochastic.

**`temper_intensity`:**
- Extract per variant/activity to check if deterministic.

### 3.5 Waiting Times (Queue Times)

**Source:** `time:timestamp` on start row − `time:timestamp` on scheduled row.

**Extraction:**
- Extract per resource class to validate queue discipline assumptions.
- hbw: activity-priority queue (priority: /hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload)
- vgr: FIFO
- All others: FIFO (no contention observed; 100% extraneous waiting)

## 4. Cases and Censoring

### 4.1 Complete Cases (3 of 18)
- WF_101_31, WF_102_32, WF_1106_22
- Used for routing inference and full-cycle duration estimation.

### 4.2 Right-Censored Cases (3 of 18)
- WF_104_21, WF_108_18, WF_109_16
- Excluded from routing inference.
- **Retained for duration estimation** (partial sequences provide valid service time observations).

### 4.3 Incomplete Interior Cases (12 of 18)
- All remaining cases (including WF_1107_17, excluded per initial_state).
- Treated as window truncation per user guidance.
- **Retained for duration estimation** only.

### 4.4 Excluded from Routing Inference
- WF_104_21, WF_108_18, WF_109_16, WF_1107_17 (per `initial_state.excluded_from_estimation`)

## 5. Distribution Fitting Priorities

| Parameter | Priority | Sample Size Concern |
|---|---|---|
| Service times (per activity) | HIGH | Many activities have <10 observations; pooling same-activity machine pairs is essential |
| Transport times (vgr_1, vgr_2) | HIGH | vgr_2 has few observations; consider pooling with vgr_1 at modeling stage |
| Gap IAT (between bursts) | MEDIUM | Only 5-6 gap observations; high variance (CV=1.2) |
| Burst IAT (within bursts) | LOW | Many observations within bursts |
| Burst sizes | LOW | 6 observed bursts |
| Failure rates (per activity) | LOW | 8 total failures; most activities have 0-1 failures |
| Sorting ejection position | LOW | Uniform {1,2,3} per spec; verify with data |

## 6. Special Considerations

### 6.1 Intra-Case Concurrency
- `/hbw/store_empty_bucket` may overlap with `/ov/burn` and `/vgr/pick_up_and_transport`.
- This pipelining behavior means some activities start before the previous one releases its resource.
- Duration extraction is unaffected (service times are measured from start to end), but this matters for model logic.

### 6.2 Early Exits
- WF_101, WF_102: 50% rejection at `/hw/human_review` (based on 2 cases each).
- Other variants: early_exit_probability = 0 (mid-process stops = window truncation).

### 6.3 Cross-Line Routing
- WF_104 only: burns at ov_2 (line 2), then crosses to line 1 for deburr, transport, punch_gill.
- Only 1 observed case (incomplete); routing assumed intentional per user guidance.

## 7. Extraction Order

1. **Service times** (durations-processing-times-agent) — highest priority, feeds most model parameters
2. **Transport times** (durations-processing-times-agent) — VGR-specific extraction
3. **Inter-arrival times** (inter-arrival-times-agent) — burst model parameters
4. **Quantities/quality** (quantities-quality-agent) — context-dependent parameters
5. **Distribution fitting** (distribution-fitting-agent) — fit distributions to all extracted samples

## 8. Assumptions and Flags for Modeling Stage

1. **Low sample sizes:** Many activities have fewer than 10 observations. Distribution fitting may be unreliable; consider using empirical distributions or parametric fits with caution.
2. **VGR pooling:** vgr_1 and vgr_2 may be pooled into a single transport-time distribution if statistically justified.
3. **Failure retry timing:** Retry delays are not captured in the event log. The assumption of immediate retry needs validation.
4. **Burst arrival parameters:** Only 6 bursts in 53 minutes. Gap IAT distribution has high variance; more data would improve reliability.
5. **Early exit probability:** 50% for WF_101/WF_102 based on only 2 cases each. May not be representative.
