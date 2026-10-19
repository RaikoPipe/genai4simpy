# Extraction Plan Report — Fischertechnik Lab A

## 1. Overview

This plan specifies which parameters to extract from the cleaned event log (`eventlog_cleaned.parquet`, 576 rows / 192 activity instances / 18 cases) and how to group, filter, and fit them for simulation input.

**Excluded cases** (right-censored, incomplete interior): `WF_104_21`, `WF_108_18`, `WF_109_16`, `WF_1107_17` — excluded from all parameter estimation.

**Failure handling**: 8 failures (codes 418/401) are treated as a unified retry mechanism. Failed attempts are excluded from duration estimation but used for per-activity failure rate estimation. Retries appear as new `identifier:id` values repeating the same activity.

---

## 2. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **YES** | Service times computable from `operation_end_time` − `time:timestamp` (start row). 20 distinct activities require per-activity duration estimation. |
| `inter-arrival-times-agent` | **YES** | Bursty arrival pattern (7 bursts, first burst = 8 cases). Requires two-phase extraction: initial burst + steady-state. |
| `quantities-quality-agent` | **YES** | `quantity` column exists; `workpiece_size` is context-dependent (categorical at burn, numeric at drill); `sorting_machine_ejection_position` needs verification. |
| `distribution-fitting-agent` | **YES** | All extracted durations and IATs require distribution fitting. Sparse data (many activities <5 observations) makes this critical. |

---

## 3. Processing Times Extraction

### 3.1 Computation

**Service time** = `operation_end_time` (start row) − `time:timestamp` (start row)

This measures pure processing duration, excluding queueing delay.

### 3.2 Grouping Strategy

Group by **activity**, with resource-level splitting only where the topology shows resource-specific behavior:

| Activity | Grouping | Rationale |
|---|---|---|
| `/vgr/pick_up_and_transport` | **Split by resource**: `vgr_1` vs `vgr_2` | vgr_2 performs first transport from hbw_2 (different distance); vgr_1 performs all internal transports. Different transport profiles. |
| `/ov/burn` | Pool ov_1 + ov_2 | Same activity on identical hardware (both ovens). |
| `/mm/mill` | Pool mm_1 + mm_2 | Same activity on identical milling machines. |
| `/mm/drill` | Pool mm_1 + mm_2 | Same activity on identical milling machines. |
| `/mm/deburr` | Pool mm_1 + mm_2 | Same activity on identical milling machines. |
| `/sm/sort` | Pool sm_1 + sm_2 | Same activity on identical sorting machines. |
| `/sm/transport` | Pool sm_1 + sm_2 | Same activity on identical sorting machines. |
| `/wt/pick_up_and_transport` | Pool wt_1 + wt_2 | Same activity on identical washing stations. |
| `/dm/lower` | dm_2 only | Single resource. |
| `/dm/cylindrical_drill` | dm_2 only | Single resource. |
| `/hbw/unload` | hbw_2 only | Single resource. |
| `/hbw/store_empty_bucket` | Pool hbw_1 + hbw_2 | Same activity on identical warehouses. |
| `/hbw/get_empty_bucket` | hbw_1 only | Single resource. |
| `/hbw/store` | hbw_1 only | Single resource. |
| `/ov/temper` | ov_1 only | Single resource. |
| `/hw/human_review` | hw_1 only | Single resource. |
| `/mm/transport_from_to` | mm_2 only | Single resource. |
| `/pm/punch_recesses` | pm_1 only | Single resource. |
| `/pm/punch_gill` | pm_1 only | Single resource. |
| `/pm/punch_ribbing` | pm_1 only | Single resource. |

**Never pool across different activities.** Machine pairs are pooled only when performing the same `concept:name`.

### 3.3 Filtering

- **Exclude** 4 censored cases: `WF_104_21`, `WF_108_18`, `WF_109_16`, `WF_1107_17`.
- **Exclude** failed attempts (lifecycle:state = "failure") from duration estimation. These 8 failures are used only for failure rate estimation.
- **Include** retry attempts (new `identifier:id` for same activity) as valid observations — they represent completed processing.

### 3.4 Sparse Data Handling

With only 18 cases (14 usable after exclusions) and 20 activities, many activities will have ≤5 observations. The distribution-fitting agent must:
- Use non-parametric or empirical CDFs where sample size is too small for parametric fitting.
- Flag activities with <3 observations for manual review at modeling stage.
- Consider pooling across variants only when the activity is variant-independent (e.g., `/hbw/unload`, `/vgr/pick_up_and_transport`).

---

