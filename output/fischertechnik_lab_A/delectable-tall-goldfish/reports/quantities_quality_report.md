# Quantities & Quality Report — Fischertechnik Lab A

## 1. Quantity

### 1.1 Overview

The `quantity` parameter is present for 11 start-row observations across 5 activities. It is **not** a unit value — it represents the number of sub-operations (e.g., number of holes to drill, punches to make).

### 1.2 Statistics per Activity

| Activity | n | mean | std | min | max | median |
|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 4.0 | 0.0 | 4 | 4 | 4.0 |
| `/mm/drill` | 4 | 5.5 | 1.0 | 4 | 6 | 6.0 |
| `/pm/punch_gill` | 1 | 8.0 | — | 8 | 8 | 8.0 |
| `/pm/punch_recesses` | 2 | 6.0 | 0.0 | 6 | 6 | 6.0 |
| `/pm/punch_ribbing` | 2 | 8.0 | 2.8 | 6 | 10 | 8.0 |

### 1.3 Unique Values

Observed quantity values: {4, 6, 8, 10}. These are discrete integers with no fractional values.

### 1.4 Modelling Note

Quantity varies by activity and variant. For activities with n ≥ 2, the values are consistent within each activity (e.g., `/dm/cylindrical_drill` always 4, `/pm/punch_recesses` always 6). `/mm/drill` shows variation (4, 6) and `/pm/punch_ribbing` shows variation (6, 10). These should be treated as variant-dependent deterministic parameters rather than stochastic distributions.

---

## 2. Workpiece Size

### 2.1 At `/ov/burn` — Categorical Lookup Table

`workpiece_size` at the burn activity is **categorical and deterministic per variant**. Each variant maps to exactly one size category.

**Variant → workpiece_size lookup:**

| Variant | workpiece_size |
|---|---|
| WF_101 | regular |
| WF_102 | middle |
| WF_103 | large |
| WF_104 | maxi |
| WF_105 | regular |
| WF_108 | maxi |
| WF_109 | regular |
| WF_1106 | middle |
| WF_1107 | large |

**Observations:** n = 13 burn events across 9 variants. Each variant has a single, consistent workpiece_size value. No stochasticity.

### 2.2 At Drill Steps — Numeric Parameter

At drill activities (`/mm/drill`, `/dm/cylindrical_drill`), `workpiece_size` is a **numeric parameter** (diameter in mm).

**Per-activity statistics:**

| Activity | n | mean | std | min | max | unique values |
|---|---|---|---|---|---|---|
| `/mm/drill` | 4 | 32.5 | 5.0 | 30 | 40 | {30, 40} |
| `/dm/cylindrical_drill` | 2 | 55.0 | 7.1 | 50 | 60 | {50, 60} |

**Overall (pooled):** n = 6, mean = 40.0, std = 12.65, range = [30, 60].

**Per-variant breakdown:**

| Variant | Activity | workpiece_size |
|---|---|---|
| WF_102 | /mm/drill | 30 |
| WF_108 | /mm/drill | 30 |
| WF_1107 | /mm/drill | 40 |
| WF_1106 | /dm/cylindrical_drill | 50, 60 |

**Modelling Note:** Values appear variant-dependent. WF_102 and WF_108 both use 30 mm at `/mm/drill`. WF_1106 shows two different values (50, 60) at `/dm/cylindrical_drill`, suggesting either intra-variant variability or a data anomaly. Small sample sizes (n ≤ 4 per activity) limit distribution fitting.

---

## 3. Workpiece Thickness

### 3.1 At `/ov/burn` — Categorical Parameter

`workpiece_thickness` at the burn activity is **categorical** with two values: `thin` and `thick`.

**Value counts:** thin = 8, thick = 5 (n = 13 total).

**Per-variant mapping:**

| Variant | workpiece_thickness |
|---|---|
| WF_101 | thin |
| WF_102 | thick |
| WF_103 | thick |
| WF_104 | thick |
| WF_105 | thin |
| WF_108 | thick |
| WF_109 | thin |
| WF_1106 | thin |
| WF_1107 | thin |

**Modelling Note:** Deterministic per variant. Each variant has a single consistent thickness value. This is a variant attribute, not a stochastic parameter.

---

## 4. Sorting Machine Ejection Position

### 4.1 At `/sm/sort` — Discrete Uniform

`sorting_machine_ejection_position` at the sorting activity takes values in {1, 2, 3}.

**Observed distribution (n = 6):**

| Position | Count | Proportion |
|---|---|---|
| 1 | 2 | 0.33 |
| 2 | 2 | 0.33 |
| 3 | 2 | 0.33 |

**Statistics:** mean = 2.0, std = 0.89.

### 4.2 Modelling

The observed distribution is **perfectly uniform** over {1, 2, 3}, consistent with the specification. Model as:

```
sorting_machine_ejection_position ~ DiscreteUniform({1, 2, 3})
```

Each position has probability 1/3.

---

## 5. Parameters Skipped

The following parameters were identified as deterministic with no simulation impact and were **not extracted**:

| Parameter | Reason |
|---|---|
| `use_nfc` | Binary flag, deterministic per activity |
| `hbw_slot` | Deterministic per variant/activity, captured in routing |
| `start_position` | Deterministic routing parameter |
| `end_position` | Deterministic routing parameter |
| `temper_intensity` | Deterministic per variant |

---

## 6. Summary of Extracted Parameters

| Parameter | Activity | Type | Modelling Approach |
|---|---|---|---|
| `quantity` | /dm/cylindrical_drill, /mm/drill, /pm/punch_* | Discrete integer | Variant-dependent lookup |
| `workpiece_size` | /ov/burn | Categorical | Variant → size lookup table |
| `workpiece_size` | /mm/drill, /dm/cylindrical_drill | Numeric (mm) | Variant-dependent; small n |
| `workpiece_thickness` | /ov/burn | Categorical (thin/thick) | Variant-dependent lookup |
| `sorting_machine_ejection_position` | /sm/sort | Discrete {1,2,3} | DiscreteUniform({1,2,3}) |
