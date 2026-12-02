# Quantities & Quality Report — Fischertechnik Lab A

## 1. Overview

This report documents the extraction of quantity parameters, quality (failure) metrics, and other activity parameters from the cleaned event log (576 rows, 192 activity instances, 18 cases, 20 activities, 15 resources, 9 variants).

| Metric | Value |
|--------|-------|
| Total activity instances | 192 |
| Successful completions | 184 (95.8%) |
| Failed attempts | 8 (4.2%) |
| Failure types | 418 (7), 401 (1) |

---

## 2. Quantity Parameter

The `quantity` column is sparse: 33/576 rows non-null (11 unique activity instances × 3 lifecycle rows each). It represents the repetition count for punch and drill operations.

### 2.1 Quantity by Activity and Variant

| Activity | Variant | Quantity | Instances |
|----------|---------|----------|-----------|
| `/dm/cylindrical_drill` | WF_1106 | 4 | 2 |
| `/mm/drill` | WF_102 | 6 | 2 |
| `/mm/drill` | WF_108 | 4 | 1 |
| `/mm/drill` | WF_1107 | 6 | 1 |
| `/pm/punch_gill` | WF_104 | 8 | 1 |
| `/pm/punch_recesses` | WF_103 | 6 | 2 |
| `/pm/punch_ribbing` | WF_109 | 6 | 1 |
| `/pm/punch_ribbing` | WF_1107 | 10 | 1 |

### 2.2 Modelling Approach

Quantity is **variant- and activity-deterministic**: each variant uses a fixed quantity for a given activity. No stochasticity is observed within a variant-activity pair.

| Activity | Quantity Distribution |
|----------|----------------------|
| `/dm/cylindrical_drill` | Deterministic: 4 (WF_1106 only) |
| `/mm/drill` | Variant-dependent: 6 (WF_102, WF_1107), 4 (WF_108) |
| `/pm/punch_gill` | Deterministic: 8 (WF_104 only) |
| `/pm/punch_recesses` | Deterministic: 6 (WF_103 only) |
| `/pm/punch_ribbing` | Variant-dependent: 10 (WF_1107), 6 (WF_109) |

---

## 3. Failure Rates (Quality)

### 3.1 Overall Failure Summary

| Status Code | Count | Description |
|-------------|-------|-------------|
| 200 | 184 | Success |
| 418 | 7 | Precondition failure |
| 401 | 1 | Authentication failure |
| **Total** | **192** | |

**Overall failure rate: 8/192 = 4.2%**

### 3.2 Per-Activity Failure Rates

Only 3 activities exhibit failures:

| Activity | Total Attempts | Failures | Failure Rate | Status Codes | Resource |
|----------|---------------|----------|-------------|--------------|----------|
| `/vgr/pick_up_and_transport` | 55 | 5 | 9.1% | 418 (×5) | vgr_1 |
| `/hbw/store_empty_bucket` | 15 | 2 | 13.3% | 418 (×2) | hbw_2 |
| `/hbw/unload` | 17 | 1 | 5.9% | 401 (×1) | hbw_2 |
| All other activities | 105 | 0 | 0.0% | — | — |

### 3.3 Failure Detail

| event_id | Case | Activity | Resource | Status | Variant |
|----------|------|----------|----------|--------|---------|
| 2473 | WF_103_29 | /hbw/store_empty_bucket | hbw_2 | 418 | WF_103 |
| 2513 | WF_103_29 | /vgr/pick_up_and_transport | vgr_1 | 418 | WF_103 |
| 2536 | WF_104_20 | /vgr/pick_up_and_transport | vgr_1 | 418 | WF_104 |
| 2541 | WF_1106_21 | /vgr/pick_up_and_transport | vgr_1 | 418 | WF_1106 |
| 2575 | WF_105_22 | /hbw/store_empty_bucket | hbw_2 | 418 | WF_105 |
| 2587 | WF_109_15 | /vgr/pick_up_and_transport | vgr_1 | 418 | WF_109 |
| 2604 | WF_103_30 | /vgr/pick_up_and_transport | vgr_1 | 418 | WF_103 |
| 2645 | WF_108_18 | /hbw/unload | hbw_2 | 401 | WF_108 |

