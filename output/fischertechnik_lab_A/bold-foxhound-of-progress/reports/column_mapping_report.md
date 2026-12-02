# Column Mapping Report — Fischertechnik Lab A

## Dataset Summary

| Metric | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Total rows | 576 |
| Total columns | 20 |
| Unique activity instances (`identifier:id`) | 192 |
| Unique cases (workpieces) | 18 |
| Unique resources (machines) | 15 |
| Unique product variants (`process_model_id`) | 9 |
| Unique activities (`concept:name`) | 20 |
| Lifecycle transitions per instance | 3 (scheduled → start → complete) |
| Successful completions | 184 |
| Failed completions | 8 |
| Duplicate rows | 0 |
| Missing values (total) | 2 629 (22.8 % of cells) |

## Column Mapping Table

| Column | Data Type | Missing | Unique | Business Meaning | Simulation Role | Sim-Relevant |
|---|---|---|---|---|---|---|
| `time:timestamp` | str (ISO 8601) | 0 | 576 | Timestamp of each lifecycle transition | Primary timestamp (maps to enabled/start/complete depending on `lifecycle:transition`) | ✅ Yes |
| `operation_end_time` | str (ISO 8601) | 0 | 575 | End of service for the activity instance | Service end timestamp (used for computing actual service time) | ✅ Yes |
| `lifecycle:transition` | str | 0 | 3 | Lifecycle state: `scheduled`, `start`, `complete` | Determines which row in a 3-row activity instance is which | ✅ Yes |
| `lifecycle:state` | str | 0 | 4 | Outcome state: `assigned`, `inProgress`, `success`, `failure` | Outcome of the activity (on `complete` rows) | ✅ Yes |
| `event_id` | int64 | 0 | 192 | Shared event ID across the 3 lifecycle rows of one activity instance | Grouping key (redundant with `identifier:id`) | ⚠️ Redundant |
| `identifier:id` | str | 0 | 192 | Unique activity instance identifier (e.g. `a_33554`) | Links the 3 lifecycle rows of one activity instance | ✅ Yes |
| `process_model_id` | str | 0 | 9 | Product variant / workflow model (e.g. `WF_101`) | Variant column — determines the sequence of activities | ✅ Yes |
| `case` | str | 0 | 18 | Workpiece/order identifier (e.g. `WF_101_30`) | Case ID — groups all activity instances for one workpiece | ✅ Yes |
| `concept:name` | str | 0 | 20 | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity type in the simulation | ✅ Yes |
| `requested_service_url` | str | 0 | 132 | Full HTTP URL of the service request | Contains resource, positions, and business key; derivable from other columns | ❌ No |
| `org:resource` | str | 0 | 15 | Executing machine/resource (e.g. `vgr_1`, `hbw_2`) | Resource column — which machine performs the activity | ✅ Yes |
| `planned_operation_time` | str (timedelta) | 0 | 24 | Nominal planned duration (e.g. `0 days 00:00:47`) | Reference duration for the activity (not observed service time) | ✅ Yes |
| `parameters` | str (JSON) | 0 | 45 | Activity-specific parameters (positions, NFC flags, etc.) | Detailed routing info; derivable from activity + resource | ❌ No |
| `case:concept:name` | str | 0 | 18 | Duplicate of `case` column | Redundant | ❌ No |
| `SubProcessID` | str (UUID) | 385 | 191 | Sub-process UUID (sparse; missing on scheduled/start rows) | Internal workflow engine ID; not needed for simulation | ❌ No |
| `current_task` | str | 390 | 59 | Human-readable task description (sparse) | Redundant with `concept:name` | ❌ No |
| `response_status_code` | float64 | 384 | 3 | HTTP status on completion: 200 (OK), 418 (precondition), 401 (unauthorized) | Failure detail; derivable from `lifecycle:state` | ⚠️ Optional |
| `complete_service_time` | str (timedelta) | 384 | 192 | Wall-clock time from scheduled → complete (includes queueing) | Derivable from timestamps | ❌ No |
| `human_workstation_green_button_pressed` | float64 | 534 | 2 | Binary flag for human workstation button press | Sparse operational detail; not needed for simulation | ❌ No |
| `unsatisfied_condition_description` | str | 552 | 6 | JSON description of failed preconditions (on failures) | Failure diagnostics; not needed for simulation | ❌ No |

## Log Schema

The event log uses a **lifecycle layout** where each activity instance spans up to 3 rows:

| Role | Column | Value |
|---|---|---|
| Case ID | `case` | — |
| Activity | `concept:name` | — |
| Resource | `org:resource` | — |
| Variant | `process_model_id` | — |
| Instance ID | `identifier:id` | — |
| Lifecycle column | `lifecycle:transition` | — |
| Request (queue entry) | `lifecycle:transition` = `scheduled` | `time:timestamp` gives the enabled/queue time |
| Service start | `lifecycle:transition` = `start` | `time:timestamp` gives the service start time |
| Service end | — | `operation_end_time` gives the service end time |
| Completion | `lifecycle:transition` = `complete` | `time:timestamp` gives the completion time |
| Outcome | `lifecycle:state` | `success` or `failure` (on `complete` rows) |

**Derived times:**
- **Waiting time** = `time:timestamp` on `start` row − `time:timestamp` on `scheduled` row
- **Service time** = `operation_end_time` − `time:timestamp` on `start` row
- **Complete service time** = `time:timestamp` on `complete` row − `time:timestamp` on `scheduled` row (includes queueing)

## Excluded Columns

The following columns are **not simulation-relevant** and may be dropped during cleaning:

1. `requested_service_url` — derivable from activity, resource, and parameters
2. `parameters` — detailed routing info embedded in activity/resource mapping
3. `case:concept:name` — exact duplicate of `case`
4. `SubProcessID` — internal workflow engine UUID, sparse
5. `current_task` — human-readable description, sparse, redundant with `concept:name`
6. `complete_service_time` — derivable from timestamps
7. `human_workstation_green_button_pressed` — sparse operational detail
8. `unsatisfied_condition_description` — failure diagnostics only
9. `response_status_code` — derivable from `lifecycle:state` (200→success, 418/401→failure)

## Key Statistics

### Resources (15)
`dm_2`, `hbw_1`, `hbw_2`, `hw_1`, `mm_1`, `mm_2`, `ov_1`, `ov_2`, `pm_1`, `sm_1`, `sm_2`, `vgr_1`, `vgr_2`, `wt_1`, `wt_2`

### Product Variants (9)
`WF_101`, `WF_102`, `WF_103`, `WF_104`, `WF_105`, `WF_108`, `WF_109`, `WF_1106`, `WF_1107`

### Activities (20)
`/dm/cylindrical_drill`, `/dm/lower`, `/hbw/get_empty_bucket`, `/hbw/store`, `/hbw/store_empty_bucket`, `/hbw/unload`, `/hw/human_review`, `/mm/deburr`, `/mm/drill`, `/mm/mill`, `/mm/transport_from_to`, `/ov/burn`, `/ov/temper`, `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing`, `/sm/sort`, `/sm/transport`, `/vgr/pick_up_and_transport`, `/wt/pick_up_and_transport`

### Failure Breakdown
- 184 successful completions (response code 200)
- 7 failures with precondition not met (response code 418)
- 1 failure with unauthorized (response code 401)
- Failed operations may be retried as new activity instances of the same case

## Remaining Ambiguities

- None identified. The lifecycle layout is clean: 192 instances × 3 transitions = 576 rows, with all transitions present for every instance.
