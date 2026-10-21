# Log Schema

## Overview

The event log follows a **lifecycle layout** where each activity instance is
represented by exactly 3 rows corresponding to the transitions
`scheduled` → `start` → `complete`.  Rows belonging to the same activity
instance share the same `identifier:id`.

| Property | Value |
|---|---|
| Layout | Lifecycle (3 rows per activity instance) |
| Total rows | 1,383 |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | ~5,944 s (~99 min) |
| Outcomes | 452 success, 9 failure |

---

## Field Definitions

### Identifier

| Field | Column | Type | Description |
|---|---|---|---|
| `id` | `identifier:id` | str | Unique activity instance identifier (e.g. `a_13068`). Links the 3 lifecycle rows of one activity instance. |

### Case / Workpiece

| Field | Column | Type | Description |
|---|---|---|---|
| `case` | `case` | str | Workpiece/process case ID (e.g. `WF_101_13`). Format: `{variant}_{instance_number}`. 38 distinct cases. |

### Activity / Resource

| Field | Column | Type | Description |
|---|---|---|---|
| `activity` | `concept:name` | str | Activity name with resource-type prefix (e.g. `/vgr/pick_up_and_transport`, `/mm/mill`). 20 distinct activities. |
| `resource` | `org:resource` | str | Executing resource name (e.g. `vgr_1`, `hbw_2`, `mm_1`). 15 distinct resources. |
| `variant` | `process_model_id` | str | Product variant / workflow type (e.g. `WF_101`). 9 distinct variants. |

### Timestamps

| Field | Column | Type | Description |
|---|---|---|---|
| `time:timestamp` | `time:timestamp` | str (ISO 8601) | Event timestamp for each lifecycle transition. Parse to seconds relative to t₀ (`2021-06-30T15:24:34.013477+00:00`). |
| `operation_end_time` | `operation_end_time` | str (ISO 8601) | Operation completion timestamp. Parse to seconds relative to t₀. Prefer this over `time:timestamp` for computing service end. |

### Durations

| Field | Source | Type | Description |
|---|---|---|---|
| `actual_duration` | Computed: `operation_end_time` − `time:timestamp` (from `start` rows only) | float (seconds) | Actual service time for the activity. Computed only from `start` transition rows. |
| `complete_service_time` | `complete_service_time` | str → float (seconds) | Full response time from `scheduled` to `complete`, including queueing delay. Format: `M:SS.ffffff`. Present only on `complete` rows. |
| `planned_operation_time` | `planned_operation_time` | str → float (seconds) | Planned/expected operation duration. Format: `0 days HH:MM:SS`. Parse to total seconds. |

### Lifecycle / State

| Field | Column | Type | Description |
|---|---|---|---|
| `lifecycle:transition` | `lifecycle:transition` | str | Lifecycle phase: `scheduled` (queue entry / enabled), `start` (service begins), `complete` (service ends). |
| `lifecycle:state` | `lifecycle:state` | str | Outcome state: `assigned` (on `scheduled`), `inProgress` (on `start`), `success` or `failure` (on `complete`). 9 failures retained as real factory behavior. |

---

## Lifecycle Mapping

| Lifecycle Value | Role | State Value | Timestamp Source |
|---|---|---|---|
| `scheduled` | Enabled / queue entry | `assigned` | `time:timestamp` → enabled time |
| `start` | Service start | `inProgress` | `time:timestamp` → start time |
| `complete` | Service completion | `success` / `failure` | `time:timestamp` → completion time; `operation_end_time` → service end |

### Waiting Time
Waiting time is observable as: `time:timestamp` of `start` row − `time:timestamp` of `scheduled` row
(both linked by `identifier:id`).

### Service Time
Service time is computed as: `operation_end_time` − `time:timestamp` from the `start` row only.

### Complete Service Time
Full response time (queue + service) is pre-recorded in `complete_service_time` on `complete` rows.

---

## Success / Failure

| Outcome | `lifecycle:state` value | Count |
|---|---|---|
| Success | `success` | 452 |
| Failure | `failure` | 9 |

Failures are retained as they reflect real factory behavior.

---

## Resource Classes (inferred from prefix)

| Prefix | Resource Type | Instances |
|---|---|---|
| `vgr` | Vertical Gantry Robot | vgr_1, vgr_2 |
| `hbw` | High Bay Warehouse | hbw_1, hbw_2 |
| `mm` | Milling Machine | mm_1, mm_2 |
| `ov` | Oven | ov_1, ov_2 |
| `hw` | Human Workstation | hw_1 |
| `wt` | Workpiece Transporter | wt_1, wt_2 |
| `sm` | Sorting Machine | sm_1, sm_2 |
| `pm` | Punching Machine | pm_1 |
| `dm` | Drilling Machine | dm_2 |
