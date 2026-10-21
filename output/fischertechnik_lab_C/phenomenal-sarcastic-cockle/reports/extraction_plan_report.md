# Extraction Plan Report — Fischertechnik Lab C

## 1. Scope

Extract stochastic parameters from `eventlog_cleaned.parquet` (37 cases, 379 activity instances, 9 variants) to populate the simulation model. This plan covers service times, arrival process, and distribution fitting. Quality/quantity metrics are excluded (no relevant columns).

## 2. Parameter Extraction Strategy

### 2.1 Service Times (Processing Times)

**Source**: `start` lifecycle rows only. Compute actual service duration as `operation_end_time − time:timestamp` on rows where `lifecycle:transition = "start"`.

**Grouping strategy**: Per activity, with per-activity×resource splits where the topology shows distinct machines:

| Activity | Resource(s) | Grouping | Rationale |
|---|---|---|---|
| `/hbw/unload` | hbw_2 | Per activity | Single resource |
| `/hbw/store_empty_bucket` | hbw_2 | Per activity | Single resource |
| `/hbw/get_empty_bucket` | hbw_1 | Per activity | Single resource |
| `/hbw/store` | hbw_1 | Per activity | Single resource |
| `/ov/burn` | ov_1, ov_2 | Per activity×resource | Different machines (Line 1 vs Line 2) |
| `/ov/temper` | ov_1 | Per activity | Single resource |
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | Per activity×resource | Different transport distances |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | Per activity×resource | Different lines |
| `/mm/mill` | mm_1 | Per activity | Single resource |
| `/mm/drill` | mm_2 | Per activity | Single resource |
| `/mm/deburr` | mm_1, mm_2 | Per activity×resource | Different lines |
| `/mm/transport_from_to` | mm_1, mm_2 | Per activity×resource | Different lines |
| `/sm/sort` | sm_1, sm_2 | Per activity×resource | Different lines |
| `/sm/transport` | sm_1, sm_2 | Per activity×resource | Different lines |
| `/pm/punch_gill` | pm_1 | Per activity | Single resource |
| `/pm/punch_recesses` | pm_1 | Per activity | Single resource |
| `/pm/punch_ribbing` | pm_1 | Per activity | Single resource |
| `/dm/lower` | dm_2 | Per activity | Single resource |
| `/dm/drill` | dm_2 | Per activity | Single resource |
| `/dm/cylindrical_drill` | dm_2 | Per activity | Single resource |
| `/hw/human_review` | hw_1 | Per activity | Single resource |

**Outlier handling**:
- `/hbw/unload` 0.03s observation: exclude as data error (physically impossible unload time)
- `/ov/burn`: use observed mean (~31s), not planned duration (222s). The planned duration is a target, not actual behavior. Digital twin must reflect actual processing times.

**Failure instances**: 5 failed activity instances (1.3%) retain `complete` transitions. Include their service times if `operation_end_time` is valid; flag for review if durations are anomalous.

### 2.2 Arrival Process

**Model**: Two-regime bursty arrival process (not Poisson).

**Extraction**:
1. **Gap process** (between bursts): Extract inter-burst intervals from the 12 observed bursts. Fit a distribution to the ~419s mean gap.
2. **Burst size**: Extract burst sizes (mean 3.1, range observed). Fit a discrete distribution.
3. **Within-burst IAT**: Extract inter-arrival times within bursts (mean 2.0s, median 1.1s). Fit a distribution.
4. **Variant mix**: Use all-case proportions (9 variants) as the variant selection probabilities at each arrival.

**Burst detection**: Use the topology report's burst boundaries (12 bursts identified via gap analysis). A new burst starts when the gap between consecutive arrivals exceeds a threshold (e.g., >100s, well above within-burst IAT of ~2s).

### 2.3 Quality/Quantity Statistics

**Decision**: SKIP. No quality or quantity columns exist in the cleaned dataset. The `lifecycle:state` column captures success/failure outcomes, which are already encoded in the topology report's early exit probabilities and variant routings. No additional quality metrics (defect rates, measurements, yields) are available for extraction.

## 3. Cases to Exclude / Censoring

| Case Type | Count | Action |
|---|---|---|
| Complete cases | 13 | Include all activity instances for service time extraction |
| Early-exit cases (real) | 24 | Include all completed activity instances; exclude incomplete trailing activities |
| Right-censored | 0 | N/A |
| Left-censored | 0 | N/A |

**Key principle**: Early exits are real process terminations (scrap, quality rejection, abandonment), not window truncation. Extract service times from all *completed* activity instances across all 37 cases. Do not use early-exit cases for routing or variant-mix estimation (use complete cases only for those).

**WF_104 special case**: No complete cases exist. Extract service times from the 3 partial WF_104 cases for activities that have `complete` transitions. Do not use WF_104 for routing validation or variant probability estimation.

## 4. Distribution Fitting

**Scope**: Fit probability distributions to:
1. Service times per activity (or activity×resource where specified)
2. Gap inter-arrival times (between bursts)
3. Within-burst inter-arrival times
4. Burst sizes (discrete)

**Candidate distributions**: Exponential, lognormal, gamma, Weibull, normal (for service times); geometric/Poisson (for burst sizes). Use goodness-of-fit tests (KS, AD) to select the best fit.

**Minimum sample size**: Flag activities with <5 observations as "insufficient data" and recommend using the planned duration or a fixed mean as fallback.

## 5. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | ✅ YES | Extract service times for 21 activities (with resource splits). Source: `start` rows, `operation_end_time − time:timestamp`. Handle `/ov/burn` observed mean override and `/hbw/unload` outlier exclusion. |
| `inter-arrival-times-agent` | ✅ YES | Extract bursty arrival process: gap IATs, within-burst IATs, burst sizes. Source: `scheduled` transitions of `/hbw/unload` (first activity). |
| `quantities-quality-agent` | ❌ NO | No quality/quantity columns in cleaned data. Success/failure already captured in topology. |
| `distribution-fitting-agent` | ✅ YES | Fit distributions to all extracted service times and arrival parameters. Validate with goodness-of-fit tests. |

## 6. Execution Order

1. **durations-processing-times-agent**: Extract service times per activity×resource group. Apply outlier exclusion (`/hbw/unload` 0.03s) and `/ov/burn` observed mean override.
2. **inter-arrival-times-agent**: Detect bursts, extract gap IATs, within-burst IATs, and burst sizes from `/hbw/unload` scheduled timestamps.
3. **distribution-fitting-agent**: Fit distributions to outputs from agents 1 and 2. Produce final parameter table for simulation model.

## 7. Assumptions & Risks

1. **Small sample sizes**: Many activities have <10 observations per resource. Distribution fits may be unreliable; recommend sensitivity analysis.
2. **WF_104 routing**: No complete cases. Service times extracted from partial sequences may not represent the full routing.
3. **Burst detection**: Threshold-based burst detection may misclassify edge cases. Validate with domain expert.
4. **Resource-specific service times**: Splitting by resource reduces sample sizes further. If distributions don't differ significantly between resources, consider merging.
5. **Intra-case concurrency**: Overlapping activities (`store_empty_bucket` → `burn`, `store_empty_bucket` → `vgr/transport`) may affect observed service times if the overlap represents parallel processing rather than sequential. Current plan extracts service times independently; concurrency is handled in the simulation model, not the extraction.
