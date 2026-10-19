# Observation Window — Fischertechnik Lab Event Log

## Time Bounds

| Boundary | Timestamp (UTC) |
|---|---|
| Start | `2021-07-01 18:48:23.227456+00:00` |
| End | `2021-07-01 20:19:24.734000+00:00` |
| Duration | 91 minutes 1.5 seconds (5461.5 s) |

## Definition

- **Start**: Timestamp of the first `scheduled` lifecycle event in the log.
- **End**: Timestamp of the last `complete` lifecycle event in the log.
- The window captures a single continuous production run on the Fischertechnik lab shop floor.

## Scope

| Dimension | Count |
|---|---|
| Activity instances | 379 |
| Lifecycle rows | 1,137 |
| Cases (workpieces) | 37 |
| Product variants | 9 (`WF_101`, `WF_102`, `WF_103`, `WF_104`, `WF_105`, `WF_108`, `WF_109`, `WF_1106`, `WF_1107`) |
| Resources | 15 |
| Activities | 21 |

## Notes

- All timestamps are in UTC (`+00:00`).
- The log is ordered chronologically by `time:timestamp`.
- No gaps or interruptions are observed within the window.
