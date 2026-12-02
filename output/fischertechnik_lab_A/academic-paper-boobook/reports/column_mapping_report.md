# Column Mapping Report

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows (raw) | 576 |
| Rows (cleaned) | 576 (no rows removed) |
| Activity instances | 192 (each has 3 lifecycle transitions) |
| Cases (workpieces) | 18 |
| Activities | 20 distinct |
| Resources | 15 distinct |
| Process models (variants) | 9 distinct |
| Time span | 2021-07-06 15:08:27 → 16:01:31 UTC (~53 min) |
| Success rate | 184/192 = 95.8% (8 failures) |

## Log Layout

**Lifecycle layout** — each activity instance is represented by 3 rows corresponding to the transitions `scheduled` → `start` → `complete`. The column `event_id` links the three rows of one activity instance (192 unique values, each appearing exactly 3 times).

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | ISO-8601 timestamp of each lifecycle event | Event timestamp (start_col) | Yes | **Keep** — primary time reference |
| `operation_end_time` | Planned/actual end time per transition row; on `start` rows it is the planned end, on `complete` rows it equals the completion timestamp | Derived: actual service duration = `operation_end_time` (from start row) − `time:timestamp` (from start row) | Yes | **Keep** — compute actual_duration from start-transition rows only |
| `lifecycle:transition` | Lifecycle state: `scheduled` (192), `start` (192), `complete` (192) | Lifecycle column for schema | Yes | **Keep** — maps to enabled/start/complete |
| `lifecycle:state` | Outcome state: `assigned` (scheduled), `inProgress` (start), `success` (184), `failure` (8) | State column for success/failure | Yes | **Keep** — outcome indicator |
| `event_id` | Integer ID linking the 3 lifecycle rows of one activity instance (192 unique) | Instance column (links lifecycle rows) | Yes | **Keep** — instance_col in log schema |
| `identifier:id` | String ID for each activity instance (e.g., `a_31551`), 192 unique, 1:1 with event_id | Alternative instance identifier | No (redundant) | **Keep** — reference only |
| `process_model_id` | Workflow variant code (e.g., `WF_101`…`WF_1107`), 9 unique | Variant column | Yes | **Keep** — variant_col in log schema |
| `case` | Workpiece identifier (e.g., `WF_101_30`), 18 unique | Case column | Yes | **Keep** — case_col in log schema |
| `concept:name` | Activity name with resource prefix (e.g., `/vgr/pick_up_and_transport`), 20 unique | Activity column | Yes | **Keep** — activity_col in log schema |
| `requested_service_url` | Full HTTP URL of the service request with query params (resource, positions, business_key) | Raw service request | No | **Keep** — reference only (redundant with parsed params) |
| `org:resource` | Resource executing the activity (e.g., `vgr_1`, `hbw_2`), 15 unique | Resource column | Yes | **Keep** — resource_col in log schema |
| `planned_operation_time` | Planned duration as string (e.g., `0 days 00:00:46`), 24 unique values | Reference planned duration | Low priority | **Keep** — for reference only |
| `parameters` | String-encoded dict with children tuples containing activity parameters | Raw parameter data | No (parsed) | **Keep** — source for parsed columns |
| `SubProcessID` | UUID for sub-process grouping, 191 unique, 385 missing (66.8%) | Sub-process identifier | No | **Keep** — reference only |
| `current_task` | Human-readable task description, 59 unique, 390 missing (67.7%) | Task description | No | **Keep** — reference only |
| `response_status_code` | HTTP status: 200 (184), 418 (7), 401 (1); 384 missing | Failure-type detail | Yes | **Keep** — provides failure-type detail beyond lifecycle:state |
| `complete_service_time` | Total elapsed time from scheduled to complete (includes queueing), 192 unique, 384 missing | Full scheduled-to-complete span | No | **Keep** — reference only (not service time) |
| `unsatisfied_condition_description` | String-encoded dict of unsatisfied preconditions for failures, 6 unique, 552 missing | Failure diagnostic | No | **Keep** — reference only |
| `start_position` | Parsed from parameters: starting position for transport activities | Activity parameter | Yes | **Derived** — parsed from `parameters` |
| `end_position` | Parsed from parameters: ending position for transport activities | Activity parameter | Yes | **Derived** — parsed from `parameters` |
| `quantity` | Parsed from parameters: quantity of workpieces | Activity parameter | Yes | **Derived** — parsed from `parameters` |
| `workpiece_size` | Parsed from parameters: burn workpiece size (e.g., `regular`, `maxi`) | Activity parameter | Yes | **Derived** — parsed from `parameters` |
| `workpiece_thickness` | Parsed from parameters: burn workpiece thickness (`thin`/`thick`) | Activity parameter | Yes | **Derived** — parsed from `parameters` |
| `temper_intensity` | Parsed from parameters: temper intensity setting | Activity parameter | Yes | **Derived** — parsed from `parameters` |
| `use_nfc` | Parsed from parameters: NFC usage flag (`true`/`false`) | Activity parameter | Yes | **Derived** — parsed from `parameters` |
| `hbw_slot` | Parsed from parameters: HBW slot identifier | Activity parameter | Yes | **Derived** — parsed from `parameters` |
| `sorting_machine_ejection_position` | Parsed from parameters: SM ejection position (1, 2, 3) | Activity parameter | Yes | **Derived** — parsed from `parameters` |

