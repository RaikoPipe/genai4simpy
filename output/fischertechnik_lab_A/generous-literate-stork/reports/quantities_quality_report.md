# Quantities & Quality Report — Fischertechnik Lab A

## 1. Scope

This report documents the extraction of quantity and quality parameters from the Fischertechnik Lab A event log. Five parameter columns contain non-null values across 192 activity instances (18 cases, 20 activities). Quality is captured through the lifecycle state (success/failure) and HTTP response status codes.

| Parameter | Non-null (all transitions) | Non-null (start only) | Activities |
|-----------|--------------------------|----------------------|------------|
| `quantity` | 33 | 11 | `/mm/drill`, `/dm/cylindrical_drill`, `/pm/*` |
| `workpiece_size` | 57 | 19 | `/ov/burn` (categorical), `/mm/drill`, `/dm/cylindrical_drill` (numeric) |
| `workpiece_thickness` | 39 | 13 | `/ov/burn` (categorical) |
| `temper_intensity` | 15 | 5 | `/ov/temper` |
| `sorting_machine_ejection_position` | 18 | 6 | `/sm/sort` |

---

## 2. Quantity Parameter

The `quantity` parameter represents the number of sub-operations (e.g., number of holes to drill, punches to make). It appears only at drilling and punching activities.

### 2.1 By Activity (n = 11 unique instances)

| Activity | n | Values | Mean | Std | Min | Max |
|----------|---|--------|------|-----|-----|-----|
| `/mm/drill` | 4 | {4, 6, 6, 6} | 5.5 | 1.0 | 4 | 6 |
| `/dm/cylindrical_drill` | 2 | {4, 4} | 4.0 | 0.0 | 4 | 4 |
| `/pm/punch_recesses` | 2 | {6, 6} | 6.0 | 0.0 | 6 | 6 |
| `/pm/punch_gill` | 1 | {8} | 8.0 | — | 8 | 8 |
| `/pm/punch_ribbing` | 2 | {6, 10} | 8.0 | 2.83 | 6 | 10 |

### 2.2 By Resource

| Resource | Activity | Values |
|----------|----------|--------|
| `mm_1` | `/mm/drill` | {6} |
| `mm_2` | `/mm/drill` | {4, 6, 6} |
| `dm_2` | `/dm/cylindrical_drill` | {4, 4} |
| `pm_1` | `/pm/punch_recesses` | {6, 6} |
| `pm_1` | `/pm/punch_gill` | {8} |
| `pm_1` | `/pm/punch_ribbing` | {6, 10} |

### 2.3 Modelling Notes

- **Drilling quantities**: `/mm/drill` varies between 4 and 6 (mostly 6). `/dm/cylindrical_drill` is constant at 4.
- **Punching quantities**: `/pm/punch_recesses` is constant at 6. `/pm/punch_gill` observed once at 8. `/pm/punch_ribbing` varies (6, 10).
- **Small samples**: Most activities have ≤ 2 observations. Treat quantities as variant-specific or activity-specific constants where possible.
- **No quantity parameter** at `/ov/burn`, `/ov/temper`, `/mm/mill`, `/mm/deburr`, `/wt/*`, `/sm/*`, `/vgr/*`, `/hbw/*`, `/hw/*`.

---

## 3. Workpiece Size Parameter

The `workpiece_size` parameter is **context-dependent**:

### 3.1 At `/ov/burn` — Categorical (n = 13)

At the burning step, `workpiece_size` is a categorical label that is **deterministic per variant**:

| Variant | Size | Thickness |
|---------|------|-----------|
| WF_101 | regular | thin |
| WF_102 | middle | thin |
| WF_103 | large | thin |
| WF_104 | maxi | thin |
| WF_105 | regular | thick |
| WF_108 | maxi | thick |
| WF_109 | regular | thin |
| WF_1106 | middle | thick |
| WF_1107 | large | thick |

**Size distribution across burn instances**: regular (5), large (3), maxi (3), middle (2).

**Thickness distribution**: thin (7), thick (6).

### 3.2 At Drill Steps — Numeric (n = 6)

At drilling activities, `workpiece_size` is a numeric value (drill diameter in mm):

| Activity | Variant | Values (mm) |
|----------|---------|-------------|
| `/mm/drill` | WF_102 | {30, 30} |
| `/mm/drill` | WF_108 | {30} |
| `/mm/drill` | WF_1107 | {40} |
| `/dm/cylindrical_drill` | WF_1106 | {60, 50} |

**Numeric summary**: mean = 40 mm, values ∈ {30, 40, 50, 60}.

### 3.3 Modelling Notes

- **Burn size is a variant lookup**, not a random variable. Model as a deterministic mapping from variant to size category.
- **Drill sizes** are numeric and vary by variant. Very small sample (n=6); treat as variant-specific constants.
- **Thickness** is also variant-deterministic at burn. Two categories: thin (7/13) and thick (6/13).

---

## 4. Temper Intensity

