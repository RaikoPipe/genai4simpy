# Column Mapping Report — Fischertechnik Lab Event Log

## 1. Dataset Summary

| Property | Value |
|---|---|
| Source format | Parquet (converted from CSV) |
| Raw rows | 1,383 |
| Raw columns | 20 |
| Cleaned rows | 1,383 |
| Cleaned columns | 11 |
| Activity instances | 461 |
| Unique cases (workpieces) | 38 |
| Unique activities | 20 |
| Unique resources | 15 |
| Product variants (process models) | 9 |
| Time span | 2021-06-30 15:24:34 → 17:03:18 (~99 min) |
| Success outcomes | 452 (98.0%) |
| Failure outcomes | 9 (2.0%) |
| Duplicate rows | 0 |

## 2. Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601 with timezone) | Lifecycle event time (scheduled/start/complete) | Yes | Keep — primary timestamp |
| `operation_end_time` | Operation completion timestamp | Service end time | Yes | Keep — preferred over timestamp for end |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Lifecycle transition marker | Yes | Keep — defines event type |
| `lifecycle:state` | Outcome state: assigned/inProgress/success/failure | Activity outcome indicator | Yes | Keep — success/failure tracking |
| `event_id` | Internal event counter (1002–1483) | Redundant identifier | No | **Dropped** |
| `identifier:id` | Activity instance ID (e.g., a_13068) | Links lifecycle rows of one instance | Yes | Keep — instance_col |
| `process_model_id` | Product variant / workflow type (WF_101–WF_1107) | Variant / process model | Yes | Keep — variant_col |
| `case` | Workpiece ID (e.g., WF_101_13) | Case / entity identifier | Yes | Keep — case_col |
| `concept:name` | Activity name (e.g., /vgr/pick_up_and_transport) | Activity type | Yes | Keep — activity_col |
| `requested_service_url` | REST API URL with resource and parameters | Redundant (duplicated by other columns) | No | **Dropped** |
| `org:resource` | Resource name (e.g., vgr_1, hbw_2, mm_1) | Resource / machine | Yes | Keep — resource_col |
| `planned_operation_time` | Planned duration (e.g., "0 days 00:00:47") | Planned service time | Yes | Keep — parse to seconds |
| `parameters` | Activity parameters (positions, NFC, etc.) | Operational detail | No | **Dropped** |
| `case:concept:name` | Duplicate of `case` column | Redundant | No | **Dropped** |
| `SubProcessID` | UUID sub-process identifier | Internal orchestration ID | No | **Dropped** |
| `current_task` | Human-readable task description | Redundant with concept:name | No | **Dropped** |
| `response_status_code` | HTTP status (200/401/418) | API response code | No | **Dropped** |
| `complete_service_time` | Full response time (scheduled→complete) | Queue + service time | Yes | Keep — for analysis |
| `human_workstation_green_button_pressed` | Binary flag for HW green button | Operational detail | No | **Dropped** |
| `unsatisfied_condition_description` | Error descriptions for failed conditions | Diagnostic detail | No | **Dropped** |

## 3. Log Schema

The event log uses a **lifecycle layout** where each activity instance spans 3 rows (scheduled → start → complete).

### Schema Parameters

| Parameter | Value |
|---|---|
| `case_col` | `case` |
| `activity_col` | `concept:name` |
| `resource_col` | `org:resource` |
| `start_col` | `time:timestamp` |
| `end_col` | `operation_end_time` |
| `variant_col` | `process_model_id` |
| `lifecycle_col` | `lifecycle:transition` |
| `instance_col` | `identifier:id` |
| `enabled_value` | `scheduled` |
| `start_value` | `start` |
| `complete_value` | `complete` |
| `state_col` | `lifecycle:state` |
| `success_values` | `["success"]` |
| `failure_values` | `["failure"]` |

### Lifecycle Structure

Each activity instance (identified by `identifier:id`) has exactly 3 rows:

| Row | `lifecycle:transition` | `lifecycle:state` | `time:timestamp` meaning | `operation_end_time` |
|---|---|---|---|---|
| 1 | `scheduled` | `assigned` | Queue entry / request time | — |
| 2 | `start` | `inProgress` | Service start time | — |
| 3 | `complete` | `success` or `failure` | Completion event time | Operation end time |

### Duration Computation

- **Waiting time** = `time:timestamp` of `start` row − `time:timestamp` of `scheduled` row
- **Actual service duration** = `operation_end_time` − `time:timestamp` of `start` row (per authoritative context)
- **Complete service time** = `complete_service_time` column (scheduled → complete, includes queueing)
- **Planned duration** = `planned_operation_time` (parse "0 days HH:MM:SS" to seconds)

### Sample Instances

| Case | Variant | Activity | Resource | Enabled (s) | Start (s) | End (s) | State |
|---|---|---|---|---|---|---|---|
| WF_101_13 | WF_101 | /hbw/unload | hbw_2 | 0.0 | 3.56 | 55.91 | success |
| WF_101_13 | WF_101 | /vgr/pick_up_and_transport | vgr_2 | 57.05 | 59.79 | 104.27 | success |
| WF_101_13 | WF_101 | /hbw/store_empty_bucket | hbw_2 | 105.42 | 109.02 | 149.72 | success |
| WF_101_13 | WF_101 | /vgr/pick_up_and_transport | vgr_1 | 105.42 | 110.41 | 152.36 | success |
| WF_102_14 | WF_102 | /hbw/unload | hbw_2 | 1.37 | 152.16 | 190.90 | success |

## 4. Excluded Columns

9 columns were dropped during cleaning:

1. **`event_id`** — Redundant internal counter; `identifier:id` serves as instance identifier.
2. **`requested_service_url`** — REST API URL duplicating resource, activity, and parameter info.
3. **`parameters`** — Operational parameters (positions, NFC flags) not needed for simulation.
4. **`SubProcessID`** — Internal orchestration UUID; 66.8% missing, not simulation-relevant.
5. **`current_task`** — Human-readable description duplicating `concept:name`; 67.7% missing.
6. **`response_status_code`** — HTTP status codes (200/401/418); outcome already in `lifecycle:state`.
7. **`human_workstation_green_button_pressed`** — Binary operational flag; 93.7% missing.
8. **`unsatisfied_condition_description`** — Error diagnostics; 98.1% missing.
9. **`case:concept:name`** — Exact duplicate of `case` column.

## 5. Cleaning Summary

| Operation | Detail |
|---|---|
| Columns dropped | 9 (see Excluded Columns above) |
| Rows removed | 0 |
| Duplicates removed | 0 (none found) |
| Missing values in key columns | 0 |
| Failure entries retained | 9 (reflects real factory behavior) |

## 6. Remaining Ambiguities and Notes

1. **`operation_end_time` has 2 duplicate values** out of 1,383 rows (unique ratio 0.9986). These are likely coincidental timestamp collisions and do not affect instance identification.
2. **`planned_operation_time`** is stored as "0 days HH:MM:SS" strings. Must be parsed to seconds for simulation use.
3. **`complete_service_time`** is only populated on `complete` rows (66.7% missing on scheduled/start rows). Format is "MM:SS.microseconds".
4. **9 failure entries** are preserved as they reflect genuine factory anomalies (e.g., NFC read failures, missing workpieces).
5. **`case` column** encodes both variant and instance number (e.g., `WF_101_13` = variant WF_101, instance 13). The `process_model_id` column provides the variant separately for clarity.
6. **Resource naming convention**: `vgr` (vertical gripper), `hbw` (high bay warehouse), `mm` (milling machine), `ov` (oven), `hw` (human workstation), `wt` (wheel transporter), `sm` (sorting machine), `pm` (punching machine), `dm` (deposition machine).