### 3.4 Modelling Approach

All failures are modelled as a **single unified retry mechanism** with per-activity Bernoulli probabilities:

| Activity | p(failure) | n (observations) |
|----------|-----------|-----------------|
| `/vgr/pick_up_and_transport` | 5/55 ≈ 0.091 | 55 |
| `/hbw/store_empty_bucket` | 2/15 ≈ 0.133 | 15 |
| `/hbw/unload` | 1/17 ≈ 0.059 | 17 |
| All other activities | 0.0 | — |

Failed operations retry (new event_id) and eventually succeed; the workpiece continues through the process. Failed attempts are excluded from service time estimation.

---

## 4. Other Activity Parameters

### 4.1 sorting_machine_ejection_position

- **Activity**: `/sm/sort` only
- **Observations**: 6 instances
- **Values**: {1, 2, 3} — each appearing exactly 2 times
- **Distribution**: Uniform over {1, 2, 3}
- **Modelling**: `DiscreteUniform({1, 2, 3})`

| Position | Count |
|----------|-------|
| 1 | 2 |
| 2 | 2 |
| 3 | 2 |

### 4.2 use_nfc

- **Observations**: 52 instances across 5 activities
- **Deterministic per activity**:

| Activity | use_nfc | Instances |
|----------|---------|-----------|
| `/hbw/get_empty_bucket` | true | 11 |
| `/hbw/store` | true | 3 |
| `/hbw/store_empty_bucket` | true | 15 |
| `/hbw/unload` | true | 17 |
| `/sm/sort` | false | 6 |

- **Modelling**: Constant per activity (no stochasticity)

### 4.3 temper_intensity

- **Activity**: `/ov/temper` only
- **Observations**: 5 instances
- **Value**: `ov_1_temper_high` (constant across all instances)
- **Modelling**: Deterministic constant

### 4.4 hbw_slot

- **Observations**: 46 instances across 4 HBW activities
- **Deterministic per activity**:

| Activity | hbw_slot | Instances |
|----------|----------|-----------|
| `/hbw/get_empty_bucket` | hbw_1_automatic_pos | 11 |
| `/hbw/store` | hbw_1_automatic_pos | 3 |
| `/hbw/store_empty_bucket` | hbw_2_automatic_pos | 15 |
| `/hbw/unload` | hbw_2_automatic_pos | 17 |

- **Modelling**: Constant per activity (no stochasticity)

### 4.5 burn_workpiece_size

- **Observations**: 19 instances across 3 activities
- **Context-dependent**:

| Activity | Values | Modelling |
|----------|--------|-----------|
| `/ov/burn` | regular, large, maxi, middle (categorical) | Variant-deterministic |
| `/mm/drill` | 30, 40 (numeric) | Variant-deterministic |
| `/dm/cylindrical_drill` | 50, 60 (numeric) | Variant-deterministic |

### 4.6 burn_workpiece_thickness

- **Activity**: `/ov/burn` only
- **Observations**: 13 instances
- **Values**: thin (WF_101, WF_102, WF_103, WF_104, WF_109), thick (WF_105, WF_108, WF_1106, WF_1107)
- **Modelling**: Variant-deterministic

---

## 5. Summary of Modelling Decisions

| Parameter | Type | Modelling |
|-----------|------|-----------|
| quantity | Variant-activity deterministic | Lookup table by (variant, activity) |
| failure | Per-activity Bernoulli | p(failure) per activity; unified retry |
| sorting_machine_ejection_position | Stochastic | DiscreteUniform({1, 2, 3}) |
| use_nfc | Activity deterministic | Constant per activity |
| temper_intensity | Constant | ov_1_temper_high |
| hbw_slot | Activity deterministic | Constant per activity |
| burn_workpiece_size | Variant-activity deterministic | Lookup table by (variant, activity) |
| burn_workpiece_thickness | Variant deterministic | Lookup table by variant |
