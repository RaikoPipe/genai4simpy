# Durations & Processing Times Report

**Generated for:** Phase 4 — Service Time Parameter Extraction
**Data source:** `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases)
**Excluded cases:** WF_104_21, WF_108_18, WF_109_16 (right-censored)
**Excluded instances:** Failed activity instances (lifecycle:state='failure')
**Service time definition:** `operation_end_time` − `time:timestamp` on the `start` row of each activity instance
**Unit:** seconds

---

## 1. Methodology

- **Service time** = `operation_end_time` − `time:timestamp` on the `start` lifecycle row.
- **Filtering:** Only `lifecycle:state = 'success'` rows used. Failed instances excluded.
- **Right-censored cases excluded:** WF_104_21, WF_108_18, WF_109_16.
- **Early-exit cases included:** Their completed activities have valid service times.
- **Grouping:** By activity × resource where machines differ by shop floor (see Section 3).
- **Distribution fitting:** Parametric fits attempted for N ≥ 30 with moment/tail gate + bootstrap KS test. Smaller samples use empirical quantiles (N ≥ 10) or triangular fallback (N < 10).

---

## 2. Service Time Summary Table

All durations in **seconds**.

### 2.1 Single-Resource Activities (not split)

| Activity | Resource | N | Mean | Std | CV | Min | Max | Recommended Distribution | Failure p |
|----------|----------|---|------|-----|----|-----|-----|--------------------------|-----------|
| /dm/cylindrical_drill | dm_2 | 2 | 23.99 | 2.86 | 0.12 | 21.97 | 26.02 | triang(21.97, 23.99, 26.02) | 0.00 |
| /dm/lower | dm_2 | 2 | 14.01 | 0.19 | 0.01 | 13.88 | 14.14 | triang(13.88, 14.01, 14.14) | 0.00 |
| /hbw/get_empty_bucket | hbw_1 | 11 | 37.06 | 5.04 | 0.14 | 30.80 | 48.59 | empirical_quantiles | 0.00 |
| /hbw/store | hbw_1 | 3 | 37.98 | 3.95 | 0.10 | 34.64 | 42.34 | triang(34.64, 36.97, 42.34) | 0.00 |
| /hbw/store_empty_bucket | hbw_2 | 12 | 39.17 | 3.90 | 0.10 | 32.64 | 44.87 | empirical_quantiles | **0.14** |
| /hbw/unload | hbw_2 | 14 | 39.35 | 6.22 | 0.16 | 32.74 | 52.25 | empirical_quantiles | 0.00 |
| /hw/human_review | hw_1 | 14 | 14.00 | 19.21 | 1.37 | 0.44 | 62.25 | empirical_quantiles | 0.00 |
| /mm/transport_from_to | mm_2 | 2 | 12.87 | 0.39 | 0.03 | 12.59 | 13.14 | triang(12.59, 12.87, 13.14) | 0.00 |
| /ov/temper | ov_1 | 5 | 51.54 | 0.06 | 0.00 | 51.45 | 51.61 | triang(51.45, 51.55, 51.61) | 0.00 |
| /pm/punch_gill | pm_1 | 1 | 27.48 | 0.00 | — | 27.48 | 27.48 | constant(27.48) | 0.00 |
| /pm/punch_recesses | pm_1 | 2 | 23.64 | 0.27 | 0.01 | 23.45 | 23.83 | triang(23.45, 23.64, 23.83) | 0.00 |
| /pm/punch_ribbing | pm_1 | 2 | 27.39 | 5.41 | 0.20 | 23.56 | 31.22 | triang(23.56, 27.39, 31.22) | 0.00 |

### 2.2 Resource-Split Activities

#### /vgr/pick_up_and_transport

| Resource | N | Mean | Std | CV | Min | Max | Recommended Distribution | Failure p |
|----------|---|------|-----|----|-----|-----|--------------------------|-----------|
| vgr_1 | 32 | 42.64 | 15.81 | 0.37 | 13.11 | 88.38 | **norm(μ=42.64, σ=15.56)** | **0.14** |
| vgr_2 | 17 | 41.00 | 3.70 | 0.09 | 35.73 | 45.30 | empirical_quantiles | 0.00 |

**Note:** vgr_1 has much higher variability (CV=0.37) than vgr_2 (CV=0.09). vgr_1 is the only activity×resource group with N≥30 and passed the bootstrap KS test (p=0.17).

#### /ov/burn

| Resource | N | Mean | Std | CV | Min | Max | Recommended Distribution | Failure p |
|----------|---|------|-----|----|-----|-----|--------------------------|-----------|
| ov_1 | 8 | 27.20 | 5.67 | 0.21 | 21.42 | 36.67 | triang(21.42, 26.52, 36.67) | 0.00 |
| ov_2 | 4 | 34.35 | 6.41 | 0.19 | 26.89 | 41.78 | triang(26.89, 34.35, 41.78) | 0.00 |

**Note:** ov_2 mean (34.35s) is ~26% higher than ov_1 (27.20s), though samples are small.

#### /mm/mill

| Resource | N | Mean | Std | CV | Min | Max | Recommended Distribution | Failure p |
|----------|---|------|-----|----|-----|-----|--------------------------|-----------|
| mm_1 | 5 | 5.12 | 0.10 | 0.02 | 5.05 | 5.28 | triang(5.05, 5.08, 5.28) | 0.00 |
| mm_2 | 1 | 14.44 | 0.00 | — | 14.44 | 14.44 | constant(14.44) | 0.00 |

**Note:** mm_1 is ~3× faster than mm_2. mm_2 has only 1 observation — constant used.

#### /mm/deburr

| Resource | N | Mean | Std | CV | Min | Max | Recommended Distribution | Failure p |
|----------|---|------|-----|----|-----|-----|--------------------------|-----------|
| mm_1 | 8 | 14.49 | 0.38 | 0.03 | 14.05 | 15.05 | triang(14.05, 14.42, 15.05) | 0.00 |
| mm_2 | 1 | 14.24 | 0.00 | — | 14.24 | 14.24 | constant(14.24) | 0.00 |

**Note:** Similar means despite different resources. mm_2 has only 1 observation.

#### /mm/drill

| Resource | N | Mean | Std | CV | Min | Max | Recommended Distribution | Failure p |
|----------|---|------|-----|----|-----|-----|--------------------------|-----------|
| mm_1 | 1 | 20.91 | 0.00 | — | 20.91 | 20.91 | constant(20.91) | 0.00 |
| mm_2 | 3 | 12.29 | 6.07 | 0.49 | 5.28 | 16.06 | triang(5.28, 15.52, 16.06) | 0.00 |

**Note:** mm_1 has only 1 observation (20.91s). mm_2 shows high variability (CV=0.49) with a low outlier at 5.28s — kept as real variability.

#### /sm/sort

| Resource | N | Mean | Std | CV | Min | Max | Recommended Distribution | Failure p |
|----------|---|------|-----|----|-----|-----|--------------------------|-----------|
| sm_1 | 4 | 11.70 | 2.28 | 0.20 | 8.58 | 13.95 | triang(8.58, 12.14, 13.95) | 0.00 |
| sm_2 | 2 | 127.03 | 167.82 | 1.32 | 8.36 | 245.70 | triang(8.36, 127.03, 245.70) | 0.00 |

**FLAGGED:** sm_2 has extreme variability — one observation at 8.36s and another at 245.70s. This is kept as observed data (not removed). The mean of 127.03s is heavily influenced by the 245.70s observation. This may indicate a data quality issue or genuine process variability (e.g., different sort complexity).

#### /sm/transport

| Resource | N | Mean | Std | CV | Min | Max | Recommended Distribution | Failure p |
|----------|---|------|-----|----|-----|-----|--------------------------|-----------|
| sm_1 | 5 | 19.92 | 1.41 | 0.07 | 18.25 | 21.58 | triang(18.25, 19.41, 21.58) | 0.00 |
| sm_2 | 4 | 14.53 | 0.13 | 0.01 | 14.39 | 14.66 | triang(14.39, 14.54, 14.66) | 0.00 |

**Note:** sm_2 is ~28% faster than sm_1. Both show low variability.

#### /wt/pick_up_and_transport

| Resource | N | Mean | Std | CV | Min | Max | Recommended Distribution | Failure p |
|----------|---|------|-----|----|-----|-----|--------------------------|-----------|
| wt_1 | 8 | 26.09 | 0.18 | 0.01 | 25.91 | 26.37 | triang(25.91, 26.05, 26.37) | 0.00 |
| wt_2 | 6 | 29.09 | 0.16 | 0.01 | 28.88 | 29.24 | triang(28.88, 29.15, 29.24) | 0.00 |

**Note:** wt_2 is ~12% slower than wt_1. Both show very low variability (CV < 0.01).

---

## 3. Grouping Rationale

### Split by resource (different shop floor machines):
- **/vgr/pick_up_and_transport:** vgr_1 vs vgr_2 — different transport distances and variability
- **/ov/burn:** ov_1 vs ov_2 — different burn times observed
- **/mm/mill:** mm_1 vs mm_2 — mm_1 is ~3× faster than mm_2
- **/mm/deburr:** mm_1 vs mm_2 — similar means but different machines
- **/mm/drill:** mm_1 vs mm_2 — different machines
- **/sm/sort:** sm_1 vs sm_2 — extreme difference in observed times
- **/sm/transport:** sm_1 vs sm_2 — sm_2 is ~28% faster
- **/wt/pick_up_and_transport:** wt_1 vs wt_2 — wt_2 is ~12% slower

### Not split (single resource):
- /hbw/unload (always hbw_2), /hbw/store (always hbw_1)
- /hbw/store_empty_bucket (always hbw_2), /hbw/get_empty_bucket (always hbw_1)
- /ov/temper (always ov_1)
- /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing (always pm_1)
- /dm/lower, /dm/cylindrical_drill (always dm_2)
- /hw/human_review (always hw_1)
- /mm/transport_from_to (always mm_2)

---

## 4. Failure Probabilities

| Activity | Resource | Attempts | Failures | Failure p |
|----------|----------|----------|----------|-----------|
| /hbw/store_empty_bucket | hbw_2 | 14 | 2 | 14.29% |
| /vgr/pick_up_and_transport | vgr_1 | 37 | 5 | 13.51% |

All other activity×resource groups had 0 failures among success observations.

---

## 5. Distribution Fitting Summary

| Distribution Type | Count | Activities |
|-------------------|-------|------------|
| norm (parametric, passed KS) | 1 | /vgr/pick_up_and_transport on vgr_1 (N=32) |
| empirical_quantiles | 5 | /hbw/get_empty_bucket, /hbw/store_empty_bucket, /hbw/unload, /hw/human_review, /vgr/pick_up_and_transport on vgr_2 |
| triang (fallback, N<10) | 18 | Most activities with 2-8 observations |
| constant (N=1) | 4 | /mm/mill on mm_2, /mm/deburr on mm_2, /mm/drill on mm_1, /pm/punch_gill |

---

## 6. Data Quality Flags

### 6.1 Flagged Outliers (KEPT — not removed)

| Activity | Resource | Value (s) | Reason |
|----------|----------|-----------|--------|
| /sm/sort | sm_2 | 245.70 | Extreme value (N=2, other value=8.36). Kept as genuine variability. |
| /hw/human_review | hw_1 | 62.25 | High value in right-skewed distribution (median=3.75). Kept as genuine variability. |
| /mm/drill | mm_2 | 5.28 | Low value (mean=12.29, other values 15.52, 16.06). Kept as genuine variability. |

### 6.2 Very Small Samples (N ≤ 2)

| Activity | Resource | N | Concern |
|----------|----------|---|---------|
| /mm/mill | mm_2 | 1 | Constant used; may not represent true distribution |
| /mm/deburr | mm_2 | 1 | Constant used; may not represent true distribution |
| /mm/drill | mm_1 | 1 | Constant used; may not represent true distribution |
| /pm/punch_gill | pm_1 | 1 | Constant used; may not represent true distribution |
| /dm/cylindrical_drill | dm_2 | 2 | Triangular fallback |
| /dm/lower | dm_2 | 2 | Triangular fallback |
| /mm/transport_from_to | mm_2 | 2 | Triangular fallback |
| /pm/punch_recesses | pm_1 | 2 | Triangular fallback |
| /pm/punch_ribbing | pm_1 | 2 | Triangular fallback |
| /sm/sort | sm_2 | 2 | Triangular fallback with extreme spread |

---

## 7. Key Observations

1. **Most activities are very stable** (CV < 0.05): /ov/temper (CV=0.001), /wt/pick_up_and_transport (CV<0.01), /mm/deburr on mm_1 (CV=0.03), /sm/transport on sm_2 (CV=0.01).
2. **High variability activities:** /hw/human_review (CV=1.37, right-skewed), /sm/sort on sm_2 (CV=1.32, extreme spread), /vgr/pick_up_and_transport on vgr_1 (CV=0.37).
3. **Resource differences matter:** /mm/mill on mm_1 (5.12s) vs mm_2 (14.44s) — 3× difference. /sm/sort on sm_1 (11.70s) vs sm_2 (127.03s) — 11× difference (though N=2 for sm_2).
4. **Failure rates are low overall** but notable for /hbw/store_empty_bucket (14.29%) and /vgr/pick_up_and_transport on vgr_1 (13.51%).
5. **Only one parametric fit passed** the full validation gate: /vgr/pick_up_and_transport on vgr_1 (normal distribution, N=32, KS p=0.17).
