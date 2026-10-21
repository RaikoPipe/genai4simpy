# Resources

**Source:** `draft_topology_spec` (from `discover_variant_routings` evidence)  
**Total resources:** 15 across 9 functional classes, all capacity 1

| Resource | Class | Capacity | Role |
|---|---|---|---|
| `hbw_1` | hbw | 1 | Hub — store, get_empty_bucket |
| `hbw_2` | hbw | 1 | Hub — unload, store_empty_bucket |
| `vgr_1` | vgr | 1 | AGV — post-processing transport |
| `vgr_2` | vgr | 1 | AGV — initial transport |
| `mm_1` | mm | 1 | Milling — mill, deburr, transport_from_to |
| `mm_2` | mm | 1 | Milling — mill, drill, deburr, sort |
| `ov_1` | ov | 1 | Laser — burn, temper |
| `ov_2` | ov | 1 | Laser — burn |
| `pm_1` | pm | 1 | Punch — punch_gill, punch_recesses, punch_ribbing |
| `sm_1` | sm | 1 | Sort/transport — sort, transport |
| `sm_2` | sm | 1 | Sort/transport — sort, transport |
| `wt_1` | wt | 1 | Workpiece transport — post-ov |
| `wt_2` | wt | 1 | Workpiece transport — post-ov |
| `dm_1` | dm | 1 | Drilling — cylindrical_drill |
| `dm_2` | dm | 1 | Drilling — lower, cylindrical_drill |
| `hw_1` | hw | 1 | Human workstation — human_review |

## Structural Pattern

Resources come in pairs (`_1` and `_2`):
- **`_2` resources** handle the first half: unload → burn → primary machining
- **`_1` resources** handle the second half: post-processing → review → store

## Queue Discipline by Class

| Class | Discipline | Evidence |
|---|---|---|
| hbw | **Priority** (case_age, 98.5% agreement) | FIFO rejected at 50% agreement (66 decision points) |
| vgr | FIFO (100% agreement) | 21 decision points |
| dm, hw, mm, ov, pm, sm, wt | FIFO (default) | No contention observed |

### hbw Priority Order (highest → lowest)

1. `/hbw/store`
2. `/hbw/get_empty_bucket`
3. `/hbw/store_empty_bucket`
4. `/hbw/unload`
