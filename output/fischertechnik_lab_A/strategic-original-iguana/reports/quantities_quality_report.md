# Quantities & Quality Report

## 1. Overview

This report documents batch quantities, workpiece sizing parameters, and quality-related findings extracted from the cleaned event log (`eventlog_cleaned.parquet`, 576 rows / 192 activity instances / 18 cases).

| Attribute | Value |
|---|---|
| Quantity column non-null | 33 / 576 rows |
| burn_workpiece_size non-null | 57 / 576 rows |
| burn_workpiece_thickness non-null | 39 / 576 rows |
| temper_intensity non-null | 15 / 576 rows |
| Explicit quality columns | None |

---

## 2. Batch Quantity (`quantity`)

The `quantity` column is sparse (33 non-null values out of 576 rows). It is only populated at 5 activities, all of which involve multi-hole/multi-feature operations. All other 15 activities process single units (quantity is null, implying quantity = 1).

### 2.1 Quantity Distribution by Activity

| Activity | Quantity Values | Total Rows | Cases Observed | Variants |
|---|---|---|---|---|
| `/mm/drill` | 4 (3 rows), 6 (9 rows) | 12 | WF_102_31, WF_102_32, WF_108_17, WF_1107_16 | WF_102, WF_108, WF_1107 |
| `/dm/cylindrical_drill` | 4 (6 rows) | 6 | WF_1106_21, WF_1106_22 | WF_1106 |
| `/pm/punch_gill` | 8 (3 rows) | 3 | WF_104_20 | WF_104 |
| `/pm/punch_recesses` | 6 (6 rows) | 6 | WF_103_29, WF_103_30 | WF_103 |
| `/pm/punch_ribbing` | 6 (3 rows), 10 (3 rows) | 6 | WF_109_15, WF_1107_16 | WF_109, WF_1107 |

### 2.2 Quantity Determinism by Variant-Activity Pair

| Variant | Activity | Quantity | Instances |
|---|---|---|---|
| WF_102 | /mm/drill | 6 | 2 cases |
| WF_108 | /mm/drill | 4 | 1 case |
| WF_1107 | /mm/drill | 6 | 1 case |
| WF_1106 | /dm/cylindrical_drill | 4 | 2 cases |
| WF_104 | /pm/punch_gill | 8 | 1 case |
| WF_103 | /pm/punch_recesses | 6 | 2 cases |
| WF_109 | /pm/punch_ribbing | 6 | 1 case |
| WF_1107 | /pm/punch_ribbing | 10 | 1 case |

**Finding:** Quantity values are deterministic per variant-activity pair. No variation observed within the same variant-activity combination.

### 2.3 Simulation Modelling Recommendation

- **Default:** All activities process single units (quantity = 1).
- **Batch activities:** Use the variant-activity lookup table above for the 5 activities that have explicit quantity values.
- **Activities without quantity data** (15 activities): `/hbw/unload`, `/vgr/pick_up_and_transport`, `/hbw/store_empty_bucket`, `/ov/burn`, `/ov/temper`, `/mm/mill`, `/wt/pick_up_and_transport`, `/mm/deburr`, `/sm/sort`, `/sm/transport`, `/dm/lower`, `/hw/human_review`, `/hbw/get_empty_bucket`, `/hbw/store`, `/mm/transport_from_to`.

---

## 3. burn_workpiece_size

This parameter appears at 3 activities with different semantics:

### 3.1 At `/ov/burn` — Categorical (Variant → Size Mapping)

All 39 rows at `/ov/burn` have a non-null `burn_workpiece_size`. The mapping is **deterministic per variant**:

| Variant | burn_workpiece_size | Instances |
|---|---|---|
| WF_101 | regular | 6 |
| WF_102 | middle | 3 |
| WF_103 | large | 6 |
| WF_104 | maxi | 6 |
| WF_105 | regular | 6 |
| WF_108 | maxi | 3 |
| WF_109 | regular | 3 |
| WF_1106 | middle | 3 |
| WF_1107 | large | 3 |

**Modelling:** Use as a deterministic lookup table. Do NOT fit a distribution.

### 3.2 At `/mm/drill` — Numeric

