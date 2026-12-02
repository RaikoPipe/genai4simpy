# Quantities & Quality Report — fischertechnik_lab_A

Run dir: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_A/liberal-cuddly-mink`
Source: `work_files/eventlog_cleaned.parquet` (576 rows, 192 instances, 18 cases, 20 activities).
Per the confirmed extraction plan (§2.4, §2.5): quantities extracted; quality skipped (no quality columns exist).

## 1. Quantity

### 1.1 Where the parameter is populated

`quantity` (parsed from `parameters.parameter_quantity`) is populated on **33 lifecycle rows = 11 unique activity instances across 10 cases** (3 rows per instance: scheduled/start/complete, all carrying the same value; 0 instances with conflicting values). It appears **only on the 5 hole-making activities** — this is structural (the parameter belongs to these operations), not random missingness:

| Activity | Resource(s) | n (instances) |
|---|---|---|
| `/mm/drill` | mm_1, mm_2 | 4 |
| `/dm/cylindrical_drill` | dm_2 | 2 |
| `/pm/punch_recesses` | pm_1 | 2 |
| `/pm/punch_ribbing` | pm_1 | 2 |
| `/pm/punch_gill` | pm_1 | 1 |

### 1.2 Distribution — per activity (instance-level, n = 11)

| Activity | n | Values | Mean | Std (ddof=1) | Min | Median | Max |
|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 4, 4 | 4.0 | 0.0 | 4 | 4.0 | 4 |
| `/mm/drill` | 4 | 4, 6, 6, 6 | 5.5 | 1.0 | 4 | 6.0 | 6 |
| `/pm/punch_gill` | 1 | 8 | 8.0 | — | 8 | 8.0 | 8 |
| `/pm/punch_recesses` | 2 | 6, 6 | 6.0 | 0.0 | 6 | 6.0 | 6 |
| `/pm/punch_ribbing` | 2 | 6, 10 | 8.0 | 2.83 | 6 | 8.0 | 10 |
| **Overall** | **11** | — | **6.0** | **1.79** | **4** | **6.0** | **10** |

Value counts (overall): **4 → 3, 6 → 6, 8 → 1, 10 → 1**. All values are even integers in 4–10.

Outlier check (IQR, k=3): bounds [3.5, 7.5] flag the two 8/10 observations; these are genuine observations, not data defects, so **none removed** (per statistics policy).

### 1.3 Structure / modelling notes

- **Deterministic per variant × activity in the observed data:** every variant × activity cell has a single quantity value (WF_102 `/mm/drill` = 6, WF_108 `/mm/drill` = 4, WF_1107 `/mm/drill` = 6, WF_103 `/pm/punch_recesses` = 6, WF_104 `/pm/punch_gill` = 8, WF_109 `/pm/punch_ribbing` = 6, WF_1106 `/dm/cylindrical_drill` = 4, WF_1107 `/pm/punch_ribbing` = 10). The only within-activity variation is across variants (e.g., `/mm/drill`: 4 vs 6).
- Small samples (n = 1–4 per activity) → the distribution-fitting agent should treat these as empirical/discrete samples, not fit continuous families.
- `quantity` is a per-operation parameter (number of holes/features), not a case-level batch size: cases with multiple hole-making steps carry it on each such step independently.

### 1.4 `workpiece_size` (covariate only, no extraction)

Per the confirmed plan, `workpiece_size` (57 non-null) is **kept in the data as a potential covariate for burn-related durations; no separate extraction is performed**. Observed encodings by activity:

| Activity | Values |
|---|---|
| `/ov/burn` | categorical: regular, large, middle, maxi (deterministic per variant) |
| `/mm/drill` | numeric: 30, 40 |
| `/dm/cylindrical_drill` | numeric: 50, 60 |

The mixed categorical/numeric encodings (two size systems) are retained as-is; any burn-duration covariate analysis must handle the categorical scale at `/ov/burn` separately.

## 2. Quality — skipped

**No quality, defect, or scrap columns exist in the log** (verified against the full 21-column cleaned schema; the only outcome-related columns are `lifecycle:state` and `response_status_code`, which capture service success/failure, not product quality). There is therefore nothing to extract or model for quality/yield/scrap. The 8 failed attempts (7× HTTP 418, 1× HTTP 401) are service-level retry events, already handled under failure rates in the extraction plan — they are not quality defects.

## 3. Findings recorded in spec

All modelling-relevant findings above (population structure, per-activity distributions, variant-determinism, workpiece_size covariate status, quality absence) have been appended to the spec `assumptions` section.
