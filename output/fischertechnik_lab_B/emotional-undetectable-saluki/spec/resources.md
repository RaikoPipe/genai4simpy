# Resources

## Overview

15 concrete resources across 9 resource classes. All resources have capacity 1. The lab features two parallel processing loops: inner loop (`_1` suffix) and outer loop (`_2` suffix).

## Resource Table

| Resource | Class | Capacity | Role |
|---|---|---|---|
| `hbw_1` | hbw | 1 | High-bay warehouse (storage side) |
| `hbw_2` | hbw | 1 | High-bay warehouse (unloading side) |
| `vgr_1` | vgr | 1 | Vertical gripper robot (inner loop) |
| `vgr_2` | vgr | 1 | Vertical gripper robot (outer loop) |
| `mm_1` | mm | 1 | Milling machine (inner loop) |
| `mm_2` | mm | 1 | Milling machine (outer loop) |
| `ov_1` | ov | 1 | Oven (inner loop) |
| `ov_2` | ov | 1 | Oven (outer loop) |
| `wt_1` | wt | 1 | Water tank (inner loop) |
| `wt_2` | wt | 1 | Water tank (outer loop) |
| `sm_1` | sm | 1 | Sorting machine (inner loop) |
| `sm_2` | sm | 1 | Sorting machine (outer loop) |
| `pm_1` | pm | 1 | Punching machine |
| `dm_2` | dm | 1 | Drilling machine |
| `hw_1` | hw | 1 | Human workstation |

## Resource Classes

| Class | Resources | Queue Discipline | Notes |
|---|---|---|---|
| hbw | `hbw_1`, `hbw_2` | Priority | case_age/activity_priority; FIFO rejected (50% agreement) |
| vgr | `vgr_1`, `vgr_2` | FIFO | 100% FIFO agreement |
| mm | `mm_1`, `mm_2` | FIFO (default) | No contention observed |
| ov | `ov_1`, `ov_2` | FIFO (default) | 100% extraneous waiting |
| wt | `wt_1`, `wt_2` | FIFO (default) | 100% extraneous waiting |
| sm | `sm_1`, `sm_2` | FIFO (default) | 100% extraneous waiting |
| pm | `pm_1` | FIFO (default) | 100% extraneous waiting |
| dm | `dm_2` | FIFO (default) | 100% extraneous waiting |
| hw | `hw_1` | FIFO (default) | 100% extraneous waiting |

## Evidence

- Source: `discover_variant_routings`, `test_dispatching_rules`, `decompose_waiting_times`
- hbw priority order: `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload`
- hbw FIFO agreement: 50% (rejected); case_age agreement: 98.5%
- vgr FIFO agreement: 100% (confirmed)
