# Quantities & Quality Report — Fischertechnik Lab A

## 1 Scope

Extract quantity (`parameter_quantity`) and quality/yield parameters from the cleaned event log (`eventlog_cleaned.parquet`, 576 rows, 192 activity instances, 18 cases, 9 variants). These parameters are embedded in the `parameters` column as Python string-dict representations and were parsed into structured key-value pairs.

## 2 `parameter_quantity` — Batch Size per Variant

### 2.1 Overview

`parameter_quantity` appears on specific processing activities (drill and punch steps) and is **deterministic per variant**. It is NOT a stochastic distribution — it is a fixed lookup value.

| Variant | Quantity | Activity(ies) where observed | Cases observed |
|---------|----------|------------------------------|----------------|
| WF_101  | —        | (not present)                | —              |
| WF_102  | 6        | /mm/drill                    | WF_102_31, WF_102_32 |
| WF_103  | 6        | /pm/punch_recesses           | WF_103_29, WF_103_30 |
| WF_104  | 8        | /pm/punch_gill               | WF_104_20      |
| WF_105  | —        | (not present)                | —              |
| WF_108  | 4        | /mm/drill                    | WF_108_17      |
| WF_109  | 6        | /pm/punch_ribbing            | WF_109_15      |
| WF_1106 | 4        | /dm/cylindrical_drill        | WF_1106_21, WF_1106_22 |
| WF_1107 | 6, 10    | /mm/drill (6), /pm/punch_ribbing (10) | WF_1107_16 |

### 2.2 Key Findings

- **Observed values:** {4, 6, 8, 10} — four distinct batch sizes.
- **WF_101 and WF_105** do not carry a `parameter_quantity` in any activity. These variants likely do not involve batched processing (drill/punch).
- **WF_1107** is the only variant with **two different quantities** across its activities: 6 at `/mm/drill` and 10 at `/pm/punch_ribbing`. This suggests quantity is activity-specific within a variant, not a single variant-level constant.
- Quantity is consistent within each (variant, activity) pair across all observed cases.

### 2.3 Modelling Recommendation

Model `parameter_quantity` as a **deterministic lookup table** keyed by `(variant, activity)`:

```
quantity_lookup = {
    ("WF_102", "/mm/drill"): 6,
    ("WF_103", "/pm/punch_recesses"): 6,
    ("WF_104", "/pm/punch_gill"): 8,
    ("WF_108", "/mm/drill"): 4,
    ("WF_109", "/pm/punch_ribbing"): 6,
    ("WF_1106", "/dm/cylindrical_drill"): 4,
    ("WF_1107", "/mm/drill"): 6,
    ("WF_1107", "/pm/punch_ribbing"): 10,
}
```

Variants WF_101 and WF_105 have no quantity parameter (not applicable).

## 3 `parameter_burn_workpiece_size` — Context-Dependent Semantics

### 3.1 At `/ov/burn` — Categorical (deterministic per variant)

At the burn activity, `burn_workpiece_size` is a **categorical label** describing the workpiece size class. It is deterministic per variant:

| Variant | burn_workpiece_size | Cases observed |
|---------|---------------------|----------------|
| WF_101  | regular             | WF_101_30      |
| WF_102  | middle              | WF_102_31, WF_102_32 |
| WF_103  | large               | WF_103_29, WF_103_30 |
| WF_104  | maxi                | WF_104_20      |
| WF_105  | regular             | WF_105_29      |
| WF_108  | maxi                | WF_108_17      |
| WF_109  | regular             | WF_109_15      |
| WF_1106 | middle              | WF_1106_21, WF_1106_22 |
| WF_1107 | large               | WF_1107_16     |

**Categories observed:** {regular, middle, large, maxi} — four size classes.
**Consistency:** Each variant maps to exactly one size class across all observed cases.

### 3.2 At Drill Activities — Numeric (diameter in mm)

