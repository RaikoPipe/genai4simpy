# Column Mapping Report

## Dataset Summary

| Metric | Value |
|--------|-------|
| Total rows (raw) | 1,383 |
| Total rows (cleaned) | 1,383 |
| Columns (raw) | 20 |
| Columns (cleaned) | 9 |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-06-30 15:24:34 → 15:24:34 + 5943.7s (~99 min) |
| Success rate | 452/461 (98.0%) |
| Failed instances | 9 |

## Log Schema

**Layout:** Lifecycle (one activity instance = up to 3 rows)

| Role | Column | Value |
|------|--------|-------|
| Case ID | `case` | — |
| Activity | `concept:name` | — |
| Resource | `org:resource` | — |
| Variant | `process_model_id` | — |
| Lifecycle column | `lifecycle:transition` | — |
| Instance ID | `identifier:id` | — |
| Enabled (queue entry) | — | `scheduled` |
| Service start | — | `start` |
| Service end | — | `complete` |
| Outcome column | `lifecycle:state` | — |
| Success values | — | `success` |
| Failure values | — | `failure` |
| Start timestamp | `time:timestamp` (on `start` row) | — |
| End timestamp | `operation_end_time` | — |

Waiting times are observable (enabled fraction = 1.0).

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|--------|-----------------|-----------------|--------------|--------|
| `case` | Workpiece/order identifier (e.g., `WF_101_13`) | Case ID | ✅ Yes | Keep |
| `concept:name` | Activity name (e.g., `/ov/burn`, `/mm/mill`) | Activity | ✅ Yes | Keep |
| `org:resource` | Executing machine (e.g., `vgr_1`, `mm_2`; suffix denotes shop floor) | Resource | ✅ Yes | Keep |
| `process_model_id` | Product variant / workflow model (e.g., `WF_101`) | Variant | ✅ Yes | Keep |
| `lifecycle:transition` | Lifecycle state: `scheduled`, `start`, `complete` | Lifecycle | ✅ Yes | Keep |
| `identifier:id` | Links the 3 lifecycle rows of one activity instance (e.g., `a_13068`) | Instance ID | ✅ Yes | Keep |
| `time:timestamp` | Timestamp of each lifecycle event | Timestamp | ✅ Yes | Keep |
| `operation_end_time` | Absolute timestamp when service ended | End timestamp | ✅ Yes | Keep |
| `lifecycle:state` | Outcome on `complete` row: `success` or `failure` | Outcome | ✅ Yes | Keep |
| `planned_operation_time` | Nominal planned duration (e.g., `0 days 00:00:47`) | Reference only | ❌ No | Dropped |
| `response_status_code` | HTTP status on failures: 200=OK, 418=precondition, 401=unauthorized | Failure detail | ❌ No | Dropped |
| `complete_service_time` | Duration scheduled→complete (includes queueing) | Derived metric | ❌ No | Dropped |
| `parameters` | Activity-specific parameters (positions, NFC flags) | Context | ❌ No | Dropped |
| `requested_service_url` | REST API URL with resource and parameters | Context | ❌ No | Dropped |
| `case:concept:name` | Duplicate of `case` | Redundant | ❌ No | Dropped |
| `event_id` | Numeric instance ID (duplicate of `identifier:id`) | Redundant | ❌ No | Dropped |
| `SubProcessID` | UUID sub-process identifier (sparse, 924 missing) | Context | ❌ No | Dropped |
| `current_task` | Human-readable task description (sparse, 937 missing) | Context | ❌ No | Dropped |
| `human_workstation_green_button_pressed` | Binary button press indicator (sparse, 1296 missing) | Context | ❌ No | Dropped |
| `unsatisfied_condition_description` | Failure reason details (sparse, 1356 missing) | Failure detail | ❌ No | Dropped |

## Cleaning Summary

- **Rows removed:** 0 (no duplicates, no missing key values)
- **Columns dropped:** 11 non-simulation-relevant columns
- **Columns retained:** 9 core columns for discrete-event simulation

## Remaining Ambiguities

- None identified. The lifecycle layout is clean: 461 instances × 3 transitions = 1,383 rows, with all instances having all three lifecycle events.
