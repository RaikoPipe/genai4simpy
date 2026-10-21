# Extraction Plan Report — Fischertechnik Lab C

## 1. Overview

This plan specifies parameter extraction from the cleaned event log (1,137 rows × 11 columns; 379 activity instances across 37 workpieces, 9 variants, 21 activities, 15 resources) to produce simulation-ready distributions for service times and inter-arrival times.

**Goal:** Build a digital twin reflecting *actual observed behavior*, not planned/target values.

## 2. Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **YES** | Start/end timestamps exist for all 379 instances; extract actual service durations (start→complete) for all 21 activities |
| `inter-arrival-times-agent` | **YES** | Bursty arrival process (burst size ~3, gap ~419s); extract case-level arrival times and decompose into burst/gap structure |
| `quantities-quality-agent` | **NO** | No quantity or quality columns in cleaned data; `parameters` column was dropped (routing via process_model_id, not params) |
| `distribution-fitting-agent` | **YES** | Fit distributions to extracted service durations and inter-arrival times |

## 3. Service Time Extraction

### 3.1 Duration Definition

**Actual service duration** = `time:timestamp` on `start` row → `time:timestamp` on `complete` row (execution time on resource only, excludes queueing).

Do NOT use `planned_operation_time` (target duration) or `complete_service_time` (includes queueing). The digital twin must reflect actual processing behavior.

### 3.2 Grouping Strategy

Group by **activity name** (not activity × resource), because resources within a class are interchangeable:

| Activity | Resources Used | Grouping |
|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | Per activity (pool both) |
| `/hbw/unload` | hbw_1, hbw_2 | Per activity (pool both) |
| `/hbw/store_empty_bucket` | hbw_1, hbw_2 | Per activity (pool both) |
| `/ov/burn` | ov_1, ov_2 | Per activity (pool both) |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | Per activity (pool both) |
| `/mm/deburr` | mm_1, mm_2 | Per activity (pool both) |
| `/sm/transport` | sm_1, sm_2 | Per activity (pool both) |
| `/hbw/get_empty_bucket` | hbw_1, hbw_2 | Per activity (pool both) |
| `/sm/sort` | sm_1, sm_2 | Per activity (pool both) |
| `/hbw/store` | hbw_1, hbw_2 | Per activity (pool both) |
| `/mm/mill` | mm_1, mm_2 | Per activity (pool both) |
| `/ov/temper` | ov_1, ov_2 | Per activity (pool both) |
| `/mm/drill` | mm_1, mm_2 | Per activity (pool both) |
| `/hw/human_review` | hw_1 | Per activity (singleton) |
| `/dm/lower` | dm_2 | Per activity (singleton) |
| `/pm/punch_gill` | pm_1 | Per activity (singleton) |
| `/dm/drill` | dm_2 | Per activity (singleton) |
| `/mm/transport_from_to` | mm_1, mm_2 | Per activity (pool both) |
| `/pm/punch_recesses` | pm_1 | Per activity (singleton) |
| `/dm/cylindrical_drill` | dm_2 | Per activity (singleton) |
| `/pm/punch_ribbing` | pm_1 | Per activity (singleton) |

**Rationale:** Topology shows no resource-specific duration differences within a class. Pooling increases sample size for distribution fitting.

### 3.3 Key Duration Notes

- **`/ov/burn`:** Use actual observed mean (~31s), NOT planned (222s). The planned duration is a system target that does not reflect actual oven behavior. This is critical for digital twin fidelity.
- **`/hbw/unload` 0.03s outlier:** Known data error. Exclude this single observation from duration estimation.
- **Low-sample activities:** `/pm/punch_recesses` (6), `/dm/cylindrical_drill` (6), `/pm/punch_ribbing` (6) have very few observations. Distribution fitting should use conservative assumptions (e.g., fixed or narrow distributions) and flag these as low-confidence.

### 3.4 Cases to Exclude from Duration Estimation