## Excluded Columns

| Column | Reason |
|---|---|
| `human_workstation_green_button_pressed` | Sparse (only 42 non-null out of 576), out of scope for simulation |
| `case:concept:name` | Identical to `case` column (redundant) |

## Log Schema

```yaml
log_schema:
  layout: lifecycle
  case_col: case
  activity_col: concept:name
  resource_col: org:resource
  start_col: time:timestamp
  end_col: null  # end derived from complete row's time:timestamp
  variant_col: process_model_id
  lifecycle_col: lifecycle:transition
  instance_col: event_id
  enabled_value: scheduled
  start_value: start
  complete_value: complete
  state_col: lifecycle:state
  success_values: [success]
  failure_values: [failure]
```

### Schema Notes

- **Waiting times are observable**: `enabled_value` = `scheduled` provides the queue-entry timestamp, so waiting time = `start` timestamp − `scheduled` timestamp.
- **Service duration**: Computed from `start`-transition rows only as `operation_end_time` (from start row) − `time:timestamp` (from start row). This gives the actual service time excluding queueing delay.
- **`complete_service_time`** measures the full scheduled-to-complete span (includes queueing) and should NOT be used as service time.
- **`response_status_code`** provides additional failure-type detail: 401 (auth failure), 418 (precondition failure), 200 (success).

## Cleaning Summary

| Operation | Detail |
|---|---|
| Columns dropped | `human_workstation_green_button_pressed` (sparse, out of scope), `case:concept:name` (redundant with `case`) |
| Rows removed | 0 (no row removal) |
| Duplicates removed | 0 (no duplicates in source) |
| Parameters parsed | `parameters` string-dict expanded into 9 typed columns: `start_position`, `end_position`, `quantity`, `workpiece_size`, `workpiece_thickness`, `temper_intensity`, `use_nfc`, `hbw_slot`, `sorting_machine_ejection_position` |

## Remaining Ambiguities

- **`operation_end_time` on start rows** is a *planned* end time (close to but not identical to actual completion). The actual service duration should be computed as `time:timestamp` (complete row) − `time:timestamp` (start row) for the most accurate measure. The `operation_end_time` from start rows provides a planned duration estimate.
- **`SubProcessID`** has 191 unique values but 385 missing; its relationship to `event_id` (192 unique) is unclear — it may represent a subset of activity instances with sub-process nesting.
- **`current_task`** provides human-readable descriptions but is missing for 67.7% of rows; useful for documentation but not for simulation logic.
