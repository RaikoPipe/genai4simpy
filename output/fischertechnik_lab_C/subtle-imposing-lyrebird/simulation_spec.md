# Simulation specification (generated from simulation_spec.json — do not edit)

## Window
t0 2021-07-01T18:48:23.227456+00:00 · horizon 5462 s · first None · terminal None

## Log Schema

| Parameter | Value |
|---|---|
| Layout | lifecycle |
| Case column | `case` |
| Activity column | `concept:name` |
| Resource column | `org:resource` |
| Variant column | `process_model_id` |
| Lifecycle column | `lifecycle:transition` |
| Instance column | `identifier:id` |
| Start timestamp | `time:timestamp` (on "start" row) |
| End timestamp | `operation_end_time` |
| Enabled timestamp | `time:timestamp` (on "scheduled" row) |
| State column | `lifecycle:state` |
| Success values | `["success"]` |
| Failure values | `["failure"]` |

### Lifecycle Transitions

| Transition | lifecycle:state | Meaning |
|---|---|---|
| `scheduled` | `assigned` | Activity request queued at resource |
| `start` | `inProgress` | Service begins on resource |
| `complete` | `success` / `failure` | Service ends with outcome |

### Timing

- **Service time** = `operation_end_time` − `time:timestamp` (on the "start" row)
- **Queueing time** = `time:timestamp` (on "start" row) − `time:timestamp` (on "scheduled" row)
- **Complete service time** = `time:timestamp` (on "complete" row) − `time:timestamp` (on "scheduled" row)

### Failures

5 out of 379 activity instances failed (1.3%). Failed instances have
`lifecycle:state` = "failure" on the complete row. Retries appear as new
activity instances of the same case.

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-11-06T14:46:59.318873+00:00 |
| window | data-analysis-agent | 2026-11-06T14:46:59.328038+00:00 |
