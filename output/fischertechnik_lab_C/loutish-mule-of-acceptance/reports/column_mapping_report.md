# Column Mapping Report

## 1. Dataset Summary

| Attribute | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows (raw) | 1,137 |
| Columns (raw) | 20 |
| Rows (cleaned) | 1,137 |
| Columns (cleaned) | 10 |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-01 18:48:23 → 2021-07-01 20:19:25 (~91 min) |
| Outcomes | 374 success, 5 failure |

The log uses a **lifecycle layout**: each activity instance produces exactly 3 rows corresponding to the transitions `scheduled` → `start` → `complete`. The column `identifier:id` links the three rows of one activity instance.

---

## 2. Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601, UTC) | Timestamp for each lifecycle transition | Yes | **Keep** — maps to `start_col` in lifecycle schema |
| `operation_end_time` | Planned/actual operation end time per event | Secondary timestamp (operation-level end) | Yes | **Keep** — used to compute actual duration from start-transition events |
| `lifecycle:transition` | Lifecycle state: `scheduled`, `start`, `complete` | Lifecycle transition column | Yes | **Keep** — maps to `lifecycle_col` |
| `identifier:id` | Unique activity instance ID (e.g., `a_26595`) | Instance identifier linking lifecycle rows | Yes | **Keep** — maps to `instance_col` |
| `case` | Workpiece ID (e.g., `WF_104_18`) | Case / entity identifier | Yes | **Keep** — maps to `case_col` |
| `concept:name` | Activity name (e.g., `/vgr/pick_up_and_transport`) | Activity type | Yes | **Keep** — maps to `activity_col` |
| `org:resource` | Resource executing the activity (e.g., `hbw_2`, `vgr_1`) | Resource identifier | Yes | **Keep** — maps to `resource_col` |
| `process_model_id` | Product variant / workflow type (e.g., `WF_103`) | Variant / product type | Yes | **Keep** — maps to `variant_col` |
| `planned_operation_time` | Target processing duration (e.g., `0 days 00:00:46`) | Target duration parameter | Yes | **Keep** — target duration for activities |
| `complete_service_time` | Full response time from scheduled to complete (includes queueing) | Actual total service time (queue + processing) | Yes | **Keep** — actual duration including waiting |
| `requested_service_url` | REST API URL with query parameters for the service call | Raw system metadata | No | **Drop** |
| `parameters` | Activity parameters as stringified dict (positions, NFC, sizes) | Activity configuration | No | **Drop** — context only, not used for routing |
| `SubProcessID` | UUID of subprocess (67% missing) | Internal workflow engine ID | No | **Drop** |
| `current_task` | Human-readable task description (67% missing) | Descriptive label | No | **Drop** |
| `response_status_code` | HTTP status: 200 (success), 418/401 (failure) | Outcome indicator (redundant with lifecycle:state) | No | **Drop** |
| `lifecycle:state` | State after transition: `assigned`, `inProgress`, `success`, `failure` | Outcome state (redundant — success/failure derived from complete rows) | No | **Drop** — outcome captured via `state_col` in schema |
| `case:concept:name` | Duplicate of `case` column | Redundant case identifier | No | **Drop** |
| `human_workstation_green_button_pressed` | Binary flag for HW green button (95% missing) | Human interaction flag | No | **Drop** |
| `unsatisfied_condition_description` | Error descriptions for failed conditions (99% missing) | Failure diagnostics | No | **Drop** |

---

## 3. Log Schema

The log follows a **lifecycle layout** with three transitions per activity instance:

| Schema Field | Column | Value |
|---|---|---|
| `case_col` | `case` | Workpiece ID (e.g., `WF_104_18`) |
| `activity_col` | `concept:name` | Activity name (e.g., `/vgr/pick_up_and_transport`) |
| `resource_col` | `org:resource` | Resource name (e.g., `hbw_2`) |
| `start_col` | `time:timestamp` | Event timestamp (used for all transitions) |
| `end_col` | *(none)* | Derived from `complete` row's `time:timestamp` |
| `variant_col` | `process_model_id` | Product variant (e.g., `WF_103`) |
| `lifecycle_col` | `lifecycle:transition` | Transition type |
| `instance_col` | `identifier:id` | Links the 3 rows of one activity instance |
| `enabled_value` | `scheduled` | Queue entry / request time |
| `start_value` | `start` | Service start time |
| `complete_value` | `complete` | Service completion time |
| `state_col` | `lifecycle:state` | Outcome: `success` or `failure` |
| `success_values` | — | `["success"]` |
| `failure_values` | — | `["failure"]` |

