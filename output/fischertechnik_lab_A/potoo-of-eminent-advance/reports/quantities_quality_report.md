# Quantities & Quality Report — Fischertechnik Lab A

## 1. Overview

This report documents the extraction of quantity and quality parameters from the cleaned event log (576 rows, 192 activity instances, 18 cases, 9 variants). Five parameters were analysed: `quantity`, `burn_workpiece_size`, `sorting_machine_ejection_position`, `burn_workpiece_thickness`, and `temper_intensity`.

---

## 2. Quantity

**Source column:** `quantity` (parsed from `parameters`)

| Statistic | Value |
|---|---|
| Activity instances with quantity | 11 of 192 (5.7%) |
| Activity instances without quantity | 181 of 192 (94.3%) |
| Unique values | {4, 6, 8, 10} |

### 2.1 Quantity by Activity

| Activity | Observed Values | Count |
|---|---|---|
| `/mm/drill` | {4, 6} | 4 |
| `/dm/cylindrical_drill` | {4} | 2 |
| `/pm/punch_recesses` | {6} | 2 |
| `/pm/punch_gill` | {8} | 1 |
| `/pm/punch_ribbing` | {6, 10} | 2 |

### 2.2 Quantity by Variant

| Variant | Observed Values | Count |
|---|---|---|
| WF_102 | {6} | 2 |
| WF_103 | {6} | 2 |
| WF_104 | {8} | 1 |
| WF_108 | {4} | 1 |
| WF_109 | {6} | 1 |
| WF_1106 | {4} | 2 |
| WF_1107 | {6, 10} | 2 |

### 2.3 Modelling Recommendation

- **Default:** `quantity = 1` for all activities (the vast majority of instances have no explicit quantity).
- **Multi-operation activities:** quantity is deterministic per activity-variant combination. Model as a lookup table keyed by `(activity, variant)`:

| Activity | Variant | Quantity |
|---|---|---|
| `/mm/drill` | WF_102 | 6 |
| `/mm/drill` | WF_108 | 4 |
| `/mm/drill` | WF_1107 | 6 |
| `/dm/cylindrical_drill` | WF_1106 | 4 |
| `/pm/punch_recesses` | WF_102 | 6 |
| `/pm/punch_recesses` | WF_103 | 6 |
| `/pm/punch_gill` | WF_104 | 8 |
| `/pm/punch_ribbing` | WF_103 | 6 |
| `/pm/punch_ribbing` | WF_1107 | 10 |

- **Flag:** Low sample sizes (1–2 observations per combination). Validate at modelling stage.

---

## 3. burn_workpiece_size

**Source column:** `workpiece_size` (parsed from `parameters`)

This parameter is **context-dependent** — it has a different semantic meaning at different activities.

### 3.1 At `/ov/burn` (Categorical — Variant Lookup)

| Variant | workpiece_size | Observations |
|---|---|---|
| WF_101 | regular | 2 |
| WF_102 | middle | 1 |
| WF_103 | large | 2 |
| WF_104 | maxi | 1 |
| WF_105 | regular | 1 |
| WF_108 | maxi | 1 |
| WF_109 | regular | 1 |
| WF_1106 | middle | 2 |
| WF_1107 | large | 2 |

**Total:** 13 observations, 9 variants. Each variant maps to exactly one size — **deterministic**.

**Modelling:** Use as a variant→size lookup table.

### 3.2 At Drill Steps (Numeric — Millimeters)

| Activity | Values | n | Mean | Std | Min | Max |
|---|---|---|---|---|---|---|
| `/mm/drill` | {30, 30, 30, 40} | 4 | 32.5 | 5.0 | 30 | 40 |
| `/dm/cylindrical_drill` | {50, 60} | 2 | 55.0 | 7.07 | 50 | 60 |

**Modelling:** Very low sample sizes. Treat as variant-dependent where possible:
- `/mm/drill`: WF_102→30, WF_108→30, WF_1107→40
- `/dm/cylindrical_drill`: WF_1106→50 (only 2 observations; 60 also observed)

---

## 4. sorting_machine_ejection_position

**Source column:** `sorting_machine_ejection_position` (parsed from `parameters`)

| Position | Count | Percentage |
|---|---|---|
| 1 | 2 | 33.3% |
| 2 | 2 | 33.3% |
| 3 | 2 | 33.3% |

**Total:** 6 observations.

**Verification:** The observed distribution is **perfectly uniform** over {1, 2, 3}, confirming the assumption.

**Modelling:** `sorting_machine_ejection_position ~ Uniform({1, 2, 3})` — confirmed by data.

---

## 5. burn_workpiece_thickness

**Source column:** `burn_workpiece_thickness` (parsed from `parameters`)

| Variant | Thickness | Observations |
|---|---|---|
| WF_101 | thin | 2 |
| WF_102 | thin | 1 |
| WF_103 | thin | 2 |
| WF_104 | thin | 2 |
| WF_105 | thick | 2 |
| WF_108 | thick | 1 |
| WF_109 | thin | 1 |
| WF_1106 | thick | 1 |
| WF_1107 | thick | 1 |

**Total:** 13 observations, 9 variants. All occur at `/ov/burn`.

**Finding:** Each variant maps to exactly one thickness — **deterministic**.

| Thickness | Variants |
|---|---|
| thin | WF_101, WF_102, WF_103, WF_104, WF_109 |
| thick | WF_105, WF_108, WF_1106, WF_1107 |

**Modelling:** Use as a variant→thickness lookup table.

---

## 6. temper_intensity

**Source column:** `temper_intensity` (parsed from `parameters`)

| Value | Count | Variants |
|---|---|---|
| ov_1_temper_high | 5 | WF_101 (2), WF_103 (2), WF_109 (1) |

**Total:** 5 observations, all at `/ov/temper`.

**Finding:** Only a single value observed across all variants — **deterministic**.

**Modelling:** `temper_intensity = "ov_1_temper_high"` (constant).

---

## 7. Summary Table

| Parameter | Activity Scope | Nature | Modelling Approach | n |
|---|---|---|---|---|
| `quantity` | 5 activities (drill, punch) | Deterministic per (activity, variant) | Lookup table; default=1 | 11 |
| `burn_workpiece_size` | `/ov/burn` | Deterministic per variant | Variant→size lookup | 13 |
| `burn_workpiece_size` | `/mm/drill`, `/dm/cylindrical_drill` | Numeric, low-n | Variant→value where possible | 6 |
| `sorting_machine_ejection_position` | `/sm/sort` | Stochastic uniform | Uniform({1,2,3}) | 6 |
| `burn_workpiece_thickness` | `/ov/burn` | Deterministic per variant | Variant→thickness lookup | 13 |
| `temper_intensity` | `/ov/temper` | Constant | Fixed value | 5 |

---

## 8. Flags for Modelling Stage

1. **Low sample sizes:** All parameters have small observation counts (5–13). Deterministic mappings are confident where each variant appears with a single value, but drill-size distributions (n=2–4) may need validation.
2. **Quantity sparsity:** Only 11 of 192 activity instances carry a quantity parameter. The default assumption of quantity=1 for the remaining 181 instances should be verified.
3. **Drill workpiece_size:** Only 6 numeric observations across two drill activities. Consider whether these should be modelled as variant-dependent constants rather than distributions.
