# Column Mapping Report — Fischertechnik Lab C

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows (raw) | 1,137 |
| Rows (cleaned) | 1,137 |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-01T18:48:23 to 2021-07-01T20:19:25 (~91 min) |
| Success rate | 374/379 (98.7%) |
| Failures | 5 |

## Log Layout

**Lifecycle layout** — each activity instance spans 3 rows:
- `scheduled` → queue entry / request (state: `assigned`)
- `start` → service begins (state: `inProgress`)
- `complete` → service ends (state: `success` or `failure`)

Rows for one instance are linked by `event_id` (379 unique values, each appearing exactly 3 times).

## Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp for each lifecycle transition | ✅ Yes | Keep |
| `operation_end_time` | Planned/actual end time per transition | End time on `start` row gives service end; on `complete` row equals complete timestamp | ✅ Yes | Keep |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Determines which timestamp to use | ✅ Yes | Keep (lifecycle_col) |
| `lifecycle:state` | Outcome: assigned/inProgress/success/failure | Outcome column for activity instances | ✅ Yes | Keep (state_col) |
| `event_id` | Activity instance identifier (int, 2046–2443) | Links the 3 lifecycle rows of one instance | ✅ Yes | Keep (instance_col) |
| `case` | Workpiece ID (e.g., `WF_103_24`) | Case / entity identifier | ✅ Yes | Keep (case_col) |
| `concept:name` | Activity name (e.g., `/vgr/pick_up_and_transport`) | Activity / task type | ✅ Yes | Keep (activity_col) |
| `org:resource` | Resource name (e.g., `hbw_2`, `vgr_1`) | Executing resource | ✅ Yes | Keep (resource_col) |
| `process_model_id` | Product variant (e.g., `WF_103`) | Variant / routing key | ✅ Yes | Keep (variant_col) |
| `planned_operation_time` | Target duration (e.g., `0 days 00:00:46`) | Planned processing time per activity | ✅ Yes | Keep |
| `complete_service_time` | Full response time: scheduled→complete (e.g., `0:00:55.856544`) | Actual total time including queueing | ✅ Yes | Keep |
| `identifier:id` | String activity instance ID (e.g., `a_26595`) | Duplicate of `event_id` | ❌ No | Dropped |
| `requested_service_url` | Full HTTP URL with resource and parameters | Redundant with resource + activity | ❌ No | Dropped |
| `parameters` | JSON-like activity parameters (positions, slots) | Context only, not for routing | ❌ No | Dropped |
| `case:concept:name` | Duplicate of `case` column | Redundant | ❌ No | Dropped |
| `SubProcessID` | UUID sub-process identifier (67% missing) | Not needed for simulation | ❌ No | Dropped |
| `current_task` | Human-readable task description (67% missing) | Not needed for simulation | ❌ No | Dropped |
| `response_status_code` | HTTP status: 200/401/418 (67% missing) | Not needed for simulation | ❌ No | Dropped |
| `human_workstation_green_button_pressed` | Binary flag for human review (95% missing) | Not needed for simulation | ❌ No | Dropped |
| `unsatisfied_condition_description` | Error/condition details (99% missing) | Not needed for simulation | ❌ No | Dropped |

## Log Schema

| Parameter | Value |
|---|---|
| **Layout** | Lifecycle (3 rows per activity instance) |
| `case_col` | `case` |
| `activity_col` | `concept:name` |
| `resource_col` | `org:resource` |
| `variant_col` | `process_model_id` |
| `lifecycle_col` | `lifecycle:transition` |
| `instance_col` | `event_id` |
| `start_col` | `time:timestamp` |
| `enabled_value` | `scheduled` |
| `start_value` | `start` |
| `complete_value` | `complete` |
| `state_col` | `lifecycle:state` |
| `success_values` | `["success"]` |
| `failure_values` | `["failure"]` |

### Duration Computation

Per the authoritative context:
- **Actual processing duration** = `operation_end_time` − `time:timestamp` from the **`start`** transition row only.
- **Complete service time** (`complete_service_time`) = full response time from `scheduled` to `complete` (includes queueing delay).
- **Planned duration** = `planned_operation_time` (target processing time).

### Waiting Time

