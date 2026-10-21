# Extraction Plan Report — Fischertechnik Lab A

## 1. Overview

This plan specifies parameter extractions from the cleaned event log (576 rows, 192 activity instances, 18 cases, 20 activities, 15 resources) to support simulation model calibration.

**Sub-agents to deploy:**

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| durations-processing-times-agent | **Yes** | Start/end timestamps available; 192 activity instances with measurable durations |
| inter-arrival-times-agent | **Yes** | 17 case releases observed; two-phase bursty pattern requires extraction |
| quantities-quality-agent | **Yes** | `parameters` column contains `parameter_quantity` and `parameter_burn_workpiece_size` |
| distribution-fitting-agent | **Yes** | Required for all extracted durations and inter-arrival times |

---

## 2. Service Time Extraction (durations-processing-times-agent)

### 2.1 Duration Computation

- **Source**: `operation_end_time − time:timestamp` on rows where `lifecycle:transition == 'start'`
- **Exclude**: `complete_service_time` (includes queueing delay)
- **Exclude**: Failed attempts (8 instances with `response_status_code` 418/401) — these are retries, not completed service. Use only `lifecycle:state == 'success'` rows for duration estimation.
- **Retry semantics**: Each `event_id` = one attempt. A retry is a new `event_id` repeating the same activity. Failed attempts are excluded from duration estimation but counted for failure rate estimation.

### 2.2 Grouping Strategy

**Primary: Group by activity name** (`concept:name`). This applies to all 20 distinct activities.

**Pooling rules for sparse data:**
- Pool machine pairs performing the **same activity** across identical hardware:
  - `/mm/mill`: pool mm_1 and mm_2 observations
  - `/mm/deburr`: pool mm_1 and mm_2 observations
  - `/mm/drill`: pool mm_1 and mm_2 observations
  - `/ov/burn`: pool ov_1 and ov_2 observations
  - `/ov/temper`: pool ov_1 (only ov_1 has temper, no pooling needed)
  - `/sm/sort`: pool sm_1 and sm_2 observations
  - `/sm/transport`: pool sm_1 and sm_2 observations
  - `/hbw/unload`: hbw_2 only (no pooling)
  - `/hbw/store`: hbw_1 only (no pooling)
  - `/hbw/store_empty_bucket`: hbw_2 only (no pooling)
  - `/hbw/get_empty_bucket`: hbw_1 only (no pooling)
- **Never pool across different activities** — even if performed by the same resource class.

**VGR transport times:**
- Use a **single transport-time distribution per VGR resource class** (pool vgr_1 and vgr_2 for `/vgr/pick_up_and_transport`).
- Rationale: identical hardware, different roles (first transport vs. subsequent) but same activity semantics.
- **Flag for revisit at modeling stage**: if simulation shows role-dependent duration differences, split into vgr_1-specific and vgr_2-specific distributions.

**WT transport times:**
- Pool wt_1 and wt_2 for `/wt/pick_up_and_transport` (identical hardware).

### 2.3 Censored Cases

- **Right-censored activities**: Activities in cases WF_104_21, WF_108_18, WF_109_16 that are cut by the observation window end — exclude their durations if the `complete` transition is missing.
- **Incomplete interior cases** (12 cases): Retain all completed activity instances for duration estimation. Only the 4 cases listed in `initial_state.excluded_from_estimation` are excluded from routing inference, not from duration extraction.
- **Failure attempts**: 8 failed attempts excluded from duration estimation.

### 2.4 Failure Rate Extraction

- Extract per-activity failure rates from the 8 failure events.
- Treat `response_status_code` 418 (precondition failed, 7 occurrences) and 401 (auth error, 1 occurrence) as a **single unified retry mechanism**.
- Compute failure rate as: `failures / total attempts` per activity.
- Activities with failures: identify which activities had the 8 failures and report rates.

---

## 3. Inter-Arrival Time Extraction (inter-arrival-times-agent)

### 3.1 Two-Phase Arrival Model

Model inter-arrivals as **two-phase**:

| Phase | Description | Cases | IAT Characteristic |
|-------|-------------|-------|--------------------|
| Initial burst | Near-simultaneous releases | First ~8 cases | Burst IAT ≈ 1.6 s (mean) |
| Steady-state | Subsequent releases | Remaining ~9 releases | Gap IAT ≈ 453 s (mean) |

### 3.2 Extraction Method

- Identify case release times from the first `scheduled` transition per case.
- Sort by release time to compute inter-release intervals.
- Separate into burst IATs (within bursts) and gap IATs (between bursts).
- Burst detection: use the observed burst structure (mean burst size 2.833, burst IAT 1.589 s, gap IAT 452.95 s).
- **Do not model completion-triggered releases**: evidence shows 0% completion-triggered behavior.

