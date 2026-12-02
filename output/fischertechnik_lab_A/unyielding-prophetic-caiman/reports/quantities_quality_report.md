# Quantities & Quality Report — Fischertechnik Manufacturing Simulation

## 1. Scope

| Property | Value |
|---|---|
| Activity instances (complete) | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Product variants | 9 |
| Right-censored cases excluded | 3 (WF_104_21, WF_108_18, WF_109_16) |

---

## 2. Quantity Parameter

### 2.1 Overview

The `quantity` column is parsed from the `parameters` string-dict in the raw log. It is **sparse**: 181 of 192 complete activity instances (94.3%) have `quantity = NaN`, implying a **default batch quantity of 1**. Only 11 instances (5.7%) carry an explicit quantity > 1.

### 2.2 Quantity Distribution

| Quantity | Count | Activities |
|---|---|---|
| 1 (default/NaN) | 181 | All activities |
| 4 | 3 | /dm/cylindrical_drill (2×), /mm/drill (1×) |
| 6 | 6 | /mm/drill (3×), /pm/punch_recesses (2×), /pm/punch_ribbing (1×) |
| 8 | 1 | /pm/punch_gill (1×) |
| 10 | 1 | /pm/punch_ribbing (1×) |

### 2.3 Quantity by Activity and Variant

| Activity | Variant | Quantity | Count | Interpretation |
|---|---|---|---|---|
| /mm/drill | WF_102 | 6 | 2 | 6 holes drilled |
| /mm/drill | WF_108 | 4 | 1 | 4 holes drilled |
| /mm/drill | WF_1107 | 6 | 1 | 6 holes drilled |
| /dm/cylindrical_drill | WF_1106 | 4 | 2 | 4 cylindrical holes |
| /pm/punch_gill | WF_104 | 8 | 1 | 8 gill punches |
| /pm/punch_recesses | WF_103 | 6 | 2 | 6 recess punches |
| /pm/punch_ribbing | WF_109 | 6 | 1 | 6 ribbing punches |
| /pm/punch_ribbing | WF_1107 | 10 | 1 | 10 ribbing punches |

### 2.4 Modelling Recommendation

- **Default quantity = 1** for all activities.
- For drilling and punching activities, quantity represents the **number of holes/punches** and is **deterministic per variant**. Model as a variant-specific lookup:
  - `/mm/drill`: WF_102→6, WF_108→4, WF_1107→6
  - `/dm/cylindrical_drill`: WF_1106→4
  - `/pm/punch_gill`: WF_104→8
  - `/pm/punch_recesses`: WF_103→6
  - `/pm/punch_ribbing`: WF_109→6, WF_1107→10

---

## 3. Context-Dependent Parameters

### 3.1 `burn_workpiece_size` at `/ov/burn`

This parameter is **categorical and deterministic per variant**. Observed mapping from 13 burn instances:

| Variant | burn_workpiece_size | Count |
|---|---|---|
| WF_101 | regular | 2 |
| WF_102 | middle | 1 |
| WF_103 | large | 2 |
| WF_104 | maxi | 2 |
| WF_105 | regular | 2 |
| WF_108 | maxi | 1 |
| WF_109 | regular | 1 |
| WF_1106 | middle | 1 |
| WF_1107 | large | 1 |

Each variant maps to exactly one size category. Model as a **variant→size lookup table**.

### 3.2 `workpiece_size` at Drill Steps

At `/mm/drill` and `/dm/cylindrical_drill`, `workpiece_size` is **numeric** (not categorical). Observed values:

| Activity | Variant | workpiece_size | Count |
|---|---|---|---|
| /mm/drill | WF_102 | 30 | 3 |
| /mm/drill | WF_108 | 30 | 1 |
| /mm/drill | WF_1107 | 40 | 1 |
| /dm/cylindrical_drill | WF_1106 | 50-60 | 2 |

Values range from 30 to 60 (likely mm). This is **deterministic per variant** with limited observations. Model as a variant-specific constant where observed; flag for validation.

### 3.3 `sorting_machine_ejection_position`