12 rows (4 unique start transitions). Values are numeric (interpreted as millimeters):

| Variant | burn_workpiece_size | Instances |
|---|---|---|
| WF_102 | 30 | 2 cases |
| WF_108 | 30 | 1 case |
| WF_1107 | 40 | 1 case |

**Statistics (start transitions only):**

| Activity | n | Mean | Std | Min | Max |
|---|---|---|---|---|---|
| /mm/drill | 4 | 32.5 | 5.0 | 30 | 40 |

**Modelling:** Sample size too small (n ≤ 2 per variant) for distribution fitting. Treat as deterministic per variant. May be revisited if drill duration stratification by size is warranted.

### 3.3 At `/dm/cylindrical_drill` — Numeric

6 rows (2 unique start transitions). Values are numeric:

| Variant | burn_workpiece_size | Instances |
|---|---|---|
| WF_1106 | 60 (case WF_1106_21), 50 (case WF_1106_22) | 2 cases |

**Statistics (start transitions only):**

| Activity | n | Mean | Std | Min | Max |
|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 55.0 | 7.07 | 50 | 60 |

**Modelling:** Only 2 observations for a single variant (WF_1106). Insufficient for distribution fitting. Note that the same variant uses different sizes (50 vs 60) across cases — this may reflect different sub-configurations or data noise. Flag for expert review.

---

## 4. burn_workpiece_thickness

This parameter appears only at `/ov/burn` (39 rows). It is **deterministic per variant**:

| Variant | burn_workpiece_thickness | Instances |
|---|---|---|
| WF_101 | thin | 6 |
| WF_102 | thin | 3 |
| WF_103 | thin | 6 |
| WF_104 | thin | 6 |
| WF_105 | thick | 6 |
| WF_108 | thick | 3 |
| WF_109 | thin | 3 |
| WF_1106 | thick | 3 |
| WF_1107 | thick | 3 |

**Modelling:** Use as a deterministic lookup table alongside burn_workpiece_size.

---

## 5. temper_intensity

This parameter appears only at `/ov/temper` (15 rows). All observed values are identical:

| Variant | temper_intensity | Instances |
|---|---|---|
| WF_101 | ov_1_temper_high | 6 |
| WF_103 | ov_1_temper_high | 6 |
| WF_109 | ov_1_temper_high | 3 |

**Modelling:** Deterministic — always `ov_1_temper_high` for variants that include tempering.

---

## 6. Quality Metrics

### 6.1 No Explicit Quality Columns

The dataset contains **no explicit quality measurement columns** (no defect rate, scrap rate, yield, pass/fail inspection scores, or grade classifications).

### 6.2 Binary Outcome via lifecycle:state

Quality is implicitly binary, captured through `lifecycle:state`:

| State | Count | Interpretation |
|---|---|---|
| success | 184 | Successful completion |
| failure | 8 | Failed attempt (HTTP 401 or 418) |

### 6.3 Failure Status Codes

| Status Code | Count | Interpretation |
|---|---|---|
| 200 | 184 | Success |
| 418 | 7 | Failure (retry-triggered) |
| 401 | 1 | Failure (retry-triggered) |
| NaN | 384 | Not applicable (scheduled/start transitions) |

**Modelling:** Failure rates are extracted by the durations-processing-times-agent. Both 401 and 418 are treated as retryable failures. The workpiece eventually succeeds and continues through the process.

---

## 7. Summary of Simulation Parameters

| Parameter | Type | Modelling Approach | Source |
|---|---|---|---|
| quantity (5 activities) | Discrete, variant-specific | Deterministic lookup | quantity column |
| quantity (15 activities) | Implicit | Default = 1 | Absence of data |
| burn_workpiece_size (/ov/burn) | Categorical | Deterministic variant→size lookup | burn_workpiece_size column |
| burn_workpiece_thickness (/ov/burn) | Categorical | Deterministic variant→thickness lookup | burn_workpiece_thickness column |
| burn_workpiece_size (drill) | Numeric | Deterministic per variant (small n) | burn_workpiece_size column |
| temper_intensity | Categorical | Fixed = ov_1_temper_high | temper_intensity column |
| Quality | Binary | Failure rates from durations agent | lifecycle:state, response_status_code |
