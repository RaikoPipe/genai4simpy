# Resources

## Overview

15 physical resources across 9 resource classes, distributed over 2 shop floors.
All resources have **capacity 1** (single-server queues).

| Resource | Class | Shop Floor | Activities Served |
|----------|-------|------------|-------------------|
| `dm_2` | dm | 2 | /dm/drill, /dm/cylindrical_drill, /dm/lower |
| `hbw_1` | hbw | 1 | /hbw/get_empty_bucket, /hbw/store |
| `hbw_2` | hbw | 2 | /hbw/unload, /hbw/store_empty_bucket |
| `hw_1` | hw | 1 | /hw/human_review |
| `mm_1` | mm | 1 | /mm/mill, /mm/deburr, /mm/transport_from_to |
| `mm_2` | mm | 2 | /mm/mill, /mm/deburr, /mm/drill, /mm/transport_from_to |
| `ov_1` | ov | 1 | /ov/burn, /ov/temper |
| `ov_2` | ov | 2 | /ov/burn |
| `pm_1` | pm | 1 | /pm/punch_recesses, /pm/punch_gill, /pm/punch_ribbing |
| `sm_1` | sm | 1 | /sm/sort, /sm/transport |
| `sm_2` | sm | 2 | /sm/sort, /sm/transport |
| `vgr_1` | vgr | 1 | /vgr/pick_up_and_transport |
| `vgr_2` | vgr | 2 | /vgr/pick_up_and_transport |
| `wt_1` | wt | 1 | /wt/pick_up_and_transport |
| `wt_2` | wt | 2 | /wt/pick_up_and_transport |

## Resource Classes

| Class | Name | Resources | Queue Discipline |
|-------|------|-----------|------------------|
| dm | Drill Machine | dm_2 | FIFO (default) |
| hbw | Handling/Buffer Workstation | hbw_1, hbw_2 | **Priority** (store_empty_bucket > unload) |
| hw | Human Workstation | hw_1 | FIFO (default) |
| mm | Milling Machine | mm_1, mm_2 | FIFO (default) |
| ov | Oven | ov_1, ov_2 | FIFO (default) |
| pm | Punch Machine | pm_1 | FIFO (default) |
| sm | Sorting Machine | sm_1, sm_2 | FIFO (default) |
| vgr | Vertical Gripper Robot | vgr_1, vgr_2 | FIFO (100% agreement) |
| wt | Wheel Transporter | wt_1, wt_2 | FIFO (default) |

## Shop Floor Split

- **Shop Floor 1** (`_1` suffix): Finishing operations — hbw_1, hw_1, mm_1, ov_1, pm_1, sm_1, vgr_1, wt_1
- **Shop Floor 2** (`_2` suffix): Initial processing — dm_2, hbw_2, mm_2, ov_2, sm_2, vgr_2, wt_2

All variants start at `hbw_2` (unload) on shop floor 2 and end at `hbw_1` (store) on shop floor 1 when complete.
