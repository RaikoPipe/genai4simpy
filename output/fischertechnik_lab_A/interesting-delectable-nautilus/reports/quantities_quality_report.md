# Quantities & Quality Report — Fischertechnik Lab A

**Source:** `eventlog_cleaned.parquet` (576 rows, 20 columns, 192 activity instances, 18 cases)
**Excluded cases:** WF_104_21, WF_108_18, WF_109_16, WF_1107_17 (right-censored)
**Analysis scope:** 14 valid cases, 549 valid rows

---

## 1. Quantity Parameter

### 1.1 Summary

The `quantity` parameter is **NOT** universally 1. It is present for only **5 out of 20 activities** (33 rows out of 576). The remaining 15 activities have `quantity = NaN`, which is interpreted as a single workpiece (quantity = 1).

### 1.2 Activities with Explicit Quantity

| Activity | Quantity Values | Mean | Cases Observed | Variant(s) |
|---|---|---|---|---|
| `/mm/drill` | 4, 6 | 5.5 | WF_102_31, WF_102_32, WF_108_17, WF_1107_16 | WF_102, WF_108, WF_1107 |
| `/dm/cylindrical_drill` | 4 | 4.0 | WF_1106_21, WF_1106_22 | WF_1106 |
| `/pm/punch_recesses` | 6 | 6.0 | WF_103_29, WF_103_30 | WF_103 |
| `/pm/punch_gill` | 8 | 8.0 | WF_104_20 | WF_104 |
| `/pm/punch_ribbing` | 6, 10 | 8.0 | WF_109_15, WF_1107_16 | WF_109, WF_1107 |

### 1.3 Variant→Quantity Mapping

| Variant | /mm/drill | /dm/cylindrical_drill | /pm/punch_recesses | /pm/punch_gill | /pm/punch_ribbing |
|---|---|---|---|---|---|
| WF_102 | 6 | — | — | — | — |
| WF_103 | — | — | 6 | — | — |
| WF_104 | — | — | — | 8 | — |
| WF_108 | 4 | — | — | — | — |
| WF_109 | — | — | — | — | 6 |
| WF_1106 | — | 4 | — | — | — |
| WF_1107 | 6 | — | — | — | 10 |

**Interpretation:** Quantity represents the number of holes/punches to be made in a single workpiece. It is deterministic per variant-activity pair. For activities without an explicit quantity, the effective quantity is 1 (single operation per workpiece).

### 1.4 Activities without Quantity (effective quantity = 1)

All 15 remaining activities: `/vgr/pick_up_and_transport`, `/wt/pick_up_and_transport`, `/hbw/unload`, `/hbw/store_empty_bucket`, `/hbw/get_empty_bucket`, `/hbw/store`, `/ov/burn`, `/ov/temper`, `/mm/mill`, `/mm/deburr`, `/mm/transport_from_to`, `/sm/sort`, `/sm/transport`, `/dm/lower`, `/hw/human_review`.

---

## 2. Workpiece Size

### 2.1 At `/ov/burn` — Categorical (Deterministic per Variant)

The `workpiece_size` at the burn step is a **categorical** value that maps deterministically to the product variant:

| Variant | Workpiece Size | Cases Observed |
|---|---|---|
| WF_101 | `regular` | WF_101_30, WF_101_31 |
| WF_102 | `middle` | WF_102_32 |
| WF_103 | `large` | WF_103_29, WF_103_30 |
| WF_104 | `maxi` | WF_104_20 |
| WF_105 | `regular` | WF_105_21, WF_105_22 |
| WF_108 | `maxi` | WF_108_17 |
| WF_109 | `regular` | WF_109_15 |
| WF_1106 | `middle` | WF_1106_22 |
| WF_1107 | `large` | WF_1107_16 |

**Consistency check:** Every variant maps to exactly one size. No variant has multiple sizes. This is a **deterministic attribute** — no distribution fitting needed.

### 2.2 At Drill Steps — Numeric

#### `/mm/drill`

| Value | Cases | Variant(s) |
|---|---|---|
| 30 | WF_102_31, WF_102_32, WF_108_17 | WF_102, WF_108 |
| 40 | WF_1107_16 | WF_1107 |

