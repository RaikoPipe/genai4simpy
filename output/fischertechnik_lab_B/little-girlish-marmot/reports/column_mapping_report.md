# Column Mapping Report

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows (raw) | 1,383 |
| Columns (raw) | 20 |
| Columns (cleaned) | 19 |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 5,943.71 seconds (~99 minutes) |
| Success outcomes | 452 |
| Failure outcomes | 9 |

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `identifier:id` | Unique activity instance ID (e.g., `a_13068`) | Instance identifier (links lifecycle rows) | Yes | **Keep** — instance_col |
| `event_id` | Internal event counter (1002–1483) | Redundant with `identifier:id` | No | **Drop** |
| `time:timestamp` | Event timestamp (ISO 8601, UTC) | Lifecycle transition time | Yes | **Keep** — start_col (for scheduled/start transitions) |
| `operation_end_time` | Operation completion timestamp | Service end time | Yes | **Keep** — end_col |
| `lifecycle:transition` | State machine transition: `scheduled`, `start`, `complete` | Lifecycle column | Yes | **Keep** — lifecycle_col |
| `lifecycle:state` | Outcome state: `assigned`, `inProgress`, `success`, `failure` | Outcome/state column | Yes | **Keep** — state_col |
| `case` | Workpiece ID (e.g., `WF_104_8`) | Case identifier | Yes | **Keep** — case_col |
| `case:concept:name` | Duplicate of `case` | Redundant | No | **Retain** (not dropped; redundant but harmless) |
| `concept:name` | Activity name (e.g., `/vgr/pick_up_and_transport`) | Activity identifier | Yes | **Keep** — activity_col |
| `process_model_id` | Product variant / workflow type (e.g., `WF_101`) | Variant column | Yes | **Keep** — variant_col |
| `org:resource` | Executing resource (e.g., `vgr_1`, `hbw_2`) | Resource identifier | Yes | **Keep** — resource_col |
| `planned_operation_time` | Planned duration (e.g., `0 days 00:00:47`) | Planned service time | Yes | **Keep** — parse to seconds |
| `complete_service_time` | Full response time: scheduled → complete (e.g., `0:00:26.234332`) | Queue + service time | Yes | **Keep** — includes queueing delay |
| `requested_service_url` | HTTP service request URL with parameters | Routing/parameter info | No | **Retain** (not simulation-critical) |
| `parameters` | JSON-like parameter string (positions, slots, NFC) | Activity parameters | No | **Retain** (not simulation-critical) |
| `SubProcessID` | UUID subprocess identifier | Internal workflow ID | No | **Retain** (not simulation-critical) |
| `current_task` | Human-readable task description | Documentation | No | **Retain** (not simulation-critical) |
| `response_status_code` | HTTP status: 200 (success), 401, 418 | Outcome indicator | No | **Retain** (redundant with lifecycle:state) |
| `human_workstation_green_button_pressed` | Binary flag for HW green button | Specific activity parameter | No | **Retain** (not simulation-critical) |
| `unsatisfied_condition_description` | Error descriptions for failed conditions | Failure diagnostics | No | **Retain** (not simulation-critical) |

## Log Schema

The event log uses a **lifecycle layout** where each activity instance spans 3 rows:

| Schema Field | Column | Value |
|---|---|---|
| case_col | `case` | — |
| activity_col | `concept:name` | — |
| resource_col | `org:resource` | — |
| variant_col | `process_model_id` | — |
| lifecycle_col | `lifecycle:transition` | — |
| instance_col | `identifier:id` | — |
| start_col | `time:timestamp` | — |
| end_col | `operation_end_time` | — |
| enabled_value | — | `scheduled` |
| start_value | — | `start` |
| complete_value | — | `complete` |
| state_col | `lifecycle:state` | — |
| success_values | — | `["success"]` |
| failure_values | — | `["failure"]` |

### Lifecycle Transition Mapping

| Transition | State | Simulation Meaning |
|---|---|---|
| `scheduled` | `assigned` | Activity enters queue / request time |
| `start` | `inProgress` | Service begins on resource |
| `complete` | `success` / `failure` | Service ends on resource |

### Duration Computation

- **Actual service duration**: `operation_end_time` − `time:timestamp` (from `start` transition row only)
- **Complete service time** (queue + service): `complete_service_time` column (available on `complete` rows)
- **Planned duration**: `planned_operation_time` column (parse `"0 days HH:MM:SS"` to seconds)

## Excluded Columns

| Column | Reason |
|---|---|
| `event_id` | Redundant with `identifier:id`; dropped during cleaning |

## Cleaning Summary

| Operation | Details |
|---|---|
| Columns dropped | `event_id` (1 column) |
| Rows removed | 0 |
| Duplicates removed | 0 |
| Missing key values | None — all schema columns fully populated |

## Remaining Ambiguities and Assumptions

1. **`case:concept:name`** is identical to `case`; retained but not used in schema.
2. **`operation_end_time`** is used as `end_col` for all lifecycle transitions; the schema tool confirmed 0 missing end times.
3. **9 failure entries** are preserved as-is; they reflect real factory behavior (e.g., NFC read failures, resource state mismatches).
4. **`complete_service_time`** is only populated on `complete` rows (922 missing on `scheduled`/`start` rows); this is expected.
5. **`planned_operation_time`** format `"0 days HH:MM:SS"` must be parsed to seconds before simulation use.
6. **`time:timestamp`** and **`operation_end_time`** are ISO 8601 strings; both must be parsed to numeric timestamps (seconds from epoch or relative to t0).
