# Column Mapping Report — Fischertechnik Lab C

## Dataset Summary

| Property | Value |
|---|---|
| Source | `eventlog.parquet` |
| Rows (raw) | 1 137 |
| Rows (cleaned) | 1 137 |
| Columns (raw) | 20 |
| Columns (cleaned) | 11 |
| Time span | 2021-07-01T18:48:23.227456+00:00 → 2021-07-01T20:19:24.734000+00:00 (~91 min) |
| Activity instances | 379 (each with 3 lifecycle rows: scheduled, start, complete) |
| Cases (workpieces) | 37 |
| Product variants (process models) | 9 |
| Activities | 21 |
| Resources | 15 |
| Success rate | 374/379 = 98.7 % (5 failures) |

## Log Layout

**Lifecycle layout** — each activity instance is represented by 3 rows:

| Lifecycle transition | Meaning | Row count |
|---|---|---|
| `scheduled` | Activity requested / queued | 379 |
| `start` | Service began on resource | 379 |
| `complete` | Service finished (success/failure) | 379 |

Rows for one instance are linked by `event_id`.

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp for each lifecycle row | Yes | Keep — primary time column |
| `operation_end_time` | Planned operation end time | Planned end-of-service timestamp | Yes | Keep — used for planned duration |
| `lifecycle:transition` | Lifecycle state (scheduled/start/complete) | Lifecycle transition column | Yes | Keep — schema key |
| `lifecycle:state` | Outcome state (assigned/inProgress/success/failure) | Outcome column | Yes | Keep — success/failure indicator |
| `event_id` | Activity instance identifier | Instance link (groups 3 lifecycle rows) | Yes | Keep — instance_col |
| `case` | Workpiece ID (e.g. WF_104_18) | Case / entity identifier | Yes | Keep — case_col |
| `process_model_id` | Product variant / workflow type (WF_101…WF_1107) | Variant / product type | Yes | Keep — variant_col |
| `concept:name` | Activity name (e.g. /vgr/pick_up_and_transport) | Activity identifier | Yes | Keep — activity_col |
| `org:resource` | Executing resource (e.g. hbw_2, vgr_1) | Resource identifier | Yes | Keep — resource_col |
| `planned_operation_time` | Target operation duration (timedelta string) | Planned service time | Yes | Keep — target duration |
| `complete_service_time` | Actual response time (scheduled→complete, includes queueing) | Actual total service time | Yes | Keep — observed response time |
| `case:concept:name` | Duplicate of `case` column | — | No | **Dropped** |
| `identifier:id` | Internal activity identifier (a_XXXXX) | — | No | **Dropped** (redundant with event_id) |
| `requested_service_url` | Full HTTP service request URL with parameters | — | No | **Dropped** (information in other columns) |
| `SubProcessID` | UUID sub-process identifier | — | No | **Dropped** (67 % missing, not needed) |
| `current_task` | Human-readable task description | — | No | **Dropped** (67 % missing, redundant) |
| `response_status_code` | HTTP response code (200/401/418) | — | No | **Dropped** (redundant with lifecycle:state) |
| `human_workstation_green_button_pressed` | Binary flag for HW green button | — | No | **Dropped** (95 % missing, edge-case detail) |
| `unsatisfied_condition_description` | Error descriptions for failed conditions | — | No | **Dropped** (99 % missing, diagnostic only) |
| `parameters` | JSON-like activity parameters (positions, sizes) | Context only | No | **Dropped** (routing via process_model_id, not params) |

## Log Schema

| Schema Parameter | Value |
|---|---|
| **case_col** | `case` |
| **activity_col** | `concept:name` |
| **resource_col** | `org:resource` |
| **variant_col** | `process_model_id` |
| **start_col** | `time:timestamp` (on `start` lifecycle row) |
| **end_col** | `time:timestamp` (on `complete` lifecycle row) |
| **lifecycle_col** | `lifecycle:transition` |
| **instance_col** | `event_id` |
| **enabled_value** | `scheduled` |
| **start_value** | `start` |
| **complete_value** | `complete` |
| **state_col** | `lifecycle:state` |
| **success_values** | `["success"]` |
| **failure_values** | `["failure"]` |

### Duration Computation

