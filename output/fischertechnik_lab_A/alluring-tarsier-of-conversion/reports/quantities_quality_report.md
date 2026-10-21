# Quantities and Quality Report — Fischertechnik Lab A

## 1. Overview

This report documents the extraction of quantity and quality parameters from the `parameters` column of the cleaned event log (576 rows, 192 activity instances, 18 cases). The `parameters` column contains a string-dict with a `children` list of key-value pairs. Parsing yielded 9 distinct parameter keys across the dataset.

**Parameter keys discovered:**

| Parameter Key | Activities | Non-null Count (all transitions) | Non-null Count (start only) |
|---|---|---|---|
| `parameter_hbw_slot` | /hbw/unload, /hbw/store_empty_bucket, /hbw/get_empty_bucket, /hbw/store | 138 | 46 |
| `parameter_use_nfc` | /hbw/unload, /hbw/store_empty_bucket, /hbw/get_empty_bucket, /hbw/store | 156 | 52 |
| `parameter_start_position` | Transport activities (vgr, wt, mm, sm, dm) | 342 | 114 |
| `parameter_end_position` | Transport activities (vgr, wt, mm, sm, dm) | 342 | 114 |
| `parameter_burn_workpiece_size` | /ov/burn (categorical), /mm/drill, /dm/cylindrical_drill (numeric) | 57 | 19 |
| `parameter_burn_workpiece_thickness` | /ov/burn | 39 | 13 |
| `parameter_temper_intensity` | /ov/temper | 15 | 5 |
| `parameter_sorting_machine_ejection_position` | /sm/sort | 18 | 6 |
| `parameter_quantity` | /mm/drill, /dm/cylindrical_drill, /pm/punch_* | 33 | 11 |

---

## 2. burn_workpiece_size — Context-Dependent Handling

### 2.1 At /ov/burn (Categorical, Deterministic per Variant)

The `parameter_burn_workpiece_size` at the burn activity is a **categorical** value that is **deterministic per variant**. Each variant specifies exactly one workpiece size.

| Variant | burn_workpiece_size | burn_workpiece_thickness | Instances Observed |
|---|---|---|---|
| WF_101 | regular | thin | 2 |
| WF_102 | middle | thin | 2 |
| WF_103 | large | thin | 2 |
| WF_104 | maxi | thin | 2 |
| WF_105 | regular | thick | 2 |
| WF_108 | maxi | thick | 1 |
| WF_109 | regular | thin | 1 |
| WF_1106 | middle | thick | 1 |
| WF_1107 | large | thick | 1 |

**Total burn instances: 13** (across 9 variants)

**Categorical value distribution:**
- regular: 5 instances (WF_101×2, WF_105×2, WF_109×1)
- large: 3 instances (WF_103×2, WF_1107×1)
- maxi: 3 instances (WF_104×2, WF_108×1)
- middle: 2 instances (WF_102×2, WF_1106×1)

**Thickness distribution:**
- thin: 8 instances
- thick: 5 instances

**Modeling implication:** `burn_workpiece_size` and `burn_workpiece_thickness` are **variant attributes**, not stochastic parameters. They should be encoded as a lookup table keyed by `process_model_id`.

### 2.2 At Drill Activities (Numeric — Hole Diameter in mm)

The `parameter_burn_workpiece_size` at drill activities represents a **numeric** value (hole diameter in millimeters). It may vary within the same activity across different cases.

#### /mm/drill (n = 4 instances)

| Case | Variant | burn_workpiece_size (mm) | quantity |
|---|---|---|---|
| WF_102_31 | WF_102 | 30 | 6 |
| WF_108_17 | WF_108 | 30 | 4 |
| WF_1107_16 | WF_1107 | 40 | 6 |
| WF_102_32 | WF_102 | 30 | 6 |

- **Values:** {30, 30, 40, 30}
- **Mean:** 32.5 mm
- **Range:** 30–40 mm
- **Unique values:** {30, 40}

#### /dm/cylindrical_drill (n = 2 instances)

| Case | Variant | burn_workpiece_size (mm) | quantity |
|---|---|---|---|
| WF_1106_21 | WF_1106 | 60 | 4 |
| WF_1106_22 | WF_1106 | 50 | 4 |

- **Values:** {60, 50}
- **Mean:** 55.0 mm
- **Range:** 50–60 mm

**Modeling implication:** Drill workpiece sizes are numeric and may vary. With sparse data (n=4 and n=2), treat as variant-specific constants or use empirical values. The sizes at /mm/drill (30-40mm) are smaller than at /dm/cylindrical_drill (50-60mm), consistent with different machine capabilities.

---

## 3. Sorting Ejection Position

The `parameter_sorting_machine_ejection_position` at `/sm/sort` is modeled as **stochastic uniform over {1, 2, 3}**.

