# Column Mapping Report

**Dataset:** `eventlog.parquet` (Fischertechnik Lab)
**Cleaned output:** `eventlog_cleaned.parquet`
**Generated:** 2024

---

## 1. Dataset Summary

| Metric | Value |
|---|---|
| Rows (raw) | 576 |
| Rows (cleaned) | 576 |
| Columns (raw) | 20 |
| Columns (cleaned) | 9 |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-06 15:08:27 → 15:41:51 (~34 min) |
| Success rate | 184/192 (95.8%) |
| Failure count | 8 |

---

## 2. Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp for all lifecycle transitions | ✅ Yes | **Keep** |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Lifecycle column (3 transitions per instance) | ✅ Yes | **Keep** |
| `lifecycle:state` | Outcome: success/failure (on complete), assigned/inProgress (on scheduled/start) | State column for success/failure | ✅ Yes | **Keep** |
| `identifier:id` | Unique activity instance ID (e.g. `a_31551`) | Instance column linking lifecycle rows | ✅ Yes | **Keep** |
| `case` | Workpiece/process instance ID (e.g. `WF_103_30`) | Case column | ✅ Yes | **Keep** |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity column | ✅ Yes | **Keep** |
| `org:resource` | Resource executing the activity (e.g. `vgr_1`, `hbw_2`) | Resource column | ✅ Yes | **Keep** |
| `process_model_id` | Product variant / workflow type (e.g. `WF_103`) | Variant column | ✅ Yes | **Keep** |
| `event_id` | Numeric event identifier (192 unique, 3 per instance) | Redundant with `identifier:id` | ❌ No | **Drop** |
| `operation_end_time` | Planned operation end time | Nominal, not observed | ❌ No | **Drop** |
| `planned_operation_time` | Nominal planned duration (e.g. `0 days 00:00:46`) | Nominal, not observed | ❌ No | **Drop** |
| `case:concept:name` | Duplicate of `case` column | Redundant | ❌ No | **Drop** |
| `requested_service_url` | REST API URL with resource/slot parameters | Implementation detail | ❌ No | **Drop** |
| `parameters` | JSON-like activity parameters (positions, sizes) | Implementation detail | ❌ No | **Drop** |
| `SubProcessID` | UUID subprocess identifier (385 missing) | Implementation detail | ❌ No | **Drop** |
| `current_task` | Human-readable task description (390 missing) | Redundant with `concept:name` | ❌ No | **Drop** |
| `response_status_code` | HTTP status: 200/401/418 (384 missing) | Redundant with `lifecycle:state` | ❌ No | **Drop** |
| `complete_service_time` | Observed service duration string (384 missing) | Derivable from timestamps | ❌ No | **Drop** |
| `human_workstation_green_button_pressed` | Binary button press (534 missing) | Implementation detail | ❌ No | **Drop** |
| `unsatisfied_condition_description` | JSON error details on failures (552 missing) | Redundant with `lifecycle:state` | ❌ No | **Drop** |

---

## 3. Log Schema

The log uses a **lifecycle layout** where each activity instance spans 3 rows (scheduled → start → complete), linked by `identifier:id`.

| Schema Parameter | Value |
|---|---|
| **Layout** | Lifecycle (3 transitions per instance) |
| `case_col` | `case` |
| `activity_col` | `concept:name` |
| `resource_col` | `org:resource` |
| `variant_col` | `process_model_id` |
| `lifecycle_col` | `lifecycle:transition` |
| `instance_col` | `identifier:id` |
| `start_col` | `time:timestamp` |
| `end_col` | `time:timestamp` |
| `enabled_value` | `scheduled` |
| `start_value` | `start` |
| `complete_value` | `complete` |
| `state_col` | `lifecycle:state` |
| `success_values` | `["success"]` |
| `failure_values` | `["failure"]` |

### Schema Validation

- **Instances:** 192 (each with exactly 3 lifecycle transitions)
- **Enabled observed:** 100% (all instances have a `scheduled` row)
- **End missing:** 0
- **Warnings:** None

### Sample Instances

| Case | Variant | Activity | Resource | Enabled (s) | Start (s) | End (s) | State |
|---|---|---|---|---|---|---|---|
| WF_101_30 | WF_101 | /hbw/unload | hbw_2 | 0.00 | 3.52 | 3.52 | success |
| WF_101_30 | WF_101 | /vgr/pick_up_and_transport | vgr_2 | 57.09 | 59.51 | 59.51 | success |
| WF_101_30 | WF_101 | /hbw/store_empty_bucket | hbw_2 | 105.92 | 108.43 | 108.43 | success |
| WF_101_30 | WF_101 | /vgr/pick_up_and_transport | vgr_1 | 105.90 | 112.32 | 112.32 | success |
| WF_102_31 | WF_102 | /hbw/unload | hbw_2 | 0.91 | 151.79 | 151.79 | success |

---

## 4. Excluded Columns (11 dropped)

| Column | Reason |
|---|---|
| `event_id` | Redundant numeric ID; `identifier:id` serves same purpose |
| `operation_end_time` | Nominal planned end time, not observed |
| `planned_operation_time` | Nominal planned duration, not observed |
| `case:concept:name` | Exact duplicate of `case` |
| `requested_service_url` | Implementation-level REST API URL |
| `parameters` | Implementation-level activity parameters |
| `SubProcessID` | Implementation-level UUID (66.7% missing) |
| `current_task` | Human-readable description (67.7% missing), redundant with `concept:name` |
| `response_status_code` | HTTP status code (66.7% missing), redundant with `lifecycle:state` |
| `complete_service_time` | Derivable from start/complete timestamps (66.7% missing) |
| `human_workstation_green_button_pressed` | Implementation detail (92.7% missing) |
| `unsatisfied_condition_description` | Error details (95.8% missing), redundant with `lifecycle:state` |

---

## 5. Cleaning Summary

| Operation | Result |
|---|---|
| Columns dropped | 11 |
| Rows with missing key values | 0 |
| Duplicate rows | 0 |
| Final shape | 576 rows × 9 columns |

No rows were removed. All 576 rows (192 instances × 3 transitions) retained.

---

## 6. Remaining Ambiguities

1. **Service end time:** The `end_col` is set to `time:timestamp`, meaning the service end is taken from the `complete` lifecycle row's timestamp. This is correct for the lifecycle layout. The `start` row's timestamp gives service start, and the `complete` row's timestamp gives service end.
2. **Waiting time:** Observable as the gap between `scheduled` (enabled) and `start` timestamps. All 192 instances have a `scheduled` row, so waiting times are fully observable.
3. **Resource naming:** Resources use codes like `vgr_1`, `hbw_2`, `mm_1`, `hw_1`. The prefix indicates resource type (vgr=vertical gripper, hbw=high bay warehouse, mm=mill, hw=human workstation, etc.).
4. **Activity naming:** Activities use a path-like format `/resource_type/activity_name` (e.g., `/vgr/pick_up_and_transport`). The prefix maps to the resource type.
5. **Failures:** 8 out of 192 instances ended with `failure` state. These are observable in the cleaned data via `lifecycle:state`.
