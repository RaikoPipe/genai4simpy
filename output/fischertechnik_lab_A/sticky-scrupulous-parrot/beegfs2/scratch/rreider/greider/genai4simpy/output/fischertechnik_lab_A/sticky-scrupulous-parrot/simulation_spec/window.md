# Simulation Window

## Time Bounds

| Field | Value |
|---|---|
| `start` | `2021-07-06T15:08:27.914751+00:00` |
| `end` | `2021-07-06T16:01:31.117000+00:00` |
| Duration | 53 minutes 3.2 seconds (3183.2 s) |

## Derivation

- **Start**: Earliest `time:timestamp` across all lifecycle transitions (first `scheduled` event).
- **End**: Latest `operation_end_time` across all activity instances (last completion).

All timestamps are in UTC (ISO 8601 with `+00:00` offset).
