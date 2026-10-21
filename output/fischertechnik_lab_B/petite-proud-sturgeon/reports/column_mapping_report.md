# Column Mapping Report — Fischertechnik Lab B

## 1. Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows (raw) | 1,383 |
| Columns (raw) | 20 |
| Columns (cleaned) | 10 |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-06-30 15:24:34 → 15:24:34 + 5,944 s (~99 min) |
| Success rate | 452 / 461 = 98.0% |
| Failures | 9 (1.9%) |
| Duplicate rows | 0 |

## 2. Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `case` | Workpiece/order identifier (e.g. `WF_101_13`) | Case ID | ✅ Yes | **Retained** |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity | ✅ Yes | **Retained** |
| `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`) | Resource | ✅ Yes | **Retained** |
| `time:timestamp` | Event timestamp (ISO 8601, UTC) | Lifecycle timestamp | ✅ Yes | **Retained** |
| `operation_end_time` | Service completion timestamp | End timestamp | ✅ Yes | **Retained** |
| `lifecycle:transition` | Lifecycle state: `scheduled`, `start`, `complete` | Lifecycle column | ✅ Yes | **Retained** |
| `lifecycle:state` | Outcome: `assigned`, `inProgress`, `success`, `failure` | State/outcome column | ✅ Yes | **Retained** |
| `identifier:id` | Activity instance ID (e.g. `a_13068`) | Instance link column | ✅ Yes | **Retained** |
| `process_model_id` | Product variant / workflow model (e.g. `WF_101`) | Variant column | ✅ Yes | **Retained** |
| `planned_operation_time` | Nominal planned duration (e.g. `0 days 00:00:47`) | Reference duration | ⚠️ Info only | **Retained** |
| `event_id` | Internal event counter (1002–1483) | — | ❌ No | **Dropped** |
| `requested_service_url` | REST API URL with resource & params | — | ❌ No | **Dropped** |
| `parameters` | JSON-like activity parameters (positions, NFC, etc.) | — | ❌ No | **Dropped** |
| `case:concept:name` | Duplicate of `case` column | — | ❌ No | **Dropped** |
| `SubProcessID` | UUID sub-process identifier (66.8% missing) | — | ❌ No | **Dropped** |
| `current_task` | Human-readable task description (67.8% missing) | — | ❌ No | **Dropped** |
| `response_status_code` | HTTP status: 200 (OK), 418 (precondition), 401 (unauth) | — | ❌ No | **Dropped** (redundant with `lifecycle:state`) |
| `complete_service_time` | Scheduled→complete duration including queueing (66.7% missing) | — | ❌ No | **Dropped** (derivable from timestamps) |
| `human_workstation_green_button_pressed` | Binary button press (93.7% missing) | — | ❌ No | **Dropped** (sparse, not needed) |
| `unsatisfied_condition_description` | Failure reason details (98.0% missing) | — | ❌ No | **Dropped** (diagnostic only) |

## 3. Log Schema

The event log uses a **lifecycle layout** where each activity instance is represented by up to three rows:

| Schema Parameter | Value |
|---|---|
| **Layout** | Lifecycle (one row per transition) |
| **Case column** | `case` |
| **Activity column** | `concept:name` |
| **Resource column** | `org:resource` |
| **Variant column** | `process_model_id` |
| **Lifecycle column** | `lifecycle:transition` |
| **Instance column** | `identifier:id` |
| **Enabled value** | `scheduled` (queue entry / request) |
| **Start value** | `start` (service begins) |
| **Complete value** | `complete` (service ends) |
| **Start timestamp** | `time:timestamp` on the `start` row |
| **End timestamp** | `operation_end_time` |
| **State column** | `lifecycle:state` |
| **Success values** | `["success"]` |
| **Failure values** | `["failure"]` |

### Schema Interpretation

- **Service time** = `operation_end_time` − `time:timestamp` (on the `start` row).
- **Waiting time** = `time:timestamp` (on the `start` row) − `time:timestamp` (on the `scheduled` row).
- **Complete service time** = `time:timestamp` (on the `complete` row) − `time:timestamp` (on the `scheduled` row); includes queueing delay.
- **Planned operation time** (`planned_operation_time`) is the nominal target duration, not the observed service time.
- A **failed** activity instance (`lifecycle:state` = `failure`) may be retried as a new activity instance of the same case.
- The `response_status_code` on failures: `418` = precondition not met, `401` = not authorised.

## 4. Data Quality

### Missing Values (raw dataset)

| Column | Missing | % Missing |
|---|---|---|
| `human_workstation_green_button_pressed` | 1,296 | 93.7% |
| `unsatisfied_condition_description` | 1,356 | 98.0% |
| `current_task` | 937 | 67.8% |
| `SubProcessID` | 924 | 66.8% |
| `complete_service_time` | 922 | 66.7% |
| `response_status_code` | 922 | 66.7% |
| `parameters` | 1 | 0.07% |
| All retained columns | 0 | 0% |