Observed at `/sm/sort` activity only. 6 instances with values:

| Position | Count |
|---|---|
| 1 | 2 |
| 2 | 2 |
| 3 | 2 |

**Uniform distribution over {1, 2, 3}**. Model as `DiscreteUniform(1, 3)`.

### 3.4 `temper_intensity`

Observed at `/ov/temper` activity only. All 5 instances use the same value:

| temper_intensity | Count |
|---|---|
| ov_1_temper_high | 5 |

**Deterministic**: all tempering uses high intensity. Model as a constant parameter.

---

## 4. Failure Rates

### 4.1 Failure Summary

8 failure events observed out of 192 activity instances (4.2%). All failures are **retryable** — the workpiece eventually completes the activity on retry.

| Activity | Failures | Total Attempts | Failure Rate (p) | Status Codes |
|---|---|---|---|---|
| /vgr/pick_up_and_transport | 5 | 55 | 0.0909 (5/55) | 418 |
| /hbw/store_empty_bucket | 2 | 15 | 0.1333 (2/15) | 418 |
| /hbw/unload | 1 | 17 | 0.0588 (1/17) | 401 |
| All other activities | 0 | 105 | 0.0000 | — |

### 4.2 Failure Detail

| event_id | Activity | Case | Resource | Status | Variant |
|---|---|---|---|---|---|
| — | /vgr/pick_up_and_transport | WF_103_29 | vgr_1 | 418 | WF_103 |
| — | /vgr/pick_up_and_transport | WF_104_20 | vgr_1 | 418 | WF_104 |
| — | /vgr/pick_up_and_transport | WF_1106_21 | vgr_1 | 418 | WF_1106 |
| — | /vgr/pick_up_and_transport | WF_109_15 | vgr_1 | 418 | WF_109 |
| — | /vgr/pick_up_and_transport | WF_103_30 | vgr_1 | 418 | WF_103 |
| — | /hbw/store_empty_bucket | WF_103_29 | hbw_2 | 418 | WF_103 |
| — | /hbw/store_empty_bucket | WF_105_22 | hbw_2 | 418 | WF_105 |
| — | /hbw/unload | WF_108_18 | hbw_2 | 401 | WF_108 |

### 4.3 Modelling Recommendation

Model failures as **per-activity Bernoulli trials** with immediate retry:

- `/vgr/pick_up_and_transport`: p_failure = 0.0909 (5/55)
- `/hbw/store_empty_bucket`: p_failure = 0.1333 (2/15)
- `/hbw/unload`: p_failure = 0.0588 (1/17)
- All other activities: p_failure = 0 (no observed failures; small samples)

On failure, the activity is immediately retried (same resource, same workpiece). The retry is observed as a new `event_id` with `lifecycle:state = success`.

---

## 5. Quality Indicators

No explicit quality columns (e.g., defect rate, rework flag) exist beyond `lifecycle:state` (success/failure). Quality is captured entirely through the **failure/retry mechanism** described above. All 184 successful completions are treated as passing quality checks.

---

## 6. Summary of Extracted Parameters

| Parameter | Type | Modelling Approach | Source |
|---|---|---|---|
| quantity (default) | Constant | 1 | eventlog_cleaned.parquet |
| quantity (drill/punch) | Variant lookup | Deterministic per variant | eventlog_cleaned.parquet |
| burn_workpiece_size | Variant lookup | Categorical per variant | eventlog_cleaned.parquet |
| workpiece_size (drill) | Variant lookup | Numeric per variant | eventlog_cleaned.parquet |
| sorting_machine_ejection_position | Stochastic | DiscreteUniform(1,3) | eventlog_cleaned.parquet |
| temper_intensity | Constant | ov_1_temper_high | eventlog_cleaned.parquet |
| failure_rate (VGR transport) | Bernoulli | p = 0.0909 | eventlog_cleaned.parquet |
| failure_rate (HBW store_empty) | Bernoulli | p = 0.1333 | eventlog_cleaned.parquet |
| failure_rate (HBW unload) | Bernoulli | p = 0.0588 | eventlog_cleaned.parquet |
