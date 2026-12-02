# Resources

15 concrete resources across 9 resource classes, organized in two shop floors.

| Resource | Class | Capacity | Shop Floor | Role |
|---|---|---|---|---|
| `hbw_1` | hbw | 1 | 1 | Bucket warehouse (finishing) |
| `hbw_2` | hbw | 1 | 2 | Bucket warehouse (initial) |
| `vgr_1` | vgr | 1 | 1 | Vertical gripper robot (finishing) |
| `vgr_2` | vgr | 1 | 2 | Vertical gripper robot (initial) |
| `ov_1` | ov | 1 | 1 | Oven (burn/temper) |
| `ov_2` | ov | 1 | 2 | Oven (burn) |
| `mm_1` | mm | 1 | 1 | Milling machine (mill/deburr) |
| `mm_2` | mm | 1 | 2 | Milling machine (drill/transport) |
| `sm_1` | sm | 1 | 1 | Sorting/transport machine |
| `sm_2` | sm | 1 | 2 | Sorting/transport machine |
| `wt_1` | wt | 1 | 1 | Water treatment |
| `wt_2` | wt | 1 | 2 | Water treatment |
| `pm_1` | pm | 1 | 1 | Punching machine |
| `dm_2` | dm | 1 | 2 | Drilling machine |
| `hw_1` | hw | 1 | 1 | Human workstation |

**Structure:** Shop floor 2 (`_2`) handles initial processing (unload, first transport, burn, drill). Shop floor 1 (`_1`) handles finishing (get bucket, store, human review). The punching machine (`pm_1`) and human workstation (`hw_1`) exist only on shop floor 1.

**Queue disciplines:**
- `hbw`: activity_priority (priority order: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`)
- `vgr`: FIFO
- All other classes: FIFO (negligible contention)
