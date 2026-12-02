# Extraction Plan Report — Fischertechnik Lab A

## 1. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| durations-processing-times-agent | **Yes** | Start/end timestamps available for all 192 activity instances. Service times computable as `operation_end_time` − start-transition `time:timestamp`. |
| inter-arrival-times-agent | **Yes** | 18 cases with observable release timestamps. Two-phase arrival pattern (burst + steady-state) requires extraction. |
| quantities-quality-agent | **Yes** | Parsed columns `quantity`, `workpiece_size`, `workpiece_thickness` exist. Context-dependent semantics for `burn_workpiece_size` require activity-specific extraction. |
| distribution-fitting-agent | **Yes** | Required for all extracted durations, inter-arrival times, and transport times. |

---

## 2. Processing Times (Service Durations)

### 2.1 Grouping Strategy

**Default: Group by activity name** (pool across resources performing the same activity).

**Exception — resource-specific grouping** (topology shows resource-specific behaviour):

| Activity | Grouping | Rationale |
|----------|----------|-----------|
| `/vgr/pick_up_and_transport` | **Per VGR resource** (vgr_1 vs vgr_2) | vgr_2 performs first transport from hbw_2 (short, fixed route); vgr_1 performs all subsequent transports (variable routes across the cell). Different distance profiles. |
| `/mm/mill` | Per activity (pool mm_1, mm_2) | Same machining operation on identical hardware class. |
| `/mm/drill` | Per activity (pool mm_1, mm_2) | Same drilling operation; appears on mm_2 (WF_102, WF_108) and mm_1 (WF_1107). |
| `/mm/deburr` | Per activity (pool mm_1, mm_2) | Same deburring operation on both lines. |
| `/ov/burn` | Per activity (pool ov_1, ov_2) | Same burning operation; deterministic duration per variant's `burn_workpiece_size`. |
| `/ov/temper` | Per activity (single resource ov_1) | Only on line 1. |
| `/sm/sort` | Per activity (pool sm_1, sm_2) | Same sorting operation. |
| `/sm/transport` | Per activity (pool sm_1, sm_2) | Same transport operation. |
| `/wt/pick_up_and_transport` | Per activity (pool wt_1, wt_2) | Same water treatment transport. |
| `/hbw/unload`, `/hbw/store`, `/hbw/store_empty_bucket`, `/hbw/get_empty_bucket` | Per activity (pool hbw_1, hbw_2) | Same warehouse operations. |
| `/hw/human_review` | Per activity (single resource hw_1) | Shared human workstation. |
| `/pm/punch_recesses`, `/pm/punch_gill`, `/pm/punch_ribbing` | Per activity (single resource pm_1) | Different punching operations, same machine. |
| `/dm/lower`, `/dm/cylindrical_drill` | Per activity (single resource dm_2) | Different drilling operations. |
| `/mm/transport_from_to` | Per activity (single resource mm_2) | Only in WF_1106. |

### 2.2 Cases to Exclude

| Category | Instances | Action |
|----------|-----------|--------|
| **Failed attempts** (8 events with HTTP 401/418) | All 8 failure rows | **Exclude from duration estimation.** These are retryable errors; the successful retry (new `event_id`) provides the valid duration. Treat 401 and 418 as a unified retry mechanism. |
| **Right-censored cases** | WF_104_21, WF_108_18, WF_109_16 | Exclude incomplete activity instances from these cases (activities cut by window end). |
| **Incomplete interior cases** | WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17 | Include only completed activity instances (those with both start and complete transitions). Exclude partial instances. |

**Event semantics:** One `event_id` = one attempt. The complete row is terminal. A retry appears as a new `event_id` repeating the same process. Extract durations only from successful completions.

### 2.3 Failure Rate Extraction

Extract per-activity failure rates from the 8 observed failures (401/418). Compute:
- Failure rate per activity = (failed attempts) / (total attempts including retries)
- Report which activities experienced failures and their retry counts

---

## 3. Inter-Arrival Times

### 3.1 Two-Phase Model

Extract arrival times (first `scheduled` timestamp per case) and model as:

| Phase | Cases | Pattern |
|-------|-------|---------|
| **Initial burst** | First 8 cases (by scheduled time) | Near-simultaneous releases, mean IAT ~1.6 s |
| **Steady-state** | Remaining 10 cases | Bursty releases: 6 bursts of sizes 1–3, separated by gaps ~377 s |

### 3.2 Extraction Details