Waiting time is observable: `time:timestamp` on `start` row minus `time:timestamp` on `scheduled` row.
All 379 instances have an enabled (scheduled) timestamp → `enabled_observed_frac = 1.0`.

## Excluded Columns (9 dropped)

| Column | Reason |
|---|---|
| `identifier:id` | Duplicate of `event_id` |
| `requested_service_url` | Redundant with `org:resource` + `concept:name` |
| `parameters` | Context only; not used for routing per instructions |
| `case:concept:name` | Exact duplicate of `case` |
| `SubProcessID` | 67% missing; not needed for simulation |
| `current_task` | 67% missing; human-readable description only |
| `response_status_code` | 67% missing; HTTP status codes |
| `human_workstation_green_button_pressed` | 95% missing; specific to human review activity |
| `unsatisfied_condition_description` | 99% missing; error diagnostic details |

## Cleaning Summary

- **Rows removed**: 0 (no duplicates, no missing key values)
- **Columns removed**: 9 of 20 (45%)
- **Columns retained**: 11
- **Data quality**: No missing values in retained columns except `complete_service_time` (missing on `scheduled` and `start` rows by design — only populated on `complete` rows)

## Activities (21 distinct)

| Activity | Count (rows) | Instances |
|---|---|---|
| `/vgr/pick_up_and_transport` | 312 | 104 |
| `/hbw/unload` | 111 | 37 |
| `/hbw/store_empty_bucket` | 102 | 34 |
| `/ov/burn` | 96 | 32 |
| `/wt/pick_up_and_transport` | 87 | 29 |
| `/mm/deburr` | 57 | 19 |
| `/sm/transport` | 57 | 19 |
| `/hw/human_review` | 51 | 17 |
| `/hbw/get_empty_bucket` | 42 | 14 |
| `/sm/sort` | 39 | 13 |
| `/hbw/store` | 39 | 13 |
| `/mm/mill` | 33 | 11 |
| `/ov/temper` | 24 | 8 |
| `/mm/drill` | 24 | 8 |
| `/dm/lower` | 12 | 4 |
| `/pm/punch_gill` | 12 | 4 |
| `/dm/drill` | 12 | 4 |
| `/mm/transport_from_to` | 9 | 3 |
| `/pm/punch_recesses` | 6 | 2 |
| `/dm/cylindrical_drill` | 6 | 2 |
| `/pm/punch_ribbing` | 6 | 2 |

## Resources (15 distinct)

| Resource | Count (rows) | Instances |
|---|---|---|
| `hbw_2` | 213 | 71 |
| `vgr_1` | 204 | 68 |
| `vgr_2` | 108 | 36 |
| `hbw_1` | 81 | 27 |
| `ov_1` | 66 | 22 |
| `mm_1` | 66 | 22 |
| `mm_2` | 57 | 19 |
| `ov_2` | 54 | 18 |
| `sm_2` | 51 | 17 |
| `hw_1` | 51 | 17 |
| `wt_2` | 45 | 15 |
| `sm_1` | 45 | 15 |
| `wt_1` | 42 | 14 |
| `dm_2` | 30 | 10 |
| `pm_1` | 24 | 8 |

## Product Variants (9 distinct)

| Variant | Rows | Instances |
|---|---|---|
| `WF_103` | 159 | 53 |
| `WF_102` | 156 | 52 |
| `WF_1106` | 156 | 52 |
| `WF_104` | 135 | 45 |
| `WF_105` | 129 | 43 |
| `WF_109` | 126 | 42 |
| `WF_101` | 102 | 34 |
| `WF_108` | 93 | 31 |
| `WF_1107` | 81 | 27 |

## Remaining Ambiguities

1. **`operation_end_time` on `scheduled` rows**: Contains a predicted end time that differs from the actual end time on `start`/`complete` rows. For duration computation, only the `start` row's `operation_end_time` should be used (per authoritative context).
2. **Two edge cases** (event_ids 2164, 2322) have only 2 distinct `operation_end_time` values because the `scheduled` and `start` timestamps coincide (near-zero queue time). These are valid and do not affect analysis.
3. **5 failures** (1.3%): All have `lifecycle:state = "failure"` on the `complete` row. The specific activities and resources involved should be investigated if failure handling is required in the simulation.
