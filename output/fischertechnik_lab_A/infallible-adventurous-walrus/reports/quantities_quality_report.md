# Quantities & Quality Report — Fischertechnik Lab A

## 1. Overview

This report documents the extraction of quantity and quality attributes from the cleaned event log (576 rows, 192 activity instances, 18 cases). All parsed columns were extracted from the `parameters` string-dict during cleaning.

| Attribute | Type | Non-null Instances | Scope |
|-----------|------|-------------------|-------|
| `quantity` | Numeric (string) | 11 | Drill, punch activities |
| `workpiece_size` | Context-dependent | 13 | Categorical at burn; numeric at drill |
| `workpiece_thickness` | Categorical {thin, thick} | 13 | Burn activities |
| `temper_intensity` | Categorical | 5 | Temper activities |
| `use_nfc` | Boolean {true, false} | 52 | HBW, sort activities |
| `sorting_machine_ejection_position` | Categorical {1, 2, 3} | 6 | Sort activities |
| `start_position` | Categorical (position name) | 49 | Transport activities |
| `end_position` | Categorical (position name) | 49 | Transport activities |
| `hbw_slot` | Categorical | 46 | HBW activities |

---

## 2. Quantity

`quantity` is present only for drill and punch activities. It represents the number of holes/punches to be made.

| Activity | Observed Values | Cases |
|----------|----------------|-------|
| `/mm/drill` | 4, 6 | WF_102 (6), WF_108 (4), WF_1107 (6) |
| `/dm/cylindrical_drill` | 4 | WF_1106 (4) |
| `/pm/punch_recesses` | 6 | WF_103 (6) |
| `/pm/punch_gill` | 8 | WF_104 (8) |
| `/pm/punch_ribbing` | 6, 10 | WF_109 (6), WF_1107 (10) |

**Modelling note:** `quantity` is deterministic per variant-activity combination. No stochastic variation observed.

---

## 3. Workpiece Size (Context-Dependent)

### 3.1 At `/ov/burn` — Categorical

At the burn activity, `workpiece_size` is a **categorical label** that is deterministic per variant:

| Variant | burn_workpiece_size | workpiece_thickness | Cases |
|---------|---------------------|---------------------|-------|
| WF_101 | regular | thin | WF_101_30, WF_101_31 |
| WF_102 | middle | thin | WF_102_32 |
| WF_103 | large | thin | WF_103_29, WF_103_30 |
| WF_104 | maxi | thin | WF_104_20, WF_104_21 |
| WF_105 | regular | thick | WF_105_21, WF_105_22 |
| WF_108 | maxi | thick | WF_108_17 |
| WF_109 | regular | thin | WF_109_15 |
| WF_1106 | middle | thick | WF_1106_22 |
| WF_1107 | large | thick | WF_1107_16 |

**Modelling note:** The burn workpiece size is a variant attribute, not a random variable. It determines burn duration deterministically.

### 3.2 At Drill Activities — Numeric

At `/mm/drill` and `/dm/cylindrical_drill`, `workpiece_size` is a **numeric value** (likely a diameter or depth in mm):

| Variant | Activity | workpiece_size | Cases |
|---------|----------|---------------|-------|
| WF_102 | /mm/drill | 30 | WF_102_31, WF_102_32 |
| WF_108 | /mm/drill | 30 | WF_108_17 |
| WF_1106 | /dm/cylindrical_drill | 50, 60 | WF_1106_21 (60), WF_1106_22 (50) |
| WF_1107 | /mm/drill | 40 | WF_1107_16 |

**Modelling note:** WF_1106 has two different drill sizes (50, 60) across two instances, suggesting variant-dependent or case-dependent drill parameters. All other variants show a single deterministic value.

---

## 4. Workpiece Thickness

`workpiece_thickness` is a **categorical attribute** with two values: `thin` and `thick`. It is deterministic per variant:

| Thickness | Variants |
|-----------|----------|
| thin | WF_101, WF_102, WF_103, WF_104, WF_109 |
| thick | WF_105, WF_108, WF_1106, WF_1107 |

**Modelling note:** Thickness is a variant attribute, not a random variable. It is observed at burn activities (13 instances).

---

## 5. Temper Intensity

