# Column Mapping Report

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows (raw) | 1,137 |
| Rows (cleaned) | 1,137 |
| Columns (raw) | 20 |
| Columns (cleaned) | 10 |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-01 18:48:23 UTC → ~2021-07-01 20:19:24 UTC (~91 min) |
| Successful completions | 374 |
| Failed completions | 5 |

## Log Layout

The event log uses a **lifecycle layout**: each activity instance is represented by up to 3 rows linked by `identifier:id`, with lifecycle transitions `scheduled` → `start` → `complete`.

| Lifecycle Value | Meaning | State Column Value |
|---|---|---|
| `scheduled` | Activity request queued at resource | `assigned` |
| `start` | Service begins on resource | `inProgress` |
| `complete` | Service ends on resource | `success` or `failure` |

## Column Mapping Table

| Column | Data Type | Meaning | Simulation Role | Sim-Relevant |
|---|---|---|---|---|
| `time:timestamp` | datetime (ISO 8601) | Timestamp of the lifecycle event | Event timestamp (queue entry for `scheduled`, service start for `start`) | ✅ Yes |
| `operation_end_time` | datetime (ISO 8601) | End of the operation on the resource | Service end timestamp (used with `start` row's `time:timestamp` to compute service time) | ✅ Yes |
| `lifecycle:transition` | categorical | Lifecycle phase: `scheduled`, `start`, `complete` | Lifecycle column distinguishing row roles | ✅ Yes |
| `lifecycle:state` | categorical | Outcome: `assigned`, `inProgress`, `success`, `failure` | State column; `success`/`failure` on `complete` rows | ✅ Yes |
| `identifier:id` | string (e.g., `a_26595`) | Unique activity instance identifier | Instance column linking lifecycle rows of one activity execution | ✅ Yes |
| `case` | string (e.g., `WF_101_25`) | Workpiece/order identifier | Case column | ✅ Yes |
| `concept:name` | string (e.g., `/vgr/pick_up_and_transport`) | Activity name with resource prefix | Activity column | ✅ Yes |
| `org:resource` | string (e.g., `vgr_1`, `hbw_2`) | Executing machine; suffix `_1`/`_2` denotes shop floor | Resource column | ✅ Yes |
| `process_model_id` | string (e.g., `WF_103`) | Product variant / workflow model | Variant column | ✅ Yes |
| `planned_operation_time` | string (e.g., `0 days 00:00:46`) | Nominal planned duration of the operation | Reference duration (not observed service time) | ✅ Yes |

## Log Schema

```yaml
log_schema:
  layout: lifecycle
  case_col: case
  activity_col: concept:name
  resource_col: org:resource
  start_col: "time:timestamp"        # timestamp on the 'start' row = service start
  end_col: operation_end_time        # service end timestamp
  variant_col: process_model_id
  lifecycle_col: "lifecycle:transition"
  instance_col: "identifier:id"
  enabled_value: scheduled           # queue entry / request time
  start_value: start                 # service start
  complete_value: complete           # service completion
  state_col: "lifecycle:state"
  success_values: ["success"]
  failure_values: ["failure"]
```

### Derived Timing Metrics

- **Service time** = `operation_end_time` − `time:timestamp` (on the `start` row)
- **Queueing time** = `time:timestamp` (on `start` row) − `time:timestamp` (on `scheduled` row)
- **Complete service time** = `time:timestamp` (on `complete` row) − `time:timestamp` (on `scheduled` row); includes queueing delay

## Excluded Columns

| Column | Reason for Exclusion |
|---|---|
| `human_workstation_green_button_pressed` | Sparse (51 non-null / 1137 rows); explicitly not needed for simulation |
| `SubProcessID` | Mostly missing (760/1137); internal workflow engine UUID |
| `current_task` | Mostly missing (765/1137); human-readable task description |
| `parameters` | Complex JSON-like strings with activity-specific parameters; 1 missing value |
| `requested_service_url` | Redundant — encodes activity + resource + parameters already captured in other columns |
| `unsatisfied_condition_description` | Mostly missing (1122/1137); failure detail for precondition checks |
| `event_id` | Internal sequential event ID; not needed for simulation |
| `case:concept:name` | Exact duplicate of `case` column |
| `complete_service_time` | Only present on `complete` rows (758 missing); computable from timestamps |
| `response_status_code` | Only on `complete` rows (758 missing); 200=OK, 418=precondition not met, 401=not authorised; derivable from `lifecycle:state` |

## Cleaning Summary

- **Rows removed:** 0
- **Columns removed:** 10 (from 20 → 10)
- **Duplicates:** None detected
- **Missing values in key columns:** None

## Activity Inventory (21 distinct activities)

| Activity | Count (rows) | Description |
|---|---|---|
| `/vgr/pick_up_and_transport` | 312 | Vertical gripper transport |
| `/hbw/unload` | 111 | High-bay warehouse unload |
| `/hbw/store_empty_bucket` | 102 | Store empty bucket in high-bay |
| `/ov/burn` | 96 | Oven burn operation |
| `/wt/pick_up_and_transport` | 87 | Workpiece transport |
| `/mm/deburr` | 57 | Milling machine deburr |
| `/sm/transport` | 57 | Sorting machine transport |
| `/hw/human_review` | 51 | Human workstation review |
| `/hbw/get_empty_bucket` | 42 | Retrieve empty bucket |
| `/sm/sort` | 39 | Sorting machine sort |
| `/ov/preheat` | 33 | Oven preheat |
| `/hbw/load` | 33 | High-bay warehouse load |
| `/mm/cylindrical_drill` | 33 | Cylindrical drilling |
| `/mm/drill` | 33 | Milling machine drill |
| `/mm/mill` | 33 | Milling operation |
| `/sm/measure` | 33 | Sorting machine measure |
| `/vgr/store_initial` | 33 | Store workpiece at initial position |
| `/hbw/retrieve` | 21 | Retrieve from high-bay |
| `/hbw/store` | 21 | Store in high-bay |
| `/vgr/retrieve_initial` | 21 | Retrieve from initial position |
| `/wt/store` | 21 | Workpiece transport store |

## Resource Inventory (15 distinct resources)

| Resource | Count (rows) | Machine Type |
|---|---|---|
| `hbw_2` | 213 | High-bay warehouse (shop floor 2) |
| `vgr_1` | 204 | Vertical gripper robot (shop floor 1) |
| `vgr_2` | 108 | Vertical gripper robot (shop floor 2) |
| `hbw_1` | 81 | High-bay warehouse (shop floor 1) |
| `ov_1` | 66 | Oven (shop floor 1) |
| `mm_1` | 66 | Milling machine (shop floor 1) |
| `mm_2` | 57 | Milling machine (shop floor 2) |
| `ov_2` | 54 | Oven (shop floor 2) |
| `sm_2` | 51 | Sorting machine (shop floor 2) |
| `hw_1` | 51 | Human workstation (shop floor 1) |
| `sm_1` | 45 | Sorting machine (shop floor 1) |
| `wt_1` | 42 | Workpiece transport (shop floor 1) |
| `wt_2` | 45 | Workpiece transport (shop floor 2) |
| `dm_1` | 33 | Drilling machine (shop floor 1) |
| `dm_2` | 33 | Drilling machine (shop floor 2) |

## Product Variants (9 workflow models)

| Variant | Count (rows) | Cases |
|---|---|---|
| `WF_103` | 159 | Multiple |
| `WF_102` | 156 | Multiple |
| `WF_1106` | 156 | Multiple |
| `WF_104` | 135 | Multiple |
| `WF_105` | 129 | Multiple |
| `WF_109` | 126 | Multiple |
| `WF_101` | 102 | Multiple |
| `WF_108` | 93 | Multiple |
| `WF_1107` | 81 | Multiple |

## Failure Analysis

5 out of 379 activity instances (1.3%) ended with `failure`:
- 3 failures with `response_status_code` 418 (precondition not met)
- 2 failures with `response_status_code` 401 (not authorised)

Failed operations are retried as new activity instances of the same case, which explains why some cases have more activity instances than others (e.g., `WF_104_18` has 69 rows = 23 activity instances, likely due to retries).

## Remaining Ambiguities

- **`planned_operation_time`**: Stored as string in format `"0 days HH:MM:SS"`. This is the nominal planned duration, not the observed service time. It should be parsed to a timedelta for comparison with actual service times.
- **Retries**: Failed operations are retried as new activity instances. The simulation should model whether retries are automatic or manual, and whether they affect resource availability.
- **Resource prefixes**: Activity names include resource prefixes (e.g., `/vgr/`, `/hbw/`), which may or may not be needed for activity classification in simulation.
