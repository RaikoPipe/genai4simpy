# Column Mapping Report — fischertechnik_lab_C

## 1. Dataset Summary

| Property | Value |
|---|---|
| Raw file | `work_files/eventlog.parquet` |
| Cleaned file | `work_files/eventlog_cleaned.parquet` |
| Rows (raw / cleaned) | 1137 / 1137 (no rows dropped) |
| Columns (raw / cleaned) | 20 / 12 |
| Activity instances | 379 (3 lifecycle rows each: scheduled → start → complete) |
| Cases (workpieces) | 37 |
| Activities | 21 |
| Resources | 15 |
| Product variants | 9 (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107) |
| Outcomes | 374 success / 5 failure |

### Analysis Window

| Parameter | Value |
|---|---|
| t0 | 2021-07-01T18:48:23.227456+00:00 |
| T (duration) | 5461.5 s |
| End | 2021-07-01T20:19:24.734000+00:00 |

## 2. Column Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle transition (ISO 8601, UTC) | Row time; service start on `start` rows, queue entry on `scheduled` rows | Yes | Keep (schema: start_col) |
| `operation_end_time` | Absolute timestamp when the operation ended (complete rows) | Service end time | Yes | Keep (schema: end_col) |
| `lifecycle:transition` | Lifecycle transition: `scheduled` / `start` / `complete` (379 each) | Lifecycle column | Yes | Keep (schema: lifecycle_col) |
| `lifecycle:state` | State on the row: `assigned` / `inProgress` / `success` / `failure` | Outcome column (success/failure on complete rows) | Yes | Keep (schema: state_col) |
| `identifier:id` | Unique id of one activity instance (379 unique; links its 3 rows) | Instance link | Yes | Keep (schema: instance_col) |
| `case` | Workpiece id, e.g. `WF_101_25` (37 unique) | Case id | Yes | Keep (schema: case_col) |
| `concept:name` | Activity name, e.g. `/hbw/unload` (21 unique) | Activity | Yes | Keep (schema: activity_col) |
| `org:resource` | Executing resource, e.g. `hbw_2` (15 unique) | Resource | Yes | Keep (schema: resource_col) |
| `process_model_id` | Product variant / process model, e.g. `WF_104` (9 unique) | Variant | Yes | Keep (schema: variant_col) |
| `planned_operation_time` | Planned (nominal) duration of the activity | Reference for duration modelling | Yes | Keep (context) |
| `parameters` | JSON parameters of the operation (1 missing: start row of a_27445, `/sm/sort`) | Context (e.g. positions, targets) | No | Keep (context; non-key, row kept) |
| `complete_service_time` | Duration of the completed service (timedelta string; only on complete rows) | Context (redundant with end − start) | No | Keep (context) |
| `event_id` | Sequential event id (379 unique, shared by the 3 rows of an instance) | None (redundant with `identifier:id`) | No | **Drop** |
| `case:concept:name` | Case name, identical to `case` | None (duplicate) | No | **Drop** |
| `requested_service_url` | REST URL of the requested service | None (redundant with `concept:name`) | No | **Drop** |
| `SubProcessID` | Sub-process id (760 missing) | None (not needed for routing) | No | **Drop** |
| `current_task` | Task label (765 missing) | None (redundant with `concept:name`) | No | **Drop** |
| `response_status_code` | HTTP status of the service call (758 missing; 200/401/418) | None (failure cause is context, not routing) | No | **Drop** |
| `human_workstation_green_button_pressed` | Flag whether the green button was pressed at the human workstation (1086 missing; 2 of 17 human_review rows = 0) | None — context only, not used for routing; WF_104 rework is modelled as a probabilistic branch after human review | No | **Drop** |
| `unsatisfied_condition_description` | Text of the unsatisfied precondition (1122 missing; 4 distinct values) | None (failure cause is context) | No | **Drop** |

## 3. Log Schema (confirmed, persisted via `set_log_schema`)

**Layout: lifecycle** — one activity instance spans 3 rows (379 instances × 3 = 1137 rows), linked by `identifier:id`.

| Schema field | Value |
|---|---|
| case_col | `case` |
| activity_col | `concept:name` |
| resource_col | `org:resource` |
| variant_col | `process_model_id` |
| start_col | `time:timestamp` (timestamp of the `start` row = service start) |
| end_col | `operation_end_time` (absolute end timestamp on the `complete` row) |
| lifecycle_col | `lifecycle:transition` |
| instance_col | `identifier:id` |
| enabled_value (queue entry / request) | `scheduled` |
| start_value (service start) | `start` |
| complete_value (completion) | `complete` |
| state_col | `lifecycle:state` |
| success_values | `["success"]` |
| failure_values | `["failure"]` |

Verification (from `set_log_schema`): 379 instances, 37 cases, 21 activities, 15 resources; `enabled_observed_frac = 1.0` (waiting times observable for all instances); `end_missing = 0`; state counts 374 success / 5 failure; no warnings.

## 4. Excluded Columns

Dropped (8): `event_id`, `case:concept:name`, `requested_service_url`, `SubProcessID`, `current_task`, `response_status_code`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description`.

Rationale: redundant identifiers/labels, or context-only failure/flag information not used for routing. In particular, `human_workstation_green_button_pressed` is context only — WF_104 rework is modelled as a probabilistic branch after human review, not driven by this flag.

## 5. Cleaning Summary

| Operation | Detail |
|---|---|
| Columns dropped | 8 (see §4) |
| Rows dropped | 0 (all 1137 rows kept; no missing values in key columns) |
| Duplicates removed | 0 (no fully duplicate rows) |
| Result | 1137 rows × 12 columns → `eventlog_cleaned.parquet` |

## 6. Data Quality Flags

- **`/hbw/unload` instance a_29921 (hbw_2)**: actual duration 0.031 s vs planned 52 s — one of the 5 failures (HTTP 401, "HBW does not contain workpiece WF_101"). Instance a_27814 (0.047 s) has the same error class.
- **5 failures total**: 2× `/hbw/unload` (HTTP 401) and 3× `/vgr/pick_up_and_transport` (HTTP 418, NFC precondition unsatisfied).
- **`/hw/human_review` durations 0–185 s** (human-dependent, high variance); 2 of 17 instances have `green_button_pressed = 0`.
- **1 missing `parameters` value** (start row of a_27445, `/sm/sort`) — non-key column, row kept.

## 7. Remaining Ambiguities

- `complete_service_time` is a duration string, not a timestamp; it is kept as context but is redundant with `operation_end_time − time:timestamp` on complete rows.
- `parameters` content (JSON) was not parsed in this phase; downstream parameter extraction should treat the 1 missing value as absent.
- Failure causes (HTTP 401/418) are excluded from the cleaned log; if failure modelling is needed later, they must be re-joined from the raw file via `identifier:id`.
