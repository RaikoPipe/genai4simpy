# Resources Specification

## Overview

15 concrete resources across 9 resource classes. All resources have capacity 1.

## Resource Table

| Resource | Class | Capacity | Activities Served |
|----------|-------|----------|-------------------|
| `hbw_1` | hbw | 1 | `/hbw/get_empty_bucket`, `/hbw/store` |
| `hbw_2` | hbw | 1 | `/hbw/unload`, `/hbw/store_empty_bucket` |
| `vgr_1` | vgr | 1 | `/vgr/pick_up_and_transport` (post-processing) |
| `vgr_2` | vgr | 1 | `/vgr/pick_up_and_transport` (initial transport) |
| `mm_1` | mm | 1 | `/mm/mill`, `/mm/deburr`, `/mm/transport_from_to` |
| `mm_2` | mm | 1 | `/mm/mill`, `/mm/drill`, `/mm/deburr` |
| `ov_1` | ov | 1 | `/ov/burn`, `/ov/temper` |
| `ov_2` | ov | 1 | `/ov/burn` |
| `wt_1` | wt | 1 | `/wt/pick_up_and_transport` |
| `wt_2` | wt | 1 | `/wt/pick_up_and_transport` |
| `sm_1` | sm | 1 | `/sm/sort`, `/sm/transport` |
| `sm_2` | sm | 1 | `/sm/sort`, `/sm/transport` |
| `pm_1` | pm | 1 | `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing` |
| `dm_2` | dm | 1 | `/dm/lower`, `/dm/cylindrical_drill` |
| `hw_1` | hw | 1 | `/hw/human_review` |

## Resource Classes

### hbw (Handling Base Workstation)
- **Resources:** `hbw_1`, `hbw_2`
- **Specialization:** hbw_2 handles beginning-of-line (unload, store_empty_bucket); hbw_1 handles end-of-line (get_empty_bucket, store)
- **Queue discipline:** Priority queue (see control_policies.md)
- **Bottleneck:** Mean wait 144.8s, P90 525.3s

### vgr (Vertical Gantry Robot)
- **Resources:** `vgr_1`, `vgr_2`
- **Specialization:** vgr_2 handles initial transport from hbw_2; vgr_1 handles post-processing transport
- **Queue discipline:** FIFO
- **Contention:** 55.6% of waiting is due to contention

### mm (Milling Machine)
- **Resources:** `mm_1`, `mm_2`
- **Specialization:** mm_1 serves line 1 variants; mm_2 serves line 2 variants
- **Queue discipline:** Irrelevant (0% contention)

### ov (Oven)
- **Resources:** `ov_1`, `ov_2`
- **Specialization:** ov_1 serves line 1 (burn + temper); ov_2 serves line 2 (burn only)
- **Queue discipline:** Irrelevant (0% contention)

### wt (Work Transport)
- **Resources:** `wt_1`, `wt_2`
- **Specialization:** wt_1 serves line 1; wt_2 serves line 2
- **Queue discipline:** Irrelevant (0% contention)

### sm (Sorting Machine)
- **Resources:** `sm_1`, `sm_2`
- **Specialization:** sm_1 serves line 1; sm_2 serves line 2
- **Queue discipline:** Irrelevant (0% contention)

### pm (Punching Machine)
- **Resources:** `pm_1`
- **Specialization:** Shared across all punching activities
- **Queue discipline:** Irrelevant (0% contention)

### dm (Drilling Machine)
- **Resources:** `dm_2`
- **Specialization:** Only drilling resource
- **Queue discipline:** Irrelevant (0% contention)

### hw (Human Workstation)
- **Resources:** `hw_1`
- **Specialization:** Quality review/inspection gate
- **Queue discipline:** Irrelevant (0% contention)
- **Note:** Primary early exit point — cases rejected after human review are scrapped

## Resource Assignment by Variant Line

### Line 1 (mm_1 group)
Variants: WF_101, WF_103, WF_105, WF_109, WF_1107
- Processing: mm_1, ov_1, wt_1, sm_1
- Shared: pm_1, hw_1

### Line 2 (mm_2 group)
Variants: WF_102, WF_104, WF_108, WF_1106
- Processing: mm_2, ov_2, wt_2, sm_2, dm_2
- Shared: pm_1, hw_1

## Evidence Source
- `discover_variant_routings` (resource assignment per step)
- `test_dispatching_rules` (queue discipline per resource class)
- `decompose_waiting_times` (contention analysis)
