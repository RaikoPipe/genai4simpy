# Quantities & Quality Report — Fischertechnik Lab A

## 1. Scope

This report documents the extraction of quantity and quality parameters from the cleaned event log (`eventlog_cleaned.parquet`, 576 rows, 192 activity instances, 18 cases). The focus is on parameters that affect processing times or are required as simulation inputs: `workpiece_size`, `sorting_machine_ejection_position`, `quantity`, `workpiece_thickness`, `temper_intensity`, and `use_nfc`.

---

## 2. `workpiece_size` at `/ov/burn` (Categorical)

### 2.1 Values by Variant

`workpiece_size` at the burn step is **deterministic per variant** (categorical). Each variant consistently uses the same size across all observed instances:

| Variant | workpiece_size | Observations |
|---------|---------------|--------------|
| WF_101  | regular       | 2            |
| WF_102  | middle        | 1            |
| WF_103  | large         | 2            |
| WF_104  | maxi          | 2            |
| WF_105  | regular       | 2            |
| WF_108  | maxi          | 1            |
| WF_109  | regular       | 1            |
| WF_1106 | middle        | 1            |
| WF_1107 | large         | 1            |

**Total observations: 13** (across 9 variants)

### 2.2 Burn Duration by Size Category

| Size    | N  | Mean (s) | Std (s) | Min (s) | Max (s) |
|---------|----|----------|---------|---------|---------|
| regular | 5  | 24.49    | 3.32    | 21.44   | 28.73   |
| middle  | 2  | 30.13    | 3.49    | 27.67   | 32.60   |
| large   | 3  | 35.44    | 4.40    | 32.82   | 40.52   |
| maxi    | 3  | 39.51    | 3.08    | 37.73   | 43.07   |

### 2.3 Correlation Analysis

Mapping sizes to ordinal ranks (regular=1, middle=2, large=3, maxi=4):

- **Pearson r = 0.899, p < 0.001**
- **Spearman ρ = 0.906, p < 0.001**

Burn duration **strongly correlates** with workpiece size rank. Larger workpieces take longer to burn. This is expected physically (more material to cut) and should be reflected in the simulation model.

### 2.4 Modelling Recommendation

Model `workpiece_size` at `/ov/burn` as a **deterministic variant parameter** (not a distribution). The size-to-duration relationship is captured by the per-activity duration distribution for `/ov/burn`, which already pools across sizes. If finer granularity is needed, consider stratifying burn durations by size category.

---

## 3. `workpiece_size` at Drill Steps (Numeric)

### 3.1 Values by Activity

At drill activities (`/mm/drill`, `/dm/cylindrical_drill`), `workpiece_size` is **numeric** (interpreted as a dimension in mm):

| Variant | Activity | workpiece_size | Duration (s) |
|---------|----------|---------------|-------------|
| WF_102  | /mm/drill | 30            | 17.21       |
| WF_102  | /mm/drill | 30            | 17.73       |
| WF_108  | /mm/drill | 30            | 6.15        |
| WF_1107 | /mm/drill | 40            | 22.06       |
| WF_1106 | /dm/cylindrical_drill | 50 | 23.71 |
| WF_1106 | /dm/cylindrical_drill | 60 | 27.07 |

**Total observations: 6**

### 3.2 Correlation with Duration

- **Pearson r = 0.796, p = 0.058** (marginal significance)
- **Spearman ρ = 0.941, p = 0.005** (strong significance)

Drill duration **strongly correlates** with workpiece size (monotonically increasing). The Spearman correlation is very high (0.94), indicating a consistent monotonic relationship despite the small sample.

### 3.3 Modelling Recommendation

With only 6 observations across 2 different drill activities, it is not advisable to stratify drill durations by workpiece size. Instead:

1. Model `workpiece_size` at drill steps as a **deterministic variant parameter** (30 for WF_102, 40 for WF_1107, 50/60 for WF_1106).
2. Use the pooled drill duration distribution, which already captures the size-dependent variability.
3. Flag for revisit: if simulation results show drill as a bottleneck, consider size-stratified drill durations.

---

## 4. `sorting_machine_ejection_position`

### 4.1 Observed Values

| Position | Count |
|----------|-------|
| 1        | 2     |
| 2        | 2     |
| 3        | 2     |

**Total observations: 6** (across 4 variants: WF_101, WF_104, WF_105, WF_108)

### 4.2 Uniformity Test

Chi-square test for uniformity over {1, 2, 3}:

- **χ² = 0.000, p = 1.000**

The observed distribution is **perfectly uniform** — exactly 2 observations per position. This confirms the specification that ejection position is stochastic and uniformly distributed over {1, 2, 3}.

### 4.3 Modelling Recommendation

Model `sorting_machine_ejection_position` as a **discrete uniform random variable** over {1, 2, 3}. No distribution fitting needed.

---

## 5. `quantity` Parameter

