# Resources

The system comprises **15 machines** across **9 resource classes**, each with capacity 1. Machines are distributed across two shop floors (suffix `_1` and `_2`).

| Resource | Class | Shop Floor | Capacity |
|----------|-------|------------|----------|
| `hbw_1` | hbw | 1 | 1 |
| `hbw_2` | hbw | 2 | 1 |
| `vgr_1` | vgr | 1 | 1 |
| `vgr_2` | vgr | 2 | 1 |
| `mm_1` | mm | 1 | 1 |
| `mm_2` | mm | 2 | 1 |
| `ov_1` | ov | 1 | 1 |
| `ov_2` | ov | 2 | 1 |
| `sm_1` | sm | 1 | 1 |
| `sm_2` | sm | 2 | 1 |
| `wt_1` | wt | 1 | 1 |
| `wt_2` | wt | 2 | 1 |
| `dm_2` | dm | 2 | 1 |
| `pm_1` | pm | 1 | 1 |
| `hw_1` | hw | 1 | 1 |

## Resource Classes

| Class | Resources | Description |
|-------|-----------|-------------|
| `hbw` | hbw_1, hbw_2 | Handling Bucket Workstation |
| `vgr` | vgr_1, vgr_2 | Vertical Gantry Robot |
| `mm` | mm_1, mm_2 | Milling Machine |
| `ov` | ov_1, ov_2 | Oven (burn/temper) |
| `sm` | sm_1, sm_2 | Sorting Machine |
| `wt` | wt_1, wt_2 | Work Transport |
| `dm` | dm_2 | Drill Machine |
| `pm` | pm_1 | Punch Machine |
| `hw` | hw_1 | Human Workstation |

## Notes

- Shop floor 2 handles initial processing (unload, burn, drill, mill, sort).
- Shop floor 1 handles finishing operations (deburr, punch, human review, final storage).
- Only one drill machine (`dm_2`), one punch machine (`pm_1`), and one human workstation (`hw_1`) exist.
