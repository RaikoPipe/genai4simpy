# Extraction Plan Report

## 1. Overview

This plan specifies parameter extraction from the cleaned event log (`eventlog_cleaned.parquet`, 576 rows / 192 activity instances / 18 cases) to support discrete-event simulation of the Fischertechnik lab.

| Attribute | Value |
|---|---|
| Activity instances | 192 (184 success, 8 failure) |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107) |
| Time span | ~3183 s (2021-07-06 15:08:27 → 15:62:51) |
| Cases excluded from estimation | WF_104_21, WF_108_18, WF_109_16, WF_1107_17 |

---

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | ✅ YES | Service times computable from `time:timestamp` (start) and `operation_end_time` (end) on `lifecycle:transition = 'start'` rows. All 20 activities have duration data. |
| **inter-arrival-times-agent** | ✅ YES | Case-level arrival timestamps available via `time:timestamp` on `scheduled` transitions. Two-phase arrival pattern (burst + steady-state) must be modeled. |
| **quantities-quality-agent** | ⚠️ PARTIAL | `quantity` column exists (33 non-null values) but is sparse. `burn_workpiece_size` (57 non-null) is context-dependent. No explicit quality metric columns beyond success/failure outcomes. Deploy only for `quantity` extraction where present. |
| **distribution-fitting-agent** | ✅ YES | Required for all extracted durations, inter-arrivals, and transport times. Must fit distributions per activity group and per VGR resource. |

---

## 3. Extraction Details by Agent

### 3.1 durations-processing-times-agent

**What to extract:** Service durations (processing times) for each activity.

**Duration computation:**
- Actual service duration = `operation_end_time` − `time:timestamp` where `lifecycle:transition = 'start'`.
- Do NOT use `complete_service_time` (includes queueing delay).

**Grouping strategy:**

| Grouping Key | Activities | Rationale |
|---|---|---|
| **Per activity** (default) | All activities | Standard grouping; each activity has its own duration distribution. |
| **Per activity × resource** (resource-specific) | `/vgr/pick_up_and_transport` | VGR transport times vary by route (start_position → end_position). Pool by VGR resource (`vgr_1` vs `vgr_2`) as identical hardware with a single distribution per resource. Flag for revisit at modeling stage. |
| **Pooled machine pairs** | `/mm/mill` (mm_1, mm_2), `/mm/deburr` (mm_1, mm_2), `/mm/drill` (mm_1, mm_2), `/ov/burn` (ov_1, ov_2), `/sm/sort` (sm_1, sm_2), `/sm/transport` (sm_1, sm_2), `/hbw/unload` (hbw_1, hbw_2), `/hbw/store` (hbw_1, hbw_2), `/hbw/store_empty_bucket` (hbw_1, hbw_2), `/hbw/get_empty_bucket` (hbw_1, hbw_2), `/wt/pick_up_and_transport` (wt_1, wt_2) | Machine pairs performing the **same activity** may be pooled when sample sizes are sparse. Never pool across different activities. |

**Failure handling:**
- 8 failures (response_status_code 401 or 418) out of 192 instances.
- Treat 401 and 418 as a **single unified retry mechanism**: a failure triggers a re-attempt, which appears as a new `event_id` repeating the same activity.
- Extract **per-activity failure rates** from the ratio of failed attempts to total attempts.
- Duration extraction includes both successful and failed attempts (each `event_id` = one attempt).

**Censored cases:**
- Exclude activity instances belonging to cases: `WF_104_21`, `WF_108_18`, `WF_109_16`, `WF_1107_17` (these were in-progress at log start and may have incomplete timing).

**Context-dependent parameters:**
- `burn_workpiece_size`: At `/ov/burn` it is **categorical and deterministic per variant** (do not fit a distribution; use as a lookup). At drill steps (`/mm/drill`, `/dm/cylindrical_drill`) it is **numeric** and may inform duration stratification.

### 3.2 inter-arrival-times-agent

**What to extract:** Inter-arrival times between case releases.

**Arrival model: Two-phase**

| Phase | Cases | Description |
|---|---|---|
| **Initial burst** | First 8 cases | Near-simultaneous releases at the start of the log. These cases arrive in rapid succession and should NOT be used to estimate steady-state inter-arrival distribution. |
| **Steady-state** | Remaining 10 cases (cases 9–18) | Regular arrivals after the initial burst. Use these to fit the inter-arrival distribution. |

