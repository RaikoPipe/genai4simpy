# Column Mapping Report — Fischertechnik Lab C

## 1. Dataset Summary

| Property | Value |
|---|---|
| Source file | `work_files/eventlog.parquet` |
| Shape | 1 137 rows × 20 columns |
| Lifecycle layout | 3 transitions per activity instance (scheduled → start → complete) |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants (process models) | 9 |
| Time span | 2021-07-01 18:48:23 → 2021-07-01 20:19:24 (~5 462 s ≈ 91 min) |
| Success / Failure | 374 success, 5 failure |
| Duplicate rows | 0 |
| Overall missing values | 5 250 (23.1 % of cells) — concentrated in non-essential columns |

## 2. Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Lifecycle event time | Yes | **Keep** — maps to `start_col` |
| `operation_end_time` | Computed end of operation (service completion time) | Service end timestamp | Yes | **Keep** — maps to `end_col` |
| `lifecycle:transition` | Lifecycle state: scheduled / start / complete | Lifecycle transition indicator | Yes | **Keep** — maps to `lifecycle_col` |
| `lifecycle:state` | Outcome state: assigned / inProgress / success / failure | Outcome indicator | Yes | **Keep** — maps to `state_col` |
| `event_id` | Activity instance identifier (379 unique, each appears 3×) | Links lifecycle rows of one instance | Yes | **Keep** — maps to `instance_col` |
| `identifier:id` | Internal activity identifier (a_XXXXX) | Redundant with event_id | No | **Drop** |
| `process_model_id` | Product variant / workflow type (WF_101…WF_1107) | Variant / routing key | Yes | **Keep** — maps to `variant_col` |
| `case` | Case ID (e.g. WF_104_18) | Workpiece / case identifier | Yes | **Keep** — maps to `case_col` |
| `concept:name` | Activity name (e.g. /vgr/pick_up_and_transport) | Activity type | Yes | **Keep** — maps to `activity_col` |
| `requested_service_url` | Full REST URL with resource, parameters, business_key | Redundant (resource + params already in separate columns) | No | **Drop** |
| `org:resource` | Resource executing the activity (hbw_1, vgr_2, …) | Resource identifier | Yes | **Keep** — maps to `resource_col` |
| `planned_operation_time` | Target/expected operation duration (timedelta string) | Target processing time | Yes | **Keep** — context for simulation |
| `parameters` | Activity parameters (positions, slots, NFC flags) | Context for routing/positioning | No | **Drop** — context only, not used for routing |
| `case:concept:name` | Duplicate of `case` column | Redundant | No | **Drop** |
| `SubProcessID` | UUID sub-process identifier (760 missing) | Not needed for simulation | No | **Drop** |
| `current_task` | Human-readable task description (765 missing) | Not needed for simulation | No | **Drop** |
| `response_status_code` | HTTP status code (200, 401, 418) (758 missing) | Not needed for simulation | No | **Drop** |
| `complete_service_time` | Full response time: scheduled → complete (queue + service) (758 missing) | Observable metric (not primary duration) | No | **Drop** — use `operation_end_time` − `time:timestamp` (start row) for actual service duration |
| `human_workstation_green_button_pressed` | Binary flag for HW green button (1086 missing) | Not needed for simulation | No | **Drop** |
| `unsatisfied_condition_description` | Error/condition descriptions (1 122 missing) | Not needed for simulation | No | **Drop** |

## 3. Log Schema

The event log uses a **lifecycle layout** where each activity instance spans exactly 3 rows:

| Schema Field | Column | Value |
|---|---|---|
| `case_col` | `case` | — |
| `activity_col` | `concept:name` | — |
| `resource_col` | `org:resource` | — |
| `start_col` | `time:timestamp` | — |
| `end_col` | `operation_end_time` | — |
| `variant_col` | `process_model_id` | — |
| `lifecycle_col` | `lifecycle:transition` | — |
| `instance_col` | `event_id` | — |
| `enabled_value` | — | `scheduled` |
| `start_value` | — | `start` |
| `complete_value` | — | `complete` |
| `state_col` | `lifecycle:state` | — |
| `success_values` | — | `["success"]` |
| `failure_values` | — | `["failure"]` |

### Duration Computation

- **Actual service duration**: Computed from `start` transition only:
  `actual_duration = operation_end_time − time:timestamp` (where `lifecycle:transition == 'start'`)
- **Complete service time** (`complete_service_time` column): Records full response time from scheduled to complete (includes queueing delay). Not used as primary duration.
- **Planned operation time** (`planned_operation_time` column): Target/expected processing time per activity type.

### Lifecycle State Mapping

| `lifecycle:transition` | `lifecycle:state` | Meaning |
|---|---|---|
| `scheduled` | `assigned` | Activity queued / request received |
| `start` | `inProgress` | Service has begun |
| `complete` | `success` or `failure` | Service finished (374 success, 5 failure) |

## 4. Excluded Columns

The following 11 columns are excluded from the simulation:

1. `identifier:id` — redundant with `event_id`
2. `requested_service_url` — redundant (resource + params already separated)
3. `parameters` — context only, not used for routing
4. `case:concept:name` — duplicate of `case`
5. `SubProcessID` — high missing rate, not needed
6. `current_task` — high missing rate, human-readable only
7. `response_status_code` — high missing rate, not needed
8. `complete_service_time` — high missing rate; actual duration computed from timestamps
9. `human_workstation_green_button_pressed` — high missing rate, not needed
10. `unsatisfied_condition_description` — high missing rate, error descriptions only

## 5. Cleaning Summary

- **No duplicate rows** detected.
- **No missing values** in any schema-critical columns (`case`, `concept:name`, `org:resource`, `time:timestamp`, `operation_end_time`, `lifecycle:transition`, `event_id`, `lifecycle:state`, `process_model_id`).
- Missing values are concentrated in the 11 excluded columns; dropping these columns eliminates all missing data.
- **5 failure cases** (out of 379 instances) are preserved as-is; they represent genuine process failures.

## 6. Remaining Ambiguities

- None. The lifecycle structure is clean (379 instances × 3 transitions = 1 137 rows). All schema columns are fully populated. The `operation_end_time` column provides a consistent end timestamp for every row.
