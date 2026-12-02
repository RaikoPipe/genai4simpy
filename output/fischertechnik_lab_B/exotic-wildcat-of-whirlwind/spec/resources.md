# Resources

15 concrete resources across 9 resource classes. All have capacity 1 (single-server queues).

| Resource | Class | Capacity | Role |
|---|---|---|---|
| `hbw_1` | hbw | 1 | Horizontal belt workstation — store, get_empty_bucket |
| `hbw_2` | hbw | 1 | Horizontal belt workstation — unload, store_empty_bucket |
| `vgr_1` | vgr | 1 | Vertical gripper robot — transport (later stages) |
| `vgr_2` | vgr | 1 | Vertical gripper robot — transport (initial stages) |
| `ov_1` | ov | 1 | Oven — burn, temper |
| `ov_2` | ov | 1 | Oven — burn |
| `mm_1` | mm | 1 | Milling machine — mill, deburr, transport_from_to |
| `mm_2` | mm | 1 | Milling machine — mill, drill |
| `sm_1` | sm | 1 | Sorting/transport machine — sort, transport |
| `sm_2` | sm | 1 | Sorting/transport machine — sort, transport |
| `wt_1` | wt | 1 | Water treatment — pick_up_and_transport |
| `wt_2` | wt | 1 | Water treatment — pick_up_and_transport |
| `pm_1` | pm | 1 | Punching machine — punch_gill, punch_recesses, punch_ribbing |
| `dm_1` | dm | 1 | Drilling machine (not observed in data) |
| `dm_2` | dm | 1 | Drilling machine — lower, cylindrical_drill |
| `hw_1` | hw | 1 | Human workstation — human_review |

## Resource Usage Pattern

- **`hbw_2`** handles initial processing (unload, store_empty_bucket)
- **`hbw_1`** handles final processing (get_empty_bucket, store)
- **`vgr_2`** handles initial transport; **`vgr_1`** handles later transport
- **`_1` suffix** machines tend to handle later-stage activities
- **`_2` suffix** machines tend to handle earlier-stage activities

## Queue Disciplines

| Resource Class | Discipline | Evidence |
|---|---|---|
| hbw | **Priority** (case_age/activity_priority) | 98.5% agreement vs 50% FIFO over 66 decisions |
| vgr | FIFO | 100% agreement over 21 decisions |
| All others | FIFO | No contention/prioritization detected |

### hbw Priority Order

1. `/hbw/store` (highest — finishing cases)
2. `/hbw/get_empty_bucket`
3. `/hbw/store_empty_bucket`
4. `/hbw/unload` (lowest — new cases)
