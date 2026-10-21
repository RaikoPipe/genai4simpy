# Column Mapping Report — Fischertechnik Lab C

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Format | XES lifecycle event log |
| Rows | 1,137 (379 activity instances × 3 lifecycle transitions) |
| Columns | 20 |
| Time span | 2021-07-01 18:48:23 → 2021-07-02 00:19:24 (~5,462 s / ~91 min) |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants (process models) | 9 |
| Outcomes | 374 success, 5 failure |
| Duplicate rows | 0 |
| Missing values | 5,250 cells (23.1%) — concentrated in complete-only columns |

## Log Schema

The dataset uses a **lifecycle layout** where each activity instance spans 3 rows:

| Schema Field | Column | Value |
|---|---|---|
| Case (workpiece) | `case` | — |
| Activity | `concept:name` | — |
| Resource | `org:resource` | — |
| Variant (process model) | `process_model_id` | — |
| Lifecycle column | `lifecycle:transition` | — |
| Instance link | `event_id` | — |
| Enabled (queue entry) | `lifecycle:transition` = `"scheduled"` | — |
| Service start | `lifecycle:transition` = `"start"` | — |
| Service end | `lifecycle:transition` = `"complete"` | — |
| Start timestamp | `time:timestamp` (on "start" row) | — |
| End timestamp | `operation_end_time` (on "start" row) | — |
| Outcome | `lifecycle:state` | `"success"` / `"failure"` |

**Duration computation:**
- **Actual service duration** = `operation_end_time` − `time:timestamp` (from the "start" transition row only).
- **Complete service time** (`complete_service_time`) records the full response time from scheduled to complete (includes queueing delay). Available only on "complete" rows.
- **Planned operation time** (`planned_operation_time`) is the target/nominal duration for each activity.

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601, UTC) | Lifecycle transition time | ✅ Yes | **Keep** — primary timestamp |
| `operation_end_time` | Predicted/actual operation end time | Service end timestamp (on "start" row) | ✅ Yes | **Keep** — compute duration with `time:timestamp` |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Lifecycle transition indicator | ✅ Yes | **Keep** — schema backbone |
| `lifecycle:state` | State: assigned/inProgress/success/failure | Outcome indicator | ✅ Yes | **Keep** — success/failure mapping |
| `event_id` | Unique activity instance ID (int, 2046–2443) | Instance link (groups 3 lifecycle rows) | ✅ Yes | **Keep** — instance identifier |
| `identifier:id` | String activity instance ID (e.g., "a_26595") | Redundant instance ID | ❌ No | **Drop** — 1:1 with `event_id` |
| `process_model_id` | Product variant / workflow type (WF_101–WF_1107) | Variant / routing key | ✅ Yes | **Keep** — distinguishes 9 product types |
| `case` | Workpiece ID (e.g., "WF_104_18") | Case identifier | ✅ Yes | **Keep** — groups activities per workpiece |
| `concept:name` | Activity name (e.g., "/vgr/pick_up_and_transport") | Activity type | ✅ Yes | **Keep** — 21 distinct activities |
| `requested_service_url` | Full REST API URL with resource, positions, business key | Redundant service descriptor | ❌ No | **Drop** — derivable from activity+resource+parameters |
| `org:resource` | Resource name (e.g., "hbw_2", "vgr_1") | Resource identifier | ✅ Yes | **Keep** — 15 distinct resources |
| `planned_operation_time` | Target/nominal duration (timedelta string) | Target processing time | ✅ Yes | **Keep** — benchmark for actual duration |
| `parameters` | Activity parameters (positions, NFC, quantities) | Contextual routing info | ⚠️ Context | **Drop** — use for context only, not routing |
| `case:concept:name` | Duplicate of `case` column | Redundant case ID | ❌ No | **Drop** — identical to `case` |
| `SubProcessID` | UUID sub-process identifier (66.8% missing) | Internal orchestration ID | ❌ No | **Drop** — high missing rate, not simulation-relevant |
| `current_task` | Human-readable task description (67.3% missing) | Descriptive label | ❌ No | **Drop** — high missing rate, redundant with `concept:name` |
| `response_status_code` | HTTP status: 200/401/418 (66.7% missing) | API response code | ❌ No | **Drop** — redundant with `lifecycle:state` |
| `complete_service_time` | Full response time: scheduled→complete (66.7% missing) | Queue + service time | ⚠️ Derived | **Drop** — derivable from lifecycle timestamps |
| `human_workstation_green_button_pressed` | Binary: green button pressed (95.5% missing) | Human interaction flag | ❌ No | **Drop** — near-total missing, not simulation-relevant |
| `unsatisfied_condition_description` | Error descriptions for failed conditions (98.7% missing) | Diagnostic info | ❌ No | **Drop** — near-total missing, not simulation-relevant |

## Excluded Columns (11 columns to drop)

| Column | Reason |
|---|---|
| `identifier:id` | Redundant 1:1 with `event_id` |
| `requested_service_url` | Redundant — derivable from activity + resource + parameters |
| `parameters` | Context only — not used for routing per key context |
| `case:concept:name` | Identical to `case` |
| `SubProcessID` | 66.8% missing, internal orchestration UUID |
| `current_task` | 67.3% missing, redundant with `concept:name` |
| `response_status_code` | 66.7% missing, redundant with `lifecycle:state` |
| `complete_service_time` | 66.7% missing, derivable from lifecycle timestamps |
| `human_workstation_green_button_pressed` | 95.5% missing, not simulation-relevant |
| `unsatisfied_condition_description` | 98.7% missing, diagnostic only |

