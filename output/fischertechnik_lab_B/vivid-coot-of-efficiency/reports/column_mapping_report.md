# Column Mapping Report

## Dataset Summary

| Attribute | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows (raw) | 1,383 |
| Rows (cleaned) | 1,383 |
| Columns (raw) | 20 |
| Columns (cleaned) | 11 |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-06-30 15:24:34 → 2021-06-30 17:03:18 (~5,944 s ≈ 99 min) |
| Success rate | 452/461 = 98.05% |
| Failure count | 9 |

The log uses a **lifecycle layout**: each activity instance produces exactly 3 rows
(`scheduled` → `start` → `complete`), hence 461 × 3 = 1,383 rows.

---

## Column Mapping Table

| Column | Type | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|---|
| `case` | str | Workpiece identifier (e.g. `WF_101_13`) | Case ID | ✅ | **Kept** — primary case identifier |
| `concept:name` | str | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity | ✅ | **Kept** — defines activity type |
| `org:resource` | str | Resource executing the activity (e.g. `vgr_1`, `mm_2`) | Resource | ✅ | **Kept** — resource assignment |
| `time:timestamp` | str (ISO 8601) | Timestamp of the lifecycle transition event | Timestamp | ✅ | **Kept** — parsed to epoch seconds; used for `scheduled` (queue entry) and `start` (service start) |
| `operation_end_time` | str (ISO 8601) | Timestamp when the operation completed | End timestamp | ✅ | **Kept** — parsed to epoch seconds; used as service end time |
| `lifecycle:transition` | str | Lifecycle state: `scheduled`, `start`, `complete` | Lifecycle column | ✅ | **Kept** — distinguishes the 3 rows per activity instance |
| `lifecycle:state` | str | Outcome state: `assigned`, `inProgress`, `success`, `failure` | State column | ✅ | **Kept** — `success`/`failure` on `complete` rows |
| `identifier:id` | str | Unique activity instance ID (e.g. `a_13068`) | Instance column | ✅ | **Kept** — links the 3 lifecycle rows of one activity instance |
| `process_model_id` | str | Product variant / workflow type (e.g. `WF_101`) | Variant | ✅ | **Kept** — distinguishes 9 product variants |
| `planned_operation_time` | str | Planned duration (e.g. `0 days 00:00:47`) | Planned duration | ✅ | **Kept** — parsed to seconds for simulation parameters |
| `complete_service_time` | str | Total response time from scheduled to complete (e.g. `0:00:43.609377`) | Response time | ✅ | **Kept** — includes queueing + service time; parsed to seconds |
| `event_id` | int64 | Sequential event log ID (repeated 3× per instance) | — | ❌ | **Dropped** — redundant with `identifier:id` |
| `SubProcessID` | str | UUID sub-process identifier (66.8% missing) | — | ❌ | **Dropped** — mostly missing, not needed for simulation |
| `current_task` | str | Human-readable task description (67.8% missing) | — | ❌ | **Dropped** — redundant with `concept:name`, mostly missing |
| `requested_service_url` | str | Full HTTP service URL with query params | — | ❌ | **Dropped** — contains resource/position info already captured elsewhere |
| `parameters` | str | Serialized parameter dict (positions, NFC flags, etc.) | — | ❌ | **Dropped** — detailed routing info not needed at simulation level |
| `response_status_code` | float64 | HTTP status code: 200, 401, 418 (66.7% missing) | — | ❌ | **Dropped** — redundant with `lifecycle:state` |
| `human_workstation_green_button_pressed` | float64 | Binary flag for HW green button (93.7% missing) | — | ❌ | **Dropped** — mostly missing, specific to human workstation |
| `unsatisfied_condition_description` | str | Error descriptions for failed conditions (98.1% missing) | — | ❌ | **Dropped** — mostly missing, diagnostic only |
| `case:concept:name` | str | Duplicate of `case` column | — | ❌ | **Dropped** — exact duplicate of `case` |

---

## Log Schema

The log follows a **lifecycle layout** with 3 transitions per activity instance:

