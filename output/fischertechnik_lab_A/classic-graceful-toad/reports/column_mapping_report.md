# Column Mapping Report

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows (raw) | 576 |
| Rows (cleaned) | 576 |
| Columns (raw) | 20 |
| Columns (cleaned) | 10 |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-06 15:08:27 → 2021-07-06 15:61:51 (~53 min) |
| Success rate | 184/192 (95.8%) |
| Failures | 8 (4× status 418, 1× status 401, 3× ValueError) |

## Log Schema

The event log uses a **lifecycle layout** where each activity instance is represented by up to three rows linked by `identifier:id`:

| Lifecycle Value | Meaning | Simulation Role |
|---|---|---|
| `scheduled` | Request queued at resource | Queue entry / enabled time |
| `start` | Service begins | Service start time |
| `complete` | Service ends | Service end (outcome on this row) |

| Schema Field | Column | Notes |
|---|---|---|
| Case | `case` | Workpiece/order identifier (e.g., `WF_104_20`) |
| Activity | `concept:name` | Activity name (e.g., `/vgr/pick_up_and_transport`) |
| Resource | `org:resource` | Executing machine (e.g., `hbw_1`, `vgr_2`) |
| Timestamp | `time:timestamp` | ISO 8601 timestamp per row |
| Service end | `operation_end_time` | End of service on 'start' row |
| Variant | `process_model_id` | Product variant / workflow model (e.g., `WF_101`) |
| Lifecycle | `lifecycle:transition` | `scheduled` / `start` / `complete` |
| Instance ID | `identifier:id` | Links lifecycle rows of one activity instance |
| Outcome | `lifecycle:state` | `success` or `failure` (on 'complete' row) |

**Derived times:**
- **Service time** = `operation_end_time` − `time:timestamp` (on 'start' row)
- **Waiting time** = `time:timestamp` (on 'start' row) − `time:timestamp` (on 'scheduled' row)
- **Complete service time** = `time:timestamp` (on 'complete' row) − `time:timestamp` (on 'scheduled' row) — includes queueing

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp for each lifecycle transition | Yes | Keep |
| `operation_end_time` | End of service operation | Service end timestamp | Yes | Keep |
| `lifecycle:transition` | Lifecycle state (`scheduled`/`start`/`complete`) | Lifecycle column | Yes | Keep |
| `lifecycle:state` | Outcome (`assigned`/`inProgress`/`success`/`failure`) | Outcome column | Yes | Keep |
| `identifier:id` | Activity instance identifier | Links lifecycle rows of one instance | Yes | Keep |
| `process_model_id` | Product variant / workflow model | Variant column | Yes | Keep |
| `case` | Workpiece/order ID | Case column | Yes | Keep |
| `concept:name` | Activity name (e.g., `/vgr/pick_up_and_transport`) | Activity column | Yes | Keep |
| `org:resource` | Executing machine (e.g., `hbw_1`) | Resource column | Yes | Keep |
| `planned_operation_time` | Nominal planned duration (string, e.g., `0 days 00:00:46`) | Reference duration | No | Dropped |
| `event_id` | Event-level unique ID | Redundant with `identifier:id` | No | Dropped |
| `requested_service_url` | HTTP URL of the service request | Raw API detail | No | Dropped |
| `parameters` | JSON-like activity parameters | Raw API detail | No | Dropped |
| `case:concept:name` | Duplicate of `case` | Redundant | No | Dropped |
| `SubProcessID` | UUID sub-process identifier | Not needed for simulation | No | Dropped |
| `current_task` | Human-readable task description | Redundant with `concept:name` | No | Dropped |
| `response_status_code` | HTTP status (200/401/418) | Failure detail (sparse) | No | Dropped |
| `complete_service_time` | Duration scheduled→complete | Redundant (derivable) | No | Dropped |
| `human_workstation_green_button_pressed` | Binary button press indicator | Sparse, not simulation-relevant | No | Dropped |
| `unsatisfied_condition_description` | Failure precondition details | Diagnostic only | No | Dropped |

## Cleaning Summary

- **Rows removed:** 0 (no missing values in key columns, no duplicates)
- **Columns dropped:** 10 non-simulation-relevant columns
- **Columns retained:** 10 core columns for simulation

## Remaining Ambiguities

1. **`planned_operation_time`** was dropped as it is nominal, not observed. It could be useful for comparing planned vs actual service times in analysis, but is not needed for the simulation model itself.
2. **`response_status_code`** was dropped. Failure detail (418 = precondition not met, 401 = not authorised) is available in the raw data but not needed for discrete-event simulation. The `lifecycle:state` column already captures success/failure.
3. **Resource suffixes** (`_1` / `_2`) denote shop floor location. Resources with the same prefix (e.g., `hbw_1`, `hbw_2`) are distinct physical machines, not replicas of a single resource.
4. **Retries** appear as new activity instances of the same case. The log schema naturally handles this since each retry gets a new `identifier:id`.
