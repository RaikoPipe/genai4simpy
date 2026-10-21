# Durations & Processing Times Report — Phase 4a

**Phase:** 4a — Service Time and Failure Probability Extraction
**Source:** Cleaned event log (`eventlog_cleaned.parquet`)
**Excluded cases:** WF_104_21, WF_108_18, WF_109_16 (right-censored)
**Unit:** seconds

---

## 1 Methodology

- **Service time** = `operation_end_time` − `time:timestamp` on the `start` lifecycle row (excludes queueing delay).
- **Grouping:** Per activity name, with `/vgr/pick_up_and_transport` split by resource (vgr_1 vs vgr_2).
- **Failures included:** Failed instances and retries are included in service time estimation (they consume resource time).
- **Distribution fitting gate:** Parametric fits require N ≥ 30 and must pass moment/tail gate + bootstrap KS test. Below threshold: empirical quantiles (N ≥ 10) or triangular fallback (N < 10).
- **Failure probability:** `lifecycle:state = 'failure'` / total instances per activity.

---

## 2 Service Time Summary Table

| Activity | Resource(s) | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|----------|-------------|---|----------|---------|-----|---------|---------|--------------------------|-----------|
| `/dm/cylindrical_drill` | dm_2 | 2 | 23.99 | 2.86 | 0.12 | 21.97 | 26.02 | triang (fallback) | 0.000 |
| `/dm/lower` | dm_2 | 2 | 14.01 | 0.19 | 0.01 | 13.88 | 14.14 | triang (fallback) | 0.000 |
| `/hbw/get_empty_bucket` | hbw_1 | 11 | 37.06 | 5.04 | 0.14 | 30.80 | 48.59 | empirical_quantiles | 0.000 |
| `/hbw/store` | hbw_1 | 3 | 37.98 | 3.95 | 0.10 | 34.64 | 42.34 | triang (fallback) | 0.000 |
| `/hbw/store_empty_bucket` | hbw_2 | 12 | 39.17 | 7.55 | 0.18 | 32.64 | 65.14 | empirical_quantiles | **0.143** |
| `/hbw/unload` | hbw_2 | 14 | 39.35 | 11.06 | 0.30 | 0.02 | 52.25 | empirical_quantiles | 0.000 |
| `/hw/human_review` | hw_1 | 14 | 14.00 | 19.21 | 1.37 | 0.44 | 62.25 | empirical_quantiles | 0.000 |
| `/mm/deburr` | mm_1, mm_2 | 9 | 14.46 | 0.38 | 0.03 | 14.05 | 15.05 | triang (fallback) | 0.000 |
| `/mm/drill` | mm_1, mm_2 | 4 | 14.44 | 6.07 | 0.42 | 5.28 | 20.91 | triang (fallback) | 0.000 |
| `/mm/mill` | mm_1, mm_2 | 6 | 6.67 | 3.79 | 0.57 | 5.05 | 14.44 | triang (fallback) | 0.000 |
| `/mm/transport_from_to` | mm_2 | 2 | 12.87 | 0.39 | 0.03 | 12.59 | 13.14 | triang (fallback) | 0.000 |
| `/ov/burn` | ov_1, ov_2 | 12 | 29.58 | 5.67 | 0.19 | 21.42 | 41.78 | empirical_quantiles | 0.000 |
| `/ov/temper` | ov_1 | 5 | 51.54 | 0.06 | 0.00 | 51.45 | 51.61 | triang (fallback) | 0.000 |
| `/pm/punch_gill` | pm_1 | 1 | 27.48 | 0.00 | — | 27.48 | 27.48 | constant (fallback) | 0.000 |
| `/pm/punch_recesses` | pm_1 | 2 | 23.64 | 0.27 | 0.01 | 23.45 | 23.83 | triang (fallback) | 0.000 |
| `/pm/punch_ribbing` | pm_1 | 2 | 27.39 | 5.41 | 0.20 | 23.56 | 31.22 | triang (fallback) | 0.000 |
| `/sm/sort` | sm_1, sm_2 | 6 | 50.15 | 83.91 | 1.67 | 8.36 | 245.70 | triang (fallback) | 0.000 |
| `/sm/transport` | sm_1, sm_2 | 9 | 17.52 | 2.83 | 0.16 | 14.39 | 21.58 | triang (fallback) | 0.000 |
| `/vgr/pick_up_and_transport` | **vgr_1** | 37 | 40.20 | 16.21 | 0.40 | 13.11 | 88.38 | **triang (parametric)** | **0.135** |
| `/vgr/pick_up_and_transport` | **vgr_2** | 18 | 40.76 | 3.73 | 0.09 | 35.73 | 45.30 | empirical_quantiles | 0.000 |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | 14 | 27.38 | 1.40 | 0.05 | 25.91 | 29.24 | empirical_quantiles | 0.000 |

---

## 3 Failure Probabilities

