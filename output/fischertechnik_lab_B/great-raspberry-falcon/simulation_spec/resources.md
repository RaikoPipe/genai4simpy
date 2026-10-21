# Resources

## Resource Classes and Instances

| Resource | Class | Capacity | Role |
|----------|-------|----------|------|
| `hbw_1` | hbw | 1 | Loading/unloading station 1 |
| `hbw_2` | hbw | 1 | Loading/unloading station 2 |
| `vgr_1` | vgr | 1 | Vertical gripper 1 |
| `vgr_2` | vgr | 1 | Vertical gripper 2 |
| `ov_1` | ov | 1 | Oven 1 |
| `ov_2` | ov | 1 | Oven 2 |
| `wt_1` | wt | 1 | Water tank 1 |
| `wt_2` | wt | 1 | Water tank 2 |
| `mm_1` | mm | 1 | Milling machine 1 |
| `mm_2` | mm | 1 | Milling machine 2 |
| `sm_1` | sm | 1 | Sorting machine 1 |
| `sm_2` | sm | 1 | Sorting machine 2 |
| `pm_1` | pm | 1 | Punching machine 1 |
| `dm_2` | dm | 1 | Drilling machine 2 |
| `hw_1` | hw | 1 | Human workstation 1 |

## Queue Discipline by Resource Class

| Resource Class | Discipline | Priority Order (if applicable) |
|---------------|-------------|-------------------------------|
| hbw | priority | `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload` |
| vgr | FIFO | — |
| ov | FIFO | — |
| wt | FIFO | — |
| mm | FIFO | — |
| sm | FIFO | — |
| pm | FIFO | — |
| dm | FIFO | — |
| hw | FIFO | — |

## Evidence

- **hbw priority**: `test_dispatching_rules` found FIFO agreement = 50% (rejected), case_age = 98.5%, activity_priority = 97% over 66 decision points.
- **vgr FIFO**: `test_dispatching_rules` found FIFO agreement = 100% over 21 decision points.
- All other resource classes had 0% contention and 100% extraneous waiting, so FIFO is the default.