Per the data semantics:
- **Actual service duration** = `time:timestamp` on `start` row → `time:timestamp` on `complete` row (execution time on resource only).
- **Planned service time** = `planned_operation_time` (target duration).
- **Complete service time** = `complete_service_time` (full response time from `scheduled` to `complete`, including queueing delay).

## Activities (21)

| Activity | Count (instances) | Primary Resource(s) |
|---|---|---|
| /vgr/pick_up_and_transport | 312 | vgr_1, vgr_2 |
| /hbw/unload | 111 | hbw_1, hbw_2 |
| /hbw/store_empty_bucket | 102 | hbw_1, hbw_2 |
| /ov/burn | 96 | ov_1, ov_2 |
| /wt/pick_up_and_transport | 87 | wt_1, wt_2 |
| /mm/deburr | 57 | mm_1, mm_2 |
| /sm/transport | 57 | sm_1, sm_2 |
| /hw/human_review | 51 | hw_1 |
| /hbw/get_empty_bucket | 42 | hbw_1, hbw_2 |
| /sm/sort | 39 | sm_1, sm_2 |
| /hbw/store | 39 | hbw_1, hbw_2 |
| /mm/mill | 33 | mm_1, mm_2 |
| /ov/temper | 24 | ov_1, ov_2 |
| /mm/drill | 24 | mm_1, mm_2 |
| /dm/lower | 12 | dm_2 |
| /pm/punch_gill | 12 | pm_1 |
| /dm/drill | 12 | dm_2 |
| /mm/transport_from_to | 9 | mm_1, mm_2 |
| /pm/punch_recesses | 6 | pm_1 |
| /dm/cylindrical_drill | 6 | dm_2 |
| /pm/punch_ribbing | 6 | pm_1 |

## Resources (15)

| Resource | Count (rows) | Resource Type |
|---|---|---|
| hbw_2 | 213 | High Bay Warehouse 2 |
| vgr_1 | 204 | Vertical Gantry Robot 1 |
| vgr_2 | 108 | Vertical Gantry Robot 2 |
| hbw_1 | 81 | High Bay Warehouse 1 |
| ov_1 | 66 | Oven 1 |
| mm_1 | 66 | Milling Machine 1 |
| mm_2 | 57 | Milling Machine 2 |
| ov_2 | 54 | Oven 2 |
| sm_2 | 51 | Sorting Machine 2 |
| hw_1 | 51 | Human Workstation 1 |
| wt_2 | 45 | Workpiece Transporter 2 |
| sm_1 | 45 | Sorting Machine 1 |
| wt_1 | 42 | Workpiece Transporter 1 |
| dm_2 | 30 | Drilling Machine 2 |
| pm_1 | 24 | Punching Machine 1 |

## Product Variants (9)

| Variant | Instances | Description |
|---|---|---|
| WF_103 | 159 | Workflow 103 |
| WF_102 | 156 | Workflow 102 |
| WF_1106 | 156 | Workflow 1106 |
| WF_104 | 135 | Workflow 104 |
| WF_105 | 129 | Workflow 105 |
| WF_109 | 126 | Workflow 109 |
| WF_101 | 102 | Workflow 101 |
| WF_108 | 93 | Workflow 108 |
| WF_1107 | 81 | Workflow 1107 |

## Cleaning Summary

- **Columns dropped (9):** `case:concept:name`, `identifier:id`, `requested_service_url`, `SubProcessID`, `current_task`, `response_status_code`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description`, `parameters`.
- **Rows removed:** 0 (no duplicates, no missing key values).
- **Cleaned dataset:** 1 137 rows × 11 columns saved to `eventlog_cleaned.parquet`.

## Remaining Ambiguities

1. **`operation_end_time`** — This column contains timestamps that appear to be planned/predicted end times rather than actual completion times. It is retained for reference but the actual end time is derived from the `complete` lifecycle row's `time:timestamp`.
2. **Failure cases (5 instances)** — These have `lifecycle:state = "failure"` and `response_status_code` of 401 or 418. They are retained in the dataset; simulation should handle them as failed activity instances.
3. **Resource classes** — Resources follow a naming convention (e.g., `vgr_1`, `vgr_2`) suggesting interchangeable resource pools. The simulation may need to model resource classes rather than individual resources.
