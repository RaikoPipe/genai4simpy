# Column Mapping Report

## Dataset Summary

| Attribute | Value |
|-----------|-------|
| Source file | `eventlog.parquet` |
| Rows | 1,383 |
| Columns | 20 |
| Activity instances | 461 |
| Cases (workpieces/orders) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-06-30 15:24:34 → 17:04:17 UTC (~99 min) |
| Success rate | 452/461 (98.0%) |
| Failures | 9 (response codes: 418 × 7, 401 × 2) |

## Log Layout

The log uses a **lifecycle layout**: each activity instance is represented by up to three rows linked by `identifier:id`:

| Lifecycle transition | lifecycle:state | Meaning |
|---------------------|-----------------|---------|
| `scheduled` | `assigned` | Request queued at the resource (queue entry time) |
| `start` | `inProgress` | Service begins on the resource |
| `complete` | `success` / `failure` | Service ends; outcome recorded |

Waiting time = `time:timestamp` on `start` row − `time:timestamp` on `scheduled` row.
Service time = `operation_end_time` − `time:timestamp` on `start` row.
`complete_service_time` spans `scheduled` → `complete` and includes queueing delay.

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|--------|-----------------|-----------------|--------------|--------|
| `time:timestamp` | Event timestamp (ISO 8601, UTC) | Timestamp for each lifecycle transition | ✅ Yes | Keep — primary time column |
| `operation_end_time` | End of service on resource | Service end timestamp | ✅ Yes | Keep — used for service time calculation |
| `lifecycle:transition` | Lifecycle phase: scheduled/start/complete | Lifecycle column | ✅ Yes | Keep — distinguishes row roles |
| `lifecycle:state` | State: assigned/inProgress/success/failure | Outcome column | ✅ Yes | Keep — success/failure on complete rows |
| `identifier:id` | Activity instance ID (e.g., `a_13068`) | Instance column linking lifecycle rows | ✅ Yes | Keep — links 3 rows per activity instance |
| `event_id` | Numeric event identifier | Redundant with `identifier:id` | ❌ No | Drop — 1:1 with identifier:id |
| `case` | Workpiece/order ID (e.g., `WF_101_13`) | Case column | ✅ Yes | Keep — identifies the workpiece |
| `case:concept:name` | Duplicate of `case` | Redundant | ❌ No | Drop — identical to `case` |
| `concept:name` | Activity name (e.g., `/vgr/pick_up_and_transport`) | Activity column | ✅ Yes | Keep — 20 distinct activities |
| `org:resource` | Executing machine (e.g., `vgr_1`, `mm_2`) | Resource column | ✅ Yes | Keep — 15 resources, suffix _1/_2 = shop floor |
| `process_model_id` | Product variant / workflow model (e.g., `WF_101`) | Variant column | ✅ Yes | Keep — 9 product variants |
| `planned_operation_time` | Nominal planned duration (e.g., `0 days 00:00:47`) | Reference duration | ✅ Yes | Keep — planned vs actual comparison |
| `complete_service_time` | Total time scheduled→complete (includes queueing) | Derived metric | ⚠️ Optional | Keep — useful for validation |
| `response_status_code` | HTTP status on complete rows: 200/401/418 | Failure detail | ⚠️ Optional | Keep — 418=precondition not met, 401=not authorised |
| `parameters` | Activity parameters (positions, slots, NFC, etc.) | Implementation detail | ❌ No | Drop — not needed for simulation |
| `requested_service_url` | Full REST API URL with query params | Redundant | ❌ No | Drop — derivable from activity+resource+parameters |
| `SubProcessID` | UUID subprocess identifier | Implementation detail | ❌ No | Drop — not simulation-relevant |
| `current_task` | Human-readable task description | Redundant | ❌ No | Drop — redundant with concept:name |
| `unsatisfied_condition_description` | Failure reason details | Diagnostic detail | ❌ No | Drop — not needed for simulation |
| `human_workstation_green_button_pressed` | Binary flag for human workstation button | Sparse operational detail | ❌ No | Drop — 93.7% missing, not simulation-relevant |

## Excluded Columns (9)

| Column | Reason |
|--------|--------|
| `event_id` | Redundant with `identifier:id` |
| `case:concept:name` | Identical to `case` |
| `parameters` | Implementation detail, not simulation-relevant |
| `requested_service_url` | Redundant with activity + resource + parameters |
| `SubProcessID` | UUID, not simulation-relevant |
| `current_task` | Human-readable description, redundant with `concept:name` |
| `unsatisfied_condition_description` | Diagnostic detail, not simulation-relevant |
| `human_workstation_green_button_pressed` | 93.7% missing, not simulation-relevant |
| `response_status_code` | Redundant with `lifecycle:state` (failure detail) |

## Cleaning Summary

- **No duplicate rows** detected.
- **No missing values** in key columns (`case`, `concept:name`, `org:resource`, `time:timestamp`, `identifier:id`, `lifecycle:transition`).
- Missing values in excluded columns are irrelevant after dropping those columns.
- `complete_service_time` and `response_status_code` are only populated on `complete` rows (66.7% missing) — this is expected for lifecycle layout.

## Remaining Ambiguities

1. **`planned_operation_time`** is stored as a string (e.g., `"0 days 00:00:47"`). It will need parsing to a numeric duration for simulation use.
2. **`operation_end_time`** has 2 duplicate values out of 1383 rows — likely a timestamp collision rather than data error.
3. **Retries**: Failed operations may be retried as new activity instances of the same case. This is observable in the data but requires case-level analysis to confirm.
