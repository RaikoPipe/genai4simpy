# Column Mapping Report — Fischertechnik Lab B

## Dataset Summary

| Attribute | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows (raw) | 1,383 |
| Rows (cleaned) | 1,383 |
| Columns (raw) | 20 |
| Columns (cleaned) | 12 |
| Activity instances | 461 |
| Unique cases (workpieces) | 38 |
| Unique activities | 20 |
| Unique resources | 15 |
| Product variants | 9 |
| Observation window | 2021-06-30 15:24:34 → 2021-06-30 17:04:18 (~99 min) |
| Failed instances | 9 (1.95%) |
| Successful instances | 452 (98.05%) |

## Log Layout

The log uses a **lifecycle layout**: each activity instance is represented by up to 3 rows linked by `identifier:id`, with lifecycle transitions `scheduled` → `start` → `complete`.

## Column Mapping Table

| Column | Semantic Meaning | Simulation Role | Sim-Relevant |
|---|---|---|---|
| `case` | Workpiece/order identifier (e.g., `WF_101_13`) | Case ID | ✅ |
| `concept:name` | Activity name (e.g., `/vgr/pick_up_and_transport`) | Activity type | ✅ |
| `org:resource` | Executing machine/resource (e.g., `vgr_1`, `hbw_2`) | Resource | ✅ |
| `time:timestamp` | Event timestamp (ISO 8601, UTC) | Lifecycle event time | ✅ |
| `operation_end_time` | Service completion timestamp | Service end time | ✅ |
| `process_model_id` | Product variant / workflow model (e.g., `WF_101`) | Variant | ✅ |
| `lifecycle:transition` | Lifecycle state: `scheduled`, `start`, `complete` | Lifecycle transition | ✅ |
| `identifier:id` | Activity instance identifier (e.g., `a_13068`) | Instance ID | ✅ |
| `lifecycle:state` | Outcome on `complete` row: `success` or `failure`; intermediate states `assigned`, `inProgress` | Outcome state | ✅ |
| `planned_operation_time` | Nominal planned duration (e.g., `0 days 00:00:47`) | Reference duration | ✅ |
| `complete_service_time` | Total time from scheduled → complete (includes queueing) | Response time | ✅ |
| `response_status_code` | HTTP status on `complete` row: 200 (OK), 418 (precondition not met), 401 (not authorised) | Failure detail | ✅ |

## Excluded Columns

| Column | Reason for Exclusion |
|---|---|
| `human_workstation_green_button_pressed` | Sparse binary flag (87 non-null out of 1,383); not needed for simulation |
| `requested_service_url` | Raw HTTP URL with embedded parameters; no simulation value |
| `parameters` | Raw JSON-like parameter dict; not directly usable |
| `SubProcessID` | Internal process UUID; not needed |
| `current_task` | Human-readable task description; redundant with `concept:name` |
| `unsatisfied_condition_description` | Failure detail text; not needed for simulation logic |
| `case:concept:name` | Exact duplicate of `case` column |
| `event_id` | Internal sequential event ID; not needed |

## Log Schema

```yaml
log_schema:
  layout: lifecycle
  case_col: case
  activity_col: concept:name
  resource_col: org:resource
  start_col: time:timestamp        # timestamp of lifecycle event
  end_col: operation_end_time       # service completion timestamp
  variant_col: process_model_id
  lifecycle_col: lifecycle:transition
  instance_col: identifier:id
  enabled_value: scheduled          # queue entry / request
  start_value: start                # service begins
  complete_value: complete          # service ends
  state_col: lifecycle:state
  success_values: ["success"]
  failure_values: ["failure"]
```

### Schema Notes

- **Waiting time** is observable as `time:timestamp` on the `start` row minus `time:timestamp` on the `scheduled` row.
- **Service time** is `operation_end_time` minus `time:timestamp` on the `start` row.
- **Complete service time** (`complete_service_time` column) spans `scheduled` → `complete` and includes queueing delay.
- **Retries** of failed operations appear as new activity instances (new `identifier:id`) of the same `case`.
- **Failure codes**: 418 = precondition not met, 401 = not authorised.

## Observation Window

```yaml
window:
  start: "2021-06-30T15:24:34.013477+00:00"
  end: "2021-06-30T17:04:17.726000+00:00"
  duration_seconds: 5943.71
  duration_minutes: 99.06
```

## Cleaning Summary

- **Rows removed**: 0 (no duplicates, no missing values in key columns)
- **Columns removed**: 8 (non-simulation-relevant columns)
- **Columns retained**: 12

## Remaining Ambiguities

- None identified. The lifecycle layout is clean: 461 instances × 3 transitions = 1,383 rows, with no missing transitions.
- The `lifecycle:state` column carries `assigned` on `scheduled` rows, `inProgress` on `start` rows, and `success`/`failure` on `complete` rows. Only the `complete` row's state is used for outcome determination.
