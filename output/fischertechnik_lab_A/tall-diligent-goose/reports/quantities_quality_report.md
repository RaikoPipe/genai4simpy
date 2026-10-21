# Quantities & Quality Report — Fischertechnik Lab A

## 1. Scope

| Property | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` |
| Activity instances analysed | 192 (start lifecycle rows) |
| Cases | 18 |
| Variants | 9 |

---

## 2. Quantity Parameter

The `quantity` column is present for **5 out of 20 activities**. The remaining 15 activities have no explicit quantity parameter (implicit quantity = 1).

### 2.1 Activities with Explicit Quantity

| Activity | Variant | Quantity | Observations | Deterministic? |
|---|---|---|---|---|
| `/mm/drill` | WF_102 | 6 | 2 cases | ✅ Yes |
| `/mm/drill` | WF_108 | 4 | 1 case | ✅ Yes |
| `/mm/drill` | WF_1107 | 6 | 1 case | ✅ Yes |
| `/dm/cylindrical_drill` | WF_1106 | 4 | 2 cases | ✅ Yes |
| `/pm/punch_recesses` | WF_103 | 6 | 2 cases | ✅ Yes |
| `/pm/punch_gill` | WF_104 | 8 | 1 case | ✅ Yes |
| `/pm/punch_ribbing` | WF_109 | 6 | 1 case | ✅ Yes |
| `/pm/punch_ribbing` | WF_1107 | 10 | 1 case | ✅ Yes |

**Finding:** Quantity is **deterministic per variant** for all 5 activities that carry an explicit quantity. No intra-variant variation observed.

### 2.2 Activities without Quantity (implicit = 1)

The following 15 activities have no quantity parameter:

`/dm/lower`, `/hbw/get_empty_bucket`, `/hbw/store`, `/hbw/store_empty_bucket`, `/hbw/unload`, `/hw/human_review`, `/mm/deburr`, `/mm/mill`, `/mm/transport_from_to`, `/ov/burn`, `/ov/temper`, `/sm/sort`, `/sm/transport`, `/vgr/pick_up_and_transport`, `/wt/pick_up_and_transport`

**Modelling recommendation:** Treat quantity as deterministic = 1 for these activities.

---

## 3. Workpiece Size (`burn_workpiece_size`)

### 3.1 At `/ov/burn` — Categorical Lookup (Variant → Size)

| Variant | Size | Observations |
|---|---|---|
| WF_101 | regular | 3 cases |
| WF_102 | middle | 2 cases |
| WF_103 | large | 3 cases |
| WF_104 | maxi | 2 cases |
| WF_105 | regular | 3 cases |
| WF_108 | maxi | 1 case |
| WF_109 | regular | 2 cases |
| WF_1106 | middle | 2 cases |
| WF_1107 | large | 1 case |

**Finding:** Size is **deterministic per variant** at `/ov/burn`. No intra-variant variation. Model as a lookup table.

### 3.2 At Drill Steps — Numeric Parameter

| Activity | Variant | Size (mm) | Observations | Deterministic? |
|---|---|---|---|---|
| `/mm/drill` | WF_102 | 30 | 2 cases | ✅ Yes |
| `/mm/drill` | WF_108 | 30 | 1 case | ✅ Yes |
| `/mm/drill` | WF_1107 | 40 | 1 case | ✅ Yes |
| `/dm/cylindrical_drill` | WF_1106 | 50, 60 | 2 cases | ⚠️ **Varies** |

**Finding:** Drill sizes are deterministic per variant for `/mm/drill`. However, `/dm/cylindrical_drill` for WF_1106 shows **intra-variant variation**: case WF_1106_21 has size 60, case WF_1106_22 has size 50. This requires clarification — it may reflect a sub-variant, a data anomaly, or a configurable parameter.

---

## 4. Workpiece Thickness (`burn_workpiece_thickness`)

Thickness is only set at `/ov/burn` and is **deterministic per variant**:

| Variant | Thickness | Observations |
|---|---|---|
| WF_101 | thin | 3 cases |
| WF_102 | thin | 2 cases |
| WF_103 | thin | 3 cases |
| WF_104 | thin | 2 cases |
| WF_105 | thick | 3 cases |
| WF_108 | thick | 1 case |
| WF_109 | thin | 2 cases |
| WF_1106 | thick | 2 cases |
| WF_1107 | thick | 1 case |

**Finding:** 5 variants are thin (WF_101, WF_102, WF_103, WF_104, WF_109), 4 variants are thick (WF_105, WF_108, WF_1106, WF_1107). No intra-variant variation. Model as a deterministic lookup.

---

## 5. Quality (Success/Failure)

Quality is binary — no explicit quality measurement columns beyond the lifecycle state.

| Metric | Value |
|---|---|
| Total activity instances | 192 |
| Successful | 184 (95.8%) |
| Failed | 8 (4.2%) |
| HTTP 418 (precondition failed) | 7 |
| HTTP 401 (auth error) | 1 |

**Finding:** Failures are retryable — the workpiece re-attempts the operation and eventually succeeds. Failure rates should be modelled per-activity (see failure rates extraction). No separate quality attribute beyond success/failure.

---

## 6. Summary of Modelling Decisions

| Parameter | Nature | Modelling Approach |
|---|---|---|
| `quantity` (5 activities) | Deterministic per variant | Lookup table: (activity, variant) → quantity |
| `quantity` (15 activities) | Implicit = 1 | Constant |
| `workpiece_size` at `/ov/burn` | Deterministic per variant | Lookup table: variant → size (categorical) |
| `workpiece_size` at `/mm/drill` | Deterministic per variant | Lookup table: variant → size (numeric) |
| `workpiece_size` at `/dm/cylindrical_drill` | ⚠️ Intra-variant variation (WF_1106: 50 vs 60) | **Requires clarification** |
| `workpiece_thickness` | Deterministic per variant | Lookup table: variant → thickness (thin/thick) |
| Quality | Binary success/failure | Modeled via per-activity failure rates (retryable) |

---

## 7. Flags for Modelling Stage

1. **WF_1106 cylindrical drill size variation**: Two cases of the same variant (WF_1106) have different drill sizes (50 vs 60). This could indicate a sub-variant, a configurable parameter, or a data quality issue. Needs clarification before finalizing the model.
2. **Small sample sizes**: Some variant-activity combinations have only 1 observation (e.g., WF_108 at `/mm/drill`, WF_1107 at `/mm/drill`). Deterministic assumptions are based on limited data.
3. **Failure rate sparsity**: Only 8 failures across 192 instances. Per-activity failure rates will be unreliable with current sample size.
