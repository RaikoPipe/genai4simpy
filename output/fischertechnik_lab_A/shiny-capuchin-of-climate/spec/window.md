# Window

## Observation Window

| Property | Value |
|---|---|
| Start | 2021-07-06 15:08:27.914751+00:00 |
| End | 2021-07-06 16:01:31.117000+00:00 |
| Duration | 53 minutes 3.2 seconds |

## Scope

- **Cases**: 18 workpieces/orders
- **Activity instances**: 192 (each with up to 3 lifecycle rows)
- **Total rows**: 576
- **Resources**: 15 machines (e.g. `vgr_1`, `hbw_2`, `mm_1`)
- **Product variants**: 9 process models (`WF_101` through `WF_1107`)
- **Activities**: 20 distinct operations

## Assumptions

1. The observation window captures a single production run on 2021-07-06.
2. All timestamps are in UTC.
3. The window is self-contained: no activity instances span outside the observed time range.