- Extract `scheduled` timestamps for all 18 cases
- Compute inter-arrival times between consecutive case releases
- Separate into burst-phase (first 8) and steady-state (remaining 10)
- For steady-state: extract within-burst IATs and between-burst gaps as separate distributions
- No completion-triggered or WIP-capped release mechanism detected

---

## 4. Quantities and Quality Attributes

### 4.1 Columns to Extract

| Column | Type | Extraction Strategy |
|--------|------|---------------------|
| `quantity` | Numeric | Extract per activity instance. Check for variation across activities/cases. |
| `workpiece_size` | Context-dependent | **At `/ov/burn`**: categorical, deterministic per variant (e.g., "30", "32", "29"). **At drill steps** (`/mm/drill`, `/dm/lower`, `/dm/cylindrical_drill`): numeric value. Extract separately by activity context. |
| `workpiece_thickness` | Numeric | Extract per case. Likely constant per variant. |
| `burn_workpiece_size` | Context-dependent | Same as `workpiece_size` above — separate by activity. |
| `temper_intensity` | Numeric | Extract per activity instance at `/ov/temper`. |
| `use_nfc` | Boolean | Extract per activity instance. |
| `sorting_machine_ejection_position` | Categorical {1, 2, 3} | Extract at `/sm/sort`. Uniform distribution per context directive. |
| `start_position`, `end_position` | Numeric | Extract for transport activities. |
| `hbw_slot` | Categorical | Extract for hbw activities. |

### 4.2 Variant-Dependent Attributes

`workpiece_size` and `workpiece_thickness` are likely determined by variant (process_model_id). Extract the mapping:

| Variant | Expected workpiece_size | Expected workpiece_thickness |
|---------|------------------------|------------------------------|
| (to be determined from data) | — | — |

---

## 5. Distribution Fitting

### 5.1 Distributions to Fit

| Parameter | Data Source | Grouping | Notes |
|-----------|-------------|----------|-------|
| Service times | Successful completions only | Per activity (see §2.1) | Small sample sizes expected; may need pooling or parametric assumptions |
| VGR transport times | vgr_1 and vgr_2 separately | Per VGR resource | Pool identical hardware; flag for revisit at modeling stage |
| Within-burst IAT | First 8 cases | Single distribution | Near-zero IATs |
| Between-burst gaps | Steady-state phase | Single distribution | ~377 s mean |
| Burst size | 7 observed bursts | Discrete distribution | Sizes: 8, 1, 1, 2, 2, 3, 1 |
| Failure rates | 8 failures / 192 attempts | Per activity | Low rate; may use empirical rate |

### 5.2 Sparse Data Handling

Many activities have very few observations (2–4 per activity). Strategy:
- Pool same activity across resources (except VGR)
- Use parametric families (exponential, lognormal, gamma) with goodness-of-fit tests
- Where sample size < 5, report empirical mean and flag for sensitivity analysis
- For VGR transport times, pool all vgr_1 transports together and all vgr_2 transports together

---

## 6. What to Skip and Why

| Item | Skip? | Reason |
|------|-------|--------|
| `complete_service_time` column | **Skip** | Includes queueing delay; not pure service time. Use `operation_end_time` − start timestamp instead. |
| `planned_operation_time` column | **Skip** | Reference only; superseded by actual durations. |
| `human_workstation_green_button_pressed` | **Skip** | Already dropped; sparse (42 non-null), out of scope. |
| `SubProcessID`, `current_task` | **Skip** | No simulation relevance. |
| Early exits / scrap | **Skip** | No genuine early exits observed; all mid-process stops are window truncation. |
| Priority-based waiting at non-hbw resources | **Skip** | Only hbw has priority queue; all others are FIFO with no contention. |
| `unsatisfied_condition_description` | **Skip for extraction** | Useful for diagnostics but not needed for stochastic parameter estimation. |

---

## 7. Summary of Extraction Tasks

1. **Service durations**: Extract from 192 activity instances, excluding 8 failed attempts and censored incomplete instances. Group by activity (VGR by resource).
2. **Inter-arrival times**: Extract 18 case release timestamps; model as two-phase (burst + steady-state with within/between burst distributions).
3. **Quantities/quality**: Extract `quantity`, `workpiece_size` (context-dependent), `workpiece_thickness`, `temper_intensity`, `use_nfc`, `sorting_machine_ejection_position`.
4. **Failure rates**: Compute per-activity failure rates from 8 observed failures (401/418 unified as retry).
5. **Distribution fitting**: Fit parametric distributions to all extracted durations and IATs; flag sparse data for sensitivity analysis.
