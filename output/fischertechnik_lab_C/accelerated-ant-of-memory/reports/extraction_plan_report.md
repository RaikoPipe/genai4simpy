# Extraction Plan Report — Fischertechnik Lab C

## 1. Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **Yes** | 374 successful completions with start/complete timestamps; service times computable as `operation_end_time − time:timestamp` on 'start' row |
| `inter-arrival-times-agent` | **Yes** | 37 cases with observable release times; bursty arrival pattern (12 bursts, mean size 3.08) requires characterisation |
| `quantities-quality-agent` | **No** | No quantity or quality columns in the dataset. Only 5 failures (1.3%) captured via `response_status_code`; insufficient for quality modelling |
| `distribution-fitting-agent` | **Yes** | Required to fit distributions to extracted service times and inter-arrival times |

## 2. Service Time Extraction (durations-processing-times-agent)

### 2.1 Data Source
- **Start time**: `time:timestamp` on rows where `lifecycle:transition = 'start'`
- **End time**: `operation_end_time` on rows where `lifecycle:transition = 'complete'`
- **Service time** = `operation_end_time` − `time:timestamp` (start row)
- Link rows via `identifier:id`

### 2.2 Grouping Strategy

**Primary grouping: per activity** (21 distinct activities).

**Resource-specific splitting** for activities served by multiple resources where shop-floor location may affect duration:

| Activity | Resources | Split by Resource? | Rationale |
|---|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | **Yes** | Different shop floors (1 vs 2); transport distances and loads differ by location |
| `/sm/sort` | sm_1, sm_2 | **Yes** | Different shop floors; may have different part mixes |
| `/sm/transport` | sm_1, sm_2 | **Yes** | Different shop floors |
| `/mm/mill` | mm_1, mm_2 | **Yes** | Different shop floors; mm_2 also serves `/mm/drill` and `/mm/transport_from_to` |
| `/mm/deburr` | mm_1, mm_2 | **Yes** | Different shop floors |
| `/ov/burn` | ov_1, ov_2 | **Yes** | Different shop floors; ov_1 also serves `/ov/temper` |
| All other activities | Single resource | No | Deterministic resource assignment; no pooling needed |

This yields **~25–28 service time groups** (21 activities + 6 resource splits).

### 2.3 Cases to Exclude

| Exclusion | Count | Reason |
|---|---|---|
| Failed completions (`lifecycle:state = 'failure'`) | 5 instances | Retries appear as new activity instances; failed durations are not representative of normal processing |
| Incomplete cases (24 early exits) | — | **Do NOT exclude** — completed activity instances within early-exit cases are valid service time observations |

### 2.4 Expected Sample Sizes

High-frequency activities (good samples):
- `/vgr/pick_up_and_transport`: ~80 instances (split ~40 vgr_1, ~40 vgr_2)
- `/hbw/unload`: ~37 instances
- `/hbw/store_empty_bucket`: ~37 instances

Low-frequency activities (thin samples, ≤5 observations):
- `/dm/cylindrical_drill`, `/dm/lower`, `/pm/punch_gill`, `/pm/punch_ribbing`, `/pm/punch_recesses`, `/ov/temper`, `/mm/transport_from_to`

For thin samples, the distribution-fitting agent should use conservative defaults (e.g., fixed or uniform distributions) rather than overfitting.

## 3. Inter-Arrival Time Extraction (inter-arrival-times-agent)

### 3.1 Data Source
- **Arrival time**: `time:timestamp` on the `scheduled` row of the first activity (`/hbw/unload`) for each case
- **Case identifier**: `case` column
- Sort cases by their first arrival timestamp to compute inter-arrival times

### 3.2 Extraction Scope
- **37 cases** total; all have observable first-activity timestamps
- Compute **36 inter-arrival times** (differences between consecutive case arrivals)
- Characterise the **burst structure**: 12 bursts identified, with burst IAT (~2s) and gap IAT (~417s)

### 3.3 Modelling Approach
The arrival process is **open with bursty releases**. Extract:
1. **Inter-burst times** (gaps between bursts): ~417s mean
2. **Burst sizes**: mean 3.08 cases per burst
3. **Intra-burst inter-arrival times**: ~2s mean between cases within a burst

This supports a compound arrival model (e.g., Poisson bursts with geometric/ Poisson burst sizes).

## 4. Distribution Fitting (distribution-fitting-agent)

### 4.1 Input Data
- Service time samples per activity (or activity × resource) group
- Inter-arrival time samples (burst-level and intra-burst)

### 4.2 Fitting Strategy
1. **Service times**: Fit candidate distributions (exponential, lognormal, gamma, normal, uniform, fixed) per group. Use AIC/BIC for selection. For groups with <5 observations, default to fixed (using `planned_operation_time` as reference) or uniform.
2. **Inter-arrival times**: Fit separate distributions for inter-burst and intra-burst intervals.
3. **Validation**: Compare fitted distributions against empirical percentiles (p50, p90, p95) and `planned_operation_time` as a sanity check.

### 4.3 Special Considerations
- **Small samples**: Many activities have ≤10 observations. Prefer simpler distributions (exponential, fixed) over complex ones (gamma, lognormal) to avoid overfitting.
- **`planned_operation_time`**: Available for all 379 instances; use as a prior or sanity bound for fitted means.
- **Resource heterogeneity**: If vgr_1 and vgr_2 service times for `/vgr/pick_up_and_transport` are statistically indistinguishable, merge them. Same for other split groups.

## 5. Execution Order

```
Phase 1 (parallel):
  ├─ durations-processing-times-agent  → service time samples per group
  └─ inter-arrival-times-agent         → arrival time samples

Phase 2 (sequential, depends on Phase 1):
  └─ distribution-fitting-agent        → fitted distributions for all parameters
```

The `quantities-quality-agent` is **not deployed** — no relevant data exists.

## 6. Special Considerations for This Dataset

1. **Lifecycle layout**: Service times require joining `start` and `complete` rows via `identifier:id`. Do not use `complete_service_time` (includes queueing delay).

2. **High early-exit rate**: 64.9% of cases exit mid-process. This reduces sample sizes for downstream activities but does not invalidate upstream observations.

3. **Priority queueing at hbw**: `/hbw/store_empty_bucket` pre-empts `/hbw/unload`. This affects waiting times but not service times (service time is measured from start to complete, independent of queue discipline).

4. **Intra-case concurrency**: 4 activity pairs overlap. Service times are unaffected (measured per activity instance), but the simulation must model concurrency correctly.

5. **Two shop floors**: Activities on `_1` vs `_2` resources may have systematically different durations due to physical layout. Resource-specific splitting captures this.

6. **Thin samples**: With only 37 cases and 21 activities, many groups will have very few observations. The distribution-fitting agent must handle small-sample regimes gracefully.

7. **Retries**: 5 failed instances are excluded from service time estimation. Their retry instances (if present) are included as normal observations.