At drill activities (`/mm/drill`, `/dm/cylindrical_drill`), `burn_workpiece_size` is a **numeric value** representing the drill diameter in millimeters:

| Variant | Activity | burn_workpiece_size (mm) | Cases observed |
|---------|----------|--------------------------|----------------|
| WF_102  | /mm/drill | 30                       | WF_102_31, WF_102_32 |
| WF_108  | /mm/drill | 30                       | WF_108_17      |
| WF_1107 | /mm/drill | 40                       | WF_1107_16     |
| WF_1106 | /dm/cylindrical_drill | 50              | WF_1106_21     |
| WF_1106 | /dm/cylindrical_drill | 60              | WF_1106_22     |

**Numeric values observed:** {30, 40, 50, 60} — four diameter sizes.
**Note on WF_1106:** Two cases show different diameters (50 and 60) at the same activity. This is the only case where the numeric size varies within a (variant, activity) pair. This may indicate:
- Different sub-variants or configurations within WF_1106
- Data variability that should be preserved in the model
- A need for further investigation at the modelling stage

### 3.3 Modelling Recommendation

Treat `burn_workpiece_size` as **two separate parameters** by activity context:

1. **Categorical at `/ov/burn`:** Deterministic variant → size_class mapping (lookup table).
2. **Numeric at drill activities:** Variant → diameter mapping. For WF_1106 at `/dm/cylindrical_drill`, consider modelling as a discrete uniform over {50, 60} or investigating whether sub-variant logic applies.

## 4 Yield, Scrap, and Quality Metrics

### 4.1 Findings

**No yield, scrap, or quality-grade metrics exist in the event log.**

- The `parameters` column contains no keys related to quality, yield, scrap, defect, rejection, or grading.
- All 184 successful activity completions (`lifecycle:state = "success"`) produce valid output with no quality differentiation.
- The 8 failures (`lifecycle:state = "failure"`, response codes 418 × 7, 401 × 1) are **transient retryable errors**, not scrap or quality defects. Each failure is followed by a retry (new `event_id`) that eventually succeeds.
- No workpiece is abandoned or scrapped in the observed data.

### 4.2 Modelling Recommendation

- **Yield rate:** 100% (no scrap observed).
- **Failure rate:** 8/192 = 4.2% (retryable, not scrap). Modelled separately in the failure rate extraction.
- No quality grading or defect classification is needed for the simulation model.

## 5 Additional Parameters Observed

The following parameters were identified in the `parameters` column but are not quantity/quality metrics:

| Parameter | Values | Activity Context | Modelling Role |
|-----------|--------|------------------|----------------|
| `parameter_burn_workpiece_thickness` | thin, thick | /ov/burn | Co-varies with burn_workpiece_size; may affect processing time |
| `parameter_temper_intensity` | ov_1_temper_high | /ov/temper | Process configuration |
| `parameter_sorting_machine_ejection_position` | 1, 2, 3 | /sm/sort | Stochastic routing (uniform) |
| `parameter_start_position` | Various positions | Transport activities | Routing logic |
| `parameter_end_position` | Various positions | Transport activities | Routing logic |
| `parameter_hbw_slot` | hbw_2_automatic_pos | /hbw/unload | Resource configuration |
| `parameter_use_nfc` | true, false | Various | Process configuration |

## 6 Summary

| Parameter | Type | Values | Modelling Approach |
|-----------|------|--------|-------------------|
| `parameter_quantity` | Integer (batch size) | {4, 6, 8, 10} | Deterministic lookup by (variant, activity) |
| `burn_workpiece_size` (burn) | Categorical | {regular, middle, large, maxi} | Deterministic lookup by variant |
| `burn_workpiece_size` (drill) | Numeric (mm) | {30, 40, 50, 60} | Deterministic lookup by variant (WF_1106 exception: {50, 60}) |
| Yield/Scrap | N/A | — | 100% yield; no scrap; failures are retryable |
