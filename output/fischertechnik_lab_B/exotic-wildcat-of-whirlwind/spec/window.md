# Observation Window

## Time Bounds

| Parameter | Value |
|---|---|
| Start (`t0`) | 2021-06-30 15:24:34.013477+00:00 |
| End (`T`) | 2021-06-30 17:03:37.726000+00:00 |
| Duration | 1 hour, 39 minutes, 3.7 seconds (5,943.7 s) |

## Scope

- **Single production run**: All events occur within one continuous shift on 2021-06-30.
- **38 cases** (workpieces/orders) processed across **9 product variants** (`WF_101`–`WF_1107`).
- **461 activity instances** executed by **15 resources** across 2 shop floors (suffix `_1` / `_2`).
- **20 distinct activities** covering material handling (AGV transport, high-bay warehouse operations), machining (milling, deburring, drilling), thermal processing (burning, tempering), sorting, and human review.

## Data Completeness

- All 461 activity instances have complete lifecycle traces (`scheduled` → `start` → `complete`).
- 452 instances completed successfully; 9 failed (response_status_code 418 or 401).
- No missing timestamps on key columns (`time:timestamp`, `operation_end_time`).
