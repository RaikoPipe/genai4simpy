# Resources Spec

15 concrete resources across 9 resource classes. All have capacity 1.

| Resource | Class | Capacity | Role |
|---|---|---|---|
| `hbw_1` | hbw | 1 | Handling base (station 1) |
| `hbw_2` | hbw | 1 | Handling base (station 2) |
| `vgr_1` | vgr | 1 | Vacuum gripper (station 1) |
| `vgr_2` | vgr | 1 | Vacuum gripper (station 2) |
| `ov_1` | ov | 1 | Oven (station 1) |
| `ov_2` | ov | 1 | Oven (station 2) |
| `wt_1` | wt | 1 | Water tank (station 1) |
| `wt_2` | wt | 1 | Water tank (station 2) |
| `mm_1` | mm | 1 | Milling machine (station 1) |
| `mm_2` | mm | 1 | Milling machine (station 2) |
| `sm_1` | sm | 1 | Sorting machine (station 1) |
| `sm_2` | sm | 1 | Sorting machine (station 2) |
| `pm_1` | pm | 1 | Punch machine (station 1) |
| `dm_2` | dm | 1 | Drill machine (station 2) |
| `hw_1` | hw | 1 | Human workstation (station 1) |

## Resource Classes

| Class | Instances | Queue Discipline | Notes |
|---|---|---|---|
| hbw | hbw_1, hbw_2 | Priority | case_age/activity_priority; order: /hbw/store > /hbw/get_empty_bucket > /hbw/store_empty_bucket > /hbw/unload |
| vgr | vgr_1, vgr_2 | FIFO | 100% FIFO agreement over 21 decisions |
| ov | ov_1, ov_2 | FIFO | No contention (100% extraneous waiting) |
| wt | wt_1, wt_2 | FIFO | No contention (100% extraneous waiting) |
| mm | mm_1, mm_2 | FIFO | No contention (100% extraneous waiting) |
| sm | sm_1, sm_2 | FIFO | No contention (100% extraneous waiting) |
| pm | pm_1 | FIFO | No contention (100% extraneous waiting) |
| dm | dm_2 | FIFO | No contention (100% extraneous waiting) |
| hw | hw_1 | FIFO | No contention (100% extraneous waiting) |

## Shop-Floor Pattern

Station 2 (`*_2`) handles the first half of processing (unload, burn, initial milling/drilling).
Station 1 (`*_1`) handles the second half (finishing, review, storage).
Exceptions: `pm` and `hw` have only one instance; `dm` has only station 2.