`temper_intensity` is observed only at `/ov/temper` (5 instances). All instances have the same value:

| Value | Count |
|-------|-------|
| ov_1_temper_high | 5 |

**Modelling note:** Constant across all observed temper operations. Model as a fixed parameter `ov_1_temper_high`.

---

## 6. use_nfc

`use_nfc` is a boolean flag observed at HBW and sorting activities.

| Value | Count | Percentage |
|-------|-------|------------|
| true | 46 | 88.5% |
| false | 6 | 11.5% |

**By activity:**

| Activity | true | false |
|----------|------|-------|
| /hbw/unload | 17 | 0 |
| /hbw/store_empty_bucket | 15 | 0 |
| /hbw/get_empty_bucket | 11 | 0 |
| /hbw/store | 3 | 0 |
| /sm/sort | 0 | 6 |

**Modelling note:** `use_nfc` is deterministic per activity: always `true` for HBW activities, always `false` for sorting. Not a random variable.

---

## 7. Sorting Machine Ejection Position

`sorting_machine_ejection_position` is observed at `/sm/sort` (6 instances). It takes values in {1, 2, 3}:

| Position | Count | Proportion |
|----------|-------|------------|
| 1 | 2 | 33.3% |
| 2 | 2 | 33.3% |
| 3 | 2 | 33.3% |

**Modelling note:** Uniform distribution over {1, 2, 3} as specified by the context directive. Model as `Uniform({1, 2, 3})`.

---

## 8. Transport Positions (start_position, end_position)

### 8.1 start_position by Activity

| Activity | start_position | Count |
|----------|---------------|-------|
| /dm/cylindrical_drill | sm_2_corner_pos | 2 |
| /dm/lower | sm_2_corner_pos | 2 |
| /mm/deburr | mm_1_initial_pos | 8 |
| /mm/deburr | mm_2_initial_pos | 1 |
| /mm/drill | mm_1_initial_pos | 1 |
| /mm/drill | mm_2_initial_pos | 3 |
| /mm/mill | mm_1_initial_pos | 5 |
| /mm/mill | mm_2_initial_pos | 1 |
| /mm/transport_from_to | mm_2_initial_pos | 2 |
| /pm/punch_gill | sm_1_corner_pos | 1 |
| /pm/punch_recesses | sm_1_corner_pos | 2 |
| /pm/punch_ribbing | sm_1_corner_pos | 2 |
| /sm/sort | sm_1_lb_1_pos | 4 |
| /sm/sort | sm_2_lb_1_pos | 2 |
| /sm/transport | sm_1_lb_1_pos | 5 |
| /sm/transport | sm_2_lb_1_pos | 4 |
| /vgr/pick_up_and_transport | dm_2_sink_pos | 14 |
| /vgr/pick_up_and_transport | hbw_1_waiting_platform_pos | 3 |
| /vgr/pick_up_and_transport | hbw_2_pos | 16 |
| /vgr/pick_up_and_transport | hw_1_pos | 11 |
| /vgr/pick_up_and_transport | pm_1_sink_pos | 5 |
| /vgr/pick_up_and_transport | sm_1_sink_1_pos | 1 |
| /vgr/pick_up_and_transport | sm_1_sink_2_pos | 1 |
| /vgr/pick_up_and_transport | sm_1_sink_3_pos | 2 |
| /vgr/pick_up_and_transport | sm_2_sink_1_pos | 1 |
| /vgr/pick_up_and_transport | sm_2_sink_2_pos | 1 |
| /wt/pick_up_and_transport | ov_1_pos | 8 |
| /wt/pick_up_and_transport | ov_2_pos | 6 |

### 8.2 end_position by Activity