| Activity | n | Values | Distribution |
|----------|---|--------|-------------|
| `/ov/temper` | 5 | {ov_1_temper_high × 5} | Constant |

All 5 observed tempering instances use `ov_1_temper_high`. This is a single resource (`ov_1`) with a single intensity level.

**Modelling note**: Treat `temper_intensity` as a constant parameter. No variability observed.

---

## 5. Sorting Machine Ejection Position

| Activity | n | Values | Distribution |
|----------|---|--------|-------------|
| `/sm/sort` | 6 | {1, 1, 2, 2, 3, 3} | Uniform |

The ejection position is uniformly distributed over {1, 2, 3}, with exactly 2 observations per position.

**Modelling note**: Model as `DiscreteUniform({1, 2, 3})`. Consistent with the extraction plan assumption.

---

## 6. Quality Metrics

### 6.1 Overall Outcomes

| Outcome | Count | Percentage |
|---------|-------|------------|
| Success | 184 | 95.8% |
| Failure | 8 | 4.2% |
| **Total** | **192** | **100%** |

### 6.2 Failure Rates by Activity

| Activity | Total | Failed | Rate | Status Codes | Resource | Cases |
|----------|-------|--------|------|-------------|----------|-------|
| `/vgr/pick_up_and_transport` | 55 | 5 | 9.1% | 418 × 5 | vgr_1 | WF_103_29, WF_104_20, WF_1106_21, WF_109_15, WF_103_30 |
| `/hbw/store_empty_bucket` | 15 | 2 | 13.3% | 418 × 2 | hbw_2 | WF_103_29, WF_105_22 |
| `/hbw/unload` | 17 | 1 | 5.9% | 401 × 1 | hbw_2 | WF_108_18 |
| All other activities | 105 | 0 | 0.0% | — | — | — |

### 6.3 Failure Characteristics

- **HTTP 418 (I'm a teapot / precondition failure)**: 7 of 8 failures. All at `/vgr/pick_up_and_transport` (vgr_1) and `/hbw/store_empty_bucket` (hbw_2). These are precondition failures — the resource was not ready.
- **HTTP 401 (Unauthorized)**: 1 failure at `/hbw/unload` (hbw_2). Authentication/authorization failure.
- **All failures are retryable**: Each failed event is followed by a retry that eventually succeeds. No workpiece is lost due to failure.
- **No explicit scrap or yield loss**: Quality is binary (success/failure with retry). There is no partial quality degradation or scrap rate.

### 6.4 Modelling Notes

- Model failures as a **per-activity retry mechanism** with the observed rates.
- `/vgr/pick_up_and_transport` has the highest failure rate (9.1%), all on vgr_1. Consider whether this is resource-specific or activity-specific.
- `/hbw/store_empty_bucket` failures (13.3%) are all on hbw_2.
- Small sample sizes make per-activity failure rates uncertain. A pooled failure rate of ~4.2% may be more robust for simulation.

---

## 7. Summary of Parameter Distributions for Simulation

| Parameter | Type | Distribution | Source | n |
|-----------|------|-------------|--------|---|
| `burn_workpiece_size` | Categorical | Deterministic per variant (regular/middle/large/maxi) | Event log | 13 |
| `burn_workpiece_thickness` | Categorical | Deterministic per variant (thin/thick) | Event log | 13 |
| `drill_workpiece_size` | Numeric | Variant-specific: {30, 40} at /mm/drill, {50, 60} at /dm/cylindrical_drill | Event log | 6 |
| `quantity` (drill) | Integer | /mm/drill: {4,6}, /dm/cylindrical_drill: {4} | Event log | 6 |
| `quantity` (punch) | Integer | /pm/punch_recesses: {6}, /pm/punch_gill: {8}, /pm/punch_ribbing: {6,10} | Event log | 5 |
| `temper_intensity` | Categorical | Constant: ov_1_temper_high | Event log | 5 |
| `sorting_machine_ejection_position` | Discrete | Uniform({1, 2, 3}) | Event log | 6 |
| `failure_rate` (overall) | Probability | ~4.2% (8/192) | Event log | 192 |
| `failure_rate` (VGR transport) | Probability | ~9.1% (5/55) | Event log | 55 |
| `failure_rate` (HBW store_empty) | Probability | ~13.3% (2/15) | Event log | 15 |

---

## 8. Limitations

1. **Small sample sizes**: Most parameters have fewer than 10 observations. Distribution estimates have high uncertainty.
2. **Variant-dependent parameters**: `workpiece_size` and `workpiece_thickness` at burn are deterministic per variant, not random. This simplifies modelling but requires variant tracking.
3. **Quantity variability**: Only 11 unique instances with quantity data. Insufficient for robust distribution fitting; treat as activity/variant constants.
4. **Failure rates**: 8 total failures across 192 instances. Per-activity rates are based on very small counts (1-5 failures).
5. **No explicit quality columns**: Quality is inferred from lifecycle states. No measurement of partial defects, rework quality, or yield loss beyond binary success/failure.