| Exclusion | Count | Reason |
|---|---|---|
| Failure instances | 5 | `lifecycle:state = "failure"`; these represent aborted activities, not valid service times |
| `/hbw/unload` 0.03s outlier | 1 | Data error (near-zero duration) |
| Early-exit cases (24 workpieces) | — | **Do NOT exclude** their completed activities. Use all successfully completed activity instances from early-exit cases for duration estimation. Only exclude the activities that were never started. |

**Effective sample:** 379 − 5 failures − 1 outlier = 373 valid duration observations.

## 4. Inter-Arrival Time Extraction

### 4.1 Arrival Process Structure

The system has a **single global arrival stream** into `hbw` (one order entry point), which then splits into variant-specific process models. The 9 variants are interleaved draws from this single stream.

### 4.2 Extraction Method

1. Extract case-level arrival times from the first activity (`/hbw/unload`) `start` timestamp for each of the 37 cases.
2. Compute inter-arrival times between consecutive case arrivals.
3. Decompose into **burst/gap structure**:
   - **Burst IATs:** Times between cases within a burst (mean ~2.0s, burst size ~3)
   - **Gap IATs:** Times between bursts (mean ~419s, 12 bursts observed)
4. Fit separate distributions to burst IATs and gap IATs.

### 4.3 Variant Mix

Use observed variant proportions from the 37 cases as the variant selection probabilities for the arrival process. The spec already provides these (WF_1106: 16.2%, WF_102: 13.5%, etc.).

## 5. Distribution Fitting

### 5.1 Scope

Fit distributions to:
1. **Service durations** for all 21 activities (373 valid observations total)
2. **Burst IATs** (within-burst inter-arrival times)
3. **Gap IATs** (between-burst inter-arrival times)

### 5.2 Fitting Approach

- Use standard continuous distributions (exponential, lognormal, gamma, Weibull) for service times.
- For very low-sample activities (n ≤ 6), consider fixed durations or narrow distributions with high uncertainty flags.
- For burst IATs (small values ~2s), consider exponential or uniform.
- For gap IATs (~419s), consider exponential or lognormal.
- Report goodness-of-fit metrics (KS test, AIC/BIC) for all fitted distributions.

### 5.3 Special Cases

- **`/ov/burn`:** Fit to actual observed durations (~31s mean). Do not use planned duration.
- **`/hw/human_review`:** 51 instances, shared bottleneck. May show higher variance due to human variability.
- **Concurrent activities:** `/hbw/store_empty_bucket` overlaps with `/ov/burn` and `/vgr/pick_up_and_transport` in 81% of cases. Duration extraction should use actual start→complete times regardless of overlap (the overlap is a concurrency modeling concern, not a duration concern).

## 6. What Is NOT Extracted

| Parameter | Reason |
|---|---|
| Quantities (batch sizes, lot sizes) | No quantity columns in data; each case = 1 workpiece |
| Quality metrics (defect rates, rework triggers) | No quality columns; WF_104 rework is modeled as a probabilistic branch in the process model, not extracted from quality data |
| Resource-specific durations | Resources within a class are interchangeable; no evidence of duration differences |
| Planned durations | Digital twin uses actual observed behavior, not targets |
| Queueing times | Derived from service times + arrival process + control policies; not extracted directly |

## 7. Execution Order

1. **`durations-processing-times-agent`** — Extract all 373 valid service durations, grouped by activity name
2. **`inter-arrival-times-agent`** — Extract 37 case arrival times, compute IATs, decompose into burst/gap
3. **`distribution-fitting-agent`** — Fit distributions to all extracted durations and IATs

## 8. Risk and Uncertainty Notes

| Risk | Mitigation |
|---|---|
| Low sample sizes for 6 activities (n=6 each) | Flag as low-confidence; consider fixed durations or borrowing strength from similar activities |
| Only 13 complete cases for routing validation | Routing is already specified in the spec; duration extraction uses all 373 valid instances regardless of case completeness |
| Burst/gap decomposition with only 12 bursts | Small sample for gap IAT distribution; use conservative fitting and flag uncertainty |
| `/ov/burn` planned vs actual discrepancy (222s vs ~31s) | Explicitly use actual observed durations; document this as a key digital twin decision |
