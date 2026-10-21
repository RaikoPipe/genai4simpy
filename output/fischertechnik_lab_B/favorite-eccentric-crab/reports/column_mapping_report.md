# Column Mapping Report

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows (raw) | 1,383 |
| Columns (raw) | 20 |
| Rows (cleaned) | 1,383 |
| Columns (cleaned) | 11 |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | ~5,944 s (~99 min) |
| Outcomes | 452 success, 9 failure |

The log uses a **lifecycle layout**: each activity instance produces 3 rows
(`scheduled` → `start` → `complete`), linked by `identifier:id`.

---

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `identifier:id` | Unique activity instance ID (e.g. `a_13068`) | Instance identifier | Yes | **Keep** — links lifecycle rows |
| `time:timestamp` | Event timestamp (ISO 8601) | Lifecycle event time | Yes | **Keep** — parse to seconds |
| `operation_end_time` | Operation completion timestamp | Service end time | Yes | **Keep** — parse to seconds; prefer over `time:timestamp` for end |
| `lifecycle:transition` | Lifecycle phase: `scheduled`, `start`, `complete` | Lifecycle column | Yes | **Keep** — defines row role |
| `lifecycle:state` | Outcome: `assigned`, `inProgress`, `success`, `failure` | State/outcome column | Yes | **Keep** — 9 failures reflect real factory behavior |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity column | Yes | **Keep** — 20 distinct activities |
| `org:resource` | Resource executing activity (e.g. `vgr_1`, `hbw_2`) | Resource column | Yes | **Keep** — 15 distinct resources |
| `case` | Case/workpiece ID (e.g. `WF_101_13`) | Case column | Yes | **Keep** — 38 distinct cases |
| `process_model_id` | Product variant / workflow type (e.g. `WF_101`) | Variant column | Yes | **Keep** — 9 distinct variants |
| `planned_operation_time` | Planned duration (e.g. `0 days 00:00:47`) | Planned duration | Yes | **Keep** — parse to seconds |
| `complete_service_time` | Full response time: scheduled→complete (e.g. `0:00:42.890666`) | Complete service time | Yes | **Keep** — includes queueing delay |
| `event_id` | Integer event ID (1002–1483) | Redundant identifier | No | **Drop** — `identifier:id` is preferred |
| `SubProcessID` | UUID subprocess identifier | Internal tracking | No | **Drop** — 67% missing, not simulation-relevant |
| `current_task` | Human-readable task description | Documentation | No | **Drop** — 68% missing, redundant with `concept:name` |
| `parameters` | JSON-like activity parameters | Configuration detail | No | **Drop** — 1 missing, not needed for simulation |
| `requested_service_url` | HTTP service endpoint URL | Infrastructure detail | No | **Drop** — not simulation-relevant |
| `response_status_code` | HTTP status (200, 401, 418) | API response | No | **Drop** — 67% missing, redundant with `lifecycle:state` |
| `human_workstation_green_button_pressed` | Binary button press flag | Human interaction | No | **Drop** — 94% missing, not simulation-relevant |
| `unsatisfied_condition_description` | Error/condition failure details | Diagnostic | No | **Drop** — 98% missing, not simulation-relevant |
| `case:concept:name` | Duplicate of `case` column | Redundant | No | **Drop** — identical to `case` |

---

## Log Schema

**Layout:** Lifecycle (one activity instance = 3 rows)

| Schema Field | Column | Value |
|---|---|---|
| Case | `case` | — |
| Activity | `concept:name` | — |
| Resource | `org:resource` | — |
| Variant | `process_model_id` | — |
| Instance | `identifier:id` | — |
| Lifecycle | `lifecycle:transition` | — |
| Enabled value | — | `scheduled` |
| Start value | — | `start` |
| Complete value | — | `complete` |
| Start time | `time:timestamp` | Parsed to seconds from t₀ |
| End time | `operation_end_time` | Parsed to seconds from t₀ |
| State | `lifecycle:state` | — |
| Success values | — | `success` |
| Failure values | — | `failure` |

### Duration Computation

- **actual_duration** = `operation_end_time` − `time:timestamp` (from `start` transition rows only)
- **complete_service_time** = full response time from `scheduled` to `complete` (pre-recorded column)
- **planned_operation_time** = planned duration (parse from `0 days HH:MM:SS` format to seconds)

---

## Cleaning Summary

| Operation | Detail |
|---|---|
| Columns dropped | 9 columns removed (see table above) |
| Rows removed | 0 (no missing values in key columns) |
| Duplicates | 0 duplicate rows detected |
| Failure entries | 9 failures retained (real factory behavior) |

---

## Remaining Ambiguities

1. **`operation_end_time` uniqueness**: 2 timestamp values appear twice (out of 1,383), likely due to sub-second rounding. No impact on simulation.
2. **`complete_service_time`**: Only present on `complete` rows (67% missing on `scheduled`/`start` rows). This is expected for lifecycle layout.
3. **Resource class inference**: 15 resources map to functional groups (vgr, hbw, mm, ov, hw, wt, sm, pm, dm). Resource classes should be inferred from prefix for simulation grouping.
