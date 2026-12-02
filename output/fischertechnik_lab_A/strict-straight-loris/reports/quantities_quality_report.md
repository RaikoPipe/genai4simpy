# Quantities & Quality Report

## 1. Overview

| Property | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` (576 rows × 19 columns) |
| Cases analysed | 18 (9 variants × 2 cases each) |
| Variants | WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107 |
| Parameters extracted | quantity, workpiece_size (categorical + numeric), burn_workpiece_thickness, use_nfc, temper_intensity, sorting_machine_ejection_position |

---

## 2. Quantity Parameter

The `parameter_quantity` field is **activity-specific**, not case-wide. It appears on drill and punching activities only. Not all variants have an observed quantity in the log (WF_101 and WF_105 have no quantity-bearing activities in the observed window).

### 2.1 Per-Variant Quantity Values

| Variant | Activity | Quantity | Cases |
|---|---|---|---|
| WF_102 | /mm/drill | 6 | WF_102_31, WF_102_32 |
| WF_103 | /pm/punch_recesses | 6 | WF_103_29, WF_103_30 |
| WF_104 | /pm/punch_gill | 8 | WF_104_20 |
| WF_108 | /mm/drill | 4 | WF_108_17 |
| WF_109 | /pm/punch_ribbing | 6 | WF_109_15 |
| WF_1106 | /dm/cylindrical_drill | 4 | WF_1106_21, WF_1106_22 |
| WF_1107 | /mm/drill | 6 | WF_1107_16 |
| WF_1107 | /pm/punch_ribbing | 10 | WF_1107_16 |
| WF_101 | — | N/A | no quantity-bearing activity observed |
| WF_105 | — | N/A | no quantity-bearing activity observed |

### 2.2 Quantity Distribution (all observations)

| Quantity | Count | Variants |
|---|---|---|
| 4 | 3 | WF_108, WF_1106 (×2) |
| 6 | 6 | WF_102 (×2), WF_103 (×2), WF_109, WF_1107 |
| 8 | 1 | WF_104 |
| 10 | 1 | WF_1107 |

**Key observation:** WF_1107 has two different quantities (6 at /mm/drill, 10 at /pm/punch_ribbing) within the same case. This confirms quantity is **activity-specific**, not a case-level batch size.

### 2.3 Modelling Recommendation

- Model `quantity` as a **deterministic per-variant, per-activity** parameter.
- For variants with multiple quantity-bearing activities (WF_1107), each activity has its own quantity.
- For variants without observed quantities (WF_101, WF_105), the parameter is not applicable to their activity set.

---

## 3. Workpiece Size (Context-Dependent)

The `parameter_burn_workpiece_size` parameter has **dual semantics** depending on the activity context. These must NOT be pooled.

### 3.1 Categorical — at `/ov/burn`

At the burn station, workpiece_size is a **categorical** parameter with four levels: `regular`, `middle`, `large`, `maxi`. The mapping is **deterministic per variant** (consistent across all cases of the same variant).

| Variant | Burn Size | Thickness | Cases |
|---|---|---|---|
| WF_101 | regular | thin | WF_101_30, WF_101_31 |
| WF_102 | middle | thin | WF_102_32 |
| WF_103 | large | thin | WF_103_29, WF_103_30 |
| WF_104 | maxi | thin | WF_104_20, WF_104_21 |
| WF_105 | regular | thick | WF_105_21, WF_105_22 |
| WF_108 | maxi | thick | WF_108_17 |
| WF_109 | regular | thin | WF_109_15 |
| WF_1106 | middle | thick | WF_1106_22 |
| WF_1107 | large | thick | WF_1107_16 |

**Consistency check:** Every variant has a single burn size across all its cases. The mapping is deterministic.

### 3.2 Numeric — at Drill Activities

At drill activities (`/mm/drill`, `/dm/cylindrical_drill`, `/dm/lower`), workpiece_size is a **numeric** dimension (30, 40, 50, 60).

| Variant | Activity | Size | Cases |
|---|---|---|---|
| WF_102 | /mm/drill | 30 | WF_102_31, WF_102_32 |
| WF_108 | /mm/drill | 30 | WF_108_17 |
| WF_1106 | /dm/cylindrical_drill | 60 | WF_1106_21 |
| WF_1106 | /dm/cylindrical_drill | 50 | WF_1106_22 |
| WF_1107 | /mm/drill | 40 | WF_1107_16 |

**Key observation:** WF_1106 has different drill sizes across cases (60 vs 50), suggesting the numeric drill size may be **stochastic** or case-dependent rather than deterministic per variant.

### 3.3 Numeric Size Distribution

| Size | Count | Variants |
|---|---|---|
| 30 | 3 | WF_102 (×2), WF_108 |
| 40 | 1 | WF_1107 |
| 50 | 1 | WF_1106 |
| 60 | 1 | WF_1106 |

### 3.4 Modelling Recommendation

- **Categorical burn size**: Deterministic lookup table per variant (9 entries).
- **Numeric drill size**: Small sample (5 observations). WF_1106 shows intra-variant variation (50 vs 60). Model as either variant-dependent with stochastic variation, or as a separate parameter drawn per case.

---

## 4. Additional Parameters

### 4.1 Burn Workpiece Thickness (`parameter_burn_workpiece_thickness`)

Binary parameter at `/ov/burn`: `thin` or `thick`. Deterministic per variant.

| Variant | Thickness |
|---|---|
| WF_101 | thin |
| WF_102 | thin |
| WF_103 | thin |
| WF_104 | thin |
| WF_105 | thick |
| WF_108 | thick |
| WF_109 | thin |
| WF_1106 | thick |
| WF_1107 | thick |

**Distribution:** thin = 5 variants, thick = 4 variants.

### 4.2 NFC Usage (`parameter_use_nfc`)

Binary parameter (`true`/`false`) appearing on hbw and sort activities. **Varies per activity within a case** — not deterministic per variant.

- Observed on: `/hbw/unload`, `/hbw/store_empty_bucket`, `/hbw/get_empty_bucket`, `/hbw/store`, `/sm/sort`
- Cases with mixed values within a single case: WF_101_30, WF_101_31, WF_104_20, WF_105_21, WF_105_22, WF_108_17
- Majority value: `true` (dominant across all cases)

**Modelling recommendation:** Treat as activity-level stochastic parameter or default to `true` unless routing logic requires differentiation.

### 4.3 Temper Intensity (`parameter_temper_intensity`)

Single observed value: `ov_1_temper_high`. Appears only at `/ov/temper` for variants that include tempering (WF_101, WF_103, WF_109).

**Modelling recommendation:** Deterministic constant. All tempering operations use high intensity.

### 4.4 Sorting Machine Ejection Position (`parameter_sorting_machine_ejection_position`)

Stochastic parameter at `/sm/sort` with values {1, 2, 3}.

| Position | Count | Cases |
|---|---|---|
| 1 | 2 | WF_101_30, WF_108_17 |
| 2 | 2 | WF_104_20, WF_105_21 |
| 3 | 2 | WF_101_31, WF_105_22 |

**Distribution:** Uniform over {1, 2, 3} (6 observations, 2 each). Consistent with the existing assumption that ejection position is stochastic uniform.

---

## 5. Summary of Parameter Types

| Parameter | Type | Scope | Values | Modelling |
|---|---|---|---|---|
| quantity | integer | per-variant, per-activity | {4, 6, 8, 10} | Deterministic lookup |
| workpiece_size (burn) | categorical | per-variant | {regular, middle, large, maxi} | Deterministic lookup |
| workpiece_size (drill) | numeric | per-case, per-activity | {30, 40, 50, 60} | Stochastic (intra-variant variation) |
| burn_workpiece_thickness | categorical | per-variant | {thin, thick} | Deterministic lookup |
| use_nfc | boolean | per-activity within case | {true, false} | Stochastic / default true |
| temper_intensity | categorical | per-activity | {ov_1_temper_high} | Constant |
| sorting_machine_ejection_position | integer | per-case | {1, 2, 3} | Uniform stochastic |

---

## 6. Data Quality Notes

1. **Small sample:** Only 18 cases across 9 variants (2 cases each). Some variants have only 1 complete case.
2. **Missing quantities:** WF_101 and WF_105 have no quantity-bearing activities in the observed window. This may be because their activities (burn, temper, sort) do not carry a quantity parameter, not because the parameter is missing.
3. **WF_1106 drill size variation:** Two cases of WF_1106 show different drill sizes (60 vs 50), suggesting stochastic assignment rather than deterministic per-variant mapping.
4. **WF_1107 dual quantities:** Same case has quantity=6 at /mm/drill and quantity=10 at /pm/punch_ribbing, confirming activity-specific quantities.
5. **No yield/scrap data:** The event log does not contain explicit yield or scrap metrics. All 184 successful completions and 8 failures are tracked at the activity level, but there is no workpiece-level pass/fail or defect rate.
