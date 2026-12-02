# Column Mapping Report — Fischertechnik Lab C Event Log

## 1. Dataset Summary

| Property | Value |
|---|---|
| File | `work_files/eventlog.parquet` (cleaned: `work_files/eventlog_cleaned.parquet`) |
| Rows | 1,137 (379 activity instances × 3 lifecycle rows each) |
| Columns | 20 raw → 16 after cleaning |
| Cases (workpieces/orders) | 37 |
| Activity types | 21 |
| Resources (machines) | 15 |
| Product variants (process models) | 9 (`WF_101`…`WF_1107`) |
| Time window | 2021-07-01 18:48:23.227 → 20:19:24.734 UTC (horizon ≈ 5,461.5 s ≈ 91 min) |
| Outcomes | 374 success, 5 failure (3 × HTTP 418 precondition not met, 2 × HTTP 401 not authorised) |
| Duplicates | 0 fully duplicate rows; 0 duplicate (case, activity, resource, timestamp) tuples |
| Missing in key columns | 0 (case, activity, resource, timestamps, instance id, lifecycle) |

## 2. Log Layout

Lifecycle layout: **one row per lifecycle transition**, three rows per activity instance linked by `identifier:id`:

| `lifecycle:transition` | `lifecycle:state` | Meaning |
|---|---|---|
| `scheduled` | `assigned` | Request queued at the resource (queue-entry / enabled time) |
| `start` | `inProgress` | Service begins |
| `complete` | `success` / `failure` | Service ends; outcome on this row |

Verified: every instance has exactly 3 rows; `time:timestamp` is strictly increasing within an instance; `operation_end_time` on the `start` row gives the service end (service time = `operation_end_time` − `time:timestamp` on the `start` row; observed 0–185 s, median ≈ 32 s). `complete_service_time` on the `complete` row spans scheduled → complete (includes queueing delay; matches observed span within ≤ 30 s on 2 instances, exact on the rest).

Retries of failed operations appear as **new activity instances** of the same case (24 case/activity/resource groups have >1 instance, e.g. repeated `/vgr/pick_up_and_transport` on `vgr_1`).

## 3. Column Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `case` | Workpiece/order id (e.g. `WF_103_24`) | Case id | Yes | Keep — case column |
| `case:concept:name` | Same value as `case` (redundant) | — | No | Keep (harmless duplicate) |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity | Yes | Keep — activity column |
| `org:resource` | Executing machine; suffix `_1`/`_2` = shop floor | Resource | Yes | Keep — resource column |
| `process_model_id` | Product variant / workflow model (`WF_101`…) | Variant | Yes | Keep — variant column |
| `identifier:id` | Activity-instance id linking the 3 lifecycle rows | Instance id | Yes | Keep — instance column |
| `event_id` | Integer id, 1:1 with `identifier:id` | Instance id (redundant) | No | Keep (harmless) |
| `lifecycle:transition` | `scheduled` / `start` / `complete` | Lifecycle transition | Yes | Keep — lifecycle column |
| `lifecycle:state` | `assigned` / `inProgress` / `success` / `failure` | Outcome (on complete row) | Yes | Keep — state column |
| `time:timestamp` | Timestamp of the lifecycle event (ISO 8601, UTC) | Event time; service start on `start` rows | Yes | Keep — start column |
| `operation_end_time` | Service end time (on `start` rows); equals `time:timestamp` on most `complete` rows | Service end | Yes | Keep — end column |
| `planned_operation_time` | Nominal (planned) duration, not observed | Reference/planning data | No (not observed behaviour) | Keep |
| `complete_service_time` | scheduled → complete duration incl. queueing (complete rows only) | Derived metric | No (recomputable) | Keep |
| `parameters` | Activity parameters as dict string (positions, slot, burn size/thickness, quantity) | Activity parameters | Yes | Keep |
| `requested_service_url` | REST URL incl. resource, start/end positions, business_key | Redundant with `org:resource` + `parameters` | No | Keep (harmless) |
| `response_status_code` | HTTP outcome on complete rows: 200 ok, 418 precondition not met, 401 not authorised | Failure detail | Yes | Keep |
| `SubProcessID` | UUID present only on `start` rows (377/379) | Internal engine id | No | **Drop** |
| `current_task` | Free-text task description on `start` rows (372/379) | Redundant with `concept:name` | No | **Drop** |
| `unsatisfied_condition_description` | Failure diagnostics on the 5 failed instances (NFC/light-barrier preconditions, HBW missing workpiece) | Failure detail (redundant with status code) | No | **Drop** |
| `human_workstation_green_button_pressed` | Sparse flag (17 rows, `/hw/human_review` only) | Not needed per project context | No | **Drop** |

## 4. Confirmed Log Schema (persisted to `reports/simulation_spec.json`)

```json
{
  "log_schema": {
    "case_col": "case",
    "activity_col": "concept:name",
    "resource_col": "org:resource",
    "start_col": "time:timestamp",
    "end_col": "operation_end_time",
    "variant_col": "process_model_id",
    "lifecycle_col": "lifecycle:transition",
    "instance_col": "identifier:id",
    "enabled_value": "scheduled",
    "start_value": "start",
    "complete_value": "complete",
    "state_col": "lifecycle:state",
    "success_values": ["success"],
    "failure_values": ["failure"]
  },
  "window": {
    "t0": "2021-07-01T18:48:23.227456+00:00",
    "horizon_s": 5461.506544
  }
}
```

Schema validation: 379 instances, 37 cases, 21 activities, 15 resources; `enabled_observed_frac = 1.0` (waiting times fully observable); no missing end times; no warnings.

## 5. Cleaning Summary

- Dropped 4 columns: `SubProcessID`, `current_task`, `unsatisfied_condition_description`, `human_workstation_green_button_pressed`.
- No rows dropped (no missing key values, no duplicate rows).
- Result: `work_files/eventlog_cleaned.parquet`, 1,137 rows × 16 columns.

## 6. Assumptions & Remaining Ambiguities

1. **`operation_end_time` on `complete` rows** equals `time:timestamp` for ~85% of complete rows and is later for the rest; per project context it is authoritative only on `start` rows (service end). The schema uses it as `end_col` on the start row, which is the verified interpretation.
2. **`complete_service_time`** deviates from the observed scheduled→complete span by up to ~30 s on 2 of 379 instances (likely internal measurement offset); treated as a derived metric, not used for the schema.
3. **`case:concept:name` and `event_id`** are redundant with `case`/`identifier:id`; kept because they are harmless, but `case` and `identifier:id` are the canonical columns.
4. **`planned_operation_time`** is nominal planning data (22 distinct values, 1–2 per activity), not observed service time — excluded from behavioural fitting.
5. **Failures**: 5 failed instances (3 × 418, 2 × 401) are retained in the log; retries appear as separate instances of the same case, so no row-level repair was needed.
6. **Window**: taken as the full observed log span (t0 = first event, horizon = last − first). No evidence of a longer intended simulation horizon.
