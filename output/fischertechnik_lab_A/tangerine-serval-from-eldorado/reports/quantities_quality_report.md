# Quantities & Quality Report — Fischertechnik Lab Manufacturing Simulation

## 1. Overview

This report documents the extraction of quantity and quality parameters from the cleaned event log (576 rows, 192 activity instances, 18 cases, 9 variants). Parameters were parsed from the `parameters` column (Python dict string encoding) and analyzed for deterministic vs. stochastic behavior.

**Key finding:** All extracted parameters are **deterministic** (lookup-table or constant). No stochastic distributions are required for quantities or quality. No explicit quality, yield, or scrap indicators exist in the log.

---

## 2. `quantity` (33 non-null values)

**Role:** Batch quantity for machining operations (number of holes/features produced per activity).

**Activities with quantity parameter:**

| Activity | Variant(s) | Quantity | Observations |
|----------|-----------|----------|-------------|
| `/mm/drill` | WF_102 | 6 | 6 |
| `/mm/drill` | WF_108 | 4 | 3 |
| `/mm/drill` | WF_1107 | 6 | 3 |
| `/dm/cylindrical_drill` | WF_1106 | 4 | 6 |
| `/pm/punch_recesses` | WF_103 | 6 | 6 |
| `/pm/punch_gill` | WF_104 | 8 | 3 |
| `/pm/punch_ribbing` | WF_109 | 6 | 3 |
| `/pm/punch_ribbing` | WF_1107 | 10 | 3 |

**Global value distribution:** 6 (n=18), 4 (n=9), 8 (n=3), 10 (n=3).

**Modelling recommendation:** Deterministic lookup by (variant, activity). Not a stochastic parameter.

---

## 3. `burn_workpiece_size` (57 non-null values)

### 3.1 At `/ov/burn` (39 values) — Categorical, Deterministic per Variant

| Variant | Size | Observations |
|---------|------|-------------|
| WF_101 | regular | 6 |
| WF_102 | middle | 3 |
| WF_103 | large | 6 |
| WF_104 | maxi | 6 |
| WF_105 | regular | 6 |
| WF_108 | maxi | 3 |
| WF_109 | regular | 3 |
| WF_1106 | middle | 3 |
| WF_1107 | large | 3 |

Each variant maps to exactly one size. **Modelling:** Deterministic lookup table (variant → size).

### 3.2 At Drill Activities (18 values) — Numeric, Mostly Deterministic

| Activity | Variant | Size(s) | Observations |
|----------|---------|---------|-------------|
| `/mm/drill` | WF_102 | 30 | 6 |
| `/mm/drill` | WF_108 | 30 | 3 |
| `/mm/drill` | WF_1107 | 40 | 3 |
| `/dm/cylindrical_drill` | WF_1106 | 50, 60 | 3 each |

**Note:** WF_1106 at `/dm/cylindrical_drill` shows two values (50 and 60, 3 observations each). This may reflect two sub-operations or a data artifact. Requires modelling-stage clarification. All other variant-activity pairs are deterministic.

**Modelling recommendation:** Deterministic lookup by (variant, activity), with a flag for WF_1106 cylindrical_drill ambiguity.

---

## 4. `burn_workpiece_thickness` (39 non-null values)

Present exclusively at `/ov/burn`. Two categorical values: `thin` and `thick`.

| Variant | Thickness | Observations |
|---------|-----------|-------------|
| WF_101 | thin | 6 |
| WF_102 | thin | 3 |
| WF_103 | thin | 6 |
| WF_104 | thin | 6 |
| WF_105 | thick | 6 |
| WF_108 | thick | 3 |
| WF_109 | thin | 3 |
| WF_1106 | thick | 3 |
| WF_1107 | thick | 3 |

Each variant maps to exactly one thickness. **Modelling:** Deterministic lookup table (variant → thickness).

---

## 5. `sorting_machine_ejection_position` (18 values)

Present exclusively at `/sm/sort`. Values: {1, 2, 3}, each appearing exactly 6 times (uniform distribution).

| Variant | Positions Observed | Observations |
|---------|-------------------|-------------|
| WF_101 | {1, 3} | 3 each |
| WF_104 | {2} | 3 |
| WF_105 | {2, 3} | 3 each |
| WF_108 | {1} | 3 |

**Modelling recommendation:** Stochastic — discrete uniform over {1, 2, 3}. Already recorded in spec assumptions.

---

## 6. `temper_intensity` (15 values)

Present exclusively at `/ov/temper`. All 15 observations have the value `ov_1_temper_high`.

| Variant | Intensity | Observations |
|---------|-----------|-------------|
| WF_101 | ov_1_temper_high | 6 |
| WF_103 | ov_1_temper_high | 6 |
| WF_109 | ov_1_temper_high | 3 |

**Modelling recommendation:** Deterministic constant (`ov_1_temper_high`). No variation observed.

---

## 7. `use_nfc` (156 values)

Binary flag (`true`/`false`). **Activity-dependent, not variant-dependent:**

| Activity | Value | Observations |
|----------|-------|-------------|
| `/hbw/unload` | true | 51 |
| `/hbw/store_empty_bucket` | true | 45 |
| `/hbw/get_empty_bucket` | true | 33 |
| `/hbw/store` | true | 9 |
| `/sm/sort` | false | 18 |

All `false` values occur exclusively at `/sm/sort` (n=18). All hbw activities are `true` (n=138). The pattern is perfectly determined by activity, not by variant.

**Modelling recommendation:** Deterministic by activity. NFC is used for warehouse operations (true) and not used for sorting (false).

---

## 8. Quality, Yield, and Scrap

**No explicit quality, yield, or scrap parameters exist in the event log.**

- All 18 cases complete successfully (after retries for 8 failed attempts).
- No defect, reject, or scrap indicators were found in parsed parameters.
- The `lifecycle:state` column distinguishes `success` (184) from `failure` (8), but failures are retryable and do not result in workpiece loss.
- No early exits or abandoned cases were detected.

**Modelling recommendation:** No quality/yield/scrap modelling required. All workpieces pass through the system.

---

## 9. Summary Table

| Parameter | Non-null | Type | Behaviour | Modelling Approach |
|-----------|----------|------|-----------|-------------------|
| `quantity` | 33 | Integer | Deterministic per (variant, activity) | Lookup table |
| `burn_workpiece_size` | 57 | Categorical/Numeric | Deterministic per (variant, activity) | Lookup table |
| `burn_workpiece_thickness` | 39 | Categorical | Deterministic per variant | Lookup table |
| `sorting_machine_ejection_position` | 18 | Integer {1,2,3} | Stochastic, uniform | Discrete uniform |
| `temper_intensity` | 15 | Categorical | Constant | Fixed value |
| `use_nfc` | 156 | Boolean | Deterministic per activity | Activity-based rule |

---

## 10. Flags for Modelling Stage

| Flag | Description |
|------|-------------|
| WF_1106 cylindrical_drill size | Two values (50, 60) observed; may need clarification on whether this is a single activity with variable input or two sub-operations |
| No quality data | Absence of scrap/yield metrics means quality cannot be modelled; assume 100% yield |
| Small sample sizes | All parameters derived from only 18 cases (2 per variant); deterministic patterns may not generalise |
