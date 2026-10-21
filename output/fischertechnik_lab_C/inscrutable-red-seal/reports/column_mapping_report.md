# Column Mapping Report

## Dataset Summary

| Metric | Value |
|--------|-------|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows (raw) | 1,137 |
| Rows (cleaned) | 1,137 |
| Columns (raw) | 20 |
| Columns (cleaned) | 11 |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-01 18:48:23 → 2021-07-01 20:19:24 (~5,462 s ≈ 91 min) |
| Successful completions | 374 |
| Failed completions | 5 |

## Log Schema

The event log uses a **lifecycle layout**: each activity instance is represented by up to three rows linked by `identifier:id`.

| Role | Column | Value |
|------|--------|-------|
| Case ID | `case` | — |
| Activity name | `concept:name` | — |
| Resource | `org:resource` | — |
| Variant | `process_model_id` | — |
| Lifecycle column | `lifecycle:transition` | — |
| Instance link | `identifier:id` | — |
| Enabled (queue entry) | `lifecycle:transition` = `scheduled` | — |
| Service start | `lifecycle:transition` = `start` | — |
| Service end | `lifecycle:transition` = `complete` | — |
| Start timestamp | `time:timestamp` (on `start` row) | — |
| End timestamp | `operation_end_time` | — |
| Outcome | `lifecycle:state` | `success` / `failure` |

- **Service time** = `operation_end_time` − `time:timestamp` (on the `start` row).
- **Complete service time** (`complete_service_time`) spans scheduled → complete and includes queueing delay.
- **Waiting time** is observable: `time:timestamp` on `start` row minus `time:timestamp` on `scheduled` row.

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|--------|-----------------|-----------------|--------------|--------|
| `time:timestamp` | Event timestamp (ISO 8601, UTC) | Timestamp for each lifecycle transition | Yes | Keep |
| `operation_end_time` | Timestamp when operation finished | Service end timestamp | Yes | Keep |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Lifecycle transition column | Yes | Keep |
| `lifecycle:state` | Outcome: assigned/inProgress/success/failure | Outcome column (success/failure) | Yes | Keep |
| `identifier:id` | Unique activity instance ID (e.g., `a_29513`) | Links lifecycle rows of one instance | Yes | Keep |
| `process_model_id` | Product variant/workflow (e.g., `WF_101`) | Variant column | Yes | Keep |
| `case` | Workpiece/order ID (e.g., `WF_104_18`) | Case ID | Yes | Keep |
| `concept:name` | Activity name (e.g., `/vgr/pick_up_and_transport`) | Activity name | Yes | Keep |
| `org:resource` | Executing machine (e.g., `hbw_2`, `vgr_1`) | Resource column | Yes | Keep |
| `planned_operation_time` | Nominal duration (e.g., `0 days 00:00:46`) | Reference duration (not observed) | Yes | Keep |
| `complete_service_time` | Total time scheduled→complete (includes queue) | Derived metric | Yes | Keep |
| `event_id` | Internal event counter | Non-simulation metadata | No | Dropped |
| `case:concept:name` | Duplicate of `case` | Redundant | No | Dropped |
| `requested_service_url` | REST API URL with query params | Non-simulation metadata | No | Dropped |
| `parameters` | Activity-specific parameters (JSON) | Non-simulation metadata | No | Dropped |
| `SubProcessID` | UUID sub-process identifier | Non-simulation metadata | No | Dropped |
| `current_task` | Human-readable task description | Non-simulation metadata | No | Dropped |
| `response_status_code` | HTTP status: 200=OK, 418=precondition fail, 401=unauthorized | Diagnostic only | No | Dropped |
| `human_workstation_green_button_pressed` | Binary flag for human button press (sparse) | Non-simulation metadata | No | Dropped |
| `unsatisfied_condition_description` | Error descriptions for failed preconditions | Diagnostic only | No | Dropped |

## Resources (15)

| Resource | Type | Shop Floor |
|----------|------|------------|
| `hbw_1` | High Bay Warehouse | 1 |
| `hbw_2` | High Bay Warehouse | 2 |
| `vgr_1` | Vertical Gantry Robot | 1 |
| `vgr_2` | Vertical Gantry Robot | 2 |
| `ov_1` | Oven | 1 |
| `ov_2` | Oven | 2 |
| `mm_1` | Milling Machine | 1 |
| `mm_2` | Milling Machine | 2 |
| `sm_1` | Sanding Machine | 1 |
| `sm_2` | Sanding Machine | 2 |
| `hw_1` | Human Workstation | 1 |
| `dm_1` | Delivery Machine | 1 |
| `dm_2` | Delivery Machine | 2 |
| `nfc_1` | NFC Reader | 1 |
| `nfc_2` | NFC Reader | 2 |

## Product Variants (9)

| Variant | Activity Instances |
|---------|-------------------|
| WF_103 | 159 |
| WF_102 | 156 |
| WF_1106 | 156 |
| WF_104 | 135 |
| WF_105 | 129 |
| WF_109 | 126 |
| WF_101 | 102 |
| WF_108 | 93 |
| WF_1107 | 81 |

## Cleaning Summary

- **Columns dropped (9)**: `event_id`, `case:concept:name`, `requested_service_url`, `parameters`, `SubProcessID`, `current_task`, `response_status_code`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description`.
- **Rows removed**: 0 (no duplicates, no missing key values).
- **Cleaned dataset saved to**: `eventlog_cleaned.parquet` (11 columns, 1,137 rows).

## Remaining Ambiguities

- `planned_operation_time` is stored as a string (e.g., `"0 days 00:00:46"`); it represents the nominal/target duration per activity type, not the observed duration.
- 5 activity instances ended in `failure` state; these represent failed precondition checks (HTTP 418/401) and may need special handling in simulation (retry, skip, or error path).
- The `_1`/`_2` suffix on resources denotes two shop-floor instances of the same machine type; they are treated as distinct resources in the simulation.