**Extraction method:**
- Use `time:timestamp` where `lifecycle:transition = 'scheduled'` and `lifecycle:state = 'scheduled'` to get case release times.
- Group by `case` and take the earliest scheduled timestamp per case.
- Sort cases chronologically and compute inter-arrival times between consecutive case releases.
- Exclude the first 8 inter-arrival intervals (burst phase) from distribution fitting.
- Fit distribution to the remaining inter-arrival times (steady-state phase).

**Excluded cases:** Do not include `WF_104_21`, `WF_108_18`, `WF_109_16`, `WF_1107_17` in arrival analysis (incomplete cases).

### 3.3 quantities-quality-agent

**What to extract:** Batch quantities where present.

**`quantity` column:**
- 33 non-null values out of 576 rows.
- Extract quantity values per activity instance where available.
- Most activities process single units (quantity = 1 or null).
- Report quantity distribution per activity for activities where quantity > 1 appears.

**`burn_workpiece_size`:**
- 57 non-null values.
- **At `/ov/burn`:** Categorical, deterministic per variant. Extract as a variant→size mapping table. Do not fit a distribution.
- **At drill activities (`/mm/drill`, `/dm/cylindrical_drill`):** Numeric. May be used to stratify drill durations if sample size permits.

**Quality:**
- No explicit quality measurement columns.
- Quality is binary: `lifecycle:state ∈ {success, failure}`.
- Failure rates extracted by durations-processing-times-agent (see §3.1).

### 3.4 distribution-fitting-agent

**What to fit:** Statistical distributions for all extracted parameters.

| Parameter | Grouping | Notes |
|---|---|---|
| Service durations | Per activity (with machine-pair pooling where sparse) | Fit to start→end durations on `start` transitions. |
| VGR transport times | Per VGR resource (`vgr_1`, `vgr_2`) | Single distribution per resource. Flag for revisit. |
| Inter-arrival times | Steady-state only (cases 9–18) | Exclude initial burst of 8 cases. |
| Failure rates | Per activity | Proportion of failed attempts (401/418) per activity. |

**Distribution fitting approach:**
- Candidate distributions: exponential, lognormal, gamma, Weibull, normal (for symmetric data).
- Use goodness-of-fit tests (KS, AD) to select the best-fitting distribution per group.
- For very small samples (<5 observations), report raw data and flag for expert review rather than forcing a distribution fit.

---

## 4. Event Semantics and Retry Handling

**Key rules:**
- One `event_id` = one attempt. The complete row (3 lifecycle transitions) represents one attempt.
- A retry appears as a **new `event_id`** that repeats the same activity for the same case.
- Both the original failed attempt and the retry attempt are included in duration extraction.
- Failure rate = (number of failed event_ids) / (total event_ids) per activity.
- Status codes 401 and 418 are treated identically as "retry-triggering failures."

---

## 5. Cases and Data Exclusions

| Exclusion Type | Cases/Rows | Reason |
|---|---|---|
| Incomplete cases | `WF_104_21`, `WF_108_18`, `WF_109_16`, `WF_1107_17` | Were in-progress at log start; may have censored durations. Exclude from all estimations. |
| Initial burst | First 8 case arrivals | Near-simultaneous releases; exclude from inter-arrival distribution fitting. |
| Failed attempts | 8 instances (status 401/418) | Include in duration extraction (they have valid durations). Use for failure rate estimation. |

---

## 6. Summary of Extraction Outputs

| Output | Source Agent | Format |
|---|---|---|
| Service duration distributions (per activity) | durations-processing-times-agent + distribution-fitting-agent | Fitted distribution parameters per activity group |
| VGR transport time distributions (per resource) | durations-processing-times-agent + distribution-fitting-agent | Fitted distribution parameters per VGR resource |
| Inter-arrival time distribution (steady-state) | inter-arrival-times-agent + distribution-fitting-agent | Fitted distribution parameters |
| Per-activity failure rates | durations-processing-times-agent | Rate per activity (failed / total attempts) |
| Variant→burn_workpiece_size mapping | quantities-quality-agent | Lookup table |
| Quantity observations (where present) | quantities-quality-agent | Raw values per activity instance |
