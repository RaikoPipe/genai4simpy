# Extraction Plan Report

## 1. Scope and Data Summary

| Item | Value |
|---|---|
| Activity instances | 461 (452 success, 9 failure) |
| Cases (workpieces) | 38 (14 complete, 24 early exit) |
| Distinct activities | 20 |
| Product variants | 9 |
| Observation window | ~5 944 s (2021-06-30 15:24–17:03) |
| Arrival structure | 14 bursts, bursty open release |

## 2. Parameter Extraction Requirements

### 2.1 Service Times (Processing Times) — **REQUIRED**

**Source columns:** `time:timestamp` (on `start` row) → `operation_end_time` (on `complete` row).

**Grouping strategy:** Per **activity name** (`concept:name`). Activities that execute on multiple resources (e.g., `/vgr/pick_up_and_transport` on `vgr_1`/`vgr_2`, `/ov/burn` on `ov_1`/`ov_2`) are pooled because the resources are identical machines on different shop floors. No evidence of resource-specific performance differences.

**Activities requiring extraction (20 total):**

| # | Activity | Resource(s) | Est. Observations |
|---|---|---|---|
| 1 | `/hbw/unload` | hbw_2 | ~38 |
| 2 | `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | ~120+ (most frequent) |
| 3 | `/hbw/store_empty_bucket` | hbw_2 | ~28 |
| 4 | `/ov/burn` | ov_1, ov_2 | ~38 |
| 5 | `/ov/temper` | ov_1 | ~14 |
| 6 | `/wt/pick_up_and_transport` | wt_1, wt_2 | ~38 |
| 7 | `/mm/mill` | mm_1, mm_2 | ~20 |
| 8 | `/mm/deburr` | mm_1, mm_2 | ~28 |
| 9 | `/mm/drill` | mm_2 | ~8 |
| 10 | `/mm/transport_from_to` | mm_1 | ~2 |
| 11 | `/sm/sort` | sm_1, sm_2 | ~18 |
| 12 | `/sm/transport` | sm_1, sm_2 | ~16 |
| 13 | `/dm/lower` | dm_2 | ~5 |
| 14 | `/dm/cylindrical_drill` | dm_2 | ~4 |
| 15 | `/pm/punch_gill` | pm_1 | ~5 |
| 16 | `/pm/punch_recesses` | pm_1 | ~5 |
| 17 | `/pm/punch_ribbing` | pm_1 | ~6 |
| 18 | `/hw/human_review` | hw_1 | ~34 |
| 19 | `/hbw/get_empty_bucket` | hbw_1 | ~22 |
| 20 | `/hbw/store` | hbw_1 | ~14 |

**Cases to include:** All 461 activity instances with a `start` → `complete` pair. Failed instances (9) are **excluded** from service time estimation (they may have truncated durations). Retries of failed operations appear as separate activity instances and are included if they completed successfully.

**Cases to exclude from estimation:**
- 9 failed activity instances (`lifecycle:state = 'failure'`) — excluded from service time distribution fitting.
- No right-censored or left-censored cases (all started and completed within the window, or exited early with complete lifecycle rows).

### 2.2 Failure Probabilities — **REQUIRED**

**Source:** `lifecycle:state` on `complete` rows. 9 failures out of 461 instances (1.95% overall).

**Grouping:** Per activity. Extract failure rate = `count(failure) / count(started)` for each activity.

**Failure detail:** `response_status_code` (418 = precondition not met, 401 = not authorised) is available for diagnostic context but not needed as a simulation parameter.

**Activities with observed failures:** To be determined during extraction. Failures are sparse; some activities may have zero observed failures. For activities with 0 failures, the failure probability will be estimated as 0 with a note on sample size.

### 2.3 Arrival Process — **REQUIRED**

**Source:** `time:timestamp` of the first activity (`/hbw/unload`) per case.

**Structure:** Bursty arrivals — 14 bursts of 1–9 cases (mean 2.7), separated by gaps of ~395 s. Within-burst inter-arrival times are ~2.4 s.

**Extraction plan:**
1. Extract **inter-arrival times** between consecutive case starts (first `/hbw/unload` timestamp per case).
2. Extract **burst sizes** (number of cases per burst).
3. Extract **inter-burst gaps** (time between last case of one burst and first case of the next).
4. Model as a compound process: burst arrival (inter-burst gap distribution) × burst size distribution × within-burst spacing.

**Variant mix:** Extract the empirical variant probability distribution from the 38 cases (already in spec, but confirm with extraction).

### 2.4 Quantity/Quality Statistics — **NOT REQUIRED**

No quantity columns (batch sizes, throughput counts) exist in the log. Each case represents a single workpiece. Quality is fully captured by the success/failure outcome already handled in §2.2. No separate extraction needed.

## 3. Distribution Fitting Plan

| Parameter | Data Source | Sample Size (est.) | Fitting Approach |
|---|---|---|---|
| Service times (20 activities) | `operation_end_time − time:timestamp` (start→complete) | 2–120+ per activity | Fit candidate distributions (exponential, lognormal, gamma, Weibull); select by AIC/BIC. Low-sample activities (<5) may use fixed or uniform distributions. |
| Inter-burst gaps | Time between burst boundaries | 13 gaps | Fit continuous distribution (exponential, lognormal). |
| Burst sizes | Cases per burst | 14 observations | Fit discrete distribution (Poisson, geometric). |
| Within-burst spacing | Inter-arrival within bursts | ~24 intra-burst gaps | Fit continuous distribution. |
| Failure probabilities | Per-activity failure counts | 9 total failures | Binomial proportion; report point estimate and confidence interval. |

**Low-sample warning:** Activities with ≤5 observations (`/mm/transport_from_to`: ~2, `/dm/cylindrical_drill`: ~4, `/dm/lower`: ~5, `/pm/punch_gill`: ~5, `/pm/punch_recesses`: ~5) will have high uncertainty. Consider pooling with similar activities (e.g., all `/pm/*` activities) if distributions are compatible, or using the planned nominal duration as a fallback.

## 4. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | ✅ YES | 20 activities with start→complete timestamps. Primary parameter extraction. |
| **inter-arrival-times-agent** | ✅ YES | Bursty arrival process with 39 case starts. Needs burst/gap/within-burst decomposition. |
| **quantities-quality-agent** | ❌ NO | No quantity columns; quality captured by success/failure (handled by durations agent's failure tracking). |
| **distribution-fitting-agent** | ✅ YES | Required for all extracted parameters: service times (20 distributions), arrival process (3 distributions), failure rates (20 proportions). |

### Execution Order

1. **durations-processing-times-agent** — Extract service times and failure counts per activity.
2. **inter-arrival-times-agent** — Extract case arrival timestamps, identify bursts, compute inter-arrival metrics.
3. **distribution-fitting-agent** — Fit distributions to all extracted numeric parameters from steps 1 and 2.

## 5. Assumptions and Notes

1. **Pooling across resources:** Activities executed on multiple identical resources (e.g., `/vgr/pick_up_and_transport` on `vgr_1`/`vgr_2`) are pooled. If distribution fitting reveals bimodality, re-extract per resource.
2. **Early exits:** 24 cases exit mid-process (scrap/abandonment). Their completed activity instances are included in service time estimation. Early exit probabilities are already in the spec and not re-estimated here.
3. **Retries:** Failed operations that are retried appear as new activity instances. Retries are included in service time estimation if they completed successfully.
4. **Low-sample activities:** 5 activities have ≤5 observations. Distribution fitting may be unreliable; nominal planned durations may serve as fallback.
5. **Concurrent steps:** 5 concurrent step pairs exist (e.g., `/hbw/store_empty_bucket` || `/ov/burn`). These affect queueing behavior but not service time extraction.
6. **hbw priority queue:** The hbw resource class uses priority scheduling (not FIFO). This affects waiting times but not service times, which are extracted from start→complete only.