## Cleaning Summary

**Proposed cleaning operations:**
1. **Drop 10 columns** listed above (non-simulation-relevant or redundant).
2. **No rows to drop** — no missing values in key schema columns (`case`, `concept:name`, `org:resource`, `time:timestamp`, `lifecycle:transition`, `event_id`).
3. **No duplicate rows** — dataset is clean.

**Retained columns (9):**
`time:timestamp`, `operation_end_time`, `lifecycle:transition`, `lifecycle:state`, `event_id`, `process_model_id`, `case`, `concept:name`, `org:resource`, `planned_operation_time`

## Activity Inventory (21 activities)

| Activity | Count (transitions) | Instances | Primary Resource(s) |
|---|---|---|---|
| `/vgr/pick_up_and_transport` | 312 | 104 | vgr_1, vgr_2 |
| `/hbw/unload` | 111 | 37 | hbw_1, hbw_2 |
| `/hbw/store_empty_bucket` | 102 | 34 | hbw_1, hbw_2 |
| `/ov/burn` | 96 | 32 | ov_1, ov_2 |
| `/wt/pick_up_and_transport` | 87 | 29 | wt_1, wt_2 |
| `/mm/deburr` | 57 | 19 | mm_1, mm_2 |
| `/sm/transport` | 57 | 19 | sm_1, sm_2 |
| `/hw/human_review` | 51 | 17 | hw_1 |
| `/hbw/get_empty_bucket` | 42 | 14 | hbw_1, hbw_2 |
| `/sm/sort` | 39 | 13 | sm_1, sm_2 |
| `/hbw/store` | 39 | 13 | hbw_1, hbw_2 |
| `/mm/mill` | 33 | 11 | mm_1, mm_2 |
| `/ov/temper` | 24 | 8 | ov_1, ov_2 |
| `/mm/drill` | 24 | 8 | mm_1, mm_2 |
| `/dm/lower` | 12 | 4 | dm_2 |
| `/pm/punch_gill` | 12 | 4 | pm_1 |
| `/dm/drill` | 12 | 4 | dm_2 |
| `/mm/transport_from_to` | 9 | 3 | mm_1, mm_2 |
| `/pm/punch_recesses` | 6 | 2 | pm_1 |
| `/dm/cylindrical_drill` | 6 | 2 | dm_2 |
| `/pm/punch_ribbing` | 6 | 2 | pm_1 |

## Resource Inventory (15 resources)

| Resource | Code | Count (transitions) | Instances | Likely Type |
|---|---|---|---|---|
| `hbw_2` | High Bay Warehouse 2 | 213 | 71 | Storage |
| `vgr_1` | Vertical Gripper 1 | 204 | 68 | Transport |
| `vgr_2` | Vertical Gripper 2 | 108 | 36 | Transport |
| `hbw_1` | High Bay Warehouse 1 | 81 | 27 | Storage |
| `ov_1` | Oven 1 | 66 | 22 | Processing |
| `mm_1` | Milling Machine 1 | 66 | 22 | Processing |
| `mm_2` | Milling Machine 2 | 57 | 19 | Processing |
| `ov_2` | Oven 2 | 54 | 18 | Processing |
| `sm_2` | Sorting Machine 2 | 51 | 17 | Sorting |
| `hw_1` | Human Workstation 1 | 51 | 17 | Human |
| `wt_2` | Workpiece Transporter 2 | 45 | 15 | Transport |
| `sm_1` | Sorting Machine 1 | 45 | 15 | Sorting |
| `wt_1` | Workpiece Transporter 1 | 42 | 14 | Transport |
| `dm_2` | Drill Mill 2 | 30 | 10 | Processing |
| `pm_1` | Punching Machine 1 | 24 | 8 | Processing |

## Product Variants (9 process models)

| Variant | Count (transitions) | Instances | Description |
|---|---|---|---|
| `WF_103` | 159 | 53 | — |
| `WF_102` | 156 | 52 | — |
| `WF_1106` | 156 | 52 | — |
| `WF_104` | 135 | 45 | — |
| `WF_105` | 129 | 43 | — |
| `WF_109` | 126 | 42 | — |
| `WF_101` | 102 | 34 | — |
| `WF_108` | 93 | 31 | — |
| `WF_1107` | 81 | 27 | — |

## Remaining Ambiguities

1. **`operation_end_time` on "scheduled" rows**: On "scheduled" rows, `operation_end_time` appears to be a predicted end time (very close to `time:timestamp`). On "start" rows, it represents the actual operation end. Duration should be computed from "start" rows only: `operation_end_time` − `time:timestamp`.
2. **`complete_service_time` format inconsistency**: Some values use `H:MM:SS.ffffff` format, others use `0 days HH:MM:SS.ffffff`. Both parse to the same timedelta.
3. **Failure cases**: 5 out of 379 instances ended in "failure" (`lifecycle:state` = "failure"). These correspond to `response_status_code` values of 401 or 418. The `unsatisfied_condition_description` column provides diagnostic context for these failures.
4. **Partial cases**: 3 cases (`WF_101_26`, `WF_101_28`, `WF_1107_15`) have only 3 transitions each (1 instance), suggesting incomplete or failed workpieces.