- **Distribution:** 30 (n=9), 40 (n=3)
- **Mean:** 32.5, **Min:** 30, **Max:** 40
- **Interpretation:** Variant-dependent. WF_102 and WF_108 use size 30; WF_1107 uses size 40.

#### `/dm/cylindrical_drill`

| Value | Cases | Variant(s) |
|---|---|---|
| 50 | WF_1106_22 | WF_1106 |
| 60 | WF_1106_21 | WF_1106 |

- **Distribution:** 50 (n=3), 60 (n=3)
- **Mean:** 55.0, **Min:** 50, **Max:** 60
- **Interpretation:** Per-case variation within the same variant (WF_1106). This is NOT deterministic per variant — two different cases of WF_1106 have different sizes (50 vs 60). This may represent a per-order specification rather than a variant attribute.

#### `/dm/lower`

No `workpiece_size` parameter present (all NaN). This activity does not take a size parameter.

### 2.3 Workpiece Thickness (Bonus Finding)

The `workpiece_thickness` parameter is present only at `/ov/burn` and is deterministic per variant:

| Variant | Thickness | Cases |
|---|---|---|
| WF_101 | `thin` | WF_101_30, WF_101_31 |
| WF_102 | `thin` | WF_102_32 |
| WF_103 | `thin` | WF_103_29, WF_103_30 |
| WF_104 | `thin` | WF_104_20 |
| WF_105 | `thick` | WF_105_21, WF_105_22 |
| WF_108 | `thick` | WF_108_17 |
| WF_109 | `thin` | WF_109_15 |
| WF_1106 | `thick` | WF_1106_22 |
| WF_1107 | `thick` | WF_1107_16 |

- **thin:** WF_101, WF_102, WF_103, WF_104, WF_109 (5 variants)
- **thick:** WF_105, WF_108, WF_1106, WF_1107 (4 variants)

---

## 3. Sorting Machine Ejection Position

### 3.1 Distribution

The `sorting_machine_ejection_position` is present only for the `/sm/sort` activity (18 rows = 6 cases × 3 lifecycle transitions).

| Position | Count | Proportion |
|---|---|---|
| 1 | 6 | 33.3% |
| 2 | 6 | 33.3% |
| 3 | 6 | 33.3% |

### 3.2 Uniformity Test

- **Chi-square statistic:** 0.0000
- **p-value:** 1.0000
- **Conclusion:** Perfectly uniform over {1, 2, 3}. Cannot reject the null hypothesis of uniformity.

### 3.3 Per-Case Positions

| Case | Position |
|---|---|
| WF_101_30 | 1 |
| WF_101_31 | 3 |
| WF_104_20 | 2 |
| WF_105_21 | 2 |
| WF_105_22 | 3 |
| WF_108_17 | 1 |

Each case has a single ejection position (consistent across all 3 lifecycle transitions for that case). The position is **not** variant-deterministic (WF_105 has both position 2 and 3 across its two cases).

### 3.4 Coverage Note

Only 6 of 14 valid cases have ejection positions. The remaining 8 cases (WF_102_31, WF_102_32, WF_103_29, WF_103_30, WF_109_15, WF_1106_21, WF_1106_22, WF_1107_16) do not pass through `/sm/sort` — they follow routing paths that skip the sorting machine.

---

## 4. Failure Rates

### 4.1 Overview

**8 total failures** across all 18 cases (7 in valid cases, 1 in censored case WF_108_18).

