# Resources Spec

15 concrete resources across 9 resource classes. Each resource has capacity 1.

## Resource Classes

| Class | Name | Instances | Queue Discipline |
|-------|------|-----------|-----------------|
| `hbw` | Handling Base Workstation | `hbw_1`, `hbw_2` | **priority** (activity_priority) |
| `vgr` | Vertical Gantry Robot | `vgr_1`, `vgr_2` | FIFO |
| `mm` | Milling Machine | `mm_1`, `mm_2` | FIFO |
| `ov` | Oven | `ov_1`, `ov_2` | FIFO |
| `sm` | Sorting Machine | `sm_1`, `sm_2` | FIFO |
| `wt` | Water Tank | `wt_1`, `wt_2` | FIFO |
| `pm` | Punching Machine | `pm_1` | FIFO |
| `dm` | Drilling Machine | `dm_2` | FIFO |
| `hw` | Human Workstation | `hw_1` | FIFO |

## Concrete Resources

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

## Shop Floor Division

- **_2 suffix:** Early-stage activities (unload, initial transport, primary machining)
- **_1 suffix:** Later-stage activities (post-processing, final transport, storage)

## Resource Utilization (activity instance counts)

| Resource | Instances | Share |
|----------|-----------|-------|
| `vgr_1` | 111 | 22.9% |
| `hbw_2` | 96 | 19.8% |
| `vgr_2` | 54 | 11.1% |
| `mm_1` | 42 | 8.6% |
| `hw_1` | 42 | 8.6% |
| `hbw_1` | 42 | 8.6% |
| `ov_1` | 39 | 8.0% |
| `sm_1` | 27 | 5.5% |
| `wt_1` | 24 | 4.9% |
| `mm_2` | 21 | 4.3% |
| `wt_2` | 18 | 3.7% |
| `sm_2` | 18 | 3.7% |
| `ov_2` | 15 | 3.1% |
| `pm_1` | 15 | 3.1% |
| `dm_2` | 12 | 2.5% |
