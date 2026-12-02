# Extraction Plan Report — Fischertechnik Lab A

## 1. Parameter Extraction Decisions

| Parameter | Extract? | Rationale |
|---|---|---|
| **Service times** | ✅ YES | `operation_end_time` and `time:timestamp` (on 'start' row) exist in cleaned data. Service time = `operation_end_time` − `time:timestamp`. Essential for all 20 activities. |
| **Arrival process** | ✅ YES | Bursty release pattern confirmed (7 bursts, mean burst size 2.57, burst IAT 1.6s, gap IAT 377.5s). Need inter-arrival times between case starts. |
| **Quantities/quality** | ❌ SKIP | No quantity or quality columns in cleaned data. Each case = 1 workpiece. No yield/defect metrics beyond success/failure (already captured in routing). |
| **Distribution fitting** | ✅ YES | Required for service times and inter-arrival times. Will fit candidate distributions and select via AIC/BIC. |

## 2. Agent Deployment Recommendation

| # | Sub-Agent | Deploy? | Reason |
|---|---|---|---|
| 1 | `durations-processing-times-agent` | ✅ YES | Extract service times for all 20 activities from lifecycle rows. |
| 2 | `inter-arrival-times-agent` | ✅ YES | Extract inter-arrival times between case starts (`/hbw/unload` timestamps). |
| 3 | `quantities-quality-agent` | ❌ NO | No quantity/quality columns exist. Not applicable. |
| 4 | `distribution-fitting-agent` | ✅ YES | Fit distributions to extracted service times and inter-arrival times. |

**Execution order:** 1 → 2 → 4 (parallel extraction of 1 and 2, then 4 depends on both).

## 3. Grouping Strategy

### 3.1 Service Times

**Group by: Activity name** (e.g., `/hbw/unload`, `/vgr/pick_up_and_transport`).

- 20 distinct activities across 9 variants.
- Activities are resource-specific in routing (e.g., `/vgr/pick_up_and_transport` uses vgr_1 or vgr_2 depending on step), but with only 192 total instances, grouping by activity name provides sufficient sample size per group.
- No evidence of resource-specific service time differences within the same activity name.

### 3.2 Inter-Arrival Times

**Group by: Burst phase** (within-burst vs between-burst).

- Releases follow a bursty pattern: cases arrive in clusters of 1–8 (mean 2.57) spaced ~1.6s apart, with ~377s gaps between bursts.
- Extract two distributions: (a) intra-burst IAT, (b) inter-burst gap IAT.

## 4. Cases to Exclude (Censoring)

| Category | Cases | Action |
|---|---|---|
| **Right-censored** (cut by window end) | WF_104_21, WF_108_18, WF_109_16 | Exclude from service time estimation for activities *after* the censoring point. Include observed service times for activities completed before truncation. |
| **Incomplete interior** (early exit) | 12 cases | Include all observed service times. These are valid completions of the activities they reached. Early exit is modelled in routing, not in durations. |
| **Failures** | 8 activity instances (4× 418, 1× 401, 3× ValueError) | Include in service time estimation. Failed instances may have biased durations (shorter if failed early), but excluding them would introduce selection bias. Flag in distribution fitting notes. |
| **Complete cases** | WF_101_31, WF_102_32, WF_1106_21 | Include all service times. High-confidence reference data. |

## 5. Extraction Details

### 5.1 Service Time Extraction

- **Source:** `eventlog_cleaned.parquet`
- **Method:** For each activity instance, find the 'start' lifecycle row and compute `operation_end_time` − `time:timestamp`.
- **Grouping:** By `concept:name` (activity name).
- **Output:** One service time per completed activity instance (success or failure).
- **Expected sample sizes:** Varies by activity. Common activities (`/vgr/pick_up_and_transport`) may have 30–50 instances; rare activities (variant-specific) may have 1–5 instances.

### 5.2 Inter-Arrival Time Extraction

- **Source:** `eventlog_cleaned.parquet`
- **Method:** Extract `time:timestamp` of the first activity (`/hbw/unload`) for each case. Sort by timestamp. Compute differences between consecutive case starts.
- **Burst detection:** Use the topology report's burst boundaries (7 bursts identified). Split IATs into intra-burst and inter-burst groups.
- **Output:** Two IAT series: (a) within-burst IATs, (b) between-burst gap IATs.

### 5.3 Distribution Fitting

- **Service times:** Fit candidate distributions (Exponential, Weibull, Lognormal, Gamma, Normal) per activity. Select via AIC. For activities with <5 observations, use empirical mean and flag as low-confidence.
- **Inter-arrival times:** Fit distributions to intra-burst and inter-burst IATs separately. Expected: intra-burst ≈ Uniform or Exponential (short, regular); inter-burst ≈ Exponential or Weibull (longer, variable).

## 6. Assumptions and Notes

1. **Service times are activity-level, not resource-level.** Activities executed by different resources (e.g., `/vgr/pick_up_and_transport` on vgr_1 vs vgr_2) are pooled. This is a pragmatic choice given small sample sizes.
2. **Failed activity instances are included** in service time estimation. Their durations may be shorter (early failure) or longer (hung process), but exclusion would bias the sample toward successes.
3. **Right-censored cases contribute partial data.** Only service times for activities completed before the window end are included.
4. **Burst boundaries** are taken from the topology report's release control analysis. If the inter-arrival agent detects different burst structure, it should override these boundaries.
5. **No initial WIP** at window start (confirmed by spec). All cases are fresh arrivals.
6. **Uniform variant probability** (1/9) is assumed per spec, though the observed mix is biased by censoring. This does not affect duration extraction but may affect simulation calibration.