| Schema Field | Column | Value |
|---|---|---|
| Case column | `case` | — |
| Activity column | `concept:name` | — |
| Resource column | `org:resource` | — |
| Variant column | `process_model_id` | — |
| Lifecycle column | `lifecycle:transition` | — |
| Instance column | `identifier:id` | — |
| Timestamp column | `time:timestamp` | — |
| End timestamp column | `operation_end_time` | — |
| Enabled value | — | `scheduled` |
| Start value | — | `start` |
| Complete value | — | `complete` |
| State column | `lifecycle:state` | — |
| Success values | — | `["success"]` |
| Failure values | — | `["failure"]` |

### Lifecycle Flow

```
scheduled  →  start  →  complete
  (t₀)        (t₁)       (t₂)
  queue      service    outcome
  entry      begins     (success/failure)
```

- **Waiting time** (queue delay): `time:timestamp` of `start` row − `time:timestamp` of `scheduled` row
- **Service time** (actual processing): `operation_end_time` of `complete` row − `time:timestamp` of `start` row
- **Complete service time** (total response): `complete_service_time` column (scheduled → complete), already provided

### Sample Instances

| Case | Variant | Activity | Resource | Enabled (s) | Start (s) | End (s) | State |
|---|---|---|---|---|---|---|---|
| WF_101_13 | WF_101 | /hbw/unload | hbw_2 | 0.00 | 3.56 | 55.91 | success |
| WF_101_13 | WF_101 | /vgr/pick_up_and_transport | vgr_2 | 57.05 | 59.79 | 104.27 | success |
| WF_101_13 | WF_101 | /hbw/store_empty_bucket | hbw_2 | 105.42 | 109.02 | 149.72 | success |
| WF_101_13 | WF_101 | /vgr/pick_up_and_transport | vgr_1 | 105.42 | 110.41 | 152.36 | success |
| WF_102_14 | WF_102 | /hbw/unload | hbw_2 | 1.37 | 152.16 | 190.90 | success |

---

## Excluded Columns (9 dropped)

1. **`event_id`** — Sequential log ID, repeated 3× per activity instance. Redundant with `identifier:id`.
2. **`SubProcessID`** — UUID sub-process identifier. 66.8% missing; not needed for simulation.
3. **`current_task`** — Human-readable task description. 67.8% missing; redundant with `concept:name`.
4. **`requested_service_url`** — Full HTTP URL with query parameters. Contains resource/position info already captured in other columns.
5. **`parameters`** — Serialized parameter dictionary. Detailed routing info not needed at simulation level.
6. **`response_status_code`** — HTTP status codes (200/401/418). 66.7% missing; redundant with `lifecycle:state`.
7. **`human_workstation_green_button_pressed`** — Binary flag. 93.7% missing; specific to human workstation.
8. **`unsatisfied_condition_description`** — Error descriptions. 98.1% missing; diagnostic only.
9. **`case:concept:name`** — Exact duplicate of `case` column.

---

## Cleaning Summary

| Operation | Details |
|---|---|
| Columns dropped | 9 non-simulation-relevant columns removed |
| Rows with missing key values | 0 (no rows dropped) |
| Duplicate rows | 0 (no duplicates found) |
| Rows retained | 1,383 (all) |
| Failure entries | 9 entries with `lifecycle:state = "failure"` retained (real factory behavior) |

### Data Type Parsing (for downstream use)

- `time:timestamp` → Parse ISO 8601 to epoch seconds (relative to log start)
- `operation_end_time` → Parse ISO 8601 to epoch seconds (relative to log start)
- `planned_operation_time` → Parse `"0 days HH:MM:SS"` format to seconds
- `complete_service_time` → Parse `"H:MM:SS.ffffff"` format to seconds

---

## Remaining Ambiguities

1. **`complete_service_time` is only populated on `complete` rows** (922 missing on `scheduled`/`start` rows). This is expected behavior — it represents the full response time and is only known at completion.
2. **`operation_end_time` is present on all rows** but semantically represents the completion time of the activity instance. It is consistent across the 3 lifecycle rows of the same instance.
3. **9 failure cases** have `lifecycle:state = "failure"` on their `complete` row. These are genuine factory failures and are retained as-is.
4. **`case` column** encodes both the product variant (e.g., `WF_101`) and an instance number (e.g., `_13`). The variant is also available in `process_model_id`.