| Position | Count | Proportion |
|---|---|---|
| 1 | 2 | 0.333 |
| 2 | 2 | 0.333 |
| 3 | 2 | 0.333 |

**Total sort instances: 6**

The observed distribution is perfectly uniform (2/6 each), consistent with a discrete uniform distribution U{1, 2, 3}.

**Modeling implication:** Use `DiscreteUniform(1, 3)` for the ejection position at `/sm/sort`.

---

## 4. Quantity Parameter

The `parameter_quantity` is present for **5 activities** (drill and punch operations). All other activities implicitly process a single workpiece (quantity = 1).

| Activity | Instances | Values | Mean | Min | Max | Unique Values |
|---|---|---|---|---|---|---|
| /mm/drill | 4 | {6, 4, 6, 6} | 5.5 | 4 | 6 | {4, 6} |
| /dm/cylindrical_drill | 2 | {4, 4} | 4.0 | 4 | 4 | {4} |
| /pm/punch_recesses | 2 | {6, 6} | 6.0 | 6 | 6 | {6} |
| /pm/punch_gill | 1 | {8} | 8.0 | 8 | 8 | {8} |
| /pm/punch_ribbing | 2 | {10, 6} | 8.0 | 6 | 10 | {6, 10} |

**Total instances with quantity parameter: 11**

### 4.1 Quantity by Variant

| Variant | Activity | Quantity |
|---|---|---|
| WF_102 | /mm/drill | 6 (×2 instances) |
| WF_103 | /pm/punch_recesses | 6 (×2 instances) |
| WF_104 | /pm/punch_gill | 8 (×1 instance) |
| WF_108 | /mm/drill | 4 (×1 instance) |
| WF_109 | /pm/punch_ribbing | 6 (×1 instance) |
| WF_1106 | /dm/cylindrical_drill | 4 (×2 instances) |
| WF_1107 | /mm/drill | 6 (×1 instance) |
| WF_1107 | /pm/punch_ribbing | 10 (×1 instance) |

**Modeling implication:** Quantity is an **activity-variant attribute** (deterministic per variant-activity pair). For activities without a quantity parameter, the implicit quantity is 1 (single workpiece processing).

---

## 5. Other Parameters

### 5.1 temper_intensity (/ov/temper)

| Value | Count |
|---|---|
| ov_1_temper_high | 5 |

All 5 temper instances use `ov_1_temper_high`. This is a constant parameter.

### 5.2 HBW Parameters

- `parameter_hbw_slot`: Always `hbw_2_automatic_pos` (for hbw_2 activities) or `hbw_1_automatic_pos` (for hbw_1 activities). Deterministic per resource.
- `parameter_use_nfc`: Always `true` for HBW activities. Constant.

### 5.3 Position Parameters

- `parameter_start_position` and `parameter_end_position` are present for all transport activities (vgr, wt, mm, sm, dm). These encode the source and destination positions and are deterministic per activity-resource pair.

---

## 6. Quality Metrics

No explicit quality metrics (yield, scrap, defect rates) are present in the parameters column. The only quality-related signal is the 8 failure events (response_status_code 418/401), which are handled as retryable errors in the failure rate extraction (Phase 4a).

---

## 7. Summary of Simulation-Relevant Parameters

| Parameter | Activities | Type | Modeling Approach |
|---|---|---|---|
| burn_workpiece_size | /ov/burn | Categorical (variant-specific) | Lookup table: variant → {regular, middle, large, maxi} |
| burn_workpiece_thickness | /ov/burn | Categorical (variant-specific) | Lookup table: variant → {thin, thick} |
| burn_workpiece_size | /mm/drill, /dm/cylindrical_drill | Numeric (mm) | Variant-activity specific constants |
| quantity | /mm/drill, /dm/cylindrical_drill, /pm/punch_* | Integer | Variant-activity specific constants |
| sorting_machine_ejection_position | /sm/sort | Discrete stochastic | DiscreteUniform(1, 3) |
| temper_intensity | /ov/temper | Categorical constant | Fixed: ov_1_temper_high |
| hbw_slot | /hbw/* | Categorical constant | Fixed per resource |
| use_nfc | /hbw/* | Boolean constant | Fixed: true |

---

## 8. Assumptions Recorded in Spec

The following assumptions have been recorded in the simulation spec `assumptions` section:

1. burn_workpiece_size at /ov/burn is deterministic per variant (9 variant mappings documented).
2. burn_workpiece_thickness at /ov/burn is deterministic per variant (9 variant mappings documented).
3. burn_workpiece_size at drill activities is numeric (hole diameter in mm), with observed values documented.
4. sorting_machine_ejection_position is uniform over {1, 2, 3} (confirmed by 6 observations).
5. quantity is variant-activity specific for 5 activities; implicit quantity=1 for all others.