### Duration Computation

- **Actual processing duration**: Computed from `start`-transition events only: `operation_end_time` − `time:timestamp` where `lifecycle:transition == 'start'`.
- **Complete service time** (`complete_service_time`): Records the full response time from `scheduled` to `complete`, including queueing delay.
- **Planned operation time** (`planned_operation_time`): Target processing duration for each activity.

---

## 4. Excluded Columns (10 dropped)

| Column | Reason |
|---|---|
| `requested_service_url` | Raw REST API URL; redundant with activity + resource + parameters |
| `parameters` | Activity configuration details; context only, not used for routing |
| `SubProcessID` | Internal workflow engine UUID; 67% missing; no simulation value |
| `current_task` | Human-readable description; 67% missing; redundant with `concept:name` |
| `response_status_code` | HTTP status codes; redundant with `lifecycle:state` outcomes |
| `lifecycle:state` | Outcome state; captured via `state_col` in schema, dropped as standalone column |
| `case:concept:name` | Exact duplicate of `case` column |
| `human_workstation_green_button_pressed` | 95% missing; human interaction flag not needed for simulation |
| `unsatisfied_condition_description` | 99% missing; failure diagnostics only |
| `event_id` | Sequential event counter; redundant with `identifier:id` |

---

## 5. Cleaning Summary

- **Rows removed**: 0 (no missing values in key columns)
- **Columns removed**: 10 (non-simulation-relevant columns)
- **Duplicates**: 0 (no duplicate rows detected)
- **Output**: `eventlog_cleaned.parquet` (1,137 rows × 10 columns)

---

## 6. Key Observations

### Activities (21 distinct)
The most frequent activities are transport-related (`/vgr/pick_up_and_transport`: 312 lifecycle events = 104 instances), followed by warehouse operations (`/hbw/unload`: 111, `/hbw/store_empty_bucket`: 102). Processing activities include `/ov/burn`, `/mm/deburr`, `/mm/mill`, `/mm/drill`, `/pm/punch_*`, `/dm/*`, `/sm/*`, and `/hw/human_review`.

### Resources (15 distinct)
- **hbw_1, hbw_2**: High Bay Warehouses (storage)
- **vgr_1, vgr_2**: Vertical Gantry Robots (transport)
- **ov_1, ov_2**: Ovens (burn/temper)
- **mm_1, mm_2**: Milling Machines (deburr, mill, drill)
- **sm_1, sm_2**: Sorting Machines (sort, transport)
- **hw_1**: Human Workstation (review)
- **wt_1, wt_2**: Workpiece Transporters
- **dm_2**: Drilling Machine
- **pm_1**: Punching Machine

### Cases and Variants (37 cases, 9 variants)
Cases follow the pattern `{variant}_{instance_number}` (e.g., `WF_104_18`). The 9 product variants are: WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107. Case sizes range from 3 to 69 lifecycle events (1 to 23 activity instances).

### Failures (5 of 379 instances)
Five activity instances ended in `failure` state. These correspond to `response_status_code` values of 418 (3) and 401 (2), with error descriptions in `unsatisfied_condition_description` (dropped column).

---

## 7. Remaining Ambiguities

- **`operation_end_time`**: Present on all 1,137 rows. Per context instructions, actual duration is computed as `operation_end_time` − `time:timestamp` from `start`-transition rows only. This column is retained for duration computation.
- **`complete_service_time`**: Only present on `complete` rows (379 of 1,137). Represents total time from `scheduled` to `complete` including queueing. Retained as the actual total service time.
- **Activity naming**: The `/prefix/activity` format encodes resource type (e.g., `/vgr/`, `/hbw/`) but the actual resource is determined by `org:resource`. The prefix is informational only.
