# Column Mapping Report

## Dataset Overview

| Attribute | Value |
|---|---|
| **Source file** | `eventlog.parquet` |
| **Row count** | 1,137 |
| **Activity instances** | 379 (each spans 3 lifecycle rows) |
| **Unique cases (workpieces)** | 37 |
| **Unique activities** | 21 |
| **Unique resources** | 15 |
| **Product variants (process models)** | 9 |
| **Date range** | 2021-07-01 18:48:23 UTC → 2021-07-01 20:19:24 UTC (~91 min) |
| **Duplicate rows** | 0 |
| **Total missing values** | 5,250 (23.1% of cells) |

The log follows a **lifecycle layout**: each activity execution produces up to three rows
(`scheduled` → `start` → `complete`) linked by `identifier:id`.

---

## Column Mapping Table

| Column | Purpose / Business Meaning | Data Type | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | datetime | Timestamp for each lifecycle transition | ✅ Yes | Keep |
| `operation_end_time` | Absolute end time of the operation (service completion) | datetime | Redundant with `time:timestamp` on `complete` row | ❌ No | Drop |
| `lifecycle:transition` | Lifecycle phase: `scheduled`, `start`, `complete` | categorical (3) | Identifies which transition each row represents | ✅ Yes | Keep |
| `lifecycle:state` | Outcome state: `assigned`, `inProgress`, `success`, `failure` | categorical (4) | Outcome on `complete` row (`success`/`failure`) | ✅ Yes | Keep |
| `event_id` | Event-level ID; shared across the 3 lifecycle rows of one instance | int64 | Redundant with `identifier:id` | ❌ No | Drop |
| `identifier:id` | Activity instance ID (links the 3 lifecycle rows) | string | Instance key for lifecycle layout | ✅ Yes | Keep |
| `process_model_id` | Product variant / workflow model (e.g., `WF_101`) | categorical (9) | Variant column | ✅ Yes | Keep |
| `case` | Workpiece / order ID (e.g., `WF_101_25`) | categorical (37) | Case ID | ✅ Yes | Keep |
| `concept:name` | Activity name (e.g., `/hbw/unload`, `/vgr/pick_up_and_transport`) | categorical (21) | Activity column | ✅ Yes | Keep |
| `requested_service_url` | Full HTTP URL of the service request | string | Redundant; contains resource + params already captured | ❌ No | Drop |
| `org:resource` | Executing machine (e.g., `hbw_1`, `vgr_2`) | categorical (15) | Resource column | ✅ Yes | Keep |
| `planned_operation_time` | Nominal planned duration (e.g., `0 days 00:00:46`) | string (timedelta) | Reference duration (not observed service time) | ⚠️ Info | Drop |
| `parameters` | Activity-specific parameters (slot, positions, etc.) | string (JSON-like) | Not needed for core simulation | ❌ No | Drop |
| `case:concept:name` | Duplicate of `case` column | string | Redundant | ❌ No | Drop |
| `SubProcessID` | UUID sub-process identifier (760 missing) | string (UUID) | Not needed for core simulation | ❌ No | Drop |
| `current_task` | Human-readable task description (765 missing) | string | Not needed for core simulation | ❌ No | Drop |
| `response_status_code` | HTTP status on completion: 200 (OK), 418, 401 | float64 (379 non-null) | Failure detail; redundant with `lifecycle:state` | ❌ No | Drop |
| `complete_service_time` | Duration from `scheduled` → `complete` (includes queueing) | string (timedelta) | Derived metric; not needed as input | ❌ No | Drop |
| `human_workstation_green_button_pressed` | Binary flag for manual button press (1086 missing) | float64 | Sparse; not needed for simulation | ❌ No | Drop |
| `unsatisfied_condition_description` | Error details for failed preconditions (1122 missing) | string | Diagnostic only | ❌ No | Drop |

---

## Log Schema Derivation

The event log uses a **lifecycle layout** where each activity instance is represented by
up to three rows linked by `identifier:id`:

| Lifecycle Value | Meaning | Key Timestamp |
|---|---|---|
| `scheduled` | Activity request queued at resource | `time:timestamp` → **enabled time** (queue entry) |
| `start` | Service begins on resource | `time:timestamp` → **service start** |
| `complete` | Service ends; outcome recorded | `time:timestamp` → **service end** |

### Schema Parameters

| Parameter | Column | Value |
|---|---|---|
| Case column | `case` | — |
| Activity column | `concept:name` | — |
| Resource column | `org:resource` | — |
| Variant column | `process_model_id` | — |
| Lifecycle column | `lifecycle:transition` | — |
| Instance column | `identifier:id` | — |
| Enabled value | — | `scheduled` |
| Start value | — | `start` |
| Complete value | — | `complete` |
| State column | `lifecycle:state` | — |
| Success values | — | `["success"]` |
| Failure values | — | `["failure"]` |

### Derived Metrics

- **Waiting time** = `time:timestamp` on `start` row − `time:timestamp` on `scheduled` row
- **Service time** = `time:timestamp` on `complete` row − `time:timestamp` on `start` row
- **Complete service time** = `time:timestamp` on `complete` row − `time:timestamp` on `scheduled` row (includes queueing)

### Outcome

- 374 out of 379 instances completed with `success` (98.7%)
- 5 instances completed with `failure` (1.3%)
- Failure codes: 418 (precondition not met, 3 cases), 401 (not authorised, 2 cases)
- Failed operations may be retried as a new activity instance of the same case

---

## Excluded Columns

The following 13 columns are excluded from the simulation model:

1. `operation_end_time` — redundant with `time:timestamp` on complete row
2. `event_id` — redundant with `identifier:id`
3. `requested_service_url` — redundant; resource and params already captured
4. `planned_operation_time` — reference value, not observed duration
5. `parameters` — activity-specific details not needed for core simulation
6. `case:concept:name` — duplicate of `case`
7. `SubProcessID` — not needed for core simulation
8. `current_task` — human-readable description, not needed
9. `response_status_code` — redundant with `lifecycle:state`
10. `complete_service_time` — derived metric, not input
11. `human_workstation_green_button_pressed` — sparse (95% missing), not needed
12. `unsatisfied_condition_description` — diagnostic only

---

## Data Quality Issues

| Issue | Detail | Impact |
|---|---|---|
| Missing values | 5,250 missing cells (23.1%) | All in non-essential columns; no impact on schema columns |
| Failed instances | 5 failures (1.3%) | Retried as new activity instances; handled by lifecycle schema |
| Timestamp format | Mixed ISO 8601 formats (with/without microseconds) | Requires `format='mixed'` parsing; no data loss |
| Sparse columns | `human_workstation_green_button_pressed` (95% missing), `unsatisfied_condition_description` (98.7% missing) | Excluded from simulation |

---

## Cleaning Summary

**Columns to drop (13):**
`operation_end_time`, `event_id`, `requested_service_url`, `planned_operation_time`,
`parameters`, `case:concept:name`, `SubProcessID`, `current_task`,
`response_status_code`, `complete_service_time`, `human_workstation_green_button_pressed`,
`unsatisfied_condition_description`

**Columns retained (7):**
`time:timestamp`, `lifecycle:transition`, `lifecycle:state`, `identifier:id`,
`process_model_id`, `case`, `concept:name`, `org:resource`

**No rows to drop:** All schema-required columns have zero missing values.
**No duplicate rows:** Dataset is clean.