### Key Observations

- **No missing values** in any of the 10 retained columns.
- **No duplicate rows** in the dataset.
- **Lifecycle balance**: exactly 461 rows each for `scheduled`, `start`, and `complete` transitions — every activity instance has all three lifecycle events.
- **Failure distribution**: 9 failures out of 461 instances (1.9%). All failures have `response_status_code` of 418 (7 cases) or 401 (2 cases).
- **Timestamps**: All ISO 8601 with UTC offset; fully unique across rows.

## 5. Activities (20 distinct)

| Activity | Count | Primary Resource(s) |
|---|---|---|
| `/vgr/pick_up_and_transport` | 381 | vgr_1, vgr_2 |
| `/wt/pick_up_and_transport` | 123 | wt_1, wt_2 |
| `/hbw/unload` | 114 | hbw_1, hbw_2 |
| `/hbw/store_empty_bucket` | 111 | hbw_1, hbw_2 |
| `/ov/burn` | 99 | ov_1, ov_2 |
| `/hw/human_review` | 90 | hw_1 |
| `/mm/deburr` | 75 | mm_1, mm_2 |
| `/sm/transport` | 63 | sm_1, sm_2 |
| `/mm/mill` | 57 | mm_1, mm_2 |
| `/sm/sort` | 48 | sm_1, sm_2 |
| `/hbw/get_empty_bucket` | 45 | hbw_1, hbw_2 |
| `/ov/temper` | 42 | ov_1 |
| `/hbw/store` | 42 | hbw_1, hbw_2 |
| `/mm/drill` | 21 | mm_1, mm_2 |
| `/pm/punch_recesses` | 15 | pm_1 |
| `/pm/punch_ribbing` | 15 | pm_1 |
| `/dm/lower` | 12 | dm_2 |
| `/dm/cylindrical_drill` | 12 | dm_2 |
| `/pm/punch_gill` | 9 | pm_1 |
| `/mm/transport_from_to` | 9 | mm_1, mm_2 |

## 6. Resources (15 distinct)

| Resource | Count | Machine Type |
|---|---|---|
| `vgr_1` | 255 | Vertical Guide Rail (shop floor 1) |
| `hbw_2` | 222 | High Bay Warehouse (shop floor 2) |
| `vgr_2` | 126 | Vertical Guide Rail (shop floor 2) |
| `mm_1` | 111 | Milling Machine (shop floor 1) |
| `ov_1` | 105 | Oven (shop floor 1) |
| `hbw_1` | 90 | High Bay Warehouse (shop floor 1) |
| `hw_1` | 90 | Human Workstation (shop floor 1) |
| `wt_1` | 81 | Wheel Transporter (shop floor 1) |
| `sm_1` | 69 | Sorting Machine (shop floor 1) |
| `mm_2` | 51 | Milling Machine (shop floor 2) |
| `wt_2` | 42 | Wheel Transporter (shop floor 2) |
| `sm_2` | 42 | Sorting Machine (shop floor 2) |
| `pm_1` | 39 | Punching Machine (shop floor 1) |
| `ov_2` | 36 | Oven (shop floor 2) |
| `dm_2` | 24 | Drill Machine (shop floor 2) |

## 7. Product Variants (9 distinct)

| Variant | Instances | Description |
|---|---|---|
| `WF_101` | 249 | Base workflow |
| `WF_104` | 177 | Variant 104 |
| `WF_103` | 171 | Variant 103 |
| `WF_109` | 159 | Variant 109 |
| `WF_102` | 144 | Variant 102 |
| `WF_1106` | 138 | Variant 1106 |
| `WF_105` | 132 | Variant 105 |
| `WF_108` | 120 | Variant 108 |
| `WF_1107` | 93 | Variant 1107 |

## 8. Cleaning Summary

- **Columns dropped**: 10 (non-simulation-relevant, redundant, or sparse)
- **Rows removed**: 0
- **Duplicates removed**: 0
- **Cleaned dataset**: 1,383 rows × 10 columns saved to `eventlog_cleaned.parquet`

## 9. Remaining Ambiguities

- **`planned_operation_time`**: Retained as reference data but not used in the log schema. It represents the nominal target duration per activity type, not the observed service time.
- **Shop floor assignment**: Resources with suffix `_1` or `_2` denote shop floor 1 or 2. Some resources (e.g., `pm_1`, `dm_2`, `hw_1`) exist on only one shop floor.
- **Case naming**: Cases follow the pattern `{variant}_{instance_number}` (e.g., `WF_101_13` = 13th instance of variant WF_101). The variant prefix in the case name matches `process_model_id`.