### 3.3 Distribution Fitting

- Fit burst IAT distribution (likely exponential or deterministic given small values).
- Fit gap IAT distribution (likely exponential given large variance).
- Fit burst size distribution (discrete, mean ~2.8).

---

## 4. Quantities and Quality Extraction (quantities-quality-agent)

### 4.1 Parameter Parsing

Parse the `parameters` string-dict column into individual columns:
- `parameter_start_position`
- `parameter_end_position`
- `parameter_quantity`
- `parameter_burn_workpiece_size`
- `parameter_burn_workpiece_thickness`
- `parameter_hbw_slot`
- `parameter_use_nfc`
- `parameter_temper_intensity`
- `parameter_sorting_machine_ejection_position`

### 4.2 burn_workpiece_size — Context-Dependent Handling

| Activity | Type | Treatment |
|----------|------|-----------|
| `/ov/burn` | **Categorical, deterministic per variant** | Each variant specifies a fixed workpiece size for burn. Extract as categorical mapping: variant → workpiece_size. |
| `/mm/drill` (and related drill steps) | **Numeric** | Extract as continuous/numeric value. May vary within activity. |

### 4.3 Sorting Ejection Position

- `parameter_sorting_machine_ejection_position`: Stochastic, uniform over {1, 2, 3}.
- Extract observed values to confirm uniformity.

### 4.4 Quantity

- `parameter_quantity`: Extract and summarize per activity. Likely constant (1) for most activities.

---

## 5. Distribution Fitting (distribution-fitting-agent)

### 5.1 Distributions to Fit

| Parameter | Grouping | Sample Size (approx.) | Notes |
|-----------|----------|------------------------|-------|
| Service times | Per activity (20 groups) | Varies; many groups < 5 observations | Sparse data; use non-parametric or simple parametric fits |
| VGR transport time | Pooled (vgr_1 + vgr_2) | ~30-40 observations | Largest single group |
| HBW service times | Per activity (4 groups) | ~4-8 per group | Very sparse |
| Burst IAT | Single distribution | ~10-15 burst intervals | Small sample |
| Gap IAT | Single distribution | ~5-8 gap intervals | Very small sample |
| Failure rates | Per activity | 8 failures total | Report as empirical rates |

### 5.2 Fitting Strategy for Sparse Data

- **Groups with ≥ 10 observations**: Fit parametric distributions (exponential, lognormal, gamma) and select via AIC/BIC.
- **Groups with 5–9 observations**: Fit simple distributions (exponential, uniform) and report empirical mean ± CI.
- **Groups with < 5 observations**: Report empirical mean and median only; flag for data collection or pooling review.
- **Never pool across different activities** to increase sample size.

---

## 6. Cases and Data Exclusions Summary

| Category | Cases | Treatment |
|----------|-------|-----------|
| Complete cases (reached /hbw/store) | WF_101_30, WF_102_31, WF_1106_22 | Full data used for all extractions |
| Right-censored (window end) | WF_104_21, WF_108_18, WF_109_16 | Exclude incomplete activity durations; use completed activities |
| Incomplete interior (truncated) | 12 remaining cases | Use all completed activity instances for duration estimation |
| Excluded from routing inference | WF_104_21, WF_108_18, WF_109_16, WF_1107_17 | Retained for duration/IAT extraction |
| Failed attempts | 8 event instances | Excluded from duration estimation; used for failure rate estimation |

---

## 7. Items Flagged for Modeling-Stage Revisit

1. **VGR transport pooling**: Single distribution for vgr_1 and vgr_2. If simulation reveals role-dependent duration differences (first transport vs. subsequent), split distributions.
2. **Sparse service time groups**: Many activities have < 5 observations. Consider whether domain knowledge justifies pooling related activities (e.g., all HBW activities) — but only if operationally defensible.
3. **Failure rate estimation**: Only 8 failures across 192 instances (~4.2% overall). Per-activity rates may be unreliable; consider pooling failure rates across similar activities if needed.
4. **Gap IAT distribution**: Very few gap intervals (~5-8). Distribution fit will be uncertain; consider using empirical mean with wide confidence intervals.

---

## 8. Execution Order

1. **Parameter parsing** (quantities-quality-agent): Parse `parameters` column first — needed for context-dependent filtering.
2. **Duration extraction** (durations-processing-times-agent): Compute service times per activity, applying pooling rules.
3. **IAT extraction** (inter-arrival-times-agent): Extract two-phase arrival pattern.
4. **Failure rate extraction**: Compute per-activity failure rates from 8 failure events.
5. **Distribution fitting** (distribution-fitting-agent): Fit distributions to all extracted parameters.
