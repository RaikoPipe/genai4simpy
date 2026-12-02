# Resources — Fischertechnik Lab A

15 resources across 9 resource classes. All have capacity 1.

## Resource Table

| Resource | Class | Capacity | Role |
|---|---|---|---|
| `hbw_1` | hbw | 1 | Home Bucket Warehouse (return) |
| `hbw_2` | hbw | 1 | Home Bucket Warehouse (source) |
| `vgr_1` | vgr | 1 | Vertical Gantry Robot (line 1) |
| `vgr_2` | vgr | 1 | Vertical Gantry Robot (line 2) |
| `ov_1` | ov | 1 | Oven (line 1) |
| `ov_2` | ov | 1 | Oven (line 2) |
| `mm_1` | mm | 1 | Milling Machine (line 1) |
| `mm_2` | mm | 1 | Milling Machine (line 2) |
| `sm_1` | sm | 1 | Sorting Machine (line 1) |
| `sm_2` | sm | 1 | Sorting Machine (line 2) |
| `wt_1` | wt | 1 | Workstation Transport (line 1) |
| `wt_2` | wt | 1 | Workstation Transport (line 2) |
| `pm_1` | pm | 1 | Punching Machine (line 1) |
| `dm_2` | dm | 1 | Drilling Machine (line 2) |
| `hw_1` | hw | 1 | Human Workstation |

## Resource Classes

| Class | Count | Capacity | Queue Discipline |
|---|---|---|---|
| hbw | 2 | 1 | Priority (activity-based) |
| vgr | 2 | 1 | FIFO |
| ov | 2 | 1 | FIFO |
| mm | 2 | 1 | FIFO |
| sm | 2 | 1 | FIFO |
| wt | 2 | 1 | FIFO |
| pm | 1 | 1 | FIFO |
| dm | 1 | 1 | FIFO |
| hw | 1 | 1 | FIFO |

## Line Assignment

- **Line 1**: hbw_1, vgr_1, ov_1, mm_1, sm_1, wt_1, pm_1, hw_1
- **Line 2**: hbw_2, vgr_2, ov_2, mm_2, sm_2, wt_2, dm_2

## JSON Spec

```json
[
  {"name": "dm_2", "resource_class": "dm", "capacity": 1},
  {"name": "hbw_1", "resource_class": "hbw", "capacity": 1},
  {"name": "hbw_2", "resource_class": "hbw", "capacity": 1},
  {"name": "hw_1", "resource_class": "hw", "capacity": 1},
  {"name": "mm_1", "resource_class": "mm", "capacity": 1},
  {"name": "mm_2", "resource_class": "mm", "capacity": 1},
  {"name": "ov_1", "resource_class": "ov", "capacity": 1},
  {"name": "ov_2", "resource_class": "ov", "capacity": 1},
  {"name": "pm_1", "resource_class": "pm", "capacity": 1},
  {"name": "sm_1", "resource_class": "sm", "capacity": 1},
  {"name": "sm_2", "resource_class": "sm", "capacity": 1},
  {"name": "vgr_1", "resource_class": "vgr", "capacity": 1},
  {"name": "vgr_2", "resource_class": "vgr", "capacity": 1},
  {"name": "wt_1", "resource_class": "wt", "capacity": 1},
  {"name": "wt_2", "resource_class": "wt", "capacity": 1}
]
```