### 5.1 Values by Variant/Activity

The `quantity` parameter appears at drill and punch activities:

| Variant | Activity | quantity | Observations |
|---------|----------|---------|-------------|
| WF_102  | /mm/drill | 6       | 2           |
| WF_103  | /pm/punch_recesses | 6 | 2      |
| WF_104  | /pm/punch_gill | 8    | 1           |
| WF_108  | /mm/drill | 4       | 1           |
| WF_109  | /pm/punch_ribbing | 6  | 1         |
| WF_1106 | /dm/cylindrical_drill | 4 | 2    |
| WF_1107 | /mm/drill | 6       | 1           |
| WF_1107 | /pm/punch_ribbing | 10 | 1      |

**Total observations: 11**

### 5.2 Modelling Recommendation

`quantity` is **deterministic per variant/activity combination**. Model as a fixed parameter in the simulation. No distribution fitting needed.

---

## 6. `workpiece_thickness` at `/ov/burn`

### 6.1 Values by Variant

| Variant | Thickness | Observations |
|---------|-----------|-------------|
| WF_101  | thin      | 2           |
| WF_102  | thin      | 1           |
| WF_103  | thin      | 2           |
| WF_104  | thin      | 2           |
| WF_105  | thick     | 2           |
| WF_108  | thick     | 1           |
| WF_109  | thin      | 1           |
| WF_1106 | thick     | 1           |
| WF_1107 | thick     | 1           |

**Total observations: 13**

- **thin**: 8 observations (WF_101, WF_102, WF_103, WF_104, WF_109)
- **thick**: 5 observations (WF_105, WF_108, WF_1106, WF_1107)

### 6.2 Modelling Recommendation

`workpiece_thickness` is **deterministic per variant**. Model as a fixed variant parameter. Its potential effect on burn duration is already captured in the per-activity duration distribution.

---

## 7. `temper_intensity`

### 7.1 Observed Values

All 5 temper instances use the same value:

| temper_intensity | Count |
|-----------------|-------|
| ov_1_temper_high | 5    |

### 7.2 Modelling Recommendation

Only one value observed. Model as a **constant parameter** (`ov_1_temper_high`). No variability to capture.

---

## 8. `use_nfc`

### 8.1 Observed Values

| use_nfc | Count | Activities |
|---------|-------|-----------|
| true    | 46    | All /hbw/* activities |
| false   | 6     | All /sm/sort activities |

### 8.2 Modelling Recommendation

`use_nfc` is **deterministic per activity type**: `true` for all HBW activities, `false` for all SM sort activities. Model as a fixed activity-level parameter.

---

## 9. `hbw_slot`

### 9.1 Observed Values

| hbw_slot | Count | Activities |
|----------|-------|-----------|
| hbw_2_automatic_pos | 32 | /hbw/unload, /hbw/store_empty_bucket |
| hbw_1_automatic_pos | 14 | /hbw/get_empty_bucket, /hbw/store |

### 9.2 Modelling Recommendation

`hbw_slot` is **deterministic per activity type**: `hbw_2_automatic_pos` for unload/store_empty_bucket, `hbw_1_automatic_pos` for get_empty_bucket/store. Model as a fixed activity-level parameter.

---

## 10. Summary Table

| Parameter | Type | Values | Modelling Approach |
|-----------|------|--------|-------------------|
| workpiece_size (burn) | Categorical | regular, middle, large, maxi | Deterministic per variant |
| workpiece_size (drill) | Numeric | 30, 40, 50, 60 | Deterministic per variant |
| sorting_machine_ejection_position | Categorical | {1, 2, 3} | Discrete uniform |
| quantity | Numeric | 4, 6, 8, 10 | Deterministic per variant/activity |
| workpiece_thickness | Categorical | thin, thick | Deterministic per variant |
| temper_intensity | Categorical | ov_1_temper_high | Constant |
| use_nfc | Boolean | true, false | Deterministic per activity type |
| hbw_slot | Categorical | hbw_1/2_automatic_pos | Deterministic per activity type |

---

## 11. Key Findings for Simulation

1. **Size-dependent burn times**: Burn duration increases monotonically with workpiece size (Spearman ρ = 0.91, p < 0.001). This is physically expected and already captured in the pooled burn duration distribution.

2. **Size-dependent drill times**: Drill duration increases with workpiece size (Spearman ρ = 0.94, p = 0.005). With only 6 observations, stratification is not recommended but should be flagged for revisit.

3. **Uniform ejection positions**: Sorting machine ejection position is perfectly uniform over {1, 2, 3} (χ² = 0, p = 1.0).

4. **No quality/yield metrics**: The dataset contains no explicit quality indicators (defect rates, scrap rates, rework flags). The 8 failures (4.2% failure rate) are captured separately in the failure rates analysis.

5. **All quantity parameters are deterministic**: No stochastic quantity parameters were found. All are fixed per variant or activity type.
