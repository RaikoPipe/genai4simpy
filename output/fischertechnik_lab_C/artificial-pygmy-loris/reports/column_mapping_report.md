# Column Mapping Report

## Dataset Summary

| Metric | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows (raw) | 1,137 |
| Columns (raw) | 20 |
| Columns (cleaned) | 11 |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Success rate | 98.7% (374/379) |
| Failure rate | 1.3% (5/379) |
| Time span | 2021-07-01 18:48:23 → 2021-07-01 20:18:25 (~5,462 s) |

The log uses a **lifecycle layout**: each activity instance produces 3 rows (scheduled → start → complete), linked by `event_id`.

---

## Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp for each lifecycle transition | Yes | **KEEP** – service start time from `start` rows |
| `operation_end_time` | Planned/actual operation end time | End timestamp for activity instances | Yes | **KEEP** – used as `end_col` |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Lifecycle transition indicator | Yes | **KEEP** – maps to enabled/start/complete |
| `event_id` | Activity instance identifier (int, 2046–2443) | Links 3 lifecycle rows per instance | Yes | **KEEP** – instance_col |
| `case` | Workpiece ID (e.g., WF_103_26) | Case/workpiece identifier | Yes | **KEEP** – case_col |
| `concept:name` | Activity name (e.g., /vgr/pick_up_and_transport) | Activity/service name | Yes | **KEEP** – activity_col |
| `org:resource` | Resource executing the activity (e.g., vgr_1) | Resource/machine identifier | Yes | **KEEP** – resource_col |
| `process_model_id` | Product variant/workflow type (e.g., WF_103) | Variant for routing | Yes | **KEEP** – variant_col |
| `planned_operation_time` | Target duration (e.g., "0 days 00:00:46") | Target processing time | Yes | **KEEP** – target duration reference |
| `complete_service_time` | Full response time (scheduled→complete) | Actual cycle time including queueing | Yes | **KEEP** – actual duration reference |
| `parameters` | Activity parameters (positions, sizes, etc.) | Contextual metadata | No | **DROP** – for context only, not routing |
| `case:concept:name` | Duplicate of `case` | Redundant | No | **DROP** |
| `identifier:id` | Alternate instance ID (e.g., a_26595) | Redundant with event_id | No | **DROP** |
| `requested_service_url` | Full HTTP service URL with query params | Redundant metadata | No | **DROP** |
| `SubProcessID` | UUID sub-process identifier (only on start rows) | Redundant metadata | No | **DROP** |
| `current_task` | Human-readable task description (only on start rows) | Redundant metadata | No | **DROP** |
| `response_status_code` | HTTP status (200/401/418) | Redundant with lifecycle:state | No | **DROP** |
| `human_workstation_green_button_pressed` | Binary flag for HW green button (only 17 non-null) | Edge-case metadata | No | **DROP** |
| `unsatisfied_condition_description` | Error descriptions for failures (only 5 non-null) | Redundant with failure state | No | **DROP** |
| `lifecycle:state` | State after transition (assigned/inProgress/success/failure) | Redundant with lifecycle:transition + outcome | No | **DROP** |

---

## Log Schema

```yaml
layout: lifecycle
case_col: case
activity_col: concept:name
resource_col: org:resource
start_col: time:timestamp          # service start from 'start' rows
end_col: operation_end_time        # operation end time
variant_col: process_model_id
lifecycle_col: lifecycle:transition
instance_col: event_id
enabled_value: scheduled           # queue entry / request
start_value: start                 # service start
complete_value: complete           # service completion
state_col: lifecycle:state         # outcome column
success_values: ["success"]
failure_values: ["failure"]
```

### Schema Notes

- **Waiting time** is observable: `enabled` (scheduled timestamp) → `start` (start timestamp) gives queue wait.
- **Service time** is computed from `start` rows: `operation_end_time` − `time:timestamp` where lifecycle:transition = 'start'.
- **Complete service time** (`complete_service_time` column) records the full response time from scheduled to complete, including queueing delay.
- **5 failures** (1.3%): 3 on `/vgr/pick_up_and_transport` (HTTP 418), 2 on `/hbw/unload` (HTTP 401).

---

## Data Quality

| Issue | Detail |
|---|---|
| Missing values | 5,250 total (23.1% of cells), but only in columns being dropped |
| Duplicate rows | 0 |
| Key columns complete | All key columns (case, concept:name, org:resource, time:timestamp, event_id) have 0 missing values |
| Lifecycle consistency | Exactly 379 rows each for scheduled, start, complete transitions |
| State consistency | scheduled→assigned, start→inProgress, complete→success/failure (1:1 mapping) |
| `operation_end_time` on complete rows | 57 cases where it differs from `time:timestamp` (minor timing discrepancies) |

---

## Cleaning Summary

| Operation | Detail |
|---|---|
| Columns dropped | 9 (case:concept:name, identifier:id, requested_service_url, SubProcessID, current_task, response_status_code, human_workstation_green_button_pressed, unsatisfied_condition_description, lifecycle:state) |
| Rows dropped | 0 |
| Duplicates removed | 0 |
| Cleaned file | `eventlog_cleaned.parquet` (1,137 rows × 11 columns) |

---

## Remaining Ambiguities

1. **`operation_end_time` on `start` rows** vs **`time:timestamp` on `complete` rows**: The `operation_end_time` on start rows appears to be a *planned* end time (start + planned_operation_time), while on complete rows it mostly matches the actual completion timestamp. For actual duration computation, use `operation_end_time` − `time:timestamp` from **start rows only** per the authoritative context.
2. **`parameters` column**: Contains routing-relevant information (start/end positions, workpiece sizes) but is dropped per instructions ("use parameters for context only, not directly for routing").
3. **`planned_operation_time`**: Stored as string duration (e.g., "0 days 00:00:46"). Needs parsing to numeric seconds for simulation use.