| Activity | Failures | Total Attempts | Failure Probability |
|----------|----------|----------------|---------------------|
| `/vgr/pick_up_and_transport` (vgr_1) | 5 | 37 | **0.1351** |
| `/hbw/store_empty_bucket` | 2 | 14 | **0.1429** |
| `/hbw/unload` | 1 | 17 | **0.0588** |
| All other activities | 0 | — | 0.000 |

**Total failures across all activities:** 8 out of 192 attempts (4.2% overall).
- 7 failures are HTTP 418 (precondition not met)
- 1 failure is HTTP 401 (unauthorized)
- All failures are retried; retries appear as new activity instances.

---

## 4 Resource-Specific Split: `/vgr/pick_up_and_transport`

The extraction plan recommends splitting this activity by resource due to different transport distances and payloads between shop-floor halves.

| Metric | vgr_1 | vgr_2 |
|--------|-------|-------|
| N | 37 | 18 |
| Mean (s) | 40.20 | 40.76 |
| Std (s) | 16.21 | 3.73 |
| CV | 0.40 | 0.09 |
| Min (s) | 13.11 | 35.73 |
| Max (s) | 88.38 | 45.30 |
| Failures | 5 (13.5%) | 0 (0%) |
| Distribution | triang (parametric, passed KS) | empirical_quantiles |

**Key observation:** vgr_1 has much higher variability (CV=0.40 vs 0.09) and all failures occur on vgr_1. The means are similar (~40s) but the distributions are clearly different.

---

## 5 Low-Count Activities (≤6 instances) — Fallback Distributions

The following activities have insufficient data for reliable parametric fitting. Triangular or constant fallbacks are used:

| Activity | N | Fallback Type | Confidence |
|----------|---|---------------|------------|
| `/pm/punch_gill` | 1 | constant | **Very Low** |
| `/dm/cylindrical_drill` | 2 | triang | **Very Low** |
| `/dm/lower` | 2 | triang | **Very Low** |
| `/mm/transport_from_to` | 2 | triang | **Very Low** |
| `/pm/punch_recesses` | 2 | triang | **Very Low** |
| `/pm/punch_ribbing` | 2 | triang | **Very Low** |
| `/hbw/store` | 3 | triang | Low |
| `/mm/drill` | 4 | triang | Low |
| `/ov/temper` | 5 | triang | Low |
| `/mm/mill` | 6 | triang | Low |
| `/sm/sort` | 6 | triang | Low |

**Recommendation:** Validate these distributions against `planned_operation_time` nominal values from process documentation.

---

## 6 Flagged Outliers (Retained)

No outliers were removed. The following activities show notable variability that is retained as real process variation:

| Activity | Notable Observation |
|----------|-------------------|
| `/hw/human_review` | CV=1.37; range 0.44–62.25s. Highly skewed — most reviews are fast (~2-4s) with occasional long reviews. |
| `/sm/sort` | CV=1.67; range 8.36–245.70s. Two extreme values on sm_2 (8.36s and 245.70s) vs sm_1 values clustered around 10-14s. |
| `/hbw/unload` | One near-zero value (0.016s) — likely a data artifact but retained as no documented defect. |
| `/vgr/pick_up_and_transport` (vgr_1) | Range 13.11–88.38s. High variability reflects different transport routes and payloads. |

---

## 7 Distribution Fitting Results

### Parametric Fits (N ≥ 30, passed gate)

| Activity | Distribution | Params | KS p-value |
|----------|-------------|--------|------------|
| `/vgr/pick_up_and_transport` (vgr_1) | triang | c=0.102, loc=11.37, scale=81.23 | 0.22 (passed) |

### Empirical Quantiles (10 ≤ N < 30)

| Activity | N |
|----------|---|
| `/hbw/get_empty_bucket` | 11 |
| `/hbw/store_empty_bucket` | 12 |
| `/hbw/unload` | 14 |
| `/hw/human_review` | 14 |
| `/ov/burn` | 12 |
| `/vgr/pick_up_and_transport` (vgr_2) | 18 |
| `/wt/pick_up_and_transport` | 14 |

### Triangular Fallback (N < 10)

| Activity | N |
|----------|---|
| `/dm/cylindrical_drill` | 2 |
| `/dm/lower` | 2 |
| `/hbw/store` | 3 |
| `/mm/deburr` | 9 |
| `/mm/drill` | 4 |
| `/mm/mill` | 6 |
| `/mm/transport_from_to` | 2 |
| `/ov/temper` | 5 |
| `/pm/punch_recesses` | 2 |
| `/pm/punch_ribbing` | 2 |
| `/sm/sort` | 6 |
| `/sm/transport` | 9 |

### Constant Fallback (N = 1)

| Activity | N | Value (s) |
|----------|---|-----------|
| `/pm/punch_gill` | 1 | 27.48 |

---

## 8 Notes

1. All durations are in **seconds**.
2. The spec `activities` section has been updated with resource-specific entries for `/vgr/pick_up_and_transport` (vgr_1 and vgr_2 as separate entries).
3. Failure probabilities are modeled as Bernoulli trials per activity attempt.
4. No data-defect removals were performed; all flagged outliers are retained.