| Failure Code | Count | Meaning |
|---|---|---|
| 418 | 7 | Precondition failed (I'm a teapot) |
| 401 | 1 | Authentication error |

### 4.2 Failures by Activity

| Activity | Failures | Total Attempts | Failure Rate | Resource(s) | Code(s) |
|---|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | 5 | 55 | **9.1%** | vgr_1 | 418 |
| `/hbw/store_empty_bucket` | 2 | 15 | **13.3%** | hbw_2 | 418 |
| `/hbw/unload` | 1 | 17 | **5.9%** | hbw_2 | 401 |
| All other activities | 0 | — | 0.0% | — | — |

### 4.3 Failure Cases

| Case | Activity | Resource | Code | Variant | Retried? |
|---|---|---|---|---|---|
| WF_103_29 | /hbw/store_empty_bucket | hbw_2 | 418 | WF_103 | No (process continued) |
| WF_103_29 | /vgr/pick_up_and_transport | vgr_1 | 418 | WF_103 | No (final transport) |
| WF_104_20 | /vgr/pick_up_and_transport | vgr_1 | 418 | WF_104 | No (final transport) |
| WF_1106_21 | /vgr/pick_up_and_transport | vgr_1 | 418 | WF_1106 | No (final transport) |
| WF_105_22 | /hbw/store_empty_bucket | hbw_2 | 418 | WF_105 | No (process continued) |
| WF_109_15 | /vgr/pick_up_and_transport | vgr_1 | 418 | WF_109 | No (final transport) |
| WF_103_30 | /vgr/pick_up_and_transport | vgr_1 | 418 | WF_103 | No (final transport) |
| WF_108_18* | /hbw/unload | hbw_2 | 401 | WF_108 | No (censored case) |

*\*WF_108_18 is a censored case; the failure is the last observed event.*

### 4.4 Key Observations

1. **No retries observed:** Failed instances do NOT have a subsequent retry with a new `identifier:id`. The process either continues to the next activity (for `/hbw/store_empty_bucket` failures) or terminates (for `/vgr/pick_up_and_transport` failures at the end of a case).

2. **VGR failures are terminal:** All 5 VGR failures occur at the last transport attempt for their respective cases. The workpiece appears to be stuck or the transport to the final destination fails.

3. **HBW failures are non-blocking:** The 2 `/hbw/store_empty_bucket` failures do not prevent the case from continuing. The process proceeds to the next activity (oven burn).

4. **All failures on line 2 resources:** Every failure occurs on `vgr_1` or `hbw_2` — no failures on line 1 resources.

5. **Low statistical power:** With only 8 failures across 192 activity instances (4.2% overall), per-activity rates are indicative but not statistically robust.

---

## 5. Simulation Modeling Recommendations

### 5.1 Quantity

- Model quantity as a **variant-activity attribute** (deterministic lookup table), not a random variable.
- For activities without explicit quantity, use quantity = 1.
- The 5 activities with explicit quantities are all machining operations (drilling, punching) where quantity represents the number of holes/features.

### 5.2 Workpiece Size

- At `/ov/burn`: Use the **variant→size lookup table** (deterministic). No distribution needed.
- At `/mm/drill`: Use the **variant→size lookup** (30 for WF_102/WF_108, 40 for WF_1107).
- At `/dm/cylindrical_drill`: Size varies per case even within the same variant (50 vs 60 for WF_1106). Consider modeling as a **per-order attribute** or uniform over {50, 60} for WF_1106.
- At `/dm/lower`: No size parameter needed.

### 5.3 Workpiece Thickness

- Deterministic per variant (thin/thick). Use variant lookup table.

### 5.4 Sorting Machine Ejection Position

- Model as **DiscreteUniform({1, 2, 3})**. Perfectly uniform in observed data (χ² = 0, p = 1.0).

### 5.5 Failure Rates

- Model failures as **Bernoulli trials** at each activity attempt:
  - `/vgr/pick_up_and_transport`: p ≈ 0.091 (5/55)
  - `/hbw/store_empty_bucket`: p ≈ 0.133 (2/15)
  - `/hbw/unload`: p ≈ 0.059 (1/17)
  - All other activities: p = 0 (no observed failures)
- On failure, the activity instance terminates (no automatic retry in observed data). The process either continues to the next step or the case ends.
- **Caution:** Low sample sizes make these rates indicative. Consider sensitivity analysis.

---

## 6. Data Quality Notes

| Issue | Severity | Impact |
|---|---|---|
| Quantity only present for 5/20 activities | Low | Other activities default to quantity=1 |
| /dm/cylindrical_drill size varies within variant | Medium | Not deterministic per variant; may need per-order attribute |
| Only 6/14 cases have ejection positions | Low | Consistent with routing (not all variants use sorting machine) |
| 8 failures total (low n) | Medium | Per-activity failure rates have wide confidence intervals |
| No retries observed after failures | Low | Contradicts "retryable" assumption; failures are terminal |
| All failures on line 2 resources | Medium | May indicate resource-specific reliability issues |
