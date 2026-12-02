# Resources Specification

## Overview

The Fischertechnik Lab A system comprises **15 concrete resources** across **9 resource classes**. All resources have capacity 1 (single-server). Resources are organized into two parallel production lines (Line 1 and Line 2), with shared warehousing and transport resources.

## Resource Inventory

| Resource | Class | Capacity | Line | Description | Activities Served |
|----------|-------|----------|------|-------------|-------------------|
| `hbw_1` | hbw | 1 | Shared | High-Bay Warehouse 1 (finished goods) | `/hbw/get_empty_bucket`, `/hbw/store` |
| `hbw_2` | hbw | 1 | Shared | High-Bay Warehouse 2 (raw materials) | `/hbw/unload`, `/hbw/store_empty_bucket` |
| `vgr_1` | vgr | 1 | Shared | VGR 1 (primary transporter) | `/vgr/pick_up_and_transport` (post-first transport) |
| `vgr_2` | vgr | 1 | Shared | VGR 2 (initial transporter) | `/vgr/pick_up_and_transport` (first transport) |
| `ov_1` | ov | 1 | Line 1 | Oven 1 | `/ov/burn`, `/ov/temper` |
| `ov_2` | ov | 1 | Line 2 | Oven 2 | `/ov/burn` |
| `mm_1` | mm | 1 | Line 1 | Milling Machine 1 | `/mm/mill`, `/mm/deburr` |
| `mm_2` | mm | 1 | Line 2 | Milling Machine 2 | `/mm/drill`, `/mm/deburr`, `/mm/transport_from_to` |
| `sm_1` | sm | 1 | Line 1 | Sorting Machine 1 | `/sm/sort`, `/sm/transport` |
| `sm_2` | sm | 1 | Line 2 | Sorting Machine 2 | `/sm/sort`, `/sm/transport` |
| `pm_1` | pm | 1 | Line 1 | Punching Machine 1 | `/pm/punch_recesses`, `/pm/punch_gill`, `/pm/punch_ribbing` |
| `dm_2` | dm | 1 | Line 2 | Drilling Machine 2 | `/dm/lower`, `/dm/cylindrical_drill` |
| `wt_1` | wt | 1 | Line 1 | Water Tank 1 | `/wt/pick_up_and_transport` |
| `wt_2` | wt | 1 | Line 2 | Water Tank 2 | `/wt/pick_up_and_transport` |
| `hw_1` | hw | 1 | Shared | Human Workstation 1 | `/hw/human_review` |

## Resource Classes

| Class | Count | Role | Queue Discipline |
|-------|-------|------|------------------|
| `hbw` | 2 | Warehousing (raw materials + finished goods) | **Activity Priority** (see Control Policies) |
| `vgr` | 2 | Automated guided vehicles (transport) | FIFO |
| `ov` | 2 | Ovens (burning, tempering) | FIFO (default) |
| `mm` | 2 | Milling machines (milling, drilling, deburring) | FIFO (default) |
| `sm` | 2 | Sorting machines (sorting, transporting) | FIFO (default) |
| `pm` | 1 | Punching machine (punching operations) | FIFO (default) |
| `dm` | 1 | Drilling machine (lowering, cylindrical drilling) | FIFO (default) |
| `wt` | 2 | Water tanks (cooling/transport) | FIFO (default) |
| `hw` | 1 | Human workstation (quality review) | FIFO (default) |

## Line Assignment

### Line 1 Resources
- `ov_1` (oven), `mm_1` (milling), `sm_1` (sorting), `pm_1` (punching), `wt_1` (water tank)
- Serves variants: WF_101, WF_103, WF_105, WF_109, WF_1107

### Line 2 Resources
- `ov_2` (oven), `mm_2` (milling), `sm_2` (sorting), `dm_2` (drilling), `wt_2` (water tank)
- Serves variants: WF_102, WF_108, WF_1106

### Shared Resources
- `hbw_1`, `hbw_2` (warehouses) — used by all variants
- `vgr_1`, `vgr_2` (transporters) — used by all variants
- `hw_1` (human workstation) — used by all variants

### Cross-Line Variant
- **WF_104** uses both lines: first stage on Line 2 (`ov_2`, `wt_2`, `mm_2`, `sm_2`), second stage on Line 1 (`wt_1`, `mm_1`, `sm_1`, `pm_1`)

## VGR Assignment Rule

| Transport Position | VGR Used | Scope |
|-------------------|----------|-------|
| First transport | `vgr_2` | All variants (role-based) |
| Subsequent transports | `vgr_1` | All variants (role-based) |
| Cross-line handoff | `vgr_2` then `vgr_1` | WF_104, WF_108 only |

**Rule:** `vgr_2` performs the first transport from raw materials. `vgr_1` handles all subsequent transports. For cross-line variants, `vgr_2` may perform additional transports on Line 2 before handing off to `vgr_1`.