| Activity | end_position | Count |
|----------|-------------|-------|
| /dm/cylindrical_drill | dm_2_sink_pos | 2 |
| /dm/lower | dm_2_sink_pos | 2 |
| /mm/deburr | sm_1_lb_1_pos | 8 |
| /mm/deburr | sm_2_lb_1_pos | 1 |
| /mm/drill | mm_2_initial_pos | 1 |
| /mm/drill | sm_1_lb_1_pos | 1 |
| /mm/drill | sm_2_lb_1_pos | 2 |
| /mm/mill | mm_1_initial_pos | 5 |
| /mm/mill | sm_2_lb_1_pos | 1 |
| /mm/transport_from_to | sm_2_lb_1_pos | 2 |
| /pm/punch_gill | pm_1_sink_pos | 1 |
| /pm/punch_recesses | pm_1_sink_pos | 2 |
| /pm/punch_ribbing | pm_1_sink_pos | 2 |
| /sm/sort | sm_1_automatic_pos | 4 |
| /sm/sort | sm_2_automatic_pos | 2 |
| /sm/transport | sm_1_corner_pos | 5 |
| /sm/transport | sm_2_corner_pos | 4 |
| /vgr/pick_up_and_transport | dm_2_sink_pos | 11 |
| /vgr/pick_up_and_transport | hbw_1_pos | 3 |
| /vgr/pick_up_and_transport | hbw_1_waiting_platform_pos | 11 |
| /vgr/pick_up_and_transport | hw_1_pos | 14 |
| /vgr/pick_up_and_transport | ov_1_pos | 9 |
| /vgr/pick_up_and_transport | ov_2_pos | 7 |
| /wt/pick_up_and_transport | mm_1_initial_pos | 8 |
| /wt/pick_up_and_transport | mm_2_initial_pos | 6 |

**Modelling note:** Positions are deterministic per activity-resource combination. They encode the physical topology of the cell. VGR has the most diverse routing (10 distinct start positions, 6 distinct end positions).

---

## 9. HBW Slot

`hbw_slot` is deterministic per activity:

| Activity | hbw_slot | Count |
|----------|----------|-------|
| /hbw/unload | hbw_2_automatic_pos | 17 |
| /hbw/store_empty_bucket | hbw_2_automatic_pos | 15 |
| /hbw/get_empty_bucket | hbw_1_automatic_pos | 11 |
| /hbw/store | hbw_1_automatic_pos | 3 |

**Modelling note:** HBW slot is deterministic: unload and store_empty_bucket always use hbw_2; get_empty_bucket and store always use hbw_1. This reflects the physical layout where raw materials are stored in hbw_2 and empty buckets in hbw_1.

---

## 10. Variant-Dependent Attribute Summary

Complete mapping of variant attributes:

| Variant | burn_size | thickness | drill_size | drill_quantity | punch_quantity |
|---------|-----------|-----------|------------|----------------|----------------|
| WF_101 | regular | thin | — | — | — |
| WF_102 | middle | thin | 30 | 6 | — |
| WF_103 | large | thin | — | — | 6 (recesses) |
| WF_104 | maxi | thin | — | — | 8 (gill) |
| WF_105 | regular | thick | — | — | — |
| WF_108 | maxi | thick | 30 | 4 | — |
| WF_109 | regular | thin | — | — | 6 (ribbing) |
| WF_1106 | middle | thick | 50, 60 | 4 | — |
| WF_1107 | large | thick | 40 | 6 | 10 (ribbing) |

---

## 11. Quality Metrics

No explicit quality metrics (yield, scrap, defect rate) are present in the event log. The only quality-related signal is the `response_status_code` column (200/401/418), which captures system-level failures (authentication, precondition errors) rather than product quality defects. All 8 failures are retryable system errors, not product defects.

**Modelling note:** No scrap or rework is observed. All cases proceed through their full process model without early termination due to quality issues.

---

## 12. Summary of Modelling Recommendations

| Attribute | Modelling Approach | Rationale |
|-----------|-------------------|-----------|
| `workpiece_size` (burn) | Deterministic per variant | Categorical label, no variation within variant |
| `workpiece_size` (drill) | Deterministic per variant | Numeric value, no variation within variant (except WF_1106) |
| `workpiece_thickness` | Deterministic per variant | Binary attribute, no variation within variant |
| `quantity` | Deterministic per variant-activity | No stochastic variation observed |
| `temper_intensity` | Fixed parameter | Single value across all instances |
| `use_nfc` | Deterministic per activity | Always true for HBW, always false for sort |
| `sorting_machine_ejection_position` | Uniform({1,2,3}) | Equal counts, context directive |
| `start_position` / `end_position` | Deterministic per activity-resource | Encodes physical topology |
| `hbw_slot` | Deterministic per activity | Fixed routing: hbw_1 for buckets, hbw_2 for materials |