## 4. Inter-Arrival Times Extraction

### 4.1 Two-Phase Model

Arrivals follow a **bursty pattern** with two distinct phases:

**Phase 1 — Initial Burst (first 8 cases):**
- Near-simultaneous arrivals within seconds of each other.
- Extract intra-burst IATs (expected: very short, <10 s).
- This burst represents system startup / batch loading.

**Phase 2 — Steady-State (remaining 10 cases):**
- 6 subsequent bursts with sizes [1, 1, 2, 2, 3, 1].
- Extract inter-burst gaps (expected: long, ~300–400 s).
- Extract intra-burst IATs within each subsequent burst.

### 4.2 Extraction Method

1. Identify all `scheduled` lifecycle events (case arrivals).
2. Sort by `time:timestamp`.
3. Separate first 8 cases (initial burst) from remaining 10.
4. For Phase 1: extract IATs between consecutive cases within the burst.
5. For Phase 2: identify burst boundaries (gaps > threshold, e.g., 60 s), extract inter-burst gaps and intra-burst IATs.
6. Report: burst sizes, inter-burst gap distribution, intra-burst IAT distribution.

### 4.3 Filtering

- **Exclude** 4 censored cases from arrival time analysis.
- Use only `scheduled` transition timestamps (not `start` or `complete`).

---

## 5. Quantities and Quality Extraction

### 5.1 Quantity

- Column: `quantity` (parsed from `parameters`, numeric).
- Extract per activity to check if batch sizes vary by activity or variant.
- Expected: mostly 1 (single workpiece processing), but verify.

### 5.2 Workpiece Size (Context-Dependent)

`workpiece_size` has mixed semantics by activity:

| Activity Context | Type | Values | Handling |
|---|---|---|---|
| `/ov/burn` | **Categorical** | `regular`, `large`, `maxi`, `middle` | Deterministic per variant. Extract variant→size mapping. |
| Drill steps (`/mm/drill`, `/dm/lower`, `/dm/cylindrical_drill`) | **Numeric** | `30`, `40`, `50`, `60` | Numeric parameter. Extract distribution per activity. |
| Other activities | Mixed | Both types may appear | Extract as-is; flag for modeling review. |

### 5.3 Sorting Machine Ejection Position

- Column: `sorting_machine_ejection_position` (numeric: 1, 2, 3).
- Expected: Uniform over {1, 2, 3} per context file.
- Extract and verify uniformity with chi-square or empirical check.

### 5.4 Failure Rates

- Extract per-activity failure counts from 8 failures (codes 418/401).
- Compute failure rate = failures / total attempts per activity.
- Treat 418 and 401 as a single failure category (unified retry mechanism).

---

## 6. Distribution Fitting

### 6.1 Scope

Fit distributions to:
1. **Service times** per activity group (Section 3.2).
2. **Inter-arrival times**: intra-burst IATs and inter-burst gaps.
3. **Waiting times** (optional, for validation): per resource class.

### 6.2 Candidate Distributions

Given sparse data, prioritize:
- **Exponential** for IATs (memoryless, common for arrivals).
- **Normal/Lognormal** for processing times (bounded below at 0).
- **Uniform** for categorical parameters (ejection position).
- **Empirical CDF** when n < 5 (non-parametric fallback).

### 6.3 Fitting Constraints

- All processing times must be positive (use truncated distributions if needed).
- IATs must be non-negative.
- Flag poor fits (KS test p < 0.05) for manual review.
- For activities with <3 observations, report raw values only and defer fitting to modeling stage.

---

## 7. Execution Order

1. **durations-processing-times-agent**: Extract service times per activity group, excluding censored cases and failures.
2. **inter-arrival-times-agent**: Extract two-phase arrival pattern (burst + steady-state).
3. **quantities-quality-agent**: Extract quantity, workpiece_size (by context), ejection position, and failure rates.
4. **distribution-fitting-agent**: Fit distributions to all extracted parameters; flag sparse/poor-fit cases.

---

## 8. Known Risks and Revisit Items

| Risk | Mitigation | Revisit Stage |
|---|---|---|
| Very sparse data per activity (many <5 obs) | Use empirical CDFs; flag for review | Modeling |
| VGR transport times pooled by resource, not by route | Single distribution per vgr_1/vgr_2; flag for revisit | Modeling |
| workpiece_size semantics vary by activity | Separate extraction by activity context | Modeling |
| Burst threshold (60 s) for Phase 2 is heuristic | Validate with gap distribution histogram | Modeling |
| Failure rates estimated from 8 events total | Low statistical power; treat as indicative | Validation |
